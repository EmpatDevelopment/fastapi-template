from datetime import datetime
from functools import wraps
from typing import Any, Callable, ParamSpec, TypeVar

from pytz import UTC

from shared.errors import ExpError, ValidationError
from shared.schemas import OkResponse
from shared.types import Error, Ok, Result

T = TypeVar('T')
E = TypeVar('E', bound=Exception)
P = ParamSpec('P')


def unwrap_result(func: Any) -> Any:
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any):
        res, err = await func(*args, **kwargs)
        if err:
            raise err
        return res

    return wrapper


def unwrap_option_error(func: Any) -> Any:
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any):
        err = await func(*args, **kwargs)
        if err:
            raise err
        return OkResponse()

    return wrapper


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def make(
    constructor: Callable[P, T],
    *args: P.args,
    **kwargs: P.kwargs,
) -> Result[T, ExpError]:
    try:
        return Ok(constructor(*args, **kwargs))
    except Exception as e:
        return Error(
            ValidationError(
                e,
                'Invalid input',
                {
                    'args': args,
                    'kwargs': kwargs,
                },
            )
        )
