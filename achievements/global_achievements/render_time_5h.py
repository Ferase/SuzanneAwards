from .render_time_1h import RenderTime1H



class RenderTime5H(RenderTime1H):
    ID = "global_render_time_5h"
    NAME = "Long Render Break"
    DESC = "Spend a total of 5 hours rendering images or movies"
    EXP = 250

    def __init__(self) -> None:
        super().__init__()
        self.goal = 18_000