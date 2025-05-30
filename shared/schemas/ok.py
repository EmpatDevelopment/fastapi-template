from typing import Literal

from .base import Response


class OkResponse(Response):
    message: Literal['ok'] = 'ok'
