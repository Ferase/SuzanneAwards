from .templates.template_event import TemplateEventAchievement



class ImportProjects(TemplateEventAchievement):
    ID = "dail_import_projects"
    NAME = "Stamp It In"
    DESC = "Apppend assets from one project into another, or copy-paste assets"
    EXP = 5

    RARITY = 4

    GOAL_VARIANTS = [1, 2, 3]

    def __init__(self) -> None:
        super().__init__()
        self.event_id = "file_blend_import"
        self.goal = self.GOAL_VARIANTS[0]