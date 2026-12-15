from .render_time_1h import RenderTime1H



class RenderTime50H(RenderTime1H):
    ID = "global_render_time_50h"
    NAME = "Overtime Job"
    DESC = "Spend a total of 50 hours rendering images or movies"
    EXP = 2000

    def __init__(self) -> None:
        super().__init__()
        self.goal = 180_000