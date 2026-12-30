from .._base import GlobalAchievement
from ...events import AchievementEvent



class FirstDailyQuestion(GlobalAchievement):
    ID = "global_first_daily_question"
    NAME = "Quiz Time!"
    DESC = "Answer your first daily question"
    EXP = 50

    def __init__(self) -> None:
        super().__init__()

    def triggered(self, event: AchievementEvent) -> None:
        if event.type != "question":
            return

        answers: int = event.properties.get("total_answered", 0)
        if not answers:
            return

        self.unlock()