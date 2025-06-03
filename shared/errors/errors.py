from abc import ABC
from typing import Any, Type

from shared.types import Err, Result


class ExpErr(ABC, Exception):
    def __init__(
        self,
        origin: Exception,
        message: str,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.origin: 'ExpErr | Exception' = origin

    def wrap_in(
        self, type_: Type['ExpErr'], message: str
    ) -> 'ExpErr':
        return type_(origin=self, message=message)

    def unwrap(self) -> 'ExpErr | Exception | None':
        return self.origin

    def as_result(self) -> Result[Any, 'ExpErr']:
        return Err(self)


class ErrNotFound(ExpErr): ...


class ErrAlreadyExists(ExpErr): ...


class ErrDataIntegrity(ExpErr): ...


class ErrPermissionDenied(ExpErr): ...


class ErrServerSide(ExpErr): ...


def do_something() -> ErrNotFound | ErrAlreadyExists | ErrDataIntegrity | ErrPermissionDenied | ErrServerSide:
    return ErrAlreadyExists(AssertionError("already exists"), "a")

def lol() -> None:
    err = do_something()
    if isinstance(err, ErrAlreadyExists):
        print("a")
    if err:
        print("a")