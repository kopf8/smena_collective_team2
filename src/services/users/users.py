from typing import Optional

from sqlalchemy import select

from services.users.models import User

# sessionmaker import - to be added later
from . import async_session  # NoQA


async def get_user_or_none(user_id: int) -> Optional[User]:
    async with async_session() as session:
        query = select(User).filter_by(id=user_id)
        result = await session.execute(query)
        user = result.scalars().first()
        if user is None:
            return None
        return user
