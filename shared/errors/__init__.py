from typing import Any, Dict
from shared.types import Error, Result


class ExpError(Exception):
    is_not_found = False
    is_data_integrity = False
    is_server_side = False
    is_permission_denied = False
    is_validation = False

    def __init__(
        self,
        origin: Exception,
        message: str,
        context: Dict[str, Any] | None = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.origin = origin
        self.context = context

    def as_not_found(self, message: str, context: Dict[str, Any] | None = None) -> 'NotFoundError':
        return NotFoundError(self, message, context)

    def as_data_integrity(self, message: str, context: Dict[str, Any] | None = None) -> 'DataIntegrityError':
        return DataIntegrityError(self, message, context)

    def as_server_side(self, message: str, context: Dict[str, Any] | None = None) -> 'ServerSideError':
        return ServerSideError(self, message, context)

    def as_permission_denied(self, message: str, context: Dict[str, Any] | None = None) -> 'PermissionDeniedError':
        return PermissionDeniedError(self, message, context)

    def as_validation(self, message: str, context: Dict[str, Any] | None = None) -> 'ValidationError':
        return ValidationError(self, message, context)

    def as_result(self) -> Result[Any, 'ExpError']:
        return Error(self)


class NotFoundError(ExpError):
    is_not_found = True


class DataIntegrityError(ExpError):
    is_data_integrity = True


class ServerSideError(ExpError):
    is_server_side = True


class PermissionDeniedError(ExpError):
    is_permission_denied = True


class ValidationError(ExpError):
    is_validation = True