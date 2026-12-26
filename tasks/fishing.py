import math
import time

import numpy as np

from core import input as inp
from core import vision
from tasks.misc import detected_pause

ROD_POS = (inp.coords()["fishing_rod"]["x"], inp.coords()["fishing_rod"]["y"])
ROD_DRAG_END = (634, ROD_POS[1])  # keeps the 155 px leftward swipe the rare-fish QTE was tuned with
TENSION_ROW = 126
TENSION_X = (316, 727)  # bar interior: blue starts at 316, green 520~685, red ends at 726; 727 is the grey tip (153)
TENSION_LIT = 150  # filled part is bright (max channel ~240+), unfilled part dim (<= 125); low so a sliver of light blue counts
TENSION_TARGET = 640  # tension settles ~35 px under this, i.e. around the green zone's middle (602)
TENSION_LEAD = 0.15  # s from a frame to the game reacting to our input (grab + Vysor lag)
VELOCITY_WINDOW = 0.1  # s; consecutive grabs often show the same game frame, so diff over a longer span
PULL_LEFT_DRAG = 0.25  # s per swipe; a single 0.5 s drag never passed the QTE, repeated quick flicks do
PENALTY_TAP_HOLD = 0.2  # s each tap stays down; long enough for the bar to light while we look
PENALTY_TAP_GAP = 0.1  # s between taps; a human mashes a few times a second
FREEZE_JITTER = 2  # px; a frozen bar reads the same level every frame
QTE_FROZEN = -1  # freeze_level placeholder: QTE seen, frozen level not read yet
COINS_PRICE = 3000  # 釣魚金幣 for one 22,500 金幣 in the fishing shop, 50 a day (user)
QTE_GRACE = 2.0  # s; the fade into the block QTE misses both the bar and is_fishing_QTE for 1~2 frames


def start_fishing():
    if vision.see("is_waiting_fishing"):
        print("開始釣魚")
        inp.click("fishing_rod")
        inp.wait(0.8)


def detect_cast_rod():
    last_tap = time.time()
    while not vision.find_template(frame := vision.grab(), "cast_rod"):
        if vision.match(frame, *vision.QUIZ_POINTS):  # the quiz can pop up after 開始釣魚 and hides the cast gauge
            vision.alert_quiz()
            last_tap = time.time()
        # the first tap after entering the spot can be ignored, leaving the rod idle
        if time.time() - last_tap > inp.RETRY_AFTER and vision.see("is_waiting_fishing"):
            print("開始釣魚（重點）")
            inp.click("fishing_rod")
            last_tap = time.time()
        inp.wait(0.1)
    print("下鉤")
    inp.click("fishing_rod")


def detect_exclamation_mark():
    while not vision.see("is_exclamation_mark"):
        inp.wait(0.1)
    print("起鉤")
    inp.click("fishing_rod")
    inp.wait(1.5)


def pull_rod2left():
    inp.drag(ROD_POS[0], ROD_POS[1], ROD_DRAG_END[0], ROD_DRAG_END[1], PULL_LEFT_DRAG)


def read_tension(frame):
    """Return the x of the TENSION bar's rightmost lit pixel, or None when the whole bar is dark (zero tension or failed-QTE penalty)."""
    row = frame[TENSION_ROW, TENSION_X[0]:TENSION_X[1]]
    lit = np.nonzero(row.max(axis=1) > TENSION_LIT)[0]
    return TENSION_X[0] + int(lit[-1]) if len(lit) else None


def penalty_tap():
    """Tap the reel once, looking while it is down; return True, still holding, if the TENSION bar lit up."""
    # look while pressed: the bar lights only during a tap, and a re-press right after a release was swallowed
    inp.press(*ROD_POS)
    inp.wait(PENALTY_TAP_HOLD)
    if read_tension(vision.grab()) is not None:
        return True
    inp.release(*ROD_POS)
    inp.wait(PENALTY_TAP_GAP)
    return False


def pull_the_fish():
    print("開始拉魚")
    last_seen = time.time()
    holding = False
    last_level, last_t, velocity = None, None, 0.0
    after_qte = False  # a dark bar after a QTE is the failure penalty, not zero tension
    freeze_level = None  # after a QTE: level the bar froze at, until it moves again
    while time.time() - last_seen < QTE_GRACE:
        if detected_pause(): return
        frame = vision.grab()
        now = time.time()

        if vision.match(frame, "is_fishing_QTE"):
            # todo: no block solver yet, so let the QTE time out → read targets and blocks, then tap a solution (BACKLOG)
            print("點方塊 QTE（未實作，等它結束）", end='\r')
            last_seen, after_qte, freeze_level = now, True, QTE_FROZEN
            if holding:
                inp.release(*ROD_POS)
                holding = False
            continue
        if not vision.match(frame, "is_fishing_tightness_bar"):
            continue
        last_seen = now

        if vision.match(frame, "is_need_pull_rod2left"):
            # swipe again on every loop the arrow still shows
            print("往左拉 QTE")
            if holding:
                inp.release(*ROD_POS)  # a swipe must start as a fresh touch
            pull_rod2left()
            holding, last_t = False, None  # the drag ends with a release
            last_seen = time.time()  # the swipe takes time the grace must not count
            after_qte, freeze_level = True, QTE_FROZEN
            continue

        # a passed QTE resumes tension where it was, so keep pulling; a failed one darkens the whole bar
        level = read_tension(frame)
        if after_qte and level is None:
            # a touch held through the penalty is ignored (bar stayed dark 9 s, fish escaped); fresh taps wake the reel
            if freeze_level is not None:
                print(f"QTE 失敗變暗，連點 {time.strftime('%H:%M:%S')}")
                freeze_level = None
            if holding:
                inp.release(*ROD_POS)
            holding = penalty_tap()
            if not holding:
                continue
            print(f"張力條亮了，改回持續拉 {time.strftime('%H:%M:%S')}")
            after_qte, last_t = False, None
            continue
        if freeze_level is not None and level is not None:
            # the bar stays frozen ~1.5 s after a QTE, and a touch made or held while frozen is ignored once it moves
            # (tension fell at release speed to zero); so stay off until it moves, then press afresh
            if freeze_level == QTE_FROZEN:
                freeze_level = level
            if abs(level - freeze_level) <= FREEZE_JITTER:
                if holding:
                    inp.release(*ROD_POS)
                    holding = False
                continue
            print(f"張力條恢復移動，重新按住 {time.strftime('%H:%M:%S')}")
            freeze_level, last_t = None, None

        # hold while tension, projected to when the input lands, is under the target; a dark bar is zero tension
        level = TENSION_X[0] if level is None else level
        if last_t is None or now - last_t >= VELOCITY_WINDOW:
            velocity = (level - last_level) / (now - last_t) if last_t else 0.0
            last_level, last_t = level, now
        want_hold = level + velocity * TENSION_LEAD < TENSION_TARGET
        if want_hold != holding:
            (inp.press if want_hold else inp.release)(*ROD_POS)
            holding = want_hold

    inp.release(*ROD_POS)  # the loop may end while still holding the rod; a held touch swallows the result's 繼續 tap
    inp.wait(3.0)


def get_fish():
    # wait instead of one look: a single miss left the loop waiting for cast_rod forever; an escaped fish goes straight back to waiting
    if vision.wait_any("is_get_fish", "is_waiting_fishing") == "is_get_fish":
        print("釣魚結算")
        inp.click_until("fishing_rod", "is_waiting_fishing")
    inp.wait(2.0)


def fishing(fishing_times):
    for _ in range(fishing_times):
        start_fishing()

        detect_cast_rod()

        detect_exclamation_mark()

        pull_the_fish()

        get_fish()

        if detected_pause(): return


def goto_fishing_map():
    """Town -> fishing map."""
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_fishing")
    vision.wait_ready("is_fishing_map")


def spend_fishing_coins(amount):
    """From town, buy 金幣 in the fishing shop until at least amount 釣魚金幣 is spent, then go back to town."""
    count = math.ceil(amount / COINS_PRICE)
    want_cost = str(count * COINS_PRICE)
    goto_fishing_map()
    inp.click("fishing_shop")
    vision.wait_ready("is_fishing_shop")
    inp.click("fishing_shop_coins")
    vision.wait_ready("is_fishing_buy_dialog")
    inp.set_count("fishing_buy", count)
    # paying cannot be undone and has no confirm box: check the item and the cost first
    frame = vision.grab()
    name = vision.read_text(frame, "fishing_buy_name")
    cost = vision.read_pixel_number(frame, "fishing_buy_cost")
    if "金幣" not in name or cost != want_cost:
        raise RuntimeError(f"要買金幣、花 {want_cost} 釣魚金幣，畫面是 {name!r}、{cost!r}")
    print(f"購買 {name}，花 {cost} 釣魚金幣")
    inp.click("fishing_buy_pay")  # no retry: a second tap could pay twice
    vision.wait_ready("is_fishing_shop")  # too few 釣魚金幣 never gets back here and times out
    inp.click("fishing_shop_close")
    vision.wait_ready("is_fishing_map")
    inp.click("fishing_map_close")
    vision.wait_ready("is_adventure_portal")
    inp.click("hometown")
    vision.wait_ready("is_town")


def fish_from_town(count):
    """Enter the last chosen fishing spot from town, catch count fish, then leave back to town."""
    goto_fishing_map()
    inp.click("fishing_enter")
    vision.wait_ready("is_waiting_fishing", "is_fishing_spot")
    inp.wait(vision.MIN_CLICK_GAP)  # the spot ignores 開始釣魚 until its UI settles, a moment after it draws
    fishing(count)
    vision.wait_ready("is_waiting_fishing", "is_fishing_spot")
    inp.click("fishing_pause")
    # no wait_ready on the pause menu: its green 設定 button reads as the loading spinner
    inp.click_until("fishing_leave", "is_fishing_leave_confirm")
    # no retry: town takes > RETRY_AFTER to load, so a retry would tap the town
    inp.click("fishing_leave_confirm")
    vision.wait_ready("is_quest_home")  # leaving the spot goes straight back to town
