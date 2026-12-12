"""Rank quests (排名 tab of the quest panel): complete finished ones, reject plain ones, read quest dialogs."""
import csv
import functools
import re
import time
from difflib import SequenceMatcher
from pathlib import Path

import cv2

from core import input as inp
from core import vision

QUESTS_PATH = Path("data/rank_quests.csv")
GOAL_MIN_RATIO = 0.6  # OCR misreads ~1 char per goal (ratio >= 0.8); an unknown goal scores far lower
DIGITS_CONFIG = "--psm 7 -c tessedit_char_whitelist=0123456789"


def sort_list(reverse):
    """Click ▼ only if the list is not already in the wanted order."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if vision.wait_any("is_rank_reversed", "is_rank_normal") != want:
        inp.click("rank_sort")


def claim_first():
    """Claim the top quest; return "cap" if 結束 is greyed out, "rank_up" if RANK went up, else "claimed"."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey") == "is_rank_claim_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return "cap"
    inp.click("rank_claim")
    # the list does not show between the claim loading and the rank-up popup
    if vision.wait_any("is_rank_normal", "is_rank_up_popup") == "is_rank_normal":
        return "claimed"
    inp.click("rank_up_confirm")
    return "rank_up"


def complete_all():
    """Claim finished quests from the top of the default-sorted list until none left or cap; return True if RANK went up."""
    sort_list(reverse=False)
    ranked_up = False
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_normal"), "is_rank_first_done"):
        result = claim_first()
        if result == "cap":
            print("daily completion cap reached")
            break
        ranked_up |= result == "rank_up"
    return ranked_up


def reject_first():
    """Reject the top quest; return False if 拒絕 is greyed out (daily reject cap reached)."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_reject_dialog", "is_rank_reject_grey") == "is_rank_reject_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return False
    inp.click("rank_reject")
    vision.wait_ready("is_rank_reject_confirm")
    inp.click("rank_reject_confirm")
    return True


def reject_plain():
    """Reverse the list, reject plain (unframed) quests from the top until a framed one or the cap; return True at the cap."""
    sort_list(reverse=True)
    while vision.match(vision.wait_ready("is_quest_panel", "is_rank_reversed"), "is_rank_first_plain"):
        if not reject_first():
            print("daily reject cap reached")
            return True
    return False


@functools.cache
def quest_table():
    with open(QUESTS_PATH, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def title_number(title):
    """Trailing number of a quest title, "" if none."""
    return re.search(r"\d*$", title).group()


def read_title_number(frame):
    """Trailing number of the dialog title; a wrapped title puts it alone on line 2."""
    return title_number(vision.read_text(frame, "quest_title")) or vision.read_text(frame, "quest_title_line2", "eng", DIGITS_CONFIG)


def read_quest_detail(frame):
    """Return the rank_quests.csv row of the quest dialog on frame; None (screenshot saved to runs/) if unknown."""
    goal = vision.read_text(frame, "quest_goal")
    score, best = max((SequenceMatcher(None, goal, row["goal"]).ratio(), row["goal"]) for row in quest_table())
    rows = [row for row in quest_table() if row["goal"] == best] if score >= GOAL_MIN_RATIO else []
    # same goal, different count (團長嗎1 = 5, 團長嗎4 = 25): only the title number tells them apart
    if len(rows) > 1:
        number = read_title_number(frame)
        rows = [row for row in rows if title_number(row["title"]) == number]
    if len(rows) == 1:
        return rows[0]
    path = inp.RUNS_DIR / time.strftime("unknown_quest-%Y%m%d-%H%M%S.png")
    path.parent.mkdir(exist_ok=True)
    cv2.imwrite(str(path), frame)
    print(f"unknown quest: goal={goal!r} best={best!r} ({score:.2f}), saved {path}")
    return None


def manage_rank_quests():
    """排名任務：放棄無框 → 完成已完成 → 再放棄無框（完成時升級會重置放棄數）"""
    inp.click("quest_home")
    vision.wait_ready("is_quest_panel")
    inp.click("quest_rank_tab")  # the panel reopens on whichever tab was last used
    vision.wait_ready("is_quest_rank_tab_sel")
    capped = reject_plain()
    ranked_up = complete_all()
    # a second pass helps only if rejects are left, or a rank up reset the reject count
    if ranked_up or not capped:
        reject_plain()
    inp.click("quest_close")
    vision.wait_ready("is_quest_home")
