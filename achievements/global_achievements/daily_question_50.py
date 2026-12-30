from .daily_question_10 import DailyQuestion10



class DailyQuestion50(DailyQuestion10):
    ID = "global_daily_question_50"
    NAME = "Practical Knowledge"
    DESC = "Answer daily questions correctly"
    EXP = 250

    def __init__(self) -> None:
        super().__init__()
        self.goal = 50