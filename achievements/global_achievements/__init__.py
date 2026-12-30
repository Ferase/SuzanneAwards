"""
Registry of global achievements.
"""

from .._base import GlobalAchievement

# General
from .delete_defaultcube import DeleteDefaultCube
from .recreate_defaultcube import RecreateDefaultCube
from .modes_1000 import Modes1000

# Object Creation
from .create_objects_1000 import CreateObjects1000
from .create_all_meshes import CreateAllMeshes
from .create_all_curves import CreateAllCurves

# Object Editing
from .move_world import MoveWorld

# Nodes
from .create_nodes_1000 import CreateNodes1000

# Daily Questions
from .first_daily_question import FirstDailyQuestion
from .daily_question_10 import DailyQuestion10
from .daily_question_20 import DailyQuestion20
from .daily_question_50 import DailyQuestion50
from .daily_question_100 import DailyQuestion100

# Rebder
from .render_10000 import Render10000
from .render_time_1h import RenderTime1H
from .render_time_5h import RenderTime5H
from .render_time_10h import RenderTime10H
from .render_time_24h import RenderTime24H
from .render_time_50h import RenderTime50H
from .render_time_100h import RenderTime100H

# Startup Streak
from .startup_2d import Startup2D
from .startup_7d import Startup7D
from .startup_14d import Startup14D
from .startup_30d import Startup30D
from .startup_60d import Startup60D
from .startup_180d import Startup180D
from .startup_365d import Startup365D

# Project
from .save_projects_50 import SaveProjects50
from .save_projects_100 import SaveProjects100
from .save_projects_250 import SaveProjects250
from .save_projects_500 import SaveProjects500
from .save_projects_1000 import SaveProjects1000

# Usage Time
from .time_used_10h import TimeUsed10H
from .time_used_24h import TimeUsed24H
from .time_used_100h import TimeUsed100H
from .time_used_250h import TimeUsed250H
from .time_used_500h import TimeUsed500H
from .time_used_1000h import TimeUsed1000H



GLOBAL_ACHIEVEMENT_CLASSES: list[GlobalAchievement] = [
    # General
    DeleteDefaultCube,
    RecreateDefaultCube,
    Modes1000,

    # Object Creation
    CreateObjects1000,
    CreateAllMeshes,
    CreateAllCurves,

    # Object Editing
    MoveWorld,

    # Nodes
    CreateNodes1000,

    # Daily Questions
    FirstDailyQuestion,
    DailyQuestion10,
    DailyQuestion20,
    DailyQuestion50,
    DailyQuestion100,

    # Render
    Render10000,
    RenderTime1H,
    RenderTime5H,
    RenderTime10H,
    RenderTime24H,
    RenderTime50H,
    RenderTime100H,

    # Startup Streak
    Startup2D,
    Startup7D,
    Startup14D,
    Startup30D,
    Startup60D,
    Startup180D,
    Startup365D,

    # Project
    SaveProjects50,
    SaveProjects100,
    SaveProjects250,
    SaveProjects500,
    SaveProjects1000,

    # Usage Time
    TimeUsed10H,
    TimeUsed24H,
    TimeUsed100H,
    TimeUsed250H,
    TimeUsed500H,
    TimeUsed1000H
]
