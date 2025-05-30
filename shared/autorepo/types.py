from typing import Any, Protocol, Self, runtime_checkable


@runtime_checkable
class FilterableQuery(Protocol):
    is_select: bool
    is_update: bool
    is_delete: bool
    is_insert: bool

    def where(self, *where: Any) -> Self: ...

    def exists(self) -> Self: ...

    def order_by(self, args: Any) -> Self: ...

    def limit(self, limit: int) -> Self: ...

    def join(self, *args: Any) -> Self: ...


@runtime_checkable
class NonFilterableQuery(Protocol):
    is_select: bool
    is_update: bool
    is_delete: bool
    is_insert: bool


Query = FilterableQuery | NonFilterableQuery
