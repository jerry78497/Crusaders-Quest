"""Rank quests (排名 tab of the quest panel): complete finished ones, reject plain ones, read quest dialogs."""
import csv
import functools
import math
import re
import time
from difflib import SequenceMatcher
from pathlib import Path

import cv2

from core import input as inp
from core import vision
from tasks import battle, fishing, misc

QUESTS_PATH = Path("data/rank_quests.csv")
# todo: fixed margin for an unexplained overcount (席魯尼絲 counted 10, quest got 9) → find what drops TOUCH without a use
GODDESS_EXTRA_USES = 3
LORD_USES_PER_RUN = 2  # 最後的審判 STAGE 03 auto battle fires the lord about twice a run (user)
CHAIN2_TARGET_FACTOR = 1.3  # only leader pairs are counted and teammates add more; ×2 (31 counted) finished at 0:27 of a 1:27 hold
RUN_TRIES = 2  # first run + one rerun when the game counted fewer uses than the runner
GODDESS_TEMPLATES = {  # 任務目標 → data/img/goddess_<name>.png
    "使用女神亞努特": "anut",
    "使用女神席魯尼絲": "sylunis",
    "使用女神克羅諾絲": "chronos",
}
GOAL_MIN_RATIO = 0.6  # OCR misreads ~1 char per goal (ratio >= 0.8); an unknown goal scores far lower
TITLE_THRESHOLD = 140  # drops the title shadow, which Tesseract fills into the strokes; 120-160 all read right
ROW_PITCH = 62  # px between rank list rows
ROW_Y = [210 + i * ROW_PITCH for i in range(4)]  # click y of the 4 visible rows; the 5th is clipped
LAST_ROW_Y = ROW_Y[3] + ROW_PITCH // 2  # lowest clickable row centre; the list is cut off at y ~450
SCROLL_X = 640
SCROLL_HOLD = 0.4  # hold before release so the list stops where the finger stops
LIST_AREA = (slice(170, 460), slice(420, 850))  # rows, cols of the list on the frame
STRIP_HEIGHT = 100  # bottom strip of the list matched after a scroll; covers ~1.5 rows of distinct text
FINISHED_DIALOGS = ("is_rank_claim_dialog", "is_rank_claim_grey")  # grey 結束 = RANK daily cap, still finished


def sort_list(reverse):
    """Click ▼ only if the list is not already in the wanted order."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if vision.wait_any("is_rank_reversed", "is_rank_normal") != want:
        inp.click("rank_sort")


def scroll_list(rows):
    """Scroll the rank list down by about rows rows (at most 3); return how far it moved in px, 0 at the bottom.

    The drag lands short and uneven (114-128 px for 2 rows), so place rows by the returned shift."""
    before = vision.grab()[LIST_AREA]
    inp.drag(SCROLL_X, ROW_Y[3], SCROLL_X, ROW_Y[3] - rows * ROW_PITCH, 0.6, SCROLL_HOLD)
    inp.wait(0.5)
    found = cv2.matchTemplate(vision.grab()[LIST_AREA], before[-STRIP_HEIGHT:], cv2.TM_CCOEFF_NORMED)
    return len(before) - STRIP_HEIGHT - cv2.minMaxLoc(found)[3][1]


def claim_first():
    """Claim the top quest; return "cap" if the daily count is used up, "rank_up" if RANK went up, else "claimed"."""
    inp.click("rank_first_row")
    if vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey") == "is_rank_claim_grey":
        inp.click("quest_close")  # the dialog X sits where the panel X is
        vision.wait_ready("is_quest_panel")
        return "cap"
    inp.click("rank_claim")
    # the list does not show between the claim loading and the rank-up popup
    shown = vision.wait_any("is_rank_normal", "is_rank_up_popup", "is_rank_claim_diamond")
    if shown == "is_rank_normal":
        return "claimed"
    if shown == "is_rank_claim_diamond":  # 結束 stays blue at the cap; never confirm, it spends a diamond
        inp.click("rank_claim_cancel")
        vision.wait_ready("is_rank_claim_dialog")
        close_dialog()
        return "cap"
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
    """Trailing number of the dialog title's first line, "" if none."""
    return title_number(vision.read_text(frame, "quest_title", threshold=TITLE_THRESHOLD))


def read_quest_detail(frame):
    """Return the rank_quests.csv row of the quest dialog on frame; None (screenshot saved to runs/) if unknown."""
    goal = vision.read_text(frame, "quest_goal")
    score, best = max((SequenceMatcher(None, goal, row["goal"]).ratio(), row["goal"]) for row in quest_table())
    rows = [row for row in quest_table() if row["goal"] == best] if score >= GOAL_MIN_RATIO else []
    # same goal, different count (團長嗎1 = 5, 團長嗎4 = 25): the title number picks the tier,
    # checked even for a single row so an unregistered tier (章節完成1 vs 5, 完成第2季皇宮 vs 皇宮2) comes out unknown
    if rows:
        number = read_title_number(frame)
        # a wrapped title puts the number alone on line 2; a one-line title sits centred over that
        # area (the 2 of 第2季 reads there), but leaves the top band, where line 1 starts, blank
        r = vision.regions()["quest_title_top"]
        top = cv2.cvtColor(frame[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]], cv2.COLOR_BGR2GRAY)
        if not number and any(title_number(row["title"]) for row in rows) and (top < TITLE_THRESHOLD).any():
            number = vision.read_text(frame, "quest_title_line2", "eng", vision.DIGITS_CONFIG)
        rows = [row for row in rows if title_number(row["title"]) == number]
    if len(rows) == 1:
        return rows[0]
    path = inp.save_frame("unknown_quest", frame)
    print(f"unknown quest: goal={goal!r} best={best!r} ({score:.2f}), saved {path}")
    return None


def open_rank_tab():
    inp.click_until("quest_home", "is_quest_panel")
    inp.click("quest_rank_tab")  # the panel reopens on whichever tab was last used
    vision.wait_ready("is_quest_rank_tab_sel")


def open_row(y):
    """Open the quest dialog at row y; return (dialog point name, table row or None)."""
    inp.click_xy(SCROLL_X, y)
    # accept first: the accept dialog also shows 拒絕, so the reject points hit on it too
    dialog = vision.wait_any("is_rank_accept_dialog", "is_rank_claim_dialog", "is_rank_claim_grey",
                             "is_rank_reject_dialog", "is_rank_reject_grey")
    return dialog, read_quest_detail(vision.grab())


def close_dialog():
    inp.click("quest_close")  # the dialog X sits where the panel X is
    vision.wait_ready("is_quest_panel")


def close_quest_panel():
    inp.click("quest_close")
    vision.wait_ready("is_quest_home")


def walk_rank_rows():
    """Open the rank tab in default order and yield the click y of every row, top to bottom; closes the panel when the walk ends.

    A caller that stops early closes the panel itself."""
    open_rank_tab()
    sort_list(reverse=False)  # finished quests on top, so is_quest_done can stop at the first unfinished one
    vision.wait_ready("is_quest_panel", "is_rank_normal")  # let a re-sort redraw before the first scroll
    # the panel always opens at the top of the list, so no scroll up is needed
    next_y = ROW_Y[0]  # centre of the first row not yet yielded
    while True:
        while next_y <= LAST_ROW_Y:
            yield next_y
            next_y += ROW_PITCH
        shift = scroll_list(2)
        if not shift:
            break
        next_y -= shift
    close_quest_panel()


def scan_rank_quests():
    """Read every rank quest dialog from top to bottom and print its table row; press nothing but close."""
    for y in walk_rank_rows():
        _, row = open_row(y)
        print(row["title"] if row else "unknown quest")
        close_dialog()


def accept_daily_quests():
    """接取 DAILY 會順手完成的排名任務（done_by_daily）"""
    for y in walk_rank_rows():
        while True:
            dialog, row = open_row(y)
            if dialog != "is_rank_accept_dialog" or not row or row["handling"] != "done_by_daily":
                break
            inp.click("rank_accept")
            vision.wait_ready("is_quest_panel")
            print(f"accepted {row['title']}")  # the list re-sorts, so re-check the same row
        close_dialog()


def accept_quest(goal, goto=True):
    """Accept the rank quest with this goal if needed, press its goal arrow (goto) or go back to town, and return its table row."""
    for _ in range(2):  # accepting re-sorts the quest into rows already walked, so walk once more
        for y in walk_rank_rows():
            dialog, row = open_row(y)
            # finished quests have no arrow; an accepted quest opens its detail (拒絕, grey at the reject cap)
            if not row or row["goal"] != goal or dialog in FINISHED_DIALOGS:
                close_dialog()
                continue
            if dialog == "is_rank_accept_dialog":
                inp.click("rank_accept")
                vision.wait_ready("is_quest_panel")
                close_quest_panel()
                if not goto:
                    return row
                break
            if not goto:
                close_dialog()
                close_quest_panel()
                return row
            inp.click("rank_goto")
            return row  # count comes from this row: 完成章節關卡 has two rows (3 and 9)
        else:
            break  # walked the whole list without finding it
    raise RuntimeError(f"排名清單找不到可執行的任務 {goal!r}")


def is_quest_done(quest):
    """Return True if this rank_quests.csv row is in the finished group of the list; claims nothing."""
    for y in walk_rank_rows():
        dialog, row = open_row(y)
        finished = dialog in FINISHED_DIALOGS
        # an unknown finished row may be the target: skipping it would rerun a done quest, so re-read, then stop
        if finished and not row:
            row = read_quest_detail(vision.grab())
            if not row:
                raise RuntimeError("已完成組裡有任務讀不出來（截圖見上），無法確認是否完成")
        close_dialog()
        # by title, not goal: tiers share a goal (章節完成1 and 5)
        if not finished or row["title"] == quest["title"]:
            break
    else:
        return False  # every quest finished, none matched; the walk closed the panel
    close_quest_panel()
    return finished


def manage_rank_quests():
    """排名任務：放棄無框 → 完成已完成 → 再放棄無框（完成時升級會重置放棄數）"""
    open_rank_tab()
    capped = reject_plain()
    ranked_up = complete_all()
    # a second pass helps only if rejects are left, or a rank up reset the reject count
    if ranked_up or not capped:
        reject_plain()
    close_quest_panel()


def run_stage_quest(goal):
    """Rank quest 完成某副本: the goal arrow opens the stage select; delegate the required runs."""
    row = accept_quest(goal)
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    battle.delegate_battle(int(row["count"]))
    return row


def run_chapter_quest(goal):
    """Rank quest 完成章節關卡: the goal arrow opens 冒險; delegate the required runs at the 1-meat stage."""
    row = accept_quest(goal)
    battle.goto_cheapest_chapter_stage()
    battle.delegate_battle(int(row["count"]))
    return row


def run_oven_quest(goal):
    """Rank quest 使用神奇火爐: the goal arrow's target is untested, so go to the bakery from town."""
    row = accept_quest(goal, goto=False)
    misc.bake_magic_oven()
    return row


def run_skill_quest(goal):
    """Rank quest 學習技能大成功: the goal arrow's skill lab makes picking a hero hard, so go through 英雄 from town."""
    row = accept_quest(goal, goto=False)
    misc.learn_skill()
    return row


def run_ring_quest(goal):
    """Rank quest 轉換戒指選項: the goal arrow opens 裝備's ring tab; convert one ring option."""
    row = accept_quest(goal)
    misc.convert_ring_option()
    return row


def run_life_water_quest(goal):
    """Rank quest 使用生命淨水: craft enough 成功的果實 from town; the goal arrow is not needed."""
    row = accept_quest(goal, goto=False)
    misc.craft_success_fruit(math.ceil(int(row["count"]) / misc.LIFE_WATER_PER_FRUIT))
    return row


def run_fishing_quest(goal):
    """Rank quest 捕魚: catch the required fish from town; the goal arrow is not needed."""
    row = accept_quest(goal, goto=False)
    fishing.fish_from_town(int(row["count"]))
    return row


def run_lord_quest(goal):
    """Rank quest 使用領主技能: delegate 最後的審判 STAGE 03, whose auto battle fires the lord."""
    row = accept_quest(goal, goto=False)
    battle.goto_judgment_stage3()
    battle.delegate_battle(math.ceil(int(row["count"]) / LORD_USES_PER_RUN))
    return row


def run_shard_quest(goal):
    """Rank quest 使用大難的碎片: identify and ascend a weapon from town (1,500 shards, more than any tier asks so far)."""
    row = accept_quest(goal, goto=False)
    misc.ascend_weapon()
    return row


def run_goddess_quest(goal):
    """Rank quest 使用女神○○: use the goddess enough times at 古代訓練場-4, then let the lord clear the stage."""
    rows = [row for row in quest_table() if row["goal"] == goal]
    if len(rows) != 1:
        raise ValueError(f"rank_quests.csv 找不到唯一的任務目標 {goal!r}（{len(rows)} 列）")
    count, goddess = int(rows[0]["count"]), GODDESS_TEMPLATES[goal]
    battle.goto_ancient_training_4()
    battle.change_team(1)
    battle.select_goddess(goddess)
    battle.check_battle_ready()
    battle.wait_until_battle_start()
    battle.disable_auto()
    used = battle.chain3_battle("green", count + GODDESS_EXTRA_USES, battle.AUTO_LAYOUT_DX)  # leader 九尾狐 is green
    battle.wait_until_battle_end()
    if used < count:
        raise RuntimeError(f"戰鬥結束但女神只用 {used}/{count} 次，任務未達標")
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")
    return rows[0]


def run_chain2_quest(goal):
    """Rank quest 使用2連鎖方塊: fire leader 2-chains at 古代訓練場-4, then let the lord clear the stage."""
    row = accept_quest(goal, goto=False)
    count = int(row["count"])
    battle.goto_ancient_training_4()
    battle.change_team(1)
    battle.check_battle_ready()
    battle.wait_until_battle_start()
    battle.disable_auto()
    fired = battle.chain2_battle("green", math.ceil(count * CHAIN2_TARGET_FACTOR), battle.AUTO_LAYOUT_DX)  # leader 九尾狐 is green
    battle.wait_until_battle_end()
    if fired < count:
        raise RuntimeError(f"戰鬥結束但 2 連鎖只點 {fired}/{count} 次，任務未達標")
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")
    return row


def run_until_done(goal, runner):
    """Run runner(goal) until the quest it ran is finished, at most RUN_TRIES times; runner returns its rank_quests.csv row."""
    for _ in range(RUN_TRIES):
        if is_quest_done(runner(goal)):
            print(f"{goal} 已完成")
            return
    raise RuntimeError(f"{goal} 跑了 {RUN_TRIES} 次仍未完成")
