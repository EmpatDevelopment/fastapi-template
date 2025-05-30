from typing import Any, Generic, List, Self, Tuple, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict
from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.types import Ok, Result


class Params(BaseModel): ...


class Response(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    def as_result(self) -> Result[Self, Any]:
        return Ok(self)


T = TypeVar('T')


class PaginatedResponse(Response, Generic[T]):
    items: List[T]
    next: str | None
    prev: str | None


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra = 'allow',
    )

    def __hash__(self) -> int:
        return id(self)


class Page(Response, Generic[T]):
    items: List[T]
    next: Tuple[int | str | UUID, Any] | None
    prev: Tuple[int | str | UUID, Any] | None
