"""Rank quest list (排名 tab of the quest panel): sort, scroll and walk it, read quest dialogs, claim finished quests, reject plain ones."""
import csv
import functools
import re
from difflib import SequenceMatcher
from pathlib import Path

import cv2

from core import input as inp
from core import vision
from tasks import daily

QUESTS_PATH = Path("data/rank_quests.csv")
GOAL_MIN_RATIO = 0.6  # OCR misreads ~1 char per goal (ratio >= 0.8); an unknown goal scores far lower
TITLE_MIN_RATIO = 0.5  # a wrapped title reads half garbled (團長嗎4 0.56); the closest-title check rules out near rows
LOOKALIKE_NAMES = ("賽拉", "貝拉")  # one character apart: with one unregistered, its quest fuzzy-matches the other's row
TITLE_THRESHOLD = 140  # drops the title shadow, which Tesseract fills into the strokes; 120-160 all read right
TITLE_THRESHOLDS = (TITLE_THRESHOLD, 120, 130, 150)  # the lone 1 of 與女神同行 1 drops out at a different threshold each frame; 100 reads 嗎? as 2
ROW_PITCH = 62  # px between rank list rows
ROW_Y = [210 + i * ROW_PITCH for i in range(4)]  # click y of the 4 visible rows; the 5th is clipped
LAST_ROW_Y = ROW_Y[3] + ROW_PITCH // 2  # lowest clickable row centre; the list is cut off at y ~450
SCROLL_X = 640
SCROLL_HOLD = 0.8  # hold before release: the list lags while 任務完成! banners flash (user); 0.4 matched slightly worse
SCROLL_PRESS_HOLD = 0.3  # wait after pressing, same reason
BADGE_AREA = (slice(176, 444), slice(430, 536))  # RANK badge and portrait: differ per row, unlike the 任務完成! banner; inside the fixed panel border
MAX_SHIFT = 138  # px, 113-129 seen; a larger shift overlaps under 2 rows and look-alike rows score close to the right one
UNMOVED_MIN = 0.95  # BADGE_AREA before vs after a drag: unmoved >= 0.9997, moved <= 0.725
SCROLL_TOP_TRIES = 5  # each drag moves ~3.5 rows; a 20-row list is back at the top in 5
FINISHED_DIALOGS = ("is_rank_claim_dialog", "is_rank_claim_grey")  # grey 結束 = RANK daily cap, still finished


def sort_list(reverse):
    """Put the list in the wanted order (click ▼ only if needed) and scroll it to the top."""
    want = "is_rank_reversed" if reverse else "is_rank_normal"
    if vision.wait_any("is_rank_reversed", "is_rank_normal") != want:
        inp.click("rank_sort")
        vision.wait_ready("is_quest_panel", want)  # let a re-sort redraw before the drag
    scroll_to_top()


def drag_list(y_from, y_to):
    """Drag the rank list from y_from to y_to and wait until it takes the next click."""
    inp.drag(SCROLL_X, y_from, SCROLL_X, y_to, 0.6, SCROLL_HOLD, SCROLL_PRESS_HOLD)
    inp.wait(vision.MIN_CLICK_GAP)


def scroll_to_top():
    """Drag the rank list down until it stops moving: a re-sort usually, not always, returns to the top."""
    for _ in range(SCROLL_TOP_TRIES):
        before = vision.grab()[BADGE_AREA]
        drag_list(ROW_Y[0], LAST_ROW_Y)
        # same size, so one score for the same position
        if cv2.matchTemplate(vision.grab()[BADGE_AREA], before, cv2.TM_CCOEFF_NORMED)[0, 0] > UNMOVED_MIN:
            return
    raise RuntimeError(f"排名清單拖了 {SCROLL_TOP_TRIES} 次仍在移動，回不到頂端")


def find_shift(before, after):
    """Return how many px the list moved up between two BADGE_AREA crops."""
    # score every row both crops show: the bottom two alone can look like the two next to them
    return max(range(MAX_SHIFT + 1), key=lambda shift: cv2.matchTemplate(
        after[:len(after) - shift], before[shift:], cv2.TM_CCOEFF_NORMED)[0, 0])


def scroll_list():
    """Scroll the rank list down by about 2 rows; return how far it moved in px, 0 at the bottom.

    The drag lands short and uneven (113-129 px), so place rows by the returned shift."""
    before = vision.grab()[BADGE_AREA]
    drag_list(ROW_Y[3], ROW_Y[1])
    return find_shift(before, vision.grab()[BADGE_AREA])


def claim_first():
    """Claim the top quest if finished; return None if it is not, else what claim_open returns."""
    if not vision.match(vision.wait_ready("is_quest_panel", "is_rank_normal"), "is_rank_first_done"):
        return None
    inp.click("rank_first_row")
    return claim_open(vision.wait_any("is_rank_claim_dialog", "is_rank_claim_grey"))


def claim_first_common():
    """Claim the last finished quest if it is blue or plain, keeping purple and gold for an EVENT day; None if there is none."""
    for y in walk_rank_rows():
        if not is_row_finished(y):
            y -= ROW_PITCH  # the last finished row; a scroll moves 2 of the 4 rows, so it is still on screen
            break
    if y < ROW_Y[0]:
        return None  # nothing finished
    dialog, row = open_row(y)
    if dialog not in FINISHED_DIALOGS:
        raise RuntimeError(f"底色判定已完成的列 (y={y}) 打開是 {dialog}")  # never press 結束's spot on another dialog
    title = row["title"] if row else "unknown quest"
    frame = vision.grab()
    # finished quests are sorted rarest first: a rare last one means there is no blue or plain one above it
    if vision.match(frame, "is_rank_badge_legend") or vision.match(frame, "is_rank_badge_hero"):
        print(f"keep {title} and the finished quests above it for an EVENT day")
        close_dialog()
        return None
    print(f"claim {title}")
    return claim_open(dialog)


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
    if rows:
        scores = {title_body(row["title"]): SequenceMatcher(None, title_body(title), title_body(row["title"])).ratio()
                  for row in quest_table()}
        # two series can share goal and number (捕魚: 垂釣者!2, 姜太公!2): the title body picks one
        rows.sort(key=lambda row: scores[title_body(row["title"])], reverse=True)
        title_score = scores[title_body(rows[0]["title"])]
        # "in", not equality: OCR adds stray characters around the name (上貝拉, 使用女神貝拉%)
        names_read = all(name in title and name in goal for name in LOOKALIKE_NAMES if name in best)
        if names_read and title_score == max(scores.values()) and title_score >= TITLE_MIN_RATIO:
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


def is_row_finished(y):
    """True if the list row centred at y has the darker background of a finished quest."""
    return vision.hit(vision.grab(), vision.points()["is_rank_first_done"] | {"y": y})


def walk_rank_rows(skip_finished=False):
    """In the open rank tab, sort to default order and yield the click y of every row, top to bottom; the caller opens and closes the panel."""
    sort_list(reverse=False)  # finished quests on top: is_quest_done and claim_first_common stop at the first unfinished one
    next_y = ROW_Y[0]  # centre of the first row not yet yielded
    while True:
        while next_y <= LAST_ROW_Y:
            if not (skip_finished and is_row_finished(next_y)):
                yield next_y
            next_y += ROW_PITCH
        shift = scroll_list()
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
