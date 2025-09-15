from __future__ import annotations

from fastadmin import (
    SqlAlchemyModelAdmin,
    WidgetType,
    action,
    display,
    register,
)
from sqlalchemy import select, update

from core.db import AsyncSessionLocal
from services.roadmaps.models import (
    Checkpoint,
    Feedback,
    FeedbackResult,
    Notice,
    NoticeResult,
    Roadmap,
    RoadmapCheckpoint,
)
from services.users.models import Intern, User


@register(Roadmap, sqlalchemy_sessionmaker=AsyncSessionLocal)
class RoadmapModelAdmin(SqlAlchemyModelAdmin):
    """Class for Checkpoint model in admin."""

    verbose_name = 'Роудмап'
    verbose_name_plural = 'Роудмапы'
    empty_value_display: str = "-"

    list_display = (
        'id',
        'name',
        'user',
        'full_name_and_role',
        'status',
        'is_active',
        'parent_id',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = (
        'status',
        'is_active',
        'full_name_and_role',
    )
    search_fields = (
        'name',
    )
    fields = (
        'name',
        'user',
        'full_name_and_role',
        'status',
        'is_active',
        'parent_id',
        'created_at',
        'updated_at',
    )
    list_select_related = ('user', )
    actions = (
        'activate',
        'deactivate',
    )

    @display()
    def parent_id(self, obj: Roadmap) -> int | str:
        """Display parent_id."""
        return obj.parent_roadmap_id or '—'

    @display()
    async def full_name_and_role(self, iid: int) -> str:
        """Display full name and role of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            admin = iid
            query = (
            select(User)
            .join(Roadmap, Roadmap.user_id == User.id)
            .where(Roadmap.user_id == admin.user_id))
            result = await session.scalars(query)
            obj = result.first()
            if not obj:
                return None
            midle = obj.middle_name if obj.middle_name else ''
            return (
                obj.first_name+' '
                +midle+' '
                +obj.last_name+' '
                +obj.role
            )

    @action(description='Set as active')
    async def activate(self, ids: list[int]) -> None:
        """Activate roadmap entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Roadmap).where(
                Roadmap.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate roadmap entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Roadmap).where(
                Roadmap.id.in_(ids),
                ).values(is_active=False))
            await session.commit()


@register(Checkpoint, sqlalchemy_sessionmaker=AsyncSessionLocal)
class CheckpointModelAdmin(SqlAlchemyModelAdmin):
    """Class for Checkpoint model in admin."""

    verbose_name = 'Чекпоинт'
    verbose_name_plural = 'Чекпоинты'

    list_display = (
        'id',
        'description',
        'type_checkpoint',
        'start_time_checkpoint',
        'control_time_checkpoint',
        'reminder_day',
        'index_checkpoint',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = (
        'type_checkpoint',
        'start_time_checkpoint',
        'control_time_checkpoint',
        'reminder_day',
    )
    search_fields = (
        'description',
    )
    fields = (
        'description',
        'type_checkpoint',
        'start_time_checkpoint',
        'control_time_checkpoint',
        'reminder_day',
        'index_checkpoint',
        'created_at',
        'updated_at',
    )
    formfield_overrides = {
        'start_time_checkpoint': (
            WidgetType.DateTimePicker, {'required': True}),
        'control_time_checkpoint': (
            WidgetType.DateTimePicker, {'required': True}),
        'reminder_day': (
            WidgetType.InputNumber, {'required': True}),
    }


@register(Notice, sqlalchemy_sessionmaker=AsyncSessionLocal)
class NoticeModelAdmin(SqlAlchemyModelAdmin):
    """Class for Notice model in admin."""

    verbose_name = 'Уведомление'
    verbose_name_plural = 'Уведомления'

    list_display = (
        'id',
        'notice',
        'response_feedback',
        'notice_reactions',
        'checkpoint',
        'is_active',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = (
        'notice',
        'response_feedback',
        'notice_reactions',
    )
    search_fields = (
        'notice',
    )
    actions = (
        'activate',
        'deactivate',
    )
    fields = (
        'notice',
        'response_feedback',
        'notice_reactions',
        'checkpoint',
        'is_active',
        'created_at',
        'updated_at',
    )

    @action(description='Set as active')
    async def activate(self, ids: list[int]) -> None:
        """Activate notice entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Notice).where(
                Notice.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate notice entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Notice).where(
                Notice.id.in_(ids),
                ).values(is_active=False))
            await session.commit()


@register(Feedback, sqlalchemy_sessionmaker=AsyncSessionLocal)
class FeedbackModelAdmin(SqlAlchemyModelAdmin):
    """Class for Feedback model in admin."""

    verbose_name = 'Обратная связь'
    verbose_name_plural = 'Обратная связь'

    list_display = (
        'id',
        'text',
        'checkpoint',
        'is_active',
        'created_at',
        'updated_at',
    )
    readonly_fields = (
        'created_at',
        'updated_at',
    )
    list_filter = ('checkpoint',)
    search_fields = ('text',)
    fields = (
        'text',
        'checkpoint',
        'is_active',
        'created_at',
        'updated_at',
    )
    actions = (
        'activate',
        'deactivate',
    )

    @action(description='Set as active')
    async def activate(self, ids: list[int]) -> None:
        """Activate feedback entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Feedback).where(
                Feedback.id.in_(ids),
                ).values(is_active=True))
            await session.commit()

    @action(description='Deactivate')
    async def deactivate(self, ids: list[int]) -> None:
        """Deactivate feedback entries by their IDs."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            await session.execute(
                update(Feedback).where(
                Feedback.id.in_(ids),
                ).values(is_active=False))
            await session.commit()


@register(FeedbackResult, sqlalchemy_sessionmaker=AsyncSessionLocal)
class FeedbackResultModelAdmin(SqlAlchemyModelAdmin):
    """Class for FeedbackResult model in admin."""

    verbose_name = 'Результат обратной связи'
    verbose_name_plural = 'Результаты обратной связи'

    list_display = (
        'id',
        'feeback_free',
        'intern',
        'intern_name',
        'feedback',
        'sent_at',
        'responded_at',
    )
    list_filter = (
        'feeback_free',
        'intern',
        'feedback',
    )
    search_fields = (
        'feeback_free',
        'intern',
        'feedback',
    )
    fields = (
        'feeback_free',
        'intern',
        'feedback',
        'sent_at',
        'responded_at',
    )

    @display()
    async def intern_name(self, obj: FeedbackResult) -> str:
        """Display full name of the intern."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            intern = await session.get(
                Intern,
                obj.intern_id,
                populate_existing=True,
            )
            user = await session.get(User, intern.user_id)
            return f"{user.first_name} {user.last_name}"


@register(NoticeResult, sqlalchemy_sessionmaker=AsyncSessionLocal)
class NoticeResultsModelAdmin(SqlAlchemyModelAdmin):
    """Class for NoticeResult model in admin."""

    verbose_name = 'Результат уведомления'
    verbose_name_plural = 'Результаты уведомлений'

    list_display = (
        'id',
        'notice',
        'notice_text',
        'intern',
        'intern_name',
        'sent_notice_time',
        'responded_at',
        'response_index',
    )
    list_filter = ('notice', 'intern')
    search_fields = ('notice', 'intern')

    @display()
    async def intern_name(self, obj: NoticeResult) -> str:
        """Display full name and role of the intern."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            intern = await session.get(
                Intern,
                obj.intern_id,
                populate_existing=True,
            )
            user = await session.get(User, intern.user_id)
            return f'{user.first_name} {user.last_name}'

    @display()
    async def notice_text(self, obj:NoticeResult) -> str:
        """Display motice text of the user."""
        sessionmaker = self.get_sessionmaker()
        async with sessionmaker() as session:
            notice = await session.get(
                Notice,
                obj.notice_id,
                populate_existing=True,
            )
            return f'{notice.notice}'


@register(RoadmapCheckpoint, sqlalchemy_sessionmaker=AsyncSessionLocal)
class RoadmapCheckpointModelAdmin(SqlAlchemyModelAdmin):
    """Class for Test model in admin."""

    verbose_name = 'Чекпоинт дорожной карты'
    verbose_name_plural = 'Чекпоинты дорожных карт'

    list_display = (
        'id',
        'roadmap',
        'roadmap_name',
        'checkpoint',
        'checkpoint_description',
    )
    list_select_related = ('roadmap',  'checkpoint')

    @display()
    async def roadmap_name(self, obj: RoadmapCheckpoint) -> str:
        """Display question text."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Roadmap).where(Roadmap.id == obj.roadmap_id),
            )
            roadmap = result.scalar_one_or_none()
            return roadmap.name if roadmap and roadmap.name else ""

    @display()
    async def checkpoint_description(self, obj: RoadmapCheckpoint) -> str:
        """Display test name."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Checkpoint).where(Checkpoint.id == obj.checkpoint_id),
            )
            checkpoint = result.scalar_one_or_none()
            return checkpoint.description \
                if checkpoint and checkpoint.description else ""
