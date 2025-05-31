# FastAPI x Celery Integration (Async-Safe)

This guide provides a clean and robust way to use **Celery** 
tasks in a **FastAPI** application while keeping the FastAPI 
endpoints fully asynchronous. Celery is a synchronous task queue, 
and calling it directly from `async def` endpoints can block the 
event loop. We'll show how to safely delegate task creation and 
status checking using `run_in_executor`.

---

## ✅ Project Structure

```
app/
├── shared/
│   ├── celery_app/         
│       ├── get_celery_app.py     # Celery instance setup
├── example_app/
│   └── tasks/                    # Celery task definitions
│       ├── <task_name>.py        # Task definition
```

Tasks are defined in `app/example_app/tasks/`, and the Celery
instance is set up in `app/shared/celery_app/get_celery_app.py`.

If some tasks are shared across multiple apps, you can place them in
`app/shared/tasks/`.

---


## 🪄 How to Launch Celery Worker

As defined in **Makefile** you can run the Celery worker with:

```bash
make celery-worker
```
This will start the Celery worker using the configuration defined in `shared/celery_app/get_celery_app.py`.
```bash
make celery-beat
```
This will start the Celery beat scheduler if you have periodic tasks defined.

---

## 🚀 Example Celery Task

**`app/tasks/example.py`**

```python
from time import sleep
from celery import shared_task

@shared_task
def example_task(x: int, y: int) -> int:
    sleep(2)  # simulate heavy computation
    return x + y
```

---

## 🌐 FastAPI Routes (Async-Safe)

**`app/api/routes/tasks.py`**

```python
from fastapi import APIRouter, HTTPException
from celery.result import AsyncResult
import asyncio
from functools import partial
from typing import Any

from app.example_app.tasks.example_tasks import example_task

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/example")
async def create_task(x: int, y: int) -> dict[str, str]:
    # Run .delay() in a thread pool
    task = await asyncio.get_event_loop().run_in_executor(
        None,
        partial(example_task.delay, x, y)
    )
    return {"task_id": task.id}

@router.get("/status/{task_id}")
async def get_task_status(task_id: str) -> dict[str, Any]:
    task_result = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: AsyncResult(task_id)
    )

    if not task_result:
        raise HTTPException(status_code=404, detail="Task not found")

    result = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: task_result.result if task_result.ready() else None
    )

    return {
        "task_id": task_id,
        "status": task_result.status,
        "result": result
    }
```

---

## 🧪 Using Context Manager for Task Results

A cleaner way to retrieve results safely:

```python
from contextlib import asynccontextmanager
from celery.result import AsyncResult
import asyncio

@asynccontextmanager
async def get_celery_result(task_id: str):
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, lambda: AsyncResult(task_id))
    try:
        yield result
    finally:
        pass  # optional cleanup if needed
```

Usage:

```python
@router.get("/safe-status/{task_id}")
async def get_task_status_safe(task_id: str):
    async with get_celery_result(task_id) as result:
        status = await asyncio.get_event_loop().run_in_executor(None, lambda: result.status)
        output = await asyncio.get_event_loop().run_in_executor(None, lambda: result.result if result.ready() else None)

        return {
            "task_id": task_id,
            "status": status,
            "result": output,
        }
```

---

## ⚠️ Error Handling Example

Always guard against task issues:

```python
from fastapi import HTTPException
from celery.exceptions import TimeoutError, TaskRevokedError

@router.get("/status/{task_id}/safe")
async def safe_get(task_id: str):
    try:
        async with get_celery_result(task_id) as result:
            status = await asyncio.get_event_loop().run_in_executor(None, lambda: result.status)
            output = await asyncio.get_event_loop().run_in_executor(None, lambda: result.result if result.ready() else None)

            return {
                "task_id": task_id,
                "status": status,
                "result": output,
            }

    except (TimeoutError, TaskRevokedError) as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## ✅ Summary

* Use `asyncio.run_in_executor` to safely invoke Celery in `async def` endpoints.
* Do **not** call `.delay()` or `.get()` directly inside async functions without wrapping.
* Use `AsyncResult` for polling task status.
* Protect result retrieval with error handling and context management.

This pattern allows you to fully benefit from async FastAPI performance without blocking the event loop.
