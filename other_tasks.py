import pyautogui
import random
import time
import keyboard
from utils import point_color_match, click_screen, click_screen_coord, click_screen_coor_old


def choose_fruit():
    # fruit_coords = [
    # {"x": 2240, "y": 211, "comment": "體力果實"},
    # {"x": 2450, "y": 211, "comment": "攻擊果實"},
    # {"x": 2240, "y": 287, "comment": "物防果實"},
    # {"x": 2450, "y": 287, "comment": "魔防果實"},
    # {"x": 2240, "y": 357, "comment": "暴擊果實"},
    # {"x": 2450, "y": 357, "comment": "暴傷果實"},
    # {"x": 2240, "y": 420, "comment": "命中果實"},
    # {"x": 2450, "y": 420, "comment": "迴避果實"}
    # ]
    idx = random.randint(0, 7)
    fruit = "orchard_fruit" + str(idx)
    click_screen(fruit)
    # pyautogui.click(coord["x"], coord["y"])


def detected_question():
    if not point_color_match("is_questioning1"):
        return False
    if not point_color_match("is_questioning2"):
        return False
    if not point_color_match("is_questioning3"):
        return False
    if not point_color_match("is_questioning4"):
        return False
    if not point_color_match("is_questioning_again"):
        return False
    print("隨機問答!!")
    return True


def detected_pause():
    if not point_color_match("is_pause0"):
        return False
    if not point_color_match("is_pause1"):
        return False
    if not point_color_match("is_pause2"):
        return False
    if not point_color_match("is_pause3"):
        return False
    print("暫停")
    return True


def click_until_weapon_modification_seccess():
    while not point_color_match("is_weapon_modification_seccess"):
        if keyboard.is_pressed("esc"): 
            print("偵測到中斷指令，退出點擊循環！")
            break
        r_s = random.uniform(-0.1, 0.1)
        click_screen("weapon_modification_newWeapon")
        time.sleep(0.3+r_s)
    time.sleep(1.0)
    click_screen("weapon_modification_newWeapon")
    time.sleep(1.0)
    click_screen("weapon_modification_ok")


def bingo(delay):
    GRID_TOP_LEFT = (2204, 170) 
    GRID_BOTTOM_RIGHT = (2481, 450)
    x1, y1 = GRID_TOP_LEFT
    x2, y2 = GRID_BOTTOM_RIGHT
    step_x = (x2 - x1) / 4.0
    step_y = (y2 - y1) / 4.0

    # ==================================================================
    # 階段一: 點擊所有非對角線的格子 (共 20 個)
    # ==================================================================
    print("--- 階段一：開始點擊所有非對角線格子 ---")
    off_diagonal_targets = []
    for i in range(5):  # i 代表行 (row)
        for j in range(5):  # j 代表列 (column)
            if i == j: continue  # 跳過對角線
            px = x1 + j * step_x
            py = y1 + i * step_y
            off_diagonal_targets.append([int(px), int(py)])
    
    for i, pos in enumerate(off_diagonal_targets):
        # print(f"點擊非對角線格 {i+1}/{len(off_diagonal_targets)}...")
        click_screen_coord(pos[0], pos[1])
        time.sleep(delay + random.uniform(-0.1, 0.1))

    # ==================================================================
    # 階段二: 等待使用者輸入大獎所在的行號
    # ==================================================================
    prize_index = 0
    while True:
        try:
            raw_input = input("\n請輸入大獎所在的行號 (0-4): ")
            prize_index = int(raw_input)
            if 0 <= prize_index <= 4:
                break
            else:
                print("輸入錯誤，請輸入 0 到 4 之間的數字。")
        except ValueError:
            print("輸入無效，請確保您輸入的是一個數字。")

    # ==================================================================
    # 階段三: 點擊對角線上除了大獎以外的 4 個格子
    # ==================================================================
    print(f"\n--- 階段三：了解，大獎在 {prize_index}。現在開始點擊其餘對角線格子 ---")
    for i in range(5):
        if prize_index == i: continue # 跳過大獎格
        
        # 這裡的邏輯是正確的，因為我們就是要點擊 (i, i) 的對角線格
        px = x1 + i * step_x
        py = y1 + i * step_y
        # print(f"點擊對角線格 ({i},{i})...")
        click_screen_coord(int(px), int(py))
        time.sleep(delay + random.uniform(-0.1, 0.1))


    # ==================================================================
    # 階段四: 點擊最後一個格子獲得大獎
    # ==================================================================
    px = x1 + prize_index * step_x
    py = y1 + prize_index * step_y
    click_screen_coord(int(px), int(py))
    

def auto_click(num):
    for _ in range(num):
        click_screen("battle_block0")
        # click_screen_coor_old(int(1475), int(543))
        time.sleep(0.23 + random.uniform(-0.05, 0.05))


def get_revive_ring(num, delay_check_ring):
    retry = True
    delay = 0.5
    for _ in range(num):
        if point_color_match("is_ring_first_block_blue"):
            click_screen("RingOption3_Convert")
            time.sleep(delay + random.uniform(-0.05, 0.05))

        while retry == True:
            while not point_color_match("is_ring_option_retry_green"):
                click_screen("RingOption_Convert_ok")
                time.sleep(delay + random.uniform(-0.05, 0.05))

                if (point_color_match("is_ring_option_retry_finish") and 
                not point_color_match("is_ring_option_retry_green")):
                    retry = False
                    break
            
            # time.sleep(delay_check_ring + random.uniform(-0.05, 0.05))
            input()
            click_screen("RingOption_Convert_Retry")
            time.sleep(delay + random.uniform(-0.05, 0.05))

        click_screen("RingOption_Convert_Retry_End")
        time.sleep(delay + random.uniform(-0.05, 0.05))
        retry = True

        if point_color_match("is_ring_initailize_blue"):
            click_screen("RingOption_Convert_Initailze")
            time.sleep(delay + random.uniform(-0.05, 0.05))
            while not point_color_match("is_ring_initailize_ok_blue"):
                click_screen("RingOption_Convert_ok")
                time.sleep(delay + random.uniform(-0.05, 0.05))
            click_screen("RingOption_Convert_Initailze_ok")
            time.sleep(delay + random.uniform(-0.05, 0.05))


if __name__ == "__main__":
    
    # click_until_weapon_modification_seccess()

    # bingo(1.5)

    # auto_click(1000)

    # print(detected_question())

    get_revive_ring(100, 2)