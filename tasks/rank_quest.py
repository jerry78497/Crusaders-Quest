"""Rank quests (排名 tab of the quest panel): complete finished ones, reject plain ones, read quest dialogs."""
import collections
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
from tasks import battle, daily, fishing, misc, stage

QUESTS_PATH = Path("data/rank_quests.csv")
# todo: fixed margin for an unexplained overcount (席魯尼絲 counted 10, quest got 9) → find what drops TOUCH without a use
GODDESS_EXTRA_USES = 3
LORD_USES_PER_RUN = 2  # 最後的審判 STAGE 03 auto battle fires the lord about twice a run (user)
CHAIN_QUESTS = {  # 任務目標 → (block window, what chain_battle counts, target per quest count)
    "使用1連鎖方塊": (1, "chain1", 1.0),
    # only leader pairs are counted and teammates add more; ×2 (31 counted) finished at 0:27 of a 1:27 hold
    "使用2連鎖方塊": (2, "chain2", 1.3),
    "使用3連鎖方塊": (3, "chain3", 1.0),
    "使用特殊技能": (3, "special", 1.0),
}
KEYS_PER_TRAINING_RUN = 5  # 古代訓練場 costs 5 dungeon keys a run (user)
MEAT_PER_JUDGMENT_RUN = 30  # 最後的審判 STAGE 03 costs 30 meat a run (user)
FRIEND_SLOTS = 5  # a friend hero used within the last few hours cannot join again: try the first row in turn (user)
RUN_TRIES = 3  # reruns when the game counted fewer uses than the runner, or the boss died before the goddess count (user)
GODDESS_SLOTS = {  # 任務目標 → 女神之屋 slot; the 九尾狐 team resets to 賽拉, so the order never changes (user)
    "使用女神賽拉": 1,
    "使用女神菲蕾絲蒂娜": 2,
    "使用女神亞努特": 3,
    "使用女神阿勒芙蕾": 4,
    "使用女神貝拉": 5,
    "使用女神迪歐奈": 6,
    "使用女神克羅諾絲": 7,
    "使用女神席魯尼絲": 8,
}
GOAL_MIN_RATIO = 0.6  # OCR misreads ~1 char per goal (ratio >= 0.8); an unknown goal scores far lower
TITLE_MIN_RATIO = 0.5  # a wrapped title reads half garbled (團長嗎4 0.56); the closest-title check rules out near rows
TITLE_THRESHOLD = 140  # drops the title shadow, which Tesseract fills into the strokes; 120-160 all read right
TITLE_THRESHOLDS = (TITLE_THRESHOLD, 120, 130, 150)  # the lone 1 of 與女神同行 1 drops out at a different threshold each frame; 100 reads 嗎? as 2
ROW_PITCH = 62  # px between rank list rows
ROW_Y = [210 + i * ROW_PITCH for i in range(4)]  # click y of the 4 visible rows; the 5th is clipped
LAST_ROW_Y = ROW_Y[3] + ROW_PITCH // 2  # lowest clickable row centre; the list is cut off at y ~450
SCROLL_X = 640
SCROLL_HOLD = 0.4  # hold before release so the list stops where the finger stops
LIST_AREA = (slice(170, 460), slice(420, 850))  # rows, cols of the list on the frame
STRIP_HEIGHT = 100  # bottom strip of the list matched after a scroll; covers ~1.5 rows of distinct text
SCROLL_TOP_TRIES = 5  # each drag moves ~3.5 rows; a 20-row list is back at the top in 5
FINISHED_DIALOGS = ("is_rank_claim_dialog", "is_rank_claim_grey")  # grey 結束 = RANK daily cap, still finished


def sort_list(reverse):
    """Put the list in the wanted order (click ▼ only if needed) and scroll it to the top."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if vision.wait_any("is_rank_reversed", "is_rank_normal") != want:
        inp.click("rank_sort")
        vision.wait_ready("is_quest_panel", want)  # let a re-sort redraw before the drag
    scroll_to_top()


def scroll_to_top():
    """Drag the rank list down until it stops moving: a re-sort usually, not always, returns to the top."""
    for _ in range(SCROLL_TOP_TRIES):
        before = vision.grab()[LIST_AREA]
        inp.drag(SCROLL_X, ROW_Y[0], SCROLL_X, LAST_ROW_Y, 0.6, SCROLL_HOLD)
        inp.wait(vision.MIN_CLICK_GAP)  # the next row click follows this drag
        found = cv2.matchTemplate(vision.grab()[LIST_AREA], before[:STRIP_HEIGHT], cv2.TM_CCOEFF_NORMED)
        if cv2.minMaxLoc(found)[3][1] == 0:
            return
    raise RuntimeError(f"排名清單拖了 {SCROLL_TOP_TRIES} 次仍在移動，回不到頂端")


def scroll_list(rows):
    """Scroll the rank list down by about rows rows (at most 3); return how far it moved in px, 0 at the bottom.

    The drag lands short and uneven (114-128 px for 2 rows), so place rows by the returned shift."""
    before = vision.grab()[LIST_AREA]
    inp.drag(SCROLL_X, ROW_Y[3], SCROLL_X, ROW_Y[3] - rows * ROW_PITCH, 0.6, SCROLL_HOLD)
    inp.wait(vision.MIN_CLICK_GAP)  # the next row click follows this drag
    found = cv2.matchTemplate(vision.grab()[LIST_AREA], before[-STRIP_HEIGHT:], cv2.TM_CCOEFF_NORMED)
    return len(before) - STRIP_HEIGHT - cv2.minMaxLoc(found)[3][1]


def claim_first():
    """Claim the top quest if finished; return None if it is not, else what claim_open returns."""
    if not vision.match(vision.wait_ready("is_quest_panel", "is_rank_normal"), "is_rank_first_done"):
        return None
    inp.click("rank_first_row")
    return claim_open(vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey"))


def claim_first_common():
    """Claim the topmost finished blue or plain quest, keeping purple and gold for an EVENT day; None if there is none."""
    for y in walk_rank_rows():
        dialog, row = open_row(y)
        if dialog not in FINISHED_DIALOGS:
            close_dialog()
            return None
        title = row["title"] if row else "unknown quest"
        frame = vision.grab()
        if not (vision.match(frame, "is_rank_badge_legend") or vision.match(frame, "is_rank_badge_hero")):
            print(f"claim {title}")
            return claim_open(dialog)
        print(f"keep {title} for an EVENT day")
        close_dialog()
    return None  # every quest finished and rare


def claim_open(dialog):
    """Claim the quest whose finished dialog is open; return "cap" if the daily count is used up, "rank_up" if RANK went up, else "claimed"."""
    if dialog == "is_rank_claim_grey":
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
    """Claim finished quests until none left or cap: all on an EVENT day, else only blue and plain; return True if RANK went up."""
    sort_list(reverse=False)
    # EVENT doubles the quest exp of a claim, so purple and gold wait for it
    event = vision.see("is_rank_event")
    print(f"rank event: {'yes' if event else 'no'}")
    claim_next = claim_first if event else claim_first_common
    ranked_up = False
    while result := claim_next():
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


def title_body(title):
    """Quest title without its trailing number."""
    return title[:len(title) - len(title_number(title))]


def read_title_number(frame):
    """Trailing number of the dialog title's first line, "" if none."""
    for threshold in TITLE_THRESHOLDS:
        number = title_number(vision.read_text(frame, "quest_title", threshold=threshold))
        if number:
            return number
    return ""


def read_quest_detail(frame):
    """Return the rank_quests.csv row of the quest dialog on frame; None (screenshot saved to runs/) if unknown."""
    goal = vision.read_text(frame, "quest_goal")
    # one wrong digit still scores high (使用3連鎖方塊 vs 使用2連鎖方塊 0.86): only goals with the same numbers compete
    digits = re.findall(r"\d+", goal)
    score, best = max(((SequenceMatcher(None, goal, row["goal"]).ratio(), row["goal"]) for row in quest_table()
                       if re.findall(r"\d+", row["goal"]) == digits), default=(0.0, None))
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
    # an unregistered quest can land on a near goal: its title body must also score highest on this row
    title = vision.read_text(frame, "quest_title", threshold=TITLE_THRESHOLD)
    if len(rows) == 1:
        scores = {title_body(row["title"]): SequenceMatcher(None, title_body(title), title_body(row["title"])).ratio()
                  for row in quest_table()}
        title_score = scores[title_body(rows[0]["title"])]
        if title_score == max(scores.values()) and title_score >= TITLE_MIN_RATIO:
            return rows[0]
    path = inp.save_frame("unknown_quest", frame)
    print(f"unknown quest: title={title!r} goal={goal!r} best={best!r} ({score:.2f}), saved {path}")
    return None


def open_rank_tab(claim_tabs=False):
    inp.click_until("quest_home", "is_quest_panel")
    # off by default: read-only scans must not claim, nor accept_daily_quests before it accepts 完成每日任務
    if claim_tabs:
        daily.claim_quest_tabs()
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
    """In the open rank tab, sort to default order and yield the click y of every row, top to bottom; the caller opens and closes the panel."""
    sort_list(reverse=False)  # finished quests on top, so is_quest_done can stop at the first unfinished one
    next_y = ROW_Y[0]  # centre of the first row not yet yielded
    while True:
        while next_y <= LAST_ROW_Y:
            yield next_y
            next_y += ROW_PITCH
        shift = scroll_list(2)
        if not shift:
            return
        next_y -= shift


def scan_rank_quests():
    """Read every rank quest dialog from top to bottom and print its table row; press nothing but close."""
    open_rank_tab()
    for y in walk_rank_rows():
        _, row = open_row(y)
        print(row["title"] if row else "unknown quest")
        close_dialog()
    close_quest_panel()


def accept_daily_quests():
    """接取 DAILY 會順手完成的排名任務（done_by_daily）"""
    def accept_row(y):
        dialog, row = open_row(y)
        if dialog != "is_rank_accept_dialog" or not row or row["handling"] != "done_by_daily":
            close_dialog()
            return False
        inp.click("rank_accept")
        vision.wait_ready("is_quest_panel")
        print(f"accepted {row['title']}")
        return True

    open_rank_tab()
    # accepting re-sorts the list and jumps it to the top, so walk again from the top after each one
    while any(accept_row(y) for y in walk_rank_rows()):
        pass
    close_quest_panel()


def start_quest(wanted, goto=None):
    """In the open rank tab: accept the topmost unfinished quest with wanted(row), then press its goal arrow if goto
    (None: as its runner says), else go back to town; return its table row, None (panel closed) if there is none."""
    for y in walk_rank_rows():
        dialog, row = open_row(y)
        # finished quests have no arrow; an accepted quest opens its detail (拒絕, grey at the reject cap)
        if row and wanted(row) and dialog not in FINISHED_DIALOGS:
            break
        close_dialog()
    else:
        close_quest_panel()
        return None
    arrow = globals()[row["runner"]].goto if goto is None else goto
    if dialog == "is_rank_accept_dialog":
        inp.click("rank_accept")
        vision.wait_ready("is_quest_panel")
        if not arrow:
            close_quest_panel()
            return row
        # accepting closes the dialog and re-sorts the quest upward: reopen it for the arrow
        reopen_row(row["title"])
    if arrow:
        inp.click("rank_goto")
    else:
        close_dialog()
        close_quest_panel()
    return row  # count comes from this row: 完成章節關卡 has two rows (3 and 9)


def reopen_row(title):
    """In the open rank tab: open the dialog of the quest with this title and return its dialog point name."""
    for y in walk_rank_rows():
        dialog, row = open_row(y)
        if row and row["title"] == title:
            return dialog
        close_dialog()
    raise RuntimeError(f"排名清單找不到剛接取的 {title}")


def is_quest_done(quest):
    """Return True if this rank_quests.csv row is in the finished group of the open rank list; claims nothing."""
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
            return finished
    return False  # every quest finished, none matched


def tidy_rank_list():
    """In the open rank tab: reject plain → claim finished → reject plain again (a rank up resets the reject count)."""
    # todo: rejecting off, it may drop unregistered or wanted quests → re-enable once the handling matrix is in place
    # capped = reject_plain()
    ranked_up = complete_all()
    # a second pass helps only if rejects are left, or a rank up reset the reject count
    # if ranked_up or not capped:
    #     reject_plain()


def manage_rank_quests():
    """排名任務：放棄無框 → 完成已完成 → 再放棄無框（完成時升級會重置放棄數）"""
    open_rank_tab()
    tidy_rank_list()
    close_quest_panel()


def runner(goto):
    """Turn body(row), which starts at the goal arrow's target (goto) or in town, into a runner(goal) that accepts the quest itself.

    run_script_quests starts the quest inside its own panel visit and calls runner.body(row) instead."""
    def wrap(body):
        @functools.wraps(body)
        def run(goal):
            open_rank_tab()
            row = start_quest(lambda row: row["goal"] == goal, goto)
            if not row:
                raise RuntimeError(f"排名清單找不到可執行的任務 {goal!r}")
            body(row)
            return row
        run.body, run.goto = body, goto
        return run
    return wrap


@runner(goto=True)
def run_stage_quest(row):
    """Rank quest 完成某副本: the goal arrow opens the stage select; delegate the required runs."""
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    stage.delegate_battle(int(row["count"]))


@runner(goto=True)
def run_chapter_quest(row):
    """Rank quest 完成章節關卡: the goal arrow opens 冒險; delegate the required runs at the 1-meat stage."""
    stage.goto_cheapest_chapter_stage()
    stage.delegate_battle(int(row["count"]))


@runner(goto=False)
def run_oven_quest(row):
    """Rank quest 使用神奇火爐: the goal arrow's target is untested, so go to the bakery from town."""
    misc.bake_magic_oven()


@runner(goto=False)
def run_skill_quest(row):
    """Rank quest 學習技能大成功: the goal arrow's skill lab makes picking a hero hard, so go through 英雄 from town."""
    misc.learn_skill()


@runner(goto=True)
def run_ring_quest(row):
    """Rank quest 轉換戒指選項: the goal arrow opens 裝備's ring tab; convert a ring option count times."""
    misc.convert_ring_option(int(row["count"]))


@runner(goto=False)
def run_fruit_quest(row):
    """Rank quest 餵食果實: feed 成功的果實 from town; the goal arrow is not needed."""
    misc.feed_success_fruits(int(row["count"]))


@runner(goto=False)
def run_weapon_mod_quest(row):
    """Rank quest 改造武器大成功: modify the first 4★ weapon from town until 大成功; the goal arrow is not needed."""
    misc.modify_weapon()


@runner(goto=False)
def run_life_water_quest(row):
    """Rank quest 使用生命淨水: craft enough 成功的果實 from town; the goal arrow is not needed."""
    misc.craft_success_fruit(math.ceil(int(row["count"]) / misc.LIFE_WATER_PER_FRUIT))


@runner(goto=False)
def run_alchemy_quest(row):
    """Rank quest 煉金術工房合成: craft one 成功的果實 per count from town, the same flow as 使用生命淨水."""
    misc.craft_success_fruit(int(row["count"]))


@runner(goto=False)
def run_fishing_quest(row):
    """Rank quest 捕魚: catch the required fish from town; the goal arrow is not needed."""
    fishing.fish_from_town(int(row["count"]))


@runner(goto=False)
def run_lord_quest(row):
    """Rank quest 使用領主技能: delegate 最後的審判 STAGE 03, whose auto battle fires the lord."""
    stage.goto_judgment_stage3()
    stage.delegate_battle(math.ceil(int(row["count"]) / LORD_USES_PER_RUN))


@runner(goto=False)
def run_booster_quest(row):
    """Rank quest 使用加速器: delegate 最後的審判 STAGE 03 with 使用推助器 on, one run per use."""
    stage.goto_judgment_stage3()
    stage.delegate_battle(int(row["count"]), booster=True)


@runner(goto=False)
def run_meat_quest(row):
    """Rank quest 使用肉: delegate 最後的審判 STAGE 03 until the meat spent covers the goal."""
    stage.goto_judgment_stage3()
    stage.delegate_battle(math.ceil(int(row["count"]) / MEAT_PER_JUDGMENT_RUN))


@runner(goto=False)
def run_hero_support_quest(row):
    """Rank quests 派遣進化/支援英雄支援領主: send heroes to the lord from town; the goal arrow is not needed."""
    misc.support_lord_heroes(int(row["count"]), evolved="進化" in row["goal"])


@runner(goto=False)
def run_friend_hero_quest(row):
    """Rank quest 使用好友的英雄: clear the 1-meat chapter stage once with a friend hero in place of member 1, on Auto."""
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_portal_adventure")
    stage.goto_cheapest_chapter_stage()
    stage.prepare_stage()
    stage.change_team(2)
    inp.click("prepare_member1")
    vision.wait_ready("is_prepare_member1_empty")
    inp.click_until("prepare_friend_tab", "is_friend_tab_sel")  # a first tap here was lost once (2026-12-22)
    # 開始 greys out with a member missing and turns blue again once a friend joins
    for i in range(1, FRIEND_SLOTS + 1):
        inp.click(f"friend_slot{i}")
        inp.wait(vision.MIN_CLICK_GAP)
        if vision.see("is_blue_ready_btn"):
            break
    else:
        raise RuntimeError(f"好友第一排 {FRIEND_SLOTS} 格都加不進隊伍（可能都在冷卻）")
    inp.click("battle_start")
    battle.wait_until_battle_start()
    battle.set_auto(True)
    # not wait_until_battle_end: its 委託 確認 check also hits STAGE CLEAR's 重新
    vision.wait_any("is_blue_next_stage_btn", "is_red_next_stage_btn", "is_gray_next_stage_btn")
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")


@runner(goto=False)
def run_dungeon_key_quest(row):
    """Rank quest 使用地牢鑰匙: delegate 古代訓練場-4 with the 全自動 team (tab 1, second slot)."""
    stage.goto_ancient_training_4()
    stage.change_team(1, "second")
    stage.delegate_runs(math.ceil(int(row["count"]) / KEYS_PER_TRAINING_RUN), dialog="delegate_training")


@runner(goto=False)
def run_shard_quest(row):
    """Rank quest 使用大難的碎片: identify and ascend a weapon from town (1,500 shards, more than any tier asks so far)."""
    misc.ascend_weapon()


def fight_training_4(window, kind, target, goddess_slot=None):
    """Fight 古代訓練場-4 by hand with team 1, holding the lord until `kind` reaches target; back in town, return the count."""
    stage.goto_ancient_training_4()
    stage.change_team(1)
    if goddess_slot:
        stage.select_goddess(goddess_slot)
    battle.check_battle_ready()
    battle.wait_until_battle_start()
    battle.set_auto(False)
    counted = battle.chain_battle(window, "green", kind, target, battle.AUTO_LAYOUT_DX)  # leader 九尾狐 is green
    battle.wait_until_battle_end()
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")
    return counted


@runner(goto=False)
def run_goddess_quest(row):
    """Rank quest 使用女神○○ / 使用女神技能: use a goddess enough times at 古代訓練場-4, then let the lord clear the stage."""
    count = int(row["count"])
    # 使用女神技能 takes any goddess: keep the team's own
    used = fight_training_4(3, "goddess", count + GODDESS_EXTRA_USES, GODDESS_SLOTS.get(row["goal"]))
    if used < count:  # the boss died early (some goddesses deal damage): run_until_done fights again, progress adds up
        print(f"戰鬥結束但女神只用 {used}/{count} 次，回城重打")


@runner(goto=False)
def run_chain_quest(row):
    """Rank quest 使用1/2/3連鎖方塊 / 使用特殊技能: fire enough of them at 古代訓練場-4, then let the lord clear the stage."""
    count = int(row["count"])
    window, kind, factor = CHAIN_QUESTS[row["goal"]]
    fired = fight_training_4(window, kind, math.ceil(count * factor))
    if fired < count:  # progress adds up: run_until_done fights again
        print(f"戰鬥結束但 {kind} 只點 {fired}/{count} 次，回城重打")


def run_until_done(goal, quest_runner):
    """Run quest_runner(goal) until the quest it ran is finished, at most RUN_TRIES times; it returns its rank_quests.csv row."""
    for _ in range(RUN_TRIES):
        row = quest_runner(goal)
        open_rank_tab()
        done = is_quest_done(row)
        close_quest_panel()
        if done:
            print(f"{goal} 已完成")
            return
    raise RuntimeError(f"{goal} 跑了 {RUN_TRIES} 次仍未完成")


def run_script_quests():
    """排名任務：每條任務只開一次任務欄（領每日/週、確認上一條、領取與放棄、接下一條並出發），直到沒有有執行器的任務"""
    last, tries = None, collections.Counter()  # runs per title
    while True:
        open_rank_tab(claim_tabs=True)  # runs often finish daily/weekly quests too
        # by title and before claiming, which removes the row (archive/019)
        if last and is_quest_done(last):
            print(f"{last['title']} 已完成")
            last = None
        # claims side completions too; claims past the daily cap wait for tomorrow's first manage_rank_quests
        tidy_rank_list()
        # the list's own order (finished, accepted, unaccepted; rarer first) is the run priority
        quest = start_quest(lambda row: row["runner"])
        if not quest:
            break
        tries[quest["title"]] += 1
        if tries[quest["title"]] > RUN_TRIES:
            raise RuntimeError(f"{quest['title']} 跑了 {RUN_TRIES} 次仍未完成")
        try:
            globals()[quest["runner"]].body(quest)
        except Exception as e:
            raise RuntimeError(f"排程停在 {quest['title']}（{quest['runner']}）") from e
        last = quest
    print("沒有可執行的任務")
