from .._base import DailyAchievement
from ...events import AchievementEvent



class SaveProjectCopies(DailyAchievement):
    ID = "dail_save_projectcopies"
    NAME = "Savestate!"
    DESC = "Save copies of projects"
    EXP = 5
    TRACKED_FIELDS = ["count"]
    INIT_VALUE: int = 0

    RARITY = 3

    GOAL_VARIANTS = [1, 2, 5]

    def __init__(self) -> None:
        super().__init__()
        self.count = self.INIT_VALUE
        self.goal = self.GOAL_VARIANTS[0]

    def triggered(self, event: AchievementEvent) -> None:
        if event.type != "file_save":
            return
 
        if not event.extra.get("is_copy", False):
            return

        self.count += 1
        if self.count < self.goal:
            self.save()
            return

        self.unlock()

    def status_text(self) -> str:
        return f"{self.count:,}/{self.goal:,}"

    def get_progress_fraction(self):
        return self.count / self.goal if self.goal > 0 else 0.0