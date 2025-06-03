from functools import lru_cache

from celery import Celery

from configs import CeleryConfig


@lru_cache
def get_celery_app() -> Celery:
    celery_app = Celery("app")

    config = CeleryConfig()
    celery_app.conf.update(config.model_dump())

    celery_app.autodiscover_tasks(["app"])
    return celery_app


celery = get_celery_app()
