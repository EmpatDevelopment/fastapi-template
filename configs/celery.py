from shared.schemas import Config


class CeleryConfig(Config):
    """Celery config

    Attributes:
        broker_url: URL for the message broker
        result_backend: URL for the result backend
        task_serializer: Format serialization of tasks
        result_serializer: Format serialization of results
        accept_content: Allowed content types for tasks
        timezone: Timezone for the tasks
        enable_utc: Use UTC for task scheduling
    """

    broker_url: str = "redis://localhost:6379/0"
    result_backend: str = "redis://localhost:6379/0"
    task_serializer: str = "json"
    result_serializer: str = "json"
    accept_content: list[str] = ["json"]
    timezone: str = "Europe/Kiev"
    enable_utc: bool = True
    beat_schedule: dict = {
        "example_periodic_task": {
            "task": "app.example_app.tasks.example_periodic_task",
            "schedule": 300.0, # Every 5 minutes
        }
    }