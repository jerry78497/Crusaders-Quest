import random
import time

import keyboard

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
    print("無法判斷隊長位")
    return "orange"


def check_battle_ready():
    time.sleep(3.0)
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
        time.sleep(1.0)
        count += 1


def auto_battle():
    delay = 1.0
    count, count_limit = 0, 60
    while (vision.see("is_battle_start") or
           vision.see("is_battle_warning")) and count < count_limit:
        time.sleep(delay)


def chain1_battle(delay):
    count, count_limit = 0, 200
    while (vision.see("is_battle_start") or
        #    vision.see("is_battle_warning")) and count < count_limit:
           vision.see("is_battle_warning")):
        time_error = random.uniform(-0.09, 0.09)
        count += 1
        inp.click("battle_goddess")
        time.sleep(abs(0.1+time_error))

        # if vision.see("is_lord_ready"):
        inp.click("battle_lord")
        time.sleep(abs(0.1+time_error))

        inp.click("battle_block0")
        time.sleep(delay+time_error)
    print("單消戰鬥結束")


def chain3_battle(leader_color, delay):
    count, count_limit = 0, 60
    target_block = 0

    while (vision.see("is_battle_start") or
           vision.see("is_battle_warning")) and count < count_limit:
        time_error = random.uniform(-0.3, 0.3)
        count += 1
        cond0 = vision.see("is_goddess_ready")
        cond1 = vision.see("is_soul_fortress_goddess_ready")
        if cond0 or cond1:
            inp.click("battle_goddess")

        if vision.see("is_lord_ready"):
            inp.click("battle_lord")

        name = "is_block" + str(target_block) + "_" + leader_color
        print(name)
        while vision.see(name) and target_block < 2:
            target_block += 1
            name = "is_block" + str(target_block) + "_" + leader_color
            print(name)

        if vision.see(name) and target_block == 2:
            target_block = 0

        inp.click("battle_block" + str(target_block))
        time.sleep(delay+time_error)
    print("三消戰鬥結束")


def ran_shoot():
    count = 0
    while True:
        count += 1
        if vision.see("is_block0_orange"):
            inp.click("battle_block0")
            break
        if vision.see("is_block1_orange"):
            inp.click("battle_block1")
            break
        if vision.see("is_block2_orange"):
            inp.click("battle_block2")
            break
        if count > 150:
            break
        time.sleep(0.1)


def wait_until_battle_end():
    count = 0
    time.sleep(5.0)
    while True:
        count += 1
        time.sleep(1.0)
        print("等待結算結束: ", count, "秒", end='\r')
        # condition0 = vision.see("is_battle_statistics_btu_appear")
        condition1 = vision.see("is_gray_next_stage_btn")
        condition2 = vision.see("is_blue_next_stage_btn")
        # if not condition0: continue
        if condition1 or condition2 or count > 20:
            break
    time.sleep(2.0)

    if vision.see("is_delegated_battle_ok"):
        inp.click("delegated_battle_ok")


def goto_next_stage():
    if (vision.see("is_blue_next_stage_btn") or
        vision.see("is_red_next_stage_btn")):
        print("前往下一個地區")
        inp.click("battle_next_stage")
        time.sleep(5.0)
        return True
    elif (vision.see("is_gray_next_stage_btn") and
          vision.see("is_return_btu_appear")):
        print("已經是最後一關")
        inp.click("battle_return")
        time.sleep(10.0)
        return False
    else:
        print("沒有偵測到下一個地區")
        inp.click("battle_return")
        time.sleep(10.0)
        return False


def restart_battle():
    if (vision.see("is_blue_next_stage_btn") or
        vision.see("is_red_next_stage_btn")):
        print("前往下一個地區")
        inp.click("battle_next_stage")
        time.sleep(5.0)
        return True
    elif (vision.see("is_gray_next_stage_btn") and
          vision.see("is_return_btu_appear")):
        print("重新戰鬥")
        inp.click("battle_restart")
        time.sleep(1.0)
        return True
    else:
        print("沒有偵測到下一個地區")
        inp.click("battle_return")
        time.sleep(10.0)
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
        chain3_battle(leader_color, 0.5)
        wait_until_battle_end()
        if not goto_next_stage():
            break


def check_JJC_tickets():
    if vision.see("having_JJC_ticket"):
        inp.click("JJC_enter_fight")
        time.sleep(2.0)
        if detected_question():
            return False
        inp.click("JJC_enter_fight")
        time.sleep(2.0)
        return True


def wait_JJC_start():
    count = 0
    while not vision.see("is_JJC_start") and count < 20:
        print(count, "秒", end='\n')
        time.sleep(1.0)
        count += 1


def JJC_battle(delay):
    time.sleep(6.0)
    print("JJC_start")
    while True:
        time_error = random.uniform(-0.1, 0.1)
        if keyboard.is_pressed("esc"):
            print("偵測到中斷指令，退出點擊循環！")
            break

        if vision.see("is_JJC_return"):
            break

        inp.click("battle_goddess")
        time.sleep(0.1+time_error)

        inp.click("battle_block0")
        time.sleep(delay+time_error)


def wait_until_JJC_end():
    time.sleep(3.0)
    condition0 = vision.see("is_JJC_return")
    condition1 = vision.see("is_JJC_prepare_fight")
    condition2 = vision.see("is_JJC_no_ticket")
    if condition0 and condition1:
        inp.click("JJC_prepare_fight")
    elif condition2:
        inp.click("JJC_return")
    time.sleep(3.0)


def play_JJC():
    while True:
        if not check_JJC_tickets():
            break
        check_battle_ready()
        JJC_battle(0.2)
        wait_until_JJC_end()


def fast_click():
    count = 500
    for _ in range(count):
        if vision.see("is_block0_orange"):
            inp.click("battle_block0")
        if keyboard.is_pressed("esc"):
            print("偵測到中斷指令，退出點擊循環！")
            break


def play_MaximumAttack():
    while True:
        cond0 = vision.see("is_MaximumAttack_finished0")
        cond1 = vision.see("is_MaximumAttack_finished1")
        if cond0 and cond1:
            time.sleep(3.0)
            break
        inp.click("MaximumAttack_UseArmy")
        time.sleep(1.0)
    inp.click("MaximumAttack_Return")


def play_dungeon():
    leader_color = get_leader_color()
    check_battle_ready()
    while True:
        wait_until_battle_start()
        chain3_battle(leader_color, 0.5)
        wait_until_battle_end()
        if not restart_battle():
            break
