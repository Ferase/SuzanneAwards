from .daily_question_10 import DailyQuestion10



class DailyQuestion20(DailyQuestion10):
    ID = "global_daily_question_20"
    NAME = "Intermediate Knowledge"
    DESC = "Answer daily questions correctly"
    EXP = 100

    def __init__(self) -> None:
        super().__init__()
        self.goal = 20