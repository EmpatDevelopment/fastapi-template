from datetime import datetime
from typing import Any

from celery import shared_task


@shared_task(bind=True)
def example_task(self, x: int, y: int) -> int:
    """
    Example task that adds two numbers.
    This task can be used to demonstrate how to create and run tasks in Celery.
    """
    return x + y


@shared_task
def example_periodic_task() -> dict[str, Any]:
    """
    Example periodic task that runs every 5 minutes.
    This task can be used to perform regular operations such as cleanup,
    """
    return {
        "task": "example_periodic_task",
        "executed_at": datetime.now().isoformat(),
        "status": "success"
    }
