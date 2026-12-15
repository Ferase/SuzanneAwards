from .render_time_1h import RenderTime1H



class RenderTime10H(RenderTime1H):
    ID = "global_render_time_10h"
    NAME = "Overnight Job"
    DESC = "Spend a total of 10 hours rendering images or movies"
    EXP = 500

    def __init__(self) -> None:
        super().__init__()
        self.goal = 36_000