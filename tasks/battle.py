import random
import re
import time
from collections import Counter

import cv2
import keyboard
import numpy as np

from core import input as inp
from core import vision
from tasks.misc import detected_question


def get_leader_color():
    if vision.see("is_orange_leader"):
        print("隊長為橘色位")
        return "orange"
    elif vision.see("is_blue_leader"):
        print("隊長為藍色位")
        return "blue"
    elif vision.see("is_green_leader"):
        print("隊長為綠色位")
        return "green"
    raise RuntimeError("無法判斷隊長位：is_orange_leader / is_blue_leader / is_green_leader 皆未命中")


def check_battle_ready():
    inp.wait(3.0)
    print("偵測戰鬥準備介面")
    if vision.see("is_blue_ready_btn"):
        inp.click("battle_start")
        print("偵測成功")
    elif vision.see("is_red_ready_btn"):
        inp.click("battle_start")
        print("偵測成功")
    else:
        print("不是戰鬥準備介面")


def wait_until_battle_start():
    count = 0
    while not vision.see("is_battle_start") and count < 20:
        print("等待戰鬥開始: ", count, "秒", end='\r')
        inp.wait(1.0)
        count += 1


def auto_battle():
    delay = 1.0
    count, count_limit = 0, 60
    while (vision.see("is_battle_start") or
           vision.see("is_battle_warning")) and count < count_limit:
        inp.wait(delay)


def chain1_battle(delay):
    count, count_limit = 0, 200
    while (vision.see("is_battle_start") or
        #    vision.see("is_battle_warning")) and count < count_limit:
           vision.see("is_battle_warning")):
        time_error = random.uniform(-0.09, 0.09)
        count += 1
        inp.click("battle_goddess")
        inp.wait(abs(0.1+time_error))

        # if vision.see("is_lord_ready"):
        inp.click("battle_lord")
        inp.wait(abs(0.1+time_error))

        inp.click("battle_block0")
        inp.wait(delay+time_error)
    print("單消戰鬥結束")


BORDER_BAND = (slice(406, 413), slice(130, 870))  # y, x: top border line of the whole block row
BORDER_HUES = {"orange": (5, 22), "green": (40, 85), "blue": (100, 130), "purple": (135, 170)}  # OpenCV hue 0~180
BLOCK_PITCH = 78.6  # px between block left edges
BLOCK0_RIGHT = 826  # block0 border right edge when settled
MIN_SEAM = 11  # blank columns between blocks are 13~15 px; gaps inside a border (icon overlap) are <= 10 px
BLOCK_WIDTH = 64
SQUARE_FILL = 0.85  # colored share of the top border: square >= 0.9, round special block's dashed ring 0.1~0.4
CORNER_DX, CORNER_ROW = 28, 410 - 406  # top corners of a block, x from its center and row inside BORDER_BAND
DARK_CORNER = 90  # V: a square border covers its corners (112~200), a round block shows the brown floor (50~58)
CLICK_SETTLE = 0.3  # 0.1~0.3 s after a click the clicked block is a glowing orb that still reads as a block
UNKNOWN_WAIT = 1.0  # unreadable (glowing) blocks count as not-leader after this
LORD_GAUGE_END = (slice(377, 383), slice(635, 659))  # y, x: right end of the lord gauge, yellow while charging, red when full
GODDESS_TOUCH = (slice(375, 393), slice(820, 831))  # y, x: "!!" of the TOUCH sign shown when the goddess gauge is full
SKILL_TAP_GAP = 0.1  # s after a goddess/lord tap before the next tap


def read_gauges(frame):
    """(goddess ready, lord ready) from the gauge colors."""
    lord = cv2.cvtColor(frame[LORD_GAUGE_END], cv2.COLOR_BGR2HSV)
    touch = cv2.cvtColor(frame[GODDESS_TOUCH], cv2.COLOR_BGR2HSV)
    lord_red = (lord[..., 0] <= 12) & (lord[..., 1] > 150) & (lord[..., 2] > 150)
    touch_blue = (touch[..., 0] >= 80) & (touch[..., 0] <= 125) & (touch[..., 1] > 100)
    return touch_blue.mean() > 0.2, lord_red.mean() > 0.5


def read_blocks(frame):
    """Border colors of block0, block1, ... (right to left); 's' = round special block, '?' = unreadable, '.' = empty."""
    hsv = cv2.cvtColor(frame[BORDER_BAND], cv2.COLOR_BGR2HSV).astype(int)
    score = hsv[..., 1] * hsv[..., 2] * (hsv[..., 2] >= 120)  # skip the dark saturated shadow under the border
    h, s, v = hsv[score.argmax(axis=0), np.arange(hsv.shape[1])].T
    corner_v = hsv[CORNER_ROW, :, 2]
    white = ((hsv[..., 1] < 60) & (hsv[..., 2] > 200)).any(axis=0)  # white dashes of round special blocks
    columns = [next((c[0] for c, (lo, hi) in BORDER_HUES.items() if lo <= hh <= hi), ".") if ss >= 90 and vv >= 120
               else "w" if ww else "." for hh, ss, vv, ww in zip(h, s, v, white)]
    line = "".join(columns)
    x0 = BORDER_BAND[1].start
    blocks, right = [], BLOCK0_RIGHT - x0 + 1
    for m in reversed(list(re.finditer(r"[^.]+(?:\.{1,%d}[^.]+)*" % (MIN_SEAM - 1), line))):
        a, b = m.span()
        n = round((b - a + 14) / BLOCK_PITCH)  # merged/glowing neighbours form one piece n blocks wide
        if n == 0 or b - a < 12:  # particles
            continue
        # a whole blank slot: empty if nothing is right of it, else a white-glowing or vanished block
        blocks += ["?" if blocks else "."] * round((right - b) / BLOCK_PITCH)
        right = a
        for k in reversed(range(n)):
            pa, pb = a + (b - a) * k // n, a + (b - a) * (k + 1) // n
            part = line[pa:pb].replace(".", "").replace("w", "")
            if len(part) >= SQUARE_FILL * BLOCK_WIDTH:
                blocks.append(Counter(part).most_common(1)[0][0])
                continue
            # dashed or glowing border: round special block if both top corners show the floor
            cx = (pa + pb) // 2
            corners = [corner_v[x] for x in (cx - CORNER_DX, cx + CORNER_DX) if 0 <= x < len(corner_v)]
            blocks.append("s" if max(corners) < DARK_CORNER else "?")
    return "".join(blocks)


def chain3_battle(leader_color):
    leader = leader_color[0]
    unknown_deadline = 0

    while True:
        frame = vision.grab()
        if not (vision.match(frame, "is_battle_start") or vision.match(frame, "is_battle_warning")):
            break
        blocks = (read_blocks(frame) + "...")[:3]
        if "?" in blocks and time.monotonic() < unknown_deadline:
            inp.wait(0.1)
            continue
        goddess_ready, lord_ready = read_gauges(frame)
        # a tap followed at once by another is dropped by Vysor; gap each one
        if goddess_ready:
            inp.click("battle_goddess")
            inp.wait(SKILL_TAP_GAP)
        if lord_ready:
            inp.click("battle_lord")
            inp.wait(SKILL_TAP_GAP)

        # first non-leader block; three leader blocks in a row fire the chain from block0
        target_block = next((k for k, c in enumerate(blocks) if c != leader), 0)

        # an empty slot: wait for the next block instead of a click that may land on it as it slides in
        if blocks[target_block] == ".":
            inp.wait(0.1)
            continue
        print(f"blocks {blocks} -> block{target_block}")
        inp.click("battle_block" + str(target_block))
        unknown_deadline = time.monotonic() + CLICK_SETTLE + UNKNOWN_WAIT
        inp.wait(CLICK_SETTLE + random.uniform(0, 0.1))
    print("三消戰鬥結束")


def wait_until_battle_end():
    count = 0
    inp.wait(5.0)
    while True:
        count += 1
        inp.wait(1.0)
        print("等待結算結束: ", count, "秒", end='\r')
        # condition0 = vision.see("is_battle_statistics_btu_appear")
        condition1 = vision.see("is_gray_next_stage_btn")
        condition2 = vision.see("is_blue_next_stage_btn")
        # if not condition0: continue
        if condition1 or condition2 or count > 20:
            break
    inp.wait(2.0)

    if vision.see("is_delegated_battle_ok"):
        inp.click("delegated_battle_ok")


def goto_next_stage():
    if (vision.see("is_blue_next_stage_btn") or
        vision.see("is_red_next_stage_btn")):
        print("前往下一個地區")
        inp.click("battle_next_stage")
        inp.wait(5.0)
        return True
    elif (vision.see("is_gray_next_stage_btn") and
          vision.see("is_return_btu_appear")):
        print("已經是最後一關")
        inp.click("battle_return")
        inp.wait(10.0)
        return False
    else:
        print("沒有偵測到下一個地區")
        inp.click("battle_return")
        inp.wait(10.0)
        return False


def restart_battle():
    if (vision.see("is_blue_next_stage_btn") or
        vision.see("is_red_next_stage_btn")):
        print("前往下一個地區")
        inp.click("battle_next_stage")
        inp.wait(5.0)
        return True
    elif (vision.see("is_gray_next_stage_btn") and
          vision.see("is_return_btu_appear")):
        print("重新戰鬥")
        inp.click("battle_restart")
        inp.wait(1.0)
        return True
    else:
        print("沒有偵測到下一個地區")
        inp.click("battle_return")
        inp.wait(10.0)
        return False


def play_soul_fortress():
    while True:
        check_battle_ready()
        wait_until_battle_start()
        chain1_battle(0.3)
        wait_until_battle_end()
        if not goto_next_stage():
            break


def play_primal_flames():
    leader_color = get_leader_color()
    while True:
        check_battle_ready()
        wait_until_battle_start()
        chain3_battle(leader_color)
        wait_until_battle_end()
        if not goto_next_stage():
            break


def check_JJC_tickets():
    if vision.see("having_JJC_ticket"):
        inp.click("JJC_enter_fight")
        inp.wait(2.0)
        if detected_question():
            return False
        inp.click("JJC_enter_fight")
        inp.wait(2.0)
        return True


def wait_JJC_start():
    # poll fast: blocks appear with the stop button and must be clicked right away
    count = 0
    while not vision.see("is_JJC_stop_btn") and count < 300:
        print("等待JJC開戰:", count // 10, "秒", end='\r')
        inp.wait(0.1)
        count += 1


def JJC_battle(delay):
    wait_JJC_start()
    print("JJC_start")
    while True:
        time_error = random.uniform(-0.1, 0.1)
        if keyboard.is_pressed("esc"):
            print("偵測到中斷指令，退出點擊循環！")
            break

        # need both: is_JJC_return sits on the block row border (a green block may hit it), and a notification can hide the stop button
        frame = vision.grab()
        if vision.match(frame, "is_JJC_return") and not vision.match(frame, "is_JJC_stop_btn"):
            break

        inp.click("battle_goddess")
        inp.wait(0.1+time_error)

        inp.click("battle_block0")
        inp.wait(delay+time_error)


def wait_until_JJC_end():
    inp.wait(3.0)
    condition0 = vision.see("is_JJC_return")
    condition1 = vision.see("is_JJC_prepare_fight")
    condition2 = vision.see("is_JJC_no_ticket")
    if condition0 and condition1:
        inp.click("JJC_prepare_fight")
    elif condition2:
        inp.click("JJC_return")
    inp.wait(3.0)


def play_JJC():
    while True:
        if not check_JJC_tickets():
            break
        check_battle_ready()
        JJC_battle(0.2)
        wait_until_JJC_end()


def play_MaximumAttack():
    while True:
        cond0 = vision.see("is_MaximumAttack_finished0")
        cond1 = vision.see("is_MaximumAttack_finished1")
        if cond0 and cond1:
            inp.wait(3.0)
            break
        inp.click("MaximumAttack_UseArmy")
        inp.wait(1.0)
    inp.click("MaximumAttack_Return")


def play_dungeon(times):
    """Replay the current dungeon `times` runs; stop on the result screen of the last run."""
    leader_color = get_leader_color()
    check_battle_ready()
    for run in range(1, times + 1):
        wait_until_battle_start()
        chain3_battle(leader_color)
        wait_until_battle_end()
        if run == times or not restart_battle():
            break
