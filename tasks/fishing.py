import random
import time

from core import input as inp
from core import vision
from tasks.misc import detected_pause, detected_question

# Rod hold point converted from old screen coords (2786,446) and drag end (2618,446)
ROD_POS = (799, 415)
ROD_DRAG_END = (644, 415)


def start_fishing():
    if vision.see("is_waiting_fishing"):
        print("開始釣魚")
        inp.click("fishing_rod")
        inp.wait(0.8)


def detect_cast_rod():
    last_tap = time.time()
    while not vision.find_template(vision.grab(), "cast_rod"):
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


def pull_the_fish():
    print("開始拉魚")
    while True:
        fishing = vision.see("is_fishing_tightness_bar")
        needed_pulling = vision.see("is_rod_needed_pull")
        needed_pull_rod2left = vision.see("is_need_pull_rod2left")
        fishing_QTE = vision.see("is_fishing_QTE")

        if not fishing and not fishing_QTE: break
        if detected_pause(): return

        if needed_pulling:
            print("mouseDown", end='\r')
            inp.press(*ROD_POS)
        else:
            time_error = random.uniform(-0.02, 0.02)
            print("mouseUp  ", end='\r')
            inp.release(*ROD_POS)
            inp.wait(0.1+time_error)

        if needed_pull_rod2left:
            pull_rod2left()

        if fishing_QTE:
            for _ in range(5):
                inp.click("fishing_rod")
                inp.wait(0.1)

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

        while detected_question():
            inp.wait(3.0)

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
