"""
Subsystem that operates the sound cues performed by the addon.
"""



import bpy
import aud
import os
from enum import StrEnum

from . import manager
from . import preferences
from .achievements._base import BlenderAchievement, AchievementKind



# Path to the bundled chime, relative to this file
ASSETS_DIR: str = os.path.join(os.path.dirname(__file__), "assets")
BASE_SOUNDS_PATH: str = os.path.join(ASSETS_DIR, "wav")
DEFAULT_SOUNDS_PATH: str = os.path.join(BASE_SOUNDS_PATH, "default")
LEVELUP_SOUNDS_PATH: str = os.path.join(BASE_SOUNDS_PATH, "levelup")

DEFAULT_SOUND_UNLOCK_DAILY: str = os.path.join(DEFAULT_SOUNDS_PATH, "unlock_daily.wav")
DEFAULT_SOUND_UNLOCK_GLOBAL: str = os.path.join(DEFAULT_SOUNDS_PATH, "unlock_global.wav")
DEFAULT_SOUND_BOOST: str = os.path.join(DEFAULT_SOUNDS_PATH, "boost.wav")
DEFAULT_SOUND_COLLECTIBLE: str = os.path.join(DEFAULT_SOUNDS_PATH, "collectible_short.wav")

QUESTION_SOUND_PATH: str = os.path.join(BASE_SOUNDS_PATH, "question")

# Playback device, created lazily on first use
_device = None
_handle = None

_should_block_new_sounds: bool = False



class QuestionSoundType(StrEnum):
    AVAILABLE = "available"
    ASK = "ask"
    CORRECT = "correct"
    INCORRECT = "incorrect"



def _get_device() -> None:
    """Create and return the aud playback device. Only runs once."""

    # Get the global device
    global _device

    # Start the aud.Device()
    if _device is None:
        _device = aud.Device()

    return _device

def _play_sound(path: str) -> None:
    global _handle

    # If sounds are blocked, skip
    if _should_block_new_sounds:
        return

    # Load the sound
    sound = aud.Sound(path)

    # Play through the device
    _handle = _get_device().play(sound)

    # Set the volume
    _handle.volume = preferences.get_prefs().volume

def _block_sounds(enable: bool) -> None:
    global _should_block_new_sounds

    _should_block_new_sounds = enable

def _block_sounds_for_seconds(seconds: float) -> None:
    _block_sounds(True)
    bpy.app.timers.register(lambda: _block_sounds(False), first_interval=seconds)

def play_unlock_sound(instance: BlenderAchievement) -> None:
    """Plays the achievement unlock sound. If a custom unlock sound exists, play that instead."""

    # Check if the achievement has a custom unlock sound
    path: str = DEFAULT_SOUND_UNLOCK_GLOBAL
    if instance.KIND == AchievementKind.DAILY:
        path = DEFAULT_SOUND_UNLOCK_DAILY

    # Play the sound
    _play_sound(path)

def play_level_up_sound(current_level: int = 1) -> None:
    """Plays the level up sound."""

    path: str = _pick_levelup_sound(current_level)

    # Play the sound
    _play_sound(path)

def play_boost_sound() -> None:
    """Plays the boost sound."""

    # Play the sound
    _play_sound(DEFAULT_SOUND_BOOST)

def play_collectible_sound() -> None:
    """Plays the collectible sound."""

    # Play the sound
    _play_sound(DEFAULT_SOUND_COLLECTIBLE)

def play_question_sound(type: QuestionSoundType) -> None:
    """Plays a question sound."""

    # Play the sound
    _play_sound(os.path.join(QUESTION_SOUND_PATH, f"question_{type}.wav"))

    # Block other sounds temporarily to give questions priority
    _block_sounds_for_seconds(2.0)

def _pick_levelup_sound(current_level: int) -> str:
    """Picks which level up sound to play based on the player's level."""

    print(current_level)
    level_normalized: int = current_level % 100

    sound_level: int = 5
    if level_normalized > 0:
        sound_level = min(max(1, (level_normalized // 25) + 1), 5)

    sound_level_str: str = str(sound_level).zfill(2)

    sound_name: str = "_".join(["level", "up", sound_level_str])
    return os.path.join(LEVELUP_SOUNDS_PATH, f"{sound_name}.wav")

def stop_sounds() -> None:
    global _handle

    if not _handle:
        return

    _handle.stop()



def register():
    """Register the sound cue's unlock listener."""

    pass

def unregister():
    """Release the playback device."""

    global _device
    _device = None
