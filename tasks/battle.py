import random
import time

import keyboard

from core import input as inp
from core import vision
from tasks import battle_view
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


CLICK_SETTLE = 0.3  # 0.1~0.3 s after a click the clicked block is a glowing orb that still reads as a block
UNKNOWN_WAIT = 1.0  # unreadable (glowing) blocks count as not-leader after this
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


def goddess_used():
    """After a goddess tap: True once TOUCH goes off (the tap worked), False if it stays on (the tap was dropped)."""
    deadline = time.monotonic() + GODDESS_USED_TIMEOUT
    while time.monotonic() < deadline:
        if not battle_view.read_gauges(vision.grab())[0]:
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
        blocks = (battle_view.read_blocks(frame, battle_view.BLOCK0_RIGHT + block_dx) + "...")[:3]
        target_block = battle_view.pick_target(blocks, leader)
        if target_block is None:
            if time.monotonic() < unknown_deadline:
                inp.wait(0.1)
                continue
            # waited long enough: unreadable blocks count as not-leader
            target_block = next(k for k, c in enumerate(blocks) if c != leader)
        goddess_ready, lord_ready = battle_view.read_gauges(frame)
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
        blocks = (battle_view.read_blocks(frame, battle_view.BLOCK0_RIGHT + block_dx) + "...")[:3]
        target_block = battle_view.pick_target(blocks[:2], leader)
        if target_block is None:
            if time.monotonic() < unknown_deadline:
                inp.wait(0.1)
                continue
            target_block = next(k for k, c in enumerate(blocks[:2]) if c != leader)
        goddess_ready, lord_ready = battle_view.read_gauges(frame)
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



