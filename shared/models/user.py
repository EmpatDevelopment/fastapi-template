from typing import Optional

from sqlalchemy.orm import Mapped, mapped_column

from .base import Model
from .mixins import TimestampMixin


class User(Model, TimestampMixin):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)

    email: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[Optional[str]]
    google_user_id: Mapped[Optional[str]] = mapped_column(unique=True, index=True)
    apple_user_id: Mapped[Optional[str]] = mapped_column(unique=True, index=True)
    facebook_user_id: Mapped[Optional[str]] = mapped_column(unique=True, index=True)
