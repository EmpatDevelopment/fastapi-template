import base64
from typing import Generic, Tuple, TypeVar
from uuid import UUID

from pydantic import BaseModel

T = TypeVar('T')


class PaginationClaims(BaseModel, Generic[T]):
    cursor: Tuple[int | str | UUID, T] | None

    def encode(self) -> str:
        return base64.b64encode(self.model_dump_json().encode()).decode()
