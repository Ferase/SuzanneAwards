"""Handles all progress saving logic."""

import bpy
import os
import json
import copy
import shutil
from typing import Any
from enum import StrEnum

SAVE_VERSOPM: int = 2

SAVE_FILENAME: str = "suzanneawards_progress.json"
OLD_SAVE_FILES: dict[str, str] = {
    "achievement_collectibles.json": "collectibles",
    "achievement_daily.json": "daily",
    "achievement_exp.json": "exp",
    "achievement_playtime.json": "playtime",
    "achievement_progress.json": "state",
}



class SaveCategory(StrEnum):
    COLLECTIBLES = "collectibles"
    DAILY = "daily"
    EXP = "exp"
    PLAYTIME = "playtime"
    QUESTION = "question"
    STATE = "state"

SAVE_DATA: dict[str, dict[str, Any]] = {
    "version": SAVE_VERSOPM,
    SaveCategory.STATE: dict(),
    SaveCategory.EXP: dict(),
    SaveCategory.DAILY: dict(),
    SaveCategory.PLAYTIME: dict(),
    SaveCategory.COLLECTIBLES: dict(),
    SaveCategory.QUESTION: dict()
}



def get_save_path() -> str:
    """Get the save file path within Blender's config directory."""

    return os.path.join(bpy.utils.user_resource("CONFIG"), SAVE_FILENAME)

def _write(data: dict) -> None:
    """Write atomically so a crash mid-write can't corrupt the save."""

    path = get_save_path()
    tmp = path + ".tmp"
    
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)

    os.replace(tmp, path)

def upgrade_old_saves() -> None:
    """Combine the old per-system save files into the single save file."""

    # Do nothing if the new save file already exists
    if os.path.exists(get_save_path()):
        return

    cfg_dir = bpy.utils.user_resource("CONFIG")
    combined: dict[str, dict[str, Any]] = {}
    found: list[str] = []

    for filename, key in OLD_SAVE_FILES.items():
        path = os.path.join(cfg_dir, filename)

        if not os.path.exists(path):
            continue

        with open(path, "r") as f:
            combined[key] = json.load(f)

        found.append(path)

    if not found:
        return

    _write(combined)

    old_files_backup_path: str = os.path.join(cfg_dir, "suzaneawards_old")
    os.mkdir(old_files_backup_path)
    for path in found:
        shutil.move(path, old_files_backup_path)



def load_all() -> None:
    """Load all save data from JSON."""

    global SAVE_DATA

    upgrade_old_saves()

    path = get_save_path()
    data: dict[str, dict[str, Any]] = {}

    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                data = json.load(f)

        except (OSError, json.JSONDecodeError) as e:
            print(f"[SaveData] Could not read save file ({e}); backing it up.")
            os.replace(path, path + ".bak")
            data = {}

    # Fix files written by the earlier migration, which used "progress" instead of "state"
    if "progress" in data and "state" not in data:
        data["state"] = data.pop("progress")

    SAVE_DATA = {
        "version": SAVE_VERSOPM,
        SaveCategory.STATE: data.get(SaveCategory.STATE, dict()),
        SaveCategory.EXP: data.get(SaveCategory.EXP, dict()),
        SaveCategory.DAILY: data.get(SaveCategory.DAILY, dict()),
        SaveCategory.PLAYTIME: data.get(SaveCategory.PLAYTIME, dict()),
        SaveCategory.COLLECTIBLES: data.get(SaveCategory.COLLECTIBLES, dict()),
        SaveCategory.QUESTION: data.get(SaveCategory.QUESTION, dict())
    }

def get_data(key: str) -> dict[str, Any]:
    """Returns a COPY of a category's data ({} if missing), so callers can't alias SAVE_DATA."""

    return copy.deepcopy(SAVE_DATA.get(key, {}))

def get_all_data() -> dict[str, dict[str, Any]]:
    return SAVE_DATA

def get_version() -> int:
    return SAVE_VERSOPM



def save_all() -> None:
    """Save all data to a file."""

    _write(SAVE_DATA)

def save_key(key: str, data: dict[str, Any]) -> None:
    """Store a snapshot of one category and write the file."""

    SAVE_DATA[key] = copy.deepcopy(data)
    save_all()