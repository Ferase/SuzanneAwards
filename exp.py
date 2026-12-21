"""
Subsystem for tracking and incrementing the user's EXP as they earn achievements.
"""



import os
import bpy
import json
from typing import Any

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

    global exp, exp_total, points, level, daily_boost_multiplier

    exp = 0
    exp_total = 0
    points = 0
    level = 1
    daily_boost_multiplier = 1
    save()



def get_current_level() -> int:
    return level

def increase_multiplier(amount: int = 1):
    """Increases the daily boost multiplier."""

    global daily_boost_multiplier

    daily_boost_multiplier += amount
    save()

def calculate_multiplied_exp(base_amount: int) -> int:
    return base_amount * daily_boost_multiplier

def add_exp(instance: BlenderAchievement) -> list[int]:
    """Add EXP to the user's current EXP. Level up the user if the EXP exceeds the level threshold, do so for as many levels the user surpasses."""

    global level, exp, exp_total, points

    # Initialize a list of levels gained
    levels_gained: list[int] = []

    # Get amount
    amount: int = instance.EXP

    # If the achievement is a daily achievement, apply the multiplier
    if instance.KIND == AchievementKind.DAILY:
        amount = calculate_multiplied_exp(amount)

    # Increment EXP counters
    exp += amount
    exp_total += amount
    points += amount

    # Get the threshold of EXP for the next level
    threshold = exp_required_for_level(level)

    # If the EXP is greater than the threshold, continuously subtract the threshold, add levels, and redefine the threshold until the EXP falls below the new threshold
    while exp >= threshold:
        exp -= threshold
        level += 1
        levels_gained.append(level)
        threshold = exp_required_for_level(level)

    # Save the EXP save file
    save()
    return levels_gained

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