from .render_time_1h import RenderTime1H



class RenderTime100H(RenderTime1H):
    ID = "global_render_time_100h"
    NAME = "GPU Stressing Professional"
    DESC = "Spend a total of 100 hours rendering images or movies"
    EXP = 5000

    def __init__(self) -> None:
        super().__init__()
        self.goal = 360_000