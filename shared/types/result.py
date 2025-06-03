from typing import Any, Tuple, TypeVar

T = TypeVar('T')
Result = Tuple


def Ok(v: T) -> Result[T, Any]:
    return v, None


def Err(e: T) -> Result[Any, T]:
    return None, e
