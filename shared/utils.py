from datetime import datetime

from pytz import UTC


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)