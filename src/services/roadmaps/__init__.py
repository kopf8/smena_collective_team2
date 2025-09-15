from .admin import CheckpointModelAdmin as CheckpointModelAdmin
from .admin import FeedbackModelAdmin as FeedbackModelAdmin
from .admin import FeedbackResultModelAdmin as FeedbackResultModelAdmin
from .admin import NoticeModelAdmin as NoticeModelAdmin
from .admin import NoticeResultsModelAdmin as NoticeResultsModelAdmin
from .admin import RoadmapModelAdmin as RoadmapModelAdmin

# Экспорт только нужных классов
__all__ = [
    "RoadmapModelAdmin",
    "CheckpointModelAdmin",
    "NoticeModelAdmin",
    "FeedbackModelAdmin",
    "FeedbackResultModelAdmin",
    "NoticeResultsModelAdmin",
]
