from .._base import GlobalAchievement
from ...events import AchievementEvent



class RenderTime1H(GlobalAchievement):
    ID = "global_render_time_1h"
    NAME = "Render Break"
    DESC = "Spend a total of 1 hour rendering images or movies"
    EXP = 100
    TRACKED_FIELDS = ["count"]
    INIT_VALUE: int = 0

    def __init__(self) -> None:
        super().__init__()
        self.count = 0
        self.valid_ops: list[str] = [
            "render_complete",
            "render_cancel",
        ]

        self.goal = 3_600

    def triggered(self, event: AchievementEvent) -> None:
        if event.type not in self.valid_ops:
            return

        render_time: str = event.extra.get("render_duration_seconds", 0)
        if not render_time:
            return

        self.count += render_time
        if self.count < self.goal:
            self.save()
            return

        self.unlock()

    def status_text(self) -> str:
        current_hours = self.count / 3600.0
        goal_hours = self.goal / 3600.0
        return f"{min(current_hours, goal_hours):,.1f} h/{goal_hours:,.1f} h"

    def get_progress_fraction(self):
        return self.count / self.goal if self.goal > 0 else 0.0