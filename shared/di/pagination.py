from base64 import b64decode
from typing import Any, Callable, Optional, Type, TypeVar

from fastapi import Query

from shared.errors import ValidationError

T = TypeVar('T', bound=Any)


def get_optional_pagination_params(
    validator: Type[T],
) -> Callable[[], Optional[T]]:
    def _(
        cursor: str | None = Query(None),
    ) -> Optional[T]:
        if cursor is None:
            return None

        try:
            cursor = b64decode(cursor).decode()
            claims = validator.model_validate_json(cursor)
        except Exception as e:
            raise ValidationError(
                message='Invalid cursor',
                origin=e,
            )

        return claims

    return _
