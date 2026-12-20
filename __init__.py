import bpy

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

from .sources import operator_poll
from .sources import undo_redo_watch
from .sources import file_watch
from .sources import render_watch
from .sources import keyframes_watch

# Modules to initialize
_modules = (preferences, playtime, ui, toast, sound, operator_poll, undo_redo_watch, file_watch, render_watch, keyframes_watch)



def register():
    """Register all modules and run startup routines."""

    # Load user save data for all systems to use
    state.load()

    # Load user experience and leveling
    exp.load()

    # Load daily achievement and timer handler
    daily.load()

    # Initialize and load collectibles
    collectibles.init_collectibles()
    collectibles.load()

    # Initialize all achievements
    manager.init_achievements()

    # Register each module
    for mod in _modules:
        if hasattr(mod, "register"):
            mod.register()

def unregister():
    """Unregister modules."""

    for mod in reversed(_modules):
        if hasattr(mod, "unregister"):
            mod.unregister()
