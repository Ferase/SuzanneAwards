"""
Handles storing and saving/loading achievement progress to a JSON file in Blender's config directory. All loaded states are then passed to the achievement manager for application to the achievement instances.
"""



import bpy
import json
from pathlib import Path
from typing import Any

from . import savedata

progress: dict[str, Any] = dict()



def load() -> None:
    """Loads achievement progress from the JSON file."""

    # Get global progress dict
    global progress

    # Load save data
    data: dict[str, Any] = savedata.get_data(savedata.SaveCategory.STATE)

    # If the save doesn't exist, creeate an empty dict and move on
    if not data:
        progress = {}
        return
    
    progress = data

def save() -> None:
    """Save achievement progress to the JSON file."""

    savedata.save_key(savedata.SaveCategory.STATE, progress)

def reset_all() -> None:
    """Resets all progress."""

    global progress

    progress.clear()
    save()
