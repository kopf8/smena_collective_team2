from .admin import AdminModelAdmin as AdminModelAdmin
from .admin import InternModelAdmin as InternModelAdmin
from .admin import InvitationModelAdmin as InvitationModelAdmin
from .admin import RoadmapInternModelAdmin as RoadmapInternModelAdmin
from .admin import UserModelAdmin as UserModelAdmin

# Экспорт только нужных классов
__all__ = ['UserModelAdmin',
           'AdminModelAdmin',
           'InternModelAdmin',
           'InvitationModelAdmin',
           'RoadmapInternModelAdmin']
