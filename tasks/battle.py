import functools
import random
import re
import time
from collections import Counter
from itertools import product

import cv2
import keyboard
import numpy as np

from core import input as inp
from core import vision
from tasks import inventory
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
    """Wait until the pause button shows on two reads in a row; raise (screen saved) after BATTLE_START_TIMEOUT."""
    deadline = time.monotonic() + BATTLE_START_TIMEOUT
    hits = 0
    while True:
        frame = vision.grab()
        hits = hits + 1 if vision.match(frame, "is_battle_start") else 0
        if hits == 2:  # a single read once passed on the stage title card
            return
        if not hits and time.monotonic() > deadline:
            path = inp.save_frame("battle_start_unknown", frame)
            raise RuntimeError(f"{BATTLE_START_TIMEOUT} 秒內沒看到戰鬥開始（右上暫停鈕），畫面存到 {path}")
        inp.wait(BATTLE_START_POLL)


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
        inp.wait(SKILL_TAP_GAP)

        # if vision.see("is_lord_ready"):
        inp.click("battle_lord")
        inp.wait(SKILL_TAP_GAP)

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
TOUCH_SHIFT = 2  # px the text may sit off the template
# share of the template's white letters and dark outline found; 476 frames: no TOUCH <= 0.28, TOUCH >= 0.40
TOUCH_MIN_SCORE = 0.35
SKILL_TAP_GAP = 0.1  # s after a goddess/lord tap before the next tap
AUTO_LAYOUT_DX = 28  # stages with an Auto button (古代訓練場) shift the block row right: block0 right edge 854
GODDESS_USED_TIMEOUT = 1.0  # a used goddess drops TOUCH within ~0.5 s; late game it refills ~0.5 s later
# s before retrying a goddess tap that did not take: back-to-back retaps (3-5 in a row) stalled the blocks,
# so the healers normal-attacked and killed the boss at 14/30
GODDESS_RETRY_GAP = 2.0
# the skill bar may still be sliding in; wait_until_battle_start also passed once 5 s early, on the stage title card
AUTO_SHOW_TIMEOUT = 20.0
BATTLE_START_TIMEOUT = 30.0  # the old 20 × 1 s loop went on silently when it ran out; keep margin over it
BATTLE_START_POLL = 0.5
AUTO_TOGGLE_TIMEOUT = 3.0  # Auto turns brown well within this after a tap
GODDESS_LIST_X = 240  # x of the drag that scrolls the 女神之屋 list (inside the left column; 288 is the gap between columns)
GODDESS_SCROLL = (270, 450)  # y of a 180 px drag; the list scrolls at most 165 px
GODDESS_SCROLL_HOLD = 0.4  # hold before release so the list stops where the finger stops
GODDESS_SCROLL_SETTLE = 1.5  # after 0.5 s the list was still sliding (2026-12-22)
GODDESS_TOP_SLOTS = 4  # slots 1-4 show when the 女神之屋 opens; 5-8 need the list scrolled to the bottom


def touch_masks(bgr):
    """(white letter, dark outline) pixel masks of a TOUCH band."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    return (hsv[..., 1] < 70) & (hsv[..., 2] > 200), hsv[..., 2] < 60


@functools.cache
def touch_template():
    """Masks of the TOUCH!! text on the goddess gauge, and where it sits."""
    bgr, _, r = vision.template("goddess_touch")
    return touch_masks(bgr), (slice(r["y"], r["y"] + r["h"]), slice(r["x"], r["x"] + r["w"]))


def touch_shown(frame):
    """True if the goddess gauge shows TOUCH!!: only then a tap uses her (a full blue gauge in cooldown does not)."""
    (white_t, dark_t), band = touch_template()
    white, dark = touch_masks(frame[band])
    shifts = range(-TOUCH_SHIFT, TOUCH_SHIFT + 1)
    # both features: a full gauge has no dark outline, an empty one no white letters
    return max(min(np.roll(white, (dy, dx), (0, 1))[white_t].mean(), np.roll(dark, (dy, dx), (0, 1))[dark_t].mean())
               for dy in shifts for dx in shifts) >= TOUCH_MIN_SCORE


def read_gauges(frame):
    """(goddess ready, lord ready): TOUCH!! text on the goddess gauge, red end of the lord gauge."""
    lord = cv2.cvtColor(frame[LORD_GAUGE_END], cv2.COLOR_BGR2HSV)
    lord_red = (lord[..., 0] <= 12) & (lord[..., 1] > 150) & (lord[..., 2] > 150)
    return touch_shown(frame), lord_red.mean() > 0.5


def read_blocks(frame, block0_right=BLOCK0_RIGHT):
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
    blocks, right = [], block0_right - x0 + 1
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


def pick_target(blocks, leader):
    """Block index to click, or None when an unreadable '?' decides the answer."""
    # all three white = a freshly merged chain flashing; any block of it fires the whole chain
    if blocks == "???":
        return 0
    # try each '?' as leader and as non-leader; a leader trio (no target) fires from any block
    targets = {next((k for k, c in enumerate(combo) if c != leader), None)
               for combo in product(*[(leader, "x") if c == "?" else c for c in blocks])}
    targets.discard(None)
    if not targets:
        return 0
    return targets.pop() if len(targets) == 1 else None


def goddess_used():
    """After a goddess tap: True once TOUCH goes off (the tap worked), False if it stays on (the tap was dropped)."""
    deadline = time.monotonic() + GODDESS_USED_TIMEOUT
    while time.monotonic() < deadline:
        if not read_gauges(vision.grab())[0]:
            return True
        inp.wait(0.05)
    return False


def chain3_battle(leader_color, goddess_target=0, block_dx=0):
    """Chain-3 blocks until the battle ends; return goddess uses counted.

    goddess_target: hold the lord until the goddess has been used this many times (rank quest 使用女神); 0 = no hold."""
    leader = leader_color[0]
    unknown_deadline = 0
    goddess_count = 0
    goddess_retry_at = 0

    while True:
        frame = vision.grab()
        if not (vision.match(frame, "is_battle_start") or vision.match(frame, "is_battle_warning")):
            break
        blocks = (read_blocks(frame, BLOCK0_RIGHT + block_dx) + "...")[:3]
        target_block = pick_target(blocks, leader)
        if target_block is None:
            if time.monotonic() < unknown_deadline:
                inp.wait(0.1)
                continue
            # waited long enough: unreadable blocks count as not-leader
            target_block = next(k for k, c in enumerate(blocks) if c != leader)
        goddess_ready, lord_ready = read_gauges(frame)
        # a tap followed at once by another is dropped by Vysor; gap each one
        if goddess_ready and time.monotonic() >= goddess_retry_at:
            inp.click("battle_goddess")
            inp.wait(SKILL_TAP_GAP)
            if goddess_target:
                # count only taps that took: 3 of 13 taps were dropped in the 018 recording
                if goddess_used():
                    goddess_count += 1
                    print(f"女神 {goddess_count}/{goddess_target}")
                else:
                    goddess_retry_at = time.monotonic() + GODDESS_RETRY_GAP
                continue  # the poll takes up to 1 s: re-read the blocks before clicking one
        if lord_ready and goddess_count >= goddess_target:
            inp.click("battle_lord")
            inp.wait(SKILL_TAP_GAP)

        # an empty slot: wait for the next block instead of a click that may land on it as it slides in
        if blocks[target_block] == ".":
            inp.wait(0.1)
            continue
        print(f"blocks {blocks} -> block{target_block}")
        inp.click("battle_block" + str(target_block), block_dx)
        unknown_deadline = time.monotonic() + CLICK_SETTLE + UNKNOWN_WAIT
        inp.wait(CLICK_SETTLE + random.uniform(0, 0.1))
    print("三消戰鬥結束")
    return goddess_count


def chain2_battle(leader_color, target, block_dx=0):
    """Like chain3_battle with a 2-block window: hold one leader block, fire the leader pair; return pairs fired.

    target: hold the lord until this many leader pairs fired (rank quest 使用2連鎖方塊)."""
    leader = leader_color[0]
    unknown_deadline = 0
    fired = 0
    while True:
        frame = vision.grab()
        if not (vision.match(frame, "is_battle_start") or vision.match(frame, "is_battle_warning")):
            break
        blocks = (read_blocks(frame, BLOCK0_RIGHT + block_dx) + "...")[:3]
        target_block = pick_target(blocks[:2], leader)
        if target_block is None:
            if time.monotonic() < unknown_deadline:
                inp.wait(0.1)
                continue
            target_block = next(k for k, c in enumerate(blocks[:2]) if c != leader)
        goddess_ready, lord_ready = read_gauges(frame)
        if goddess_ready:
            inp.click("battle_goddess")
            inp.wait(SKILL_TAP_GAP)
        if lord_ready and fired >= target:
            inp.click("battle_lord")
            inp.wait(SKILL_TAP_GAP)
        if blocks[target_block] == ".":
            inp.wait(0.1)
            continue
        # a third leader block behind the pair makes it a 3-chain, which the quest does not count
        if blocks[:2] == leader * 2 and blocks[2] not in (leader, "?"):
            fired += 1
            print(f"blocks {blocks} -> 2連鎖 ({fired}/{target})")
        else:
            print(f"blocks {blocks} -> block{target_block}")
        inp.click("battle_block" + str(target_block), block_dx)
        unknown_deadline = time.monotonic() + CLICK_SETTLE + UNKNOWN_WAIT
        inp.wait(CLICK_SETTLE + random.uniform(0, 0.1))
    print("二消戰鬥結束")
    return fired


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

    # the 確認 point alone also hits STAGE CLEAR's 重新, which would start another battle
    if vision.match(vision.grab(), "is_delegate_result", "is_delegated_battle_ok"):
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
        vision.wait_ready("is_quest_home")
        return False
    else:
        print("沒有偵測到下一個地區")
        inp.click("battle_return")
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
    while True:
        # each stage fields a different team, so its leader slot changes too
        vision.wait_any("is_blue_ready_btn", "is_red_ready_btn")
        leader_color = get_leader_color()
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
        inp.wait(SKILL_TAP_GAP)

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
    vision.wait_ready("is_quest_home")


def set_auto(on):
    """Call once the battle starts: tap Auto if it is not already on/off as asked, and confirm it switched."""
    deadline = time.monotonic() + AUTO_SHOW_TIMEOUT
    last = None
    while True:
        frame = vision.grab()
        state = next((n for n in ("is_auto_off", "is_auto_on") if vision.match(frame, n)), None)
        # the skill bar may still be sliding in: trust a state only when two reads in a row agree
        if state and state == last:
            break
        last = state
        if time.monotonic() > deadline:
            path = inp.save_frame("auto_unknown", frame)
            raise RuntimeError(f"{AUTO_SHOW_TIMEOUT} 秒內看不到 Auto 開或關，畫面存到 {path}")
        inp.wait(0.2)
    wanted, label = ("is_auto_on", "開啟") if on else ("is_auto_off", "關閉")
    if state == wanted:
        print(f"Auto 已{label}")
        return
    inp.click("battle_auto")
    deadline = time.monotonic() + AUTO_TOGGLE_TIMEOUT
    while time.monotonic() < deadline:
        inp.wait(0.3)
        if vision.see(wanted):
            print(f"Auto 已{label}")
            return
    raise RuntimeError(f"點了 Auto 但 {AUTO_TOGGLE_TIMEOUT} 秒內沒有{label}")


def goto_ancient_training_4():
    """Home screen -> battle prepare of 古代訓練場-4 (path recorded in 018)."""
    inp.click_until("adventure", "is_adventure_portal")
    for name in ["adventure_dungeon", "dungeon_resource", "dungeon_ancient", "ancient_stage4"]:
        inp.click(name)
        inp.wait(2.0)
    inp.click("ancient_battle_prepare")
    inp.wait(2.0)


def change_team(tab, slot="first"):
    """Battle prepare screen: pick the first or second team of tab (tab 1: 女神, 全自動; tab 2: delegate team)."""
    inp.click("battle_prepare_team")
    vision.wait_ready("is_team_select")
    inp.click(f"team_tab{tab}")
    vision.wait_ready(f"is_team_tab{tab}_sel")
    # clicking the tab already open keeps its selected team, so click the slot too
    inp.click(f"team_{slot}_slot")
    vision.wait_ready(f"is_team_{slot}_sel")
    inp.click("team_confirm")
    vision.wait_ready("is_prepare_vs")  # 委託 is not on every prepare screen; the 隊伍 button turns purple after a change


def select_goddess(slot):
    """Battle prepare screen: invite the goddess at 女神之屋 slot 1-8 (fixed order, see rank_quest.GODDESS_SLOTS)."""
    inp.click("battle_prepare_goddess")
    inp.wait(2.0)

    # the list opens at the top; a 180 px drag always ends at the bottom (it scrolls at most 165 px)
    if slot > GODDESS_TOP_SLOTS:
        low, high = GODDESS_SCROLL
        inp.drag(GODDESS_LIST_X, high, GODDESS_LIST_X, low, 0.6, GODDESS_SCROLL_HOLD)
        inp.wait(GODDESS_SCROLL_SETTLE)

    inp.click(f"goddess_slot_{slot}")
    inp.wait(1.0)
    inp.click("goddess_invite")
    inp.wait(1.0)
    inp.click("goddess_house_close")
    inp.wait(2.0)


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


CHAPTER_LIST_X = 705
CHAPTER_LIST_SCROLLS = 4  # drags to reach the top of the chapter list from any chapter
DELEGATE_RUN_TIMEOUT = 180  # s allowed per delegated run; 皇宮 took ~32 s a run, 天界外圍 over 60 s


def goto_cheapest_chapter_stage():
    """冒險 (opened by the goal arrow) -> 使徒的復活 / 森林 / STAGE 01, the 1-meat stage, on its stage select."""
    vision.wait_ready("is_adventure_menu")
    inp.click("adventure_chapter")
    vision.wait_ready("is_chapter_list")
    for _ in range(CHAPTER_LIST_SCROLLS):  # the list opens at the last played chapter
        if vision.see("is_chapter_list_top"):
            break
        inp.drag(CHAPTER_LIST_X, 120, CHAPTER_LIST_X, 380, 0.4)
        inp.wait(vision.MIN_CLICK_GAP)  # let inertia stop before checking the top
    vision.wait_ready("is_chapter_list_top")
    inp.click("chapter_apostle")
    inp.wait(vision.MIN_CLICK_GAP)
    inp.click("chapter_select")
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    inp.click("chapter_forest_tab")  # the chapter opens on the last played tab
    vision.wait_ready("is_forest_tab_sel")  # STAGE 01 is preselected


def goto_judgment_stage3():
    """Home screen -> 挑戰 / 最後的審判 / STAGE 03 stage select (auto battle fires the lord about twice a run)."""
    # todo: 最後的審判 is the first EVENT card now → find it by name if the challenge list order changes
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_portal_adventure")
    vision.wait_ready("is_adventure_menu")
    inp.click("adventure_challenge")
    vision.wait_ready("is_challenge_list")
    inp.click("challenge_judgment")
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    inp.click("judgment_stage3")
    vision.wait_ready("is_judgment_stage3_sel")


def prepare_stage():
    """Stage select: press 準備; if an item is over its cap, sell fruits and press again."""
    inp.click("stage_prepare")
    # not is_battle_prepare: 委託戰鬥 greys out while the remembered team has an empty slot (a friend left after the last run)
    if vision.wait_any("is_prepare_vs", "is_item_full_popup") == "is_prepare_vs":
        return
    # todo: only fruit is handled → read the item name on the popup when another storage fills
    inp.click("item_full_goto")
    inventory.sell_fruits()
    vision.wait_ready("is_item_full_popup")  # the popup is still up after 成長 closes
    inp.click("item_full_ok")
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    inp.click("stage_prepare")
    vision.wait_ready("is_prepare_vs")


def delegate_battle(count, booster=False):
    """Stage select -> delegate `count` runs with the delegate team, 使用推助器 set to booster -> back to town."""
    prepare_stage()
    change_team(2)
    delegate_runs(count, booster)


def delegate_runs(count, booster=False, dialog="delegate"):
    """Battle prepare screen -> delegate `count` runs with the team set there, 使用推助器 set to booster -> back to town.

    dialog: "delegate" for stages, "delegate_training" for 古代訓練場 (its dialog sits elsewhere and has no booster)."""
    vision.wait_ready("is_battle_prepare")
    inp.click("delegate_battle")
    vision.wait_ready(f"is_{dialog}_dialog")
    for _ in range(count - 1):  # the dialog opens at 1 run
        inp.click(f"{dialog}_plus")
        inp.wait(vision.MIN_CLICK_GAP)
    # a dropped click or too little meat would set fewer runs without any error
    shown = vision.read_text(vision.grab(), f"{dialog}_count", "eng", vision.DIGITS_CONFIG)
    if shown != str(count):
        raise RuntimeError(f"委託次數要 {count}，畫面是 {shown!r}（肉不夠或點擊被吞）")
    if vision.see("is_booster_on") != booster:
        inp.click("delegate_booster")
        inp.wait(vision.MIN_CLICK_GAP)
    inp.click(f"{dialog}_start")
    # the 確認 point alone also hits the dialog's 開始 and STAGE CLEAR's 重新
    vision.wait_ready("is_delegate_result", "is_delegated_battle_ok", timeout=count * DELEGATE_RUN_TIMEOUT)
    inp.click("delegated_battle_ok")
    vision.wait_any("is_blue_next_stage_btn", "is_red_next_stage_btn", "is_gray_next_stage_btn")
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")
