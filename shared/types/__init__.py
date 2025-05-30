# from typing import Any, Tuple, TypeVar
#
# T = TypeVar('T')
# Result = Tuple
#
#
# def Ok(v: T) -> Result[T, Any]:
#     return v, None
#
#
# def Err(e: T) -> Result[Any, T]:
#     return None, e
#
#
# __all__ = ['Result', 'Ok', 'Err',]

from typing import Generic, TypeVar, Union

T = TypeVar('T')
E = TypeVar('E')

class Ok(Generic[T]):
    def __init__(self, value: T):
        self.value = value

    def is_ok(self) -> bool:
        return True

    def is_err(self) -> bool:
        return False


class Error(Generic[E]):
    def __init__(self, error: E):
        self.error = error

    def is_ok(self) -> bool:
        return False

    def is_err(self) -> bool:
        return True

Result = Union[Ok[T], Error[E]]

__all__ = ['Result', 'Ok', 'Error',]