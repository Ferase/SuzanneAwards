import os

import bpy
import bpy.utils.previews

from . import manager
from . import exp
from . import daily
from . import toast
from . import sound
from . import playtime
from . import collectibles
from . import question
from .events import AchievementEvent
from .achievements._base import BlenderAchievement, AchievementKind

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

ICON_FILES = {
    "unlocked": os.path.join(ASSETS_DIR, "img", "default", "award.png"),
    "locked": os.path.join(ASSETS_DIR, "img", "default", "locked_award.png"),
}

# Rank flavor text
RANK_FLAVOR_TEXT: dict[int, str] = {
    0: "Vert",
    10: "Edge",
    20: "Plane",
    30: "Circle",
    40: "Cube",
    50: "Cone",
    60: "Cylinder",
    70: "Ico Sphere",
    80: "UV Sphere",
    90: "Torus",
    100: "Suzanne",
}

# bpy.utils.previews.ImagePreviewCollection, populated by _load_icons()
_icons = None

# Icon size in the tile
COLLECTIBLE_ICON_SCALE: float = 4.0



def _load_icons() -> None:
    """Load and cache achievement icons."""

    global _icons

    pcoll = bpy.utils.previews.new()

    for key, path in ICON_FILES.items():
        if not os.path.exists(path):
            print(f"[UI] Icon not found at {path}, falling back to a builtin icon for '{key}'.")
            continue
        
        pcoll.load(key, path, "IMAGE")

    _icons = pcoll

def _icon_kwargs_for(instance) -> dict:
    """Returns the right kwarg (icon_value=... or icon=...) for a template_icon/label call."""

    key = "unlocked" if instance.unlocked else "locked"

    if _icons is not None and key in _icons:
        return {"icon_value": _icons[key].icon_id}

    return {"icon": "CHECKMARK" if instance.unlocked else "LOCKED"}

def _draw_achievement_box(layout: bpy.types.UILayout, instance: BlenderAchievement) -> None:
    """Draw one achievement's box - shared by both the Daily and Global sections."""

    box = layout.box()
    row = box.row()

    icon_col = row.column()
    icon_kwargs = _icon_kwargs_for(instance)
    if "icon_value" in icon_kwargs:
        icon_col.template_icon(scale=3.0, **icon_kwargs)
    else:
        icon_col.label(**icon_kwargs)

    text_col = row.column()
    text_col.label(text=instance.NAME)
    text_col.label(text=instance.DESC)

    status = instance.status_text()
    if status:
        text_col.progress(
            factor=instance.get_progress_fraction(),
            text=status
        )

def _draw_daily_complete_popup(self, context: bpy.types.Context) -> None:
    """Body of the popup shown once all of today's daily achievements are complete."""

    layout = self.layout
    layout.label(text="You've completed all of today's Daily Awards!")
    layout.label(
        text=f"You can now claim a permanent boost! Future daily EXP goes from x{exp.daily_boost_multiplier} to x{exp.daily_boost_multiplier + 1}."
    )

    row = layout.row(align=True)
    row.operator("suzanneawards.skip_boost", text="Skip for now")
    row.operator("suzanneawards.powerup", text="Gimme a boost!")

def _show_daily_complete_popup() -> None:
    """Calls the daily awards complete popup."""

    bpy.context.window_manager.popup_menu(
        _draw_daily_complete_popup,
        title="All Daily Awards Complete!",
        icon="FUND",
    )

def _on_daily_complete() -> None:
    """Fires when all daily achievements are complete."""

    bpy.app.timers.register(_show_daily_complete_popup, first_interval=0.0, persistent=True)

def _add_debug_controls(layout: bpy.types.UILayout) -> None:
    """(DEBUG) Adds debug options to the N-panel view."""

    debug_header, debug_body = layout.panel("suzanne_awards_debug", default_closed=False)
    debug_header.label(text="Debug controls")

    column_btn: bpy.types.UILayout = layout.column()

    btn_unlockall: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.unlockall", text="Unlock all awards")
    btn_lockall: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.lockall", text="Lock all awards")
    column_btn.separator()
    btn_unlockglobal: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.unlockglobal", text="Unlock global awards")
    btn_lockglobal: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.lockglobal", text="Lock global awards")
    column_btn.separator()
    btn_unlockdaily: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.unlockdaily", text="Unlock daily awards")
    btn_lockdaily: bpy.types.OperatorProperties = column_btn.operator("suzanneawards.lockdaily", text="Lock daily awards")

def _get_rank_text() -> str:
    level: int = exp.level

    chosen: str = ""
    for minimum_level, text in RANK_FLAVOR_TEXT.items():
        if level < minimum_level:
            break

        chosen = text

    return chosen



def _collectible_icon_id(instance: collectibles.SuzanneCollectible) -> int:
    """Preview icon id for a collectible. Falls back to default.png, then 0 (no custom icon)."""

    pcoll = collectibles.icons
    if pcoll is None:
        return 0

    id: str = instance.id + ("_unlocked" if instance.unlocked else "_locked")
    default: str = "default" + ("_unlocked" if instance.unlocked else "_locked")

    if id in pcoll:
        return pcoll[id].icon_id

    if default in pcoll:
        return pcoll[default].icon_id

    return 0

def _draw_collectible_tile(layout: bpy.types.UILayout, instance: collectibles.SuzanneCollectible, points: int) -> None:
    """Draw a collectible tile for slotting into the N-Panel UI."""

    box = layout.box()
    col = box.column(align=True)
    col.alignment = "CENTER"

    # Greyed + unclickable only while it's unaffordable. Owned tiles stay normal.
    col.enabled = instance.unlocked or points >= instance.price

    op_id = SUZANNEAWARDS_OT_collectible.bl_idname
    icon_id = _collectible_icon_id(instance)

    # Large icon, centered by row alignment (no spacers)
    icon_row = col.row()
    icon_row.alignment = "CENTER"
    if icon_id:
        icon_row.template_icon(icon_value=icon_id, scale=COLLECTIBLE_ICON_SCALE)
    else:
        icon_row.scale_y = COLLECTIBLE_ICON_SCALE / 2
        icon_row.label(text="", icon="CHECKMARK" if instance.unlocked else "LOCKED")

    # Name + status buttons fused into the bottom of the block
    name_row = col.row()
    name_row.alignment = "CENTER"
    name_row.label(text=instance.name)

    btn_row = col.row()
    btn_row.alignment = "CENTER"
    btn_row.enabled = not instance.unlocked
    op = btn_row.operator(op_id, text="Collected!" if instance.unlocked else f"Get ({instance.price} Pts.)")
    op.collectible_id = instance.id

def _draw_collectibles_panel(layout: bpy.types.UILayout) -> None:
    """Draw the collections section of the N-Panel UI."""

    header, body = layout.panel("suzanne_awards_collectibles", default_closed=True)
    header.label(text="Collectibles")

    if body is None:
        return

    body.label(text=f"Points: {exp.points:,}")
    body.separator()

    items = list(collectibles.COLLECTIBLES.values())

    # One split per pair of items: two fixed 50% halves, so a lone last item never stretches
    for i in range(0, len(items), 2):
        split = body.split(factor=0.5)

        _draw_collectible_tile(split.column(), items[i], exp.points)

        right = split.column()
        if i + 1 < len(items):
            _draw_collectible_tile(right, items[i + 1], exp.points)



def _draw_daily_questions(layout: bpy.types.UILayout) -> None:
    """Draw the daily questions section of the N-Panel UI."""

    box = layout.box()

    box.label(text="Daily Question")

    if question.has_answered_today():
        box.label(text="Already answered today. Come back tomorrow!")
        return

    ready = question.is_available()
    if ready:
        box.label(text=f"Answer today's question and earn {question.EXP_GAIN} EXP!")
    else:
        box.label(text="Today's question isn't ready yet. Check back later!")

    row = box.row()
    row.enabled = ready
    row.operator("suzanneawards.question", text="See Today's Question")

    box.label(text=f"Total questions answered: {question.dqs_answered}")
    box.label(text=f"Total correct answers: {question.dqs_answered_correct}")

def _draw_question_popup(self, context: bpy.types.Context) -> None:
    """Draw the daily question popup."""

    layout = self.layout
    current = question.get_todays_question()
    if current is None:
        return

    question.wrapped_label(layout, current.question)
    layout.separator()

    col = layout.column(align=True)
    col.scale_y = 1.3
    for key, text in question.get_shuffled(current):
        op = col.operator(SUZANNEAWARDS_OT_answer_question.bl_idname, text=text)
        op.answer_key = key



class SUZANNEAWARDS_OT_collectible(bpy.types.Operator):
    bl_idname = "suzanneawards.collectible"
    bl_label = "Collectible"
    bl_description = "Purchase this collectible"
    bl_options = {"INTERNAL"}

    collectible_id: bpy.props.StringProperty()

    def execute(self, context: bpy.types.Context):
        instance = collectibles.COLLECTIBLES.get(self.collectible_id)
        if instance is None or instance.unlocked:
            return {"CANCELLED"}

        if not collectibles.unlock_collectible(self.collectible_id):
            return {"CANCELLED"}

        return {"FINISHED"}

class SUZANNEAWARDS_OT_unlockall(bpy.types.Operator):
    bl_idname = "suzanneawards.unlockall"
    bl_label = "Unlock all achievements"
    bl_description = "Unlocks everything"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_all(True)
        return {'FINISHED'}
    
class SUZANNEAWARDS_OT_lockall(bpy.types.Operator):
    bl_idname = "suzanneawards.lockall"
    bl_label = "Lock all achievements"
    bl_description = "Locks everything"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_all(False)
        return {'FINISHED'}

class SUZANNEAWARDS_OT_unlockglobal(bpy.types.Operator):
    bl_idname = "suzanneawards.unlockglobal"
    bl_label = "Unlock all global achievements"
    bl_description = "Unlocks all global achievements"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_global(True)
        return {'FINISHED'}
    
class SUZANNEAWARDS_OT_lockglobal(bpy.types.Operator):
    bl_idname = "suzanneawards.lockglobal"
    bl_label = "Lock all global achievements"
    bl_description = "Locks all global achievements"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_global(False)
        return {'FINISHED'}

class SUZANNEAWARDS_OT_unlockdaily(bpy.types.Operator):
    bl_idname = "suzanneawards.unlockdaily"
    bl_label = "Unlock all active daily achievements"
    bl_description = "Unlocks all active daily achivements"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_daily(True)
        return {'FINISHED'}
    
class SUZANNEAWARDS_OT_lockdaily(bpy.types.Operator):
    bl_idname = "suzanneawards.lockdaily"
    bl_label = "Lock all active daily achievements"
    bl_description = "Locks all active daily achivements"

    def execute(self, context: bpy.types.Context):
        manager.set_unlocked_daily(False)
        return {'FINISHED'}

    

class SUZANNEAWARDS_OT_skip_boost(bpy.types.Operator):
    bl_idname = "suzanneawards.skip_boost"
    bl_label = "Skip for now"
    bl_description = "Dismiss this - you can still claim your Daily Boost later today from the Achievements panel."

    def execute(self, context: bpy.types.Context):
        # Deliberately does nothing - daily.boost_available stays True,
        # so the N-panel button remains enabled for the rest of the day
        return {'FINISHED'}



class SUZANNEAWARDS_OT_boostbtn(bpy.types.Operator):
    bl_idname = "suzanneawards.powerup"
    bl_label = "Daily Boost"
    bl_description = "Every day you earn all of your daily achievements, you can click this button, allowing you to boost EXP gained from daily achievements by 2x!\n\nThis has no cap, so continuing to complete your daily achievements every day will allow you to increase it to 3x, 4x, and so on!"

    def execute(self, context: bpy.types.Context):
        claimed = daily.claim_boost()

        if claimed:
            toast.show_toast("You boosted your EXP gain!", f"Boosted x{exp.daily_boost_multiplier}")
            sound.play_boost_sound()

        # Redraw immediately so the button reflects boost_available's state
        for window in context.window_manager.windows:
            for area in window.screen.areas:
                area.tag_redraw()

        return {'FINISHED'}



class SUZANNEAWARDS_OT_question(bpy.types.Operator):
    """Opens the question dialog."""

    bl_idname = "suzanneawards.question"
    bl_label = "Daily Question"
    bl_description = "Answer today's question"
    bl_options = {"INTERNAL"}

    def invoke(self, context: bpy.types.Context, event):
        if question.get_todays_question() is None or question.has_answered_today() or not question.can_answer_now():
            return {"CANCELLED"}

        sound.play_question_sound(sound.QuestionSoundType.ASK)

        context.window_manager.popup_menu(_draw_question_popup, title="Daily Question")
        return {"FINISHED"}

    def execute(self, context):
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        current = question.get_todays_question()
        if current is None:
            return

        question.wrapped_label(layout, current.question)
        layout.separator()

        col = layout.column(align=True)
        col.scale_y = 1.3
        for key, text in question.get_shuffled(current):
            op = col.operator(SUZANNEAWARDS_OT_answer_question.bl_idname, text=text)
            op.answer_key = key

class SUZANNEAWARDS_OT_answer_question(bpy.types.Operator):
    """Grades the clicked answer, then opens the result popup."""

    bl_idname = "suzanneawards.answer_question"
    bl_label = "Answer"
    bl_options = {"INTERNAL"}

    answer_key: bpy.props.IntProperty()

    def execute(self, context: bpy.types.Context):
        current = question.get_todays_question()
        if current is None or question.has_answered_today():
            return {"CANCELLED"}

        question.submit_answer(current, self.answer_key)

        if question.last_result.get("correct"):
            sound.play_question_sound(sound.QuestionSoundType.CORRECT)
        else:
            sound.play_question_sound(sound.QuestionSoundType.INCORRECT)

        bpy.app.timers.register(_show_result_popup, first_interval=0.0)

        for window in context.window_manager.windows:
            for area in window.screen.areas:
                area.tag_redraw()

        return {"FINISHED"}

    def draw(self, context: bpy.types.Context):
        layout = self.layout
        result = question.last_result

        if result.get("correct"):
            layout.label(text="Correct! Great work!", icon="CHECKMARK")
        else:
            layout.label(text="Sorry, that's incorrect!", icon="CANCEL")
            question.wrapped_label(layout, f"You chose: {result.get('chosen', '')}")
            question.wrapped_label(layout, "Correct: " + " / ".join(result.get("correct_texts", [])))

        layout.separator()
        question.wrapped_label(layout, result.get("explanation", ""))

def _show_result_popup() -> None:
    bpy.ops.suzanneawards.question_result("INVOKE_DEFAULT")

class SUZANNEAWARDS_OT_question_result(bpy.types.Operator):
    bl_idname = "suzanneawards.question_result"
    bl_label = "Result"
    bl_options = {"INTERNAL"}

    def invoke(self, context, event):
        return context.window_manager.invoke_popup(self, width=420)

    def execute(self, context):
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        result = question.last_result

        if result.get("correct"):
            layout.label(text="Correct!", icon="CHECKMARK")
        else:
            layout.label(text="Incorrect", icon="CANCEL")
            question.wrapped_label(layout, f"You chose: {result.get('chosen', '')}")
            question.wrapped_label(layout, "Correct: " + " / ".join(result.get("correct_texts", [])))

        # Emit an event for the daily question
        # Find a better way to do this, this shouldn't be called here
        manager.handle_event(AchievementEvent(
            "question",
            properties={
                "correct": result.get("correct"),
                "total_answered": question.dqs_answered,
                "total_answered_correct": question.dqs_answered_correct,
            }
        ))

        layout.separator()
        question.wrapped_label(layout, result.get("explanation", ""))



class SUZANNEAWARDS_PT_panel(bpy.types.Panel):
    bl_label = "Achievements"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Achievements"

    def draw(self, context: bpy.types.Context):
        """Draw the N-panel tab."""

        layout: bpy.types.UILayout = self.layout

        # EXP/level header
        threshold: int = exp.exp_required_for_level(exp.level)
        header = layout.box()
        header.label(text=f"Level {exp.level:,}")
        header.label(text=f"Your current rank is: {_get_rank_text()}")
        header.progress(
            factor=exp.get_progress_fraction(),
            text=f"{exp.exp:,}/{threshold:,}",
        )

        header.separator()

        streak: int = playtime.get_current_streak()
        header.label(text=f"Current startup streak: {streak:,} " + ("day" if streak == 1 else "days"))

        header.separator()

        header.label(text=f"Current Multiplier: x{exp.daily_boost_multiplier}")
        row_btn: bpy.types.UILayout = header.row()
        row_btn.enabled = daily.boost_available

        btn_boost: bpy.types.OperatorProperties = row_btn.operator("suzanneawards.powerup", text="Gimme a boost!")

        # Split achievement instances into their repsective types
        instances = manager.get_instances().values()
        daily_instances = [i for i in instances if getattr(i, "KIND", None) == AchievementKind.DAILY]
        global_instances = [i for i in instances if getattr(i, "KIND", None) == AchievementKind.GLOBAL]

        if manager.DEBUG:
            _add_debug_controls(layout)

        # Daily questions
        _draw_daily_questions(layout)

        # Collapsable section for collectibles
        _draw_collectibles_panel(layout)

        # Collapsable section for daily achievements
        daily_header, daily_body = layout.panel("suzanne_awards_daily", default_closed=False)
        daily_header.label(text="Daily Awards")
        if daily_body is not None:
            for instance in daily_instances:
                _draw_achievement_box(daily_body, instance)

        # Collapsable section for global achievements
        global_header, global_body = layout.panel("suzanne_awards_global", default_closed=False)
        global_header.label(text="Global Awards")
        if global_body is not None:
            for instance in global_instances:
                _draw_achievement_box(global_body, instance)



classes = (
    SUZANNEAWARDS_OT_question,
    SUZANNEAWARDS_OT_answer_question,
    SUZANNEAWARDS_OT_question_result,
    SUZANNEAWARDS_OT_collectible,
    SUZANNEAWARDS_OT_boostbtn,
    SUZANNEAWARDS_OT_skip_boost,
    SUZANNEAWARDS_PT_panel
)

debug_classes = (
    SUZANNEAWARDS_OT_unlockall,
    SUZANNEAWARDS_OT_lockall,
    SUZANNEAWARDS_OT_unlockglobal,
    SUZANNEAWARDS_OT_lockglobal,
    SUZANNEAWARDS_OT_unlockdaily,
    SUZANNEAWARDS_OT_lockdaily
)



def register():
    """Register the N-panel."""

    if manager.DEBUG:
        for cls in debug_classes:
            bpy.utils.register_class(cls)

    for cls in classes:
        bpy.utils.register_class(cls)

    # Deferred - see _load_icons() docstring
    bpy.app.timers.register(_load_icons, first_interval=0.0, persistent=True)

    daily.add_daily_complete_listener(_on_daily_complete)

def unregister():
    """Unregister the N-panel."""

    if manager.DEBUG:
        for cls in reversed(debug_classes):
            bpy.utils.unregister_class(cls)

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    if bpy.app.timers.is_registered(_load_icons):
        bpy.app.timers.unregister(_load_icons)

    try:
        if _icons is not None:
            bpy.utils.previews.remove(_icons)
            _icons = None
    except UnboundLocalError:
        pass