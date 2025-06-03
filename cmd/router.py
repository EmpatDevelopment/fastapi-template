from fastapi import FastAPI

from app import auth, healthcheck

api_v1_app = FastAPI()

api_v1_app.include_router(
    router=auth.router,
    prefix="/auth",
    tags=["Auth"],
)
api_v1_app.include_router(
    router=healthcheck.router,
    prefix="/healthcheck",
    tags=["Healthcheck"]
)

__all__ = ['api_v1_app']
