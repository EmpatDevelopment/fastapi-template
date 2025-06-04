from functools import wraps
from typing import Any, Awaitable, Callable, ParamSpec, TypeVar

from sqlalchemy.exc import IntegrityError, NoResultFound

from shared.errors.errors import (
    ErrAlreadyExists,
    ErrDataIntegrity,
    ErrNotFound,
    ErrServerSide,
    ExpErr,
)
from shared.types import Err, Ok, Result

T = TypeVar('T')
P = ParamSpec('P')


def catch_database_errors(
    func: Callable[P, Awaitable[T]],
) -> Callable[P, Awaitable[Result[T, ExpErr]]]:
    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Result[T, ExpErr]:
        try:
            result = await func(*args, **kwargs)
            return Ok(result)

        except NoResultFound as e:
            return Err(ErrNotFound(origin=e, message='not found'))

        except IntegrityError as e:
            if hasattr(e.orig, 'pgcode') and e.orig.pgcode == '23505':  # type: ignore
                return Err(ErrAlreadyExists(origin=e, message='already exists'))
            else:
                return Err(ErrDataIntegrity(origin=e, message='invalid data'))

        except Exception as e:
            return Err(ErrServerSide(origin=e, message=str(e)))

    return wrapper
