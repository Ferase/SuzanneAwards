from .render_time_1h import RenderTime1H



class RenderTime24H(RenderTime1H):
    ID = "global_render_time_24h"
    NAME = "Full-Day Job"
    DESC = "Spend a total of 24 hours rendering images or movies"
    EXP = 1000

    def __init__(self) -> None:
        super().__init__()
        self.goal = 86_400