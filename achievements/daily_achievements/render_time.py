from .._base import DailyAchievement
from ...events import AchievementEvent



class RenderTime(DailyAchievement):
    ID = "daily_render_time"
    NAME = "Sit Back"
    DESC = "Spend a total of {goal_label} rendering images or movies"
    EXP = 5
    TRACKED_FIELDS = ["count"]
    INIT_VALUE: int = 0

    RARITY = 1

    GOAL_VARIANTS = [
        (300, "5 minutes"),
        (600, "10 minutes"),
        (900, "15 minutes")
    ]

    def __init__(self) -> None:
        super().__init__()
        self.count = 0
        self.valid_ops: list[str] = [
            "render_complete",
            "render_cancel",
        ]

        self.goal = self.GOAL_VARIANTS[0]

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
        return f"{self.count:,}/{self.goal:,}"

    def get_progress_fraction(self):
        return self.count / self.goal if self.goal > 0 else 0.0