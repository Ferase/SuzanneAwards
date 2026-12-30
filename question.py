"""The handler for the daily quiz questions the user is asked."""

import bpy
import os
import json
import random
import datetime
import textwrap
from typing import Any

from . import daily
from . import exp
from . import sound
from . import toast
from . import savedata

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
JSON_FILE: str = os.path.join(ASSETS_DIR, "questions.json")

# The amount of characters per line in popups
WRAP_WIDTH: int = 55

QUESTIONS: dict[str, "BlenderQuestion"] = {}

# How much EXP the user gets by answering correctly
EXP_GAIN: int = 50

# The top and bottom bounds for the RNG used to pick the random times for question start and end windows
DQ_AVAILABLE_WINDOW_START: tuple[int, int] = (9, 0)
DQ_AVAILABLE_WINDOW_END: tuple[int, int] = (21, 0)

# Delay duration if the user opens Blender after the scheduled unlock time
DQ_LATE_LAUNCH_DELAY: datetime.timedelta = datetime.timedelta(minutes=10)

# The amount of time before midnight the following day if the user happens to launch Blender 10 minutes before the next day
DQ_LATE_LAUNCH_DELAY_MAX: datetime.time = datetime.time(23, 50)

# THe interval by which the time is checked
DQ_CHECK_INTERVAL: float = 15.0

# Selected date and time the question should be made available
dq_available_planned_date: str = ""

# When the question was actually made available
dq_was_made_available_at: str = ""

# Whether the user was in Blender while today's question became available
dq_delivered: bool = False

# Total answered questions
dqs_answered: int = 0
dqs_answered_correct: int = 0

# Prevent firing available notification multiple times
_was_available: bool = False



# The last day a question was answered, what question it was, and if it was answered correctly
answered_date: str = ""
answered_id: str = ""
answered_correct: bool = False

# Shuffled order for questions
shuffled_question_id: str = ""
shuffled_answers: list[tuple[int, str]] = []

# The result of the answer the user submitted
last_result: dict[str, Any] = dict()



class BlenderQuestion():
    def __init__(self, id: str, question: str, answers: list[str], explanation: str, n_correct: int = 1):
        self.id: str = id
        self.question: str = question
        self.explanation: str = explanation

        # Answers whose original index is below this number are correct
        self.below_idx_is_correct: int = n_correct

        self.answers: dict[int, str] = {idx: text for idx, text in enumerate(answers)}

    def shuffle_answers(self) -> list[tuple[int, str]]:
        """Returns the (original index, text) pairs in random order."""

        items = list(self.answers.items())
        random.shuffle(items)
        return items

    def is_correct(self, key: int) -> bool:
        """Checks if the given answer is correct."""

        return key < self.below_idx_is_correct

    def correct_texts(self) -> list[str]:
        """Gets all correct answers."""

        return [self.answers[i] for i in range(self.below_idx_is_correct)]



def init_questions() -> None:
    """Initialize all daily questions."""

    global QUESTIONS

    QUESTIONS = {}
    with open(JSON_FILE, "r") as j:
        json_data: list[dict[str, Any]] = json.load(j)

    for entry in json_data:
        QUESTIONS[entry["id"]] = BlenderQuestion(**entry)

def get_todays_question() -> BlenderQuestion | None:
    """Get today's question, chosen randomly with a key derived from today's date."""

    if not QUESTIONS:
        return None

    rng = random.Random(daily.today_str())
    return QUESTIONS[rng.choice(sorted(QUESTIONS))]

def has_answered_today() -> bool:
    """If the user has answered today's question."""

    return answered_date == daily.today_str()

def get_shuffled(question: BlenderQuestion) -> list[tuple[int, str]]:
    """Shuffle the answers to each question, store them so they don't re-randomize if the user calls the question again."""

    global shuffled_question_id, shuffled_answers

    
    if shuffled_question_id != question.id:
        shuffled_answers = question.shuffle_answers()
        shuffled_question_id = question.id

    return shuffled_answers

def submit_answer(question: BlenderQuestion, key: int) -> bool:
    """Determine whether an answer was correct and save progress. Grant the user EXP if they got it right."""

    global answered_date, answered_id, answered_correct, last_result, dqs_answered, dqs_answered_correct

    # Check if the answer is correct
    correct = question.is_correct(key)

    # Record save values
    answered_date = daily.today_str()
    answered_id = question.id
    answered_correct = correct

    # Incrememnt answered counter, increment correct answer counter if the user answered correctly
    dqs_answered += 1
    if correct:
        dqs_answered_correct += 1

    # Save progression
    save()

    # Save last result for record
    last_result = {
        "correct": correct,
        "chosen": question.answers.get(key, ""),
        "correct_texts": question.correct_texts(),
        "explanation": question.explanation,
    }

    # Grant reward
    if correct:
        _reward()

    return correct

def _reward() -> None:
    """Grant EXP and points to the user."""

    exp.add_exp_and_check_level(EXP_GAIN)



def scheduled_available(date_str: str) -> datetime.datetime:
    """Picks a random time the question will become available today, seeded by the date."""

    # Seed the random value
    rng = random.Random(f"daily_question_{date_str}")

    # Get the start bound
    start = DQ_AVAILABLE_WINDOW_START[0] * 60 + DQ_AVAILABLE_WINDOW_START[1]

    # Get the end bound
    end = DQ_AVAILABLE_WINDOW_END[0] * 60 + DQ_AVAILABLE_WINDOW_END[1]

    # Get the minutes for the random time
    minutes = rng.randint(start, end)

    # Get the current date
    day = datetime.date.fromisoformat(date_str)

    # Return the final date and time
    return datetime.datetime.combine(day, datetime.time(minutes // 60, minutes % 60))

def _plan_today(now: datetime.datetime, at_launch: bool) -> None:
    """Picks the time the daily question will be made available today. Also handles if the user opened Blender past the available time."""

    global dq_available_planned_date, dq_was_made_available_at, dq_delivered

    today = now.date().isoformat()
    latest = datetime.datetime.combine(now.date(), DQ_LATE_LAUNCH_DELAY_MAX)

    # Already planned today
    if dq_available_planned_date == today:
        # Blender was closed when the question became available, so delay it again
        if at_launch and not dq_delivered and not has_answered_today():
            try:
                planned = datetime.datetime.fromisoformat(dq_was_made_available_at)
            except ValueError:
                return

            if now >= planned:
                dq_was_made_available_at = min(now + DQ_LATE_LAUNCH_DELAY, latest).isoformat()
                save()
        return

    # First plan of the day
    scheduled = scheduled_available(today)
    if at_launch and now >= scheduled:
        target = min(now + DQ_LATE_LAUNCH_DELAY, latest)
    else:
        target = scheduled

    dq_available_planned_date = today
    dq_was_made_available_at = target.isoformat()
    dq_delivered = False
    save()

def is_available() -> bool:
    """Whether or not the daily question is currently available (or should be available)."""

    now = datetime.datetime.now()
    _plan_today(now, at_launch=False)

    try:
        return now >= datetime.datetime.fromisoformat(dq_was_made_available_at)
    except ValueError:
        return True

def can_answer_now() -> bool:
    """Check if the daily question can be answered and hasn't been answered yet."""

    return is_available() and not has_answered_today()



def load() -> None:
    """Load the daily question data."""

    global answered_date, answered_id, answered_correct, dq_available_planned_date, dq_was_made_available_at, dq_delivered, dqs_answered, dqs_answered_correct

    data = savedata.get_data(savedata.SaveCategory.QUESTION)
    answered_date = data.get("answered_date", "")
    answered_id = data.get("answered_id", "")
    answered_correct = data.get("answered_correct", False)
    dq_available_planned_date = data.get("dq_available_planned_date", "")
    dq_was_made_available_at = data.get("dq_was_made_available_at", "")
    dq_delivered = data.get("dq_delivered", False)
    dqs_answered = data.get("dqs_answered", 0)
    dqs_answered_correct = data.get("dqs_answered_correct", 0)

    # If Blender was just opened
    _plan_today(datetime.datetime.now(), at_launch=True)

def save() -> None:
    """Save the daily question data."""

    savedata.save_key(savedata.SaveCategory.QUESTION, {
        "answered_date": answered_date,
        "answered_id": answered_id,
        "answered_correct": answered_correct,
        "dq_available_planned_date": dq_available_planned_date,
        "dq_was_made_available_at": dq_was_made_available_at,
        "dq_delivered": dq_delivered,
        "dqs_answered": dqs_answered,
        "dqs_answered_correct": dqs_answered_correct,
    })

def reset() -> None:
    """Resets all daily questions progress."""

    global answered_date, answered_id, answered_correct, dq_available_planned_date, dq_was_made_available_at, dq_delivered, dqs_answered, dqs_answered_correct

    answered_date = ""
    answered_id = ""
    answered_correct = False
    dq_available_planned_date = ""
    dq_was_made_available_at = ""
    dq_delivered = False
    dqs_answered = 0
    dqs_answered_correct = 0
    save()



def _redraw_all() -> None:
    wm = bpy.context.window_manager
    if wm is None:
        return

    for window in wm.windows:
        for area in window.screen.areas:
            area.tag_redraw()



def _tick() -> float:
    """Redraw the panel when the button should flip between disabled and enabled."""

    global _was_available, dq_delivered

    available = is_available()

    # The user was in Blender while it was available
    if available and not dq_delivered:
        dq_delivered = True
        save()

    if available != _was_available:
        _was_available = available
        _redraw_all()

        if available and not has_answered_today():
            sound.play_question_sound(sound.QuestionSoundType.AVAILABLE)
            toast.show_toast(
                "Daily question ready!",
                f"{EXP_GAIN} EXP for today's question!"
            )

    return DQ_CHECK_INTERVAL

def register():
    global _was_available

    _was_available = is_available()

    if not bpy.app.timers.is_registered(_tick):
        bpy.app.timers.register(_tick, first_interval=1.0, persistent=True)

def register():
    if not bpy.app.timers.is_registered(_tick):
        bpy.app.timers.register(_tick, first_interval=1.0, persistent=True)

def unregister():
    if bpy.app.timers.is_registered(_tick):
        bpy.app.timers.unregister(_tick)



def wrapped_label(layout: bpy.types.UILayout, text: str) -> None:
    """Wrap the lines in each popup."""

    col = layout.column(align=True)
    for line in textwrap.wrap(text, WRAP_WIDTH) or [""]:
        col.label(text=line)