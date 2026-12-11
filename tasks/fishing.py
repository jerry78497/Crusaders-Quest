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
        time.sleep(0.8)


def detect_cast_rod():
    while not vision.find_template(vision.grab(), "cast_rod"):
        time.sleep(0.1)
    print("下鉤")
    inp.click("fishing_rod")


def detect_exclamation_mark():
    while not vision.see("is_exclamation_mark"):
        time.sleep(0.1)
    print("起鉤")
    inp.click("fishing_rod")
    time.sleep(1.5)


def pull_rod2left():
    inp.drag(ROD_POS[0], ROD_POS[1], ROD_DRAG_END[0], ROD_DRAG_END[1], 0.5)
    time.sleep(1.5)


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
            time.sleep(0.1+time_error)

        if needed_pull_rod2left:
            pull_rod2left()

        if fishing_QTE:
            for _ in range(5):
                inp.click("fishing_rod")
                time.sleep(0.1)

    time.sleep(3.0)


def get_fish():
    if vision.see("is_get_fish"):
        print("釣魚結算")
        inp.click("fishing_rod")
    time.sleep(2.0)


def fishing(fishing_times):
    for _ in range(fishing_times):
        start_fishing()

        while detected_question():
            time.sleep(3.0)

        detect_cast_rod()

        detect_exclamation_mark()

        pull_the_fish()

        get_fish()

        if detected_pause(): return
