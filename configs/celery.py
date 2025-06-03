from typing import List

from pydantic import Field

from .base import Config


class CeleryConfig(Config):
    BROKER_URL: str = Field(..., description="URL for the message broker")
    RESULT_BACKEND: str = Field(..., description="URL for the result backend")
    TIMEZONE: str = Field(..., description="Timezone for the tasks")
    
    # Format serialization of tasks
    TASK_SERIALIZER: str = "json"
    
    # Format serialization of results
    RESULT_SERIALIZER: str = "json"

    # Allowed content types for tasks
    ACCEPT_CONTENT: List[str] = ["json"]

    class Config:
        env_prefix = 'CELERY_'