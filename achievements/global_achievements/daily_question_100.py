from .daily_question_10 import DailyQuestion10



class DailyQuestion100(DailyQuestion10):
    ID = "global_daily_question_100"
    NAME = "Seasoned Knowledge"
    DESC = "Answer daily questions correctly"
    EXP = 500

    def __init__(self) -> None:
        super().__init__()
        self.goal = 100