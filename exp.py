"""
Subsystem for tracking and incrementing the user's EXP as they earn achievements.
"""



import os
import bpy
import json
from typing import Any

from . import toast
from . import sound
from . import savedata
from .achievements._base import BlenderAchievement, AchievementKind

# Required EXP to level up to level 2
BASE_EXP_TO_LEVEL: int = 100

# The amount by which the requried EXP to level up increases linearly
EXP_INCREMENT_PER_LEVEL: int = 25

# Current level
level: int = 1

# EXP within the current level
exp: int = 0

# EXP all-time total
exp_total: int = 0

# Points for collectibles
points: int = 0

# Boost multiplier
daily_boost_multiplier: int = 1

_levelup_queue: int = 0



def exp_required_for_level(lvl: int) -> int:
    """Calculate EXP threshold required to advance from the given level to the next one."""

    return BASE_EXP_TO_LEVEL + EXP_INCREMENT_PER_LEVEL * (lvl - 1)

def load() -> None:
    """Load EXP and level from the EXP save file."""

    global level, exp, exp_total, points, daily_boost_multiplier

    # Get the EXP save file path
    data: dict[str, Any] = savedata.get_data(savedata.SaveCategory.EXP)

    # If the save file doesn't exist, set to default values
    if not data:
        level = 1
        exp = 0
        exp_total = 0
        points = 0
        daily_boost_multiplier = 1
    else:
        level = data.get("level", 1)
        exp = data.get("exp", 0)
        exp_total = data.get("exp_total", 0)
        points = data.get("points", 0)
        daily_boost_multiplier = data.get("daily_boost_multiplier", 1)

def save() -> None:
    """Save EXP and level to the EXP save file."""

    data: dict[str, Any] = {
        "level": level,
        "exp": exp,
        "exp_total": exp_total,
        "points": points,
        "daily_boost_multiplier": daily_boost_multiplier
    }

    savedata.save_key(savedata.SaveCategory.EXP, data)

def reset() -> None:
    """Resets all EXP and levels to 0."""

    global exp, exp_total, points, level, daily_boost_multiplier, _levelup_queue

    exp = 0
    exp_total = 0
    points = 0
    level = 1
    daily_boost_multiplier = 1
    _levelup_queue = 0
    save()



def _show_levelup_toast(current_level: int = 1) -> None:
    global _levelup_queue

    if (current_level % 101) < _levelup_queue:
        return

    toast.show_levelup_toast(
        "Congratulations!",
        f"You reached level {current_level:,}!",
        current_level
    )
    sound.play_level_up_sound(current_level)

    _levelup_queue = 0

def _handle_levelup_toast(current_level: int = 1, levels_gained: int = 1) -> None:
    global _levelup_queue

    if levels_gained:
        if (current_level % 101) < _levelup_queue:
            return

        _levelup_queue = (current_level % 101)

        bpy.app.timers.register(
            lambda: _show_levelup_toast(current_level),
            first_interval=2.0,
            persistent=True
        )



def get_current_level() -> int:
    return level

def increase_multiplier(amount: int = 1):
    """Increases the daily boost multiplier."""

    global daily_boost_multiplier

    daily_boost_multiplier += amount
    save()

def calculate_multiplied_exp(base_amount: int) -> int:
    return base_amount * daily_boost_multiplier

def add_exp(amount: int, scale_with_multiplier: bool = False) -> int:
    """Handle granting EXP to the user."""

    global level, exp, exp_total, points

    true_amount: int = calculate_multiplied_exp(amount) if scale_with_multiplier else amount

    # Increment EXP counters
    exp += true_amount
    exp_total += true_amount
    points += true_amount

def check_level_up() -> list[int]:
    """Check whether the user will level up, and if so, level them up."""

    global exp, level

    # Initialize a list of levels gained
    levels_gained: list[int] = []

    # Get the threshold of EXP for the next level
    threshold = exp_required_for_level(level)

    # If the EXP is greater than the threshold, continuously subtract the threshold, add levels, and redefine the threshold until the EXP falls below the new threshold
    while exp >= threshold:
        exp -= threshold
        level += 1
        levels_gained.append(level)
        threshold = exp_required_for_level(level)

    _handle_levelup_toast(level, len(levels_gained))

    return levels_gained

def add_exp_and_check_level(amount: int, scale_with_multiplier: bool = False) -> list[int]:
    """Add EXP and increase levels."""

    # If the achievement is a daily achievement, apply the multiplier
    add_exp(amount, scale_with_multiplier)

    # Handle level increase
    levels_gained: list[int] = check_level_up()

    # Save the EXP save file
    save()
    return levels_gained

def add_exp_from_achievement(instance: BlenderAchievement) -> list[int]:
    """Add EXP to the user's current EXP based on the achievement. Level up the user if the EXP exceeds the level threshold, do so for as many levels the user surpasses."""

    # Get amount
    amount: int = instance.EXP

    return add_exp_and_check_level(amount, instance.KIND == AchievementKind.DAILY)

def spend_points(amount: int) -> None:
    """Spends the given amount of points."""

    global points

    points -= amount
    save()

def has_enough_points(amount: int) -> bool:
    """Checks if the user has enough points to account for the given amount."""

    global points

    return False if amount > points else True

def get_progress_fraction() -> float:
    """Calculates a normalized 0.0-1.0 value to represent how far along the user is on their current level. Used for the UI progress bar."""

    # Get the current threshold and calculate the current EXP value's percentage of it
    threshold = exp_required_for_level(level)
    return exp / threshold if threshold > 0 else 0.0