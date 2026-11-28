"""The focus as the readers get it (owcoach/briefs.py): each item's wording with its test rule.

Run with `python -m pytest tests` (or `python tests/test_briefs.py`). Pure Python: no video,
no cv2.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from owcoach.briefs import focus_entries, focus_wording  # noqa: E402

WALL = "When you're under half HP and your escape is on cooldown, put a wall between you and the shooter."
DOLL = "On Mizuki, leave Katashiro behind a wall the enemy can't see."
DOWN_TWO = "When the counter shows your team down two or more, back off to the last wall toward your spawn."
AHEAD = "When your team is up a player or more, stay with your tank."

# The shape `owcoach focus` writes: one '- **wording**' entry per item, its lines indented
# under it. The first item carries a second habit, added later with its own test rule.
LESSONS = f"""# Lessons

## Current focus
<!-- - **A commented-out item.**
  - Would test it next: never. -->
- **{WALL}** Chosen 2026-11-11 (option 1 of the proposal).
  **{DOLL}**
  - Grades so far: wall 9/21 held.
  - Would test it next: every low-HP episode that starts with the escape cooling.
  - 2026-11-10 evening: wall 22/44.
  - Would test it next: every Mizuki Return press; held if the Return lands out of sight,
    broke if it lands in sight. Mizuki only.
- **{DOWN_TWO}** Chosen 2026-11-11 (option 2 of the proposal).
  - Evidence: 7 deaths in the 2026-10-16 session.
  - Would test it next: every moment the alive count drops to two or more down; held if they
    reach a wall before the next death, broke if they die in the fight or in the open.
  - 2026-11-10 evening: 16/19.
- **{AHEAD}** Chosen 2026-11-11 (option 3 of the proposal).
  - Evidence: 5 deaths with the team ahead.

## Focus options
- **Not a current item.** Proposed 2026-11-11, not chosen.
  - Would test it next: not this one.
"""


def _lessons(text: str) -> Path:
    path = Path(tempfile.mkdtemp()) / "lessons.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_each_item_carries_its_own_rule():
    wall, down_two, ahead = focus_entries(_lessons(LESSONS))
    assert wall["wording"] == f"{WALL} {DOLL}"
    assert down_two["wording"] == DOWN_TWO
    # Only the rule's own line: the dated grade line under it is not part of the rule.
    assert down_two["rule"].startswith("every moment the alive count drops to two or more down;")
    assert "16/19" not in down_two["rule"]
    assert ahead == {"wording": AHEAD, "rule": ""}


def test_item_with_two_habits_keeps_both_rules():
    # 2026-11-11: the Mizuki doll habit joined the wall item with its own rule further down.
    # Taking the first line alone dropped the only one that says what held and broke mean.
    rule = focus_entries(_lessons(LESSONS))[0]["rule"]
    assert rule.startswith("every low-HP episode that starts with the escape cooling.")
    assert "held if the Return lands out of sight" in rule


def test_wording_numbers_items_and_marks_the_rule():
    line = focus_wording(_lessons(LESSONS))
    assert line.startswith(f"(1) {WALL} {DOLL} Graded: every low-HP episode")
    assert f"(2) {DOWN_TWO} Graded: every moment the alive count" in line
    # No rule in the lessons file: the wording alone, no empty "Graded:".
    assert line.endswith(f"(3) {AHEAD}")
    assert "commented-out" not in line and "Not a current item" not in line


def test_wording_falls_back_without_entries():
    assert focus_wording(_lessons("# Lessons\n\n## Current focus\nStay behind cover.\n")) == "Stay behind cover."
    assert focus_wording(_lessons("# Lessons\n")) == "none set"
    assert focus_wording(Path(tempfile.mkdtemp()) / "missing.md") == "none set"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
