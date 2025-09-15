from datetime import datetime
from enum import Enum
from typing import Annotated

from passlib.context import CryptContext
from sqlalchemy import DateTime
from sqlalchemy.orm import mapped_column

CREATED_AT = Annotated[
    datetime, mapped_column(DateTime, default=datetime.now, nullable=False),
]
UPDATED_AT = Annotated[
    datetime, mapped_column(DateTime,
                            default=datetime.now,
                            onupdate=datetime.now,
                            nullable=False,
                            ),
]
MAX_REST_NAME_LENGTH = 50


class UserRole(str, Enum):
    """Роли пользователей."""

    INTERN = "INTERN"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"


class CheckpointType(str, Enum):
    """Типы чекпоинтов(контрольных точек)."""

    NOTICE = "NOTICE"
    TEST = "TEST"
    FEEDBACK = "FEEDBACK"


class RoadmapStatus(str, Enum):
    """Статусы роадмапа (дорожной карты)."""

    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"


pwd_context = CryptContext(
    schemes=['bcrypt'],
    deprecated='auto',
    bcrypt__rounds=12,
)
