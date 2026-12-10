from .._base import DailyAchievement
from ...events import AchievementEvent
import math



class RotateCircles(DailyAchievement):
    ID = "daily_rotate_circles"
    NAME = "Dizzy Yet?"
    DESC = "Rotate objects or bones to add up to {goal_label} full circle rotations"
    EXP = 5
    TRACKED_FIELDS = ["distance"]
    INIT_VALUE: float = 0.0

    RARITY = 5

    GOAL_VARIANTS = [
        (3600, "10"),
        (9000, "25"),
        (18000, "50")
    ]

    def __init__(self) -> None:
        super().__init__()
        self.distance: float = self.INIT_VALUE
        self.valid_ops: list[str] = [
            "TRANSFORM_OT_rotate",
            "TRANSFORM_OT_trackball"
        ]

        # Placeholder
        self.goal = self.GOAL_VARIANTS[0]

    def _get_distance(self, radians: float | tuple[float,...]) -> int:
        if isinstance(radians, tuple):
            radians: float = sum(radians)

        degrees: float = math.degrees(radians)
        return degrees

    def triggered(self, event: AchievementEvent) -> None:
        if event.type != "operator":
            return

        if event.bl_idname not in self.valid_ops:
            return

        self.distance += abs(self._get_distance(event.properties.get("value", 0.0)))
        if self.distance < self.goal:
            self.save()
            return

        self.unlock()

    def status_text(self) -> str:
        return f"{round(self.distance):,}°/{self.goal:,}°"

    def get_progress_fraction(self):
        return self.distance / self.goal if self.goal > 0 else 0.0
