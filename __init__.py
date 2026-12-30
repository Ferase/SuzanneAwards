import bpy

from . import savedata
from . import preferences
from . import state
from . import exp
from . import playtime
from . import manager
from . import toast
from . import sound
from . import daily
from . import ui
from . import collectibles
from . import question

from .sources import operator_poll
from .sources import undo_redo_watch
from .sources import file_watch
from .sources import render_watch
from .sources import keyframes_watch

# Modules to initialize
_modules = (
    # Subsystems
    preferences,
    playtime,
    ui,
    toast,
    sound,
    question,

    # Watchers
    operator_poll,
    undo_redo_watch,
    file_watch,
    render_watch,
    keyframes_watch
)



def register():
    """Register all modules and run startup routines."""

    # Load all save data
    savedata.load_all()

    # Load subsystems with newly-loaded save data
    state.load()
    exp.load()
    daily.load()
    collectibles.init_collectibles()
    collectibles.load()
    question.init_questions()
    question.load()

    # Initialize all achievements
    manager.init_achievements()

    # Register each module
    for mod in _modules:
        if hasattr(mod, "register"):
            mod.register()

def unregister():
    """Unregister modules."""

    # Save all save data
    savedata.save_all()

    for mod in reversed(_modules):
        if hasattr(mod, "unregister"):
            mod.unregister()
