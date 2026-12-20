import bpy
import bpy.utils.previews
import os
import json

from dataclasses import dataclass

from . import exp
from . import sound



# The name of the file saved to Blender's config
SAVE_FILENAME: str = "achievement_collectibles.json"

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
COLLECTIBLE_ASSETS_DIR = os.path.join(ASSETS_DIR, "collectibles")
JSON_FILE: str = os.path.join(ASSETS_DIR, "collectibles.json")

icons = None



@dataclass
class SuzanneCollectible():
    id: str
    name: str
    price: int
    unlocked: bool = False

COLLECTIBLES: dict[str, SuzanneCollectible] = dict()



def init_collectibles() -> None:
    with open(JSON_FILE, "r") as j:
        json_data: dict[str, dict[str, str | int]] = json.load(j)
        for id, values in json_data.items():
            COLLECTIBLES[id] = SuzanneCollectible(id, **values)

    bpy.app.timers.register(_load_icons, first_interval=0.0, persistent=True)

def _load_icons() -> None:
    """Load and cache collectibles icons."""

    global icons

    pcoll = bpy.utils.previews.new()

    for collectible in os.listdir(COLLECTIBLE_ASSETS_DIR):
        locked_image_file: str = os.path.join(COLLECTIBLE_ASSETS_DIR, collectible, "locked.png")
        unlocked_image_file: str = os.path.join(COLLECTIBLE_ASSETS_DIR, collectible, "unlocked.png")

        if not os.path.exists(locked_image_file) or not os.path.exists(unlocked_image_file):
            continue

        locked_key: str = f"{collectible}_" + os.path.splitext(os.path.basename(locked_image_file))[0]
        unlocked_key: str = f"{collectible}_" + os.path.splitext(os.path.basename(unlocked_image_file))[0]

        pcoll.load(locked_key, locked_image_file, "IMAGE")
        pcoll.load(unlocked_key, unlocked_image_file, "IMAGE")

        print("Loaded key", locked_key)
        print("Loaded key", unlocked_key)

    icons = pcoll

    missing = [id for id in COLLECTIBLES if id.split("_unlocked")[0].split("_locked")[0] not in pcoll]
    if missing:
        print(f"[Collectibles] No icon file for: {missing} (loaded: {list(pcoll.keys())})")



def can_purchase_collectible(id: str) -> bool:
    """Returns whether the user has the required points to purchase a collectible."""

    if id in COLLECTIBLES:
        return exp.has_enough_points(COLLECTIBLES[id].price)

    return False

def unlock_collectible(id: str) -> bool:
    """Unlocks a collectible. Returns true if unlocked, false otherwise"""

    global COLLECTIBLES

    if not can_purchase_collectible(id):
        return False

    if id in COLLECTIBLES:
        exp.spend_points(COLLECTIBLES[id].price)
        COLLECTIBLES[id].unlocked = True
        sound.play_collectible_sound()

    save()
    return True



def get_save_path() -> str:
    """Get the collectible save file path within Blender's config directory."""

    # Get the Blender config
    cfg_dir = bpy.utils.user_resource('CONFIG')
    return os.path.join(cfg_dir, SAVE_FILENAME)

def load() -> None:
    """Load the collectibles save file."""

    global COLLECTIBLES

    # Get the play time save file path
    path = get_save_path()

    # If the file doesn't exist, skip
    if not os.path.exists(path):
        return

    # Otherwise, open the JSON file and read its data
    with open(path, "r") as f:
        data: dict[str, bool] = json.load(f)

    # Set unlocked state
    for id, unlocked in data.items():
        if id in COLLECTIBLES:
            COLLECTIBLES[id].unlocked = unlocked

def save() -> None:
    """Save the collectibles save file."""

    # Write JSON
    with open(get_save_path(), "w") as f:
        unlocked_collectibles: dict[str, bool] = dict()
        for id, collectible in COLLECTIBLES.items():
            unlocked_collectibles[id] = collectible.unlocked

        json.dump(unlocked_collectibles, f, indent=2)

def reset() -> None:
    """Resets all collectible unlocks."""

    for id, collectible in COLLECTIBLES.items():
        collectible.unlocked = False

    save()