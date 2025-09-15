from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from crud.base import CRUDBase
from services.roadmaps.models import Roadmap


class RoadmapCRUD(CRUDBase):
    """CRUD-класс для работы с объектами Roadmap."""

    async def update_roadmap(
            self,
            roadmap_id: int,
            session: AsyncSession,
            **kwargs: dict[str, Any],
    ) -> Optional[Roadmap]:
        """Обновление объекта юзера."""
        roadmap = await session.get(self.model, roadmap_id)
        if roadmap:
            for key, value in kwargs.items():
                setattr(roadmap, key, value)
            await session.commit()
            await session.refresh(roadmap)
        return roadmap


roadmaps_crud = RoadmapCRUD(Roadmap)
