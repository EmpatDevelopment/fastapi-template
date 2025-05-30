from sqlalchemy import Column, DateTime
from sqlalchemy.sql import func


class TimestampMixin(object):
    """Mixin to add created_at and updated_at timestamps to a model."""
    created_at = Column(
        DateTime,
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
    )
