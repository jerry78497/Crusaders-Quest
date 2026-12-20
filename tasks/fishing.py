import time

import numpy as np

from core import input as inp
from core import vision
from tasks.misc import detected_pause

# Rod hold point converted from old screen coords (2786,446) and drag end (2618,446)
ROD_POS = (799, 415)
ROD_DRAG_END = (644, 415)
TENSION_ROW = 126
TENSION_X = (316, 728)  # bar interior: blue starts at 316, green 520~685, red ends at 727
TENSION_LIT = 200  # filled part is bright (max channel ~240+), unfilled part is dim (~120)
TENSION_TARGET = 640  # tension settles ~35 px under this, i.e. around the green zone's middle (602)
TENSION_LEAD = 0.15  # s from a frame to the game reacting to our input (grab + Vysor lag)
VELOCITY_WINDOW = 0.1  # s; consecutive grabs often show the same game frame, so diff over a longer span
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
    inp.drag(ROD_POS[0], ROD_POS[1], ROD_DRAG_END[0], ROD_DRAG_END[1], 0.5)
    inp.wait(1.5)


def read_tension(frame):
    """Return the x of the TENSION bar's rightmost lit pixel, or TENSION_X[0] when the whole bar is dimmed."""
    row = frame[TENSION_ROW, TENSION_X[0]:TENSION_X[1]]
    lit = np.nonzero(row.max(axis=1) > TENSION_LIT)[0]
    return TENSION_X[0] + int(lit[-1]) if len(lit) else TENSION_X[0]


def pull_the_fish():
    print("開始拉魚")
    last_seen = time.time()
    holding = False
    last_level, last_t, velocity = None, None, 0.0
    while time.time() - last_seen < QTE_GRACE:
        if detected_pause(): return
        frame = vision.grab()
        now = time.time()

        if vision.match(frame, "is_fishing_QTE"):
            # todo: no block solver yet, so let the QTE time out → solve it (005 next round)
            print("點方塊 QTE（未實作，等它結束）", end='\r')
            last_seen = now
            if holding:
                inp.release(*ROD_POS)
                holding = False
            continue
        if not vision.match(frame, "is_fishing_tightness_bar"):
            continue
        last_seen = now

        if vision.match(frame, "is_need_pull_rod2left"):
            print("往左拉 QTE")
            pull_rod2left()
            holding, last_t = False, None  # the drag ends with a release
            continue

        # hold while tension, projected to when the input lands, is under the target
        level = read_tension(frame)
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


def fish_from_town(count):
    """Enter the last chosen fishing spot from town, catch count fish, then leave back to town."""
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_fishing")
    vision.wait_ready("is_fishing_map")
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
