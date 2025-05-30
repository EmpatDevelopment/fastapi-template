from typing import Any, Protocol, Self


class ISelect(Protocol):
    def where(self, *where: Any) -> Self: ...

    def join(self, *join: Any) -> Self: ...


class IUpdate(Protocol):
    def where(self, *where: Any) -> Any: ...


class IDelete(Protocol):
    def where(self, *where: Any) -> Any: ...
