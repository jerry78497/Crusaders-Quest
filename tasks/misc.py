import random

from core import input as inp
from core import vision

LIFE_WATER_PER_FRUIT = 10  # one 成功的果實 takes 10 生命淨水
ALCHEMY_SCROLL_TRIES = 8  # the fruit list bottoms out after ~3 drags
ALCHEMY_DRAG = (320, 420, 320, 180)  # x1, y1, x2, y2 over the recipe list
LEARN_TRY_TIMEOUT = 60  # s per 直到大成功 run before stopping and learning again; one run took ~75 s (150 RANK points + 5,000 gold a try)
SUPPORT_SLOTS = 5  # only the first row of the 英雄支援 list is registered (user: pick from the left of row 1)
RETURN_SLOTS = 8  # first row of the hero list; no quest tier is known to need more
ORCHARD_DRAG = (766, 358, 766, 188)  # x1, y1, x2, y2 over the plot list; one drag shows the last plot
ORCHARD_BTN_THRESHOLD = 0.1  # the list can stop between pixels (0.004); screens without the button score over 0.4
HERO_CARD_PITCH = 90.7  # px between hero list cards
BINGO_ORANGE = (255, 148, 12)  # prize-line cell background; flipped is green (135,194,87), unflipped grey (128,124,102)
BINGO_CELL_EDGE = 22  # px up-left of a cell center: plain background, clear of the reward icon
BINGO_COLOR_TOL = 40  # max per-channel diff; orange vs green differs by 120 in red
DISMANTLE_ROWS = 4  # list rows on screen; picking more would need an unreliable scroll (user)
WEAPON_MOD_TIMEOUT = 600  # s for the game's own 至大成功 loop; one run took 11 tries in ~30 s (10,000 gold a try)


def choose_fruit():
    idx = random.randint(0, 7)
    fruit = "orchard_fruit" + str(idx)
    inp.click(fruit)


def detected_pause():
    if vision.see("is_pause0", "is_pause1", "is_pause2", "is_pause3"):
        print("暫停")
        return True
    return False


def bingo(delay):
    # Grid corners converted from old screen coords (2204,170) and (2481,450)
    GRID_TOP_LEFT = (262, 160)
    GRID_BOTTOM_RIGHT = (518, 418)
    x1, y1 = GRID_TOP_LEFT
    x2, y2 = GRID_BOTTOM_RIGHT
    step_x = (x2 - x1) / 4.0
    step_y = (y2 - y1) / 4.0

    # 階段一: 點擊所有非對角線的格子 (共 20 個)
    print("--- 階段一：開始點擊所有非對角線格子 ---")
    off_diagonal_targets = []
    for i in range(5):  # i 代表行 (row)
        for j in range(5):  # j 代表列 (column)
            if i == j: continue  # 跳過對角線
            px = x1 + j * step_x
            py = y1 + i * step_y
            off_diagonal_targets.append([int(px), int(py)])

    for i, pos in enumerate(off_diagonal_targets):
        inp.click_xy(pos[0], pos[1])
        inp.wait(delay + random.uniform(-0.1, 0.1))

    # 階段二: 讀橘色線找出大獎 (the prize's row or column turns orange; the prize is always on the diagonal)
    frame = vision.grab()
    orange = [[False] * 5 for _ in range(5)]
    for i in range(5):
        for j in range(5):
            rgb = vision.color(frame, int(x1 + j * step_x) - BINGO_CELL_EDGE, int(y1 + i * step_y) - BINGO_CELL_EDGE)
            orange[i][j] = max(abs(c - t) for c, t in zip(rgb, BINGO_ORANGE)) < BINGO_COLOR_TOL
    line_counts = [max(sum(orange[k]), sum(row[k] for row in orange)) for k in range(5)]
    if max(line_counts) == 0:
        raise RuntimeError("bingo: no orange line after flipping 20 cells")
    prize_index = line_counts.index(max(line_counts))

    # 階段三: 點擊對角線上除了大獎以外的 4 個格子
    print(f"\n--- 階段三：了解，大獎在 {prize_index}。現在開始點擊其餘對角線格子 ---")
    for i in range(5):
        if prize_index == i: continue # 跳過大獎格
        px = x1 + i * step_x
        py = y1 + i * step_y
        inp.click_xy(int(px), int(py))
        inp.wait(delay + random.uniform(-0.1, 0.1))

    # 階段四: 點擊最後一個格子獲得大獎
    px = x1 + prize_index * step_x
    py = y1 + prize_index * step_y
    inp.click_xy(int(px), int(py))
    vision.wait_ready("is_bingo_prize")
    inp.click("bingo_prize_ok")


def get_revive_ring(num, delay_check_ring):
    retry = True
    delay = 0.5
    for _ in range(num):
        if vision.see("is_ring_first_block_blue"):
            inp.click("RingOption3_Convert")
            inp.wait(delay + random.uniform(-0.05, 0.05))

        while retry == True:
            while not vision.see("is_ring_option_retry_green"):
                inp.click("RingOption_Convert_ok")
                inp.wait(delay + random.uniform(-0.05, 0.05))

                if (vision.see("is_ring_option_retry_finish") and
                not vision.see("is_ring_option_retry_green")):
                    retry = False
                    break

            # inp.wait(delay_check_ring + random.uniform(-0.05, 0.05))
            input()
            inp.click("RingOption_Convert_Retry")
            inp.wait(delay + random.uniform(-0.05, 0.05))

        inp.click("RingOption_Convert_Retry_End")
        inp.wait(delay + random.uniform(-0.05, 0.05))
        retry = True

        if vision.see("is_ring_initailize_blue"):
            inp.click("RingOption_Convert_Initailze")
            inp.wait(delay + random.uniform(-0.05, 0.05))
            while not vision.see("is_ring_initailize_ok_blue"):
                inp.click("RingOption_Convert_ok")
                inp.wait(delay + random.uniform(-0.05, 0.05))
            inp.click("RingOption_Convert_Initailze_ok")
            inp.wait(delay + random.uniform(-0.05, 0.05))


def bake_magic_oven():
    """Bake once in the free 神奇火爐 from town, then return to town; raises if FREE is used up."""
    if not vision.match(inp.click_until("bakery_btn", "is_bakery"), "is_bakery_free"):
        raise RuntimeError("神奇火爐 FREE 次數已用完")
    inp.click("magic_oven")
    vision.wait_ready("is_bake_result")
    inp.click("bake_confirm")
    vision.wait_ready("is_bakery")
    inp.click("quest_close")  # the bakery X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def convert_ring_option(times=1):
    """From 裝備's ring tab (the 轉換戒指選項 quest arrow's target): convert option 1 of the first unequipped 5★ ring times times, then back to town."""
    vision.wait_ready("is_equip_list")
    inp.click("equip_filter_menu")  # the filter resets on every visit
    vision.wait_ready("is_ring_filter_menu")
    inp.click("ring_filter_unequipped")
    vision.wait_ready("is_ring_unequipped_on")
    inp.click("ring_filter_star5")
    vision.wait_ready("is_ring_star5_on")
    # a click on the list sometimes only closes the filter menu, sometimes also opens the ring
    inp.click_until("equip_list_first", "is_ring_detail")
    inp.click("ring_detail_convert")
    for _ in range(times):
        # 轉換初始化 turns blue only when the ring's conversions are used up; it costs 3 普勾斯點數
        if vision.match(vision.wait_ready("is_ring_convert_dialog"), "is_ring_initailize_blue"):
            inp.click("RingOption_Convert_Initailze")
            vision.wait_ready("is_ring_reset_confirm")
            inp.click("ring_option_confirm")
            vision.wait_ready("is_ring_option_retry_finish")
            inp.click("RingOption_Convert_Initailze_ok")
            vision.wait_ready("is_ring_convert_dialog")
        inp.click("RingOption1_Convert")
        # 品質轉換 costs 5 red items instead of 2,000 blue, so make sure 選項轉換 is the one selected
        if not vision.match(vision.wait_ready("is_ring_mode_dialog"), "is_ring_mode_option_sel"):
            inp.click("ring_mode_option")
            vision.wait_ready("is_ring_mode_option_sel")
        inp.click("ring_mode_confirm")
        vision.wait_ready("is_ring_option_confirm")
        inp.click("ring_option_confirm")
        # the conversion that uses up the ring's count shows only 確認, no 重新嘗試/結束
        if vision.wait_any("is_ring_option_retry_green", "is_ring_option_retry_finish") == "is_ring_option_retry_green":
            inp.click("RingOption_Convert_Retry_End")
        else:
            inp.click("RingOption_Convert_Initailze_ok")  # same 確認 button as the reset result
    vision.wait_ready("is_ring_convert_dialog")
    inp.click("ring_convert_close")
    vision.wait_ready("is_equip_list")
    inp.click("quest_close")  # the 裝備 X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def modify_weapon():
    """From town: 一般改造 the attack option of the first 4★ weapon until 大成功 (the game loops itself), keep it; back to town."""
    inp.click_until("equip_btn", "is_equip_list")
    inp.click("equip_filter_menu")  # the filter resets on every visit
    vision.wait_ready("is_weapon_filter_menu")
    inp.click("weapon_filter_star4")
    vision.wait_ready("is_weapon_star4_on")
    inp.click_until("equip_list_first", "is_weapon_upgrade_btn")
    inp.click("weapon_mod_btn")
    vision.wait_ready("is_weapon_mod_dialog")
    inp.click("weapon_mod_attack")
    vision.wait_ready("is_weapon_mod_method")
    inp.click("weapon_mod_method_confirm")
    vision.wait_ready("is_weapon_mod_until")
    inp.click("weapon_mod_until_success")  # not remembered between runs (user)
    vision.wait_ready("is_weapon_mod_until_on")
    inp.click("weapon_mod_confirm")
    vision.wait_ready("is_weapon_modification_seccess", timeout=WEAPON_MOD_TIMEOUT)
    inp.click("weapon_modification_newWeapon")
    vision.wait_ready("is_weapon_mod_after_sel")
    inp.click("weapon_modification_ok")
    vision.wait_ready("is_weapon_mod_result")
    inp.click("weapon_mod_result_ok")
    vision.wait_ready("is_weapon_mod_dialog")
    inp.click("weapon_mod_close")
    vision.wait_ready("is_equip_list")
    inp.click("quest_close")  # the 裝備 X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def dismantle_weapons(count):
    """From town: 普通分解 count unequipped 一般 weapons, lowest ★ first, then back to town. The weapons are gone for good."""
    inp.click_until("equip_btn", "is_equip_list")
    inp.click("equip_filter_menu")  # the filter resets on every visit, but stays through the dismantles below
    vision.wait_ready("is_weapon_filter_menu")
    inp.click("weapon_filter_unequipped")
    vision.wait_ready("is_weapon_unequipped_on")
    inp.click("weapon_filter_normal")
    vision.wait_ready("is_weapon_normal_on")
    inp.click("equip_filter_menu")
    if not vision.match(vision.wait_ready("is_equip_filter_closed"), "is_equip_sort_asc"):
        inp.click("equip_sort_dir")
        vision.wait_ready("is_equip_sort_asc")
    for done in range(0, count, DISMANTLE_ROWS):
        inp.click("dismantle_mode")
        vision.wait_ready("is_dismantle_mode")
        # the list moves up after each dismantle, so the next weapons are always in the top rows
        for i in range(1, min(DISMANTLE_ROWS, count - done) + 1):
            inp.click(f"dismantle_row{i}")
            vision.wait_ready(f"is_dismantle_row{i}_sel")
        inp.click("dismantle_btn")
        # 中級分解 costs 2,500 gold: only go on with the free one selected
        vision.wait_ready("is_dismantle_method", "is_dismantle_normal_sel")
        inp.click("dismantle_confirm")
        inp.click_until("dismantle_skip", "is_dismantle_result")
        inp.click("dismantle_result_ok")
        vision.wait_ready("is_equip_list")
    inp.click("quest_close")  # the 裝備 X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def craft_success_fruit(count):
    """Craft count 成功的果實 (10 生命淨水 each) in 煉金術工房 from town, then return to town."""
    inp.click_until("facility_btn", "is_facility_menu")
    inp.click("alchemy_btn")
    vision.wait_ready("is_alchemy")
    inp.click("alchemy_fruit_tab")
    vision.wait_ready("is_alchemy_fruit_tab")
    # 成功的果實 is the last recipe of the fruit tab
    for _ in range(ALCHEMY_SCROLL_TRIES):
        inp.drag(*ALCHEMY_DRAG, 0.6, 0.4)
        if vision.match(vision.wait_ready("is_alchemy"), "is_alchemy_list_bottom"):
            break
    else:
        raise RuntimeError(f"煉金術工房果實清單拖了 {ALCHEMY_SCROLL_TRIES} 次還沒到底")
    inp.click("alchemy_last_item")
    vision.wait_ready("is_success_fruit_sel")
    for _ in range(count - 1):  # the amount starts at 1
        inp.wait(vision.MIN_CLICK_GAP)
        inp.click("alchemy_plus")
    inp.wait(vision.MIN_CLICK_GAP)
    inp.click("alchemy_craft")
    vision.wait_ready("is_alchemy_confirm")
    inp.click("alchemy_confirm")
    vision.wait_ready("is_alchemy_result")
    inp.click("alchemy_result_ok")
    vision.wait_ready("is_success_fruit_sel")
    inp.click("quest_close")  # the 煉金術工房 X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def feed_success_fruits(count):
    """From town, feed count 成功的果實 to the first hero of 成長's fruit tab in one 食用, then return to town."""
    inp.click_until("home_warehouse", "is_warehouse_menu")
    inp.click("warehouse_growth")
    # the tab may be remembered from the last visit
    if vision.wait_any("is_growth_bread_tab", "is_growth_fruit_tab") == "is_growth_bread_tab":
        inp.click("growth_fruit_tab")
        vision.wait_ready("is_growth_fruit_tab")
    inp.click("fruit_hero_first")
    vision.wait_ready("is_fruit_detail")
    # filter 大成功 + 普通 so 成功的果實 is the only card
    inp.click("fruit_filter_menu")
    vision.wait_ready("is_fruit_filter_menu")
    inp.click("fruit_filter_big_success")
    vision.wait_ready("is_fruit_big_success_on")
    inp.click("fruit_filter_normal")
    vision.wait_ready("is_fruit_normal_on")
    inp.click("fruit_filter_menu")
    vision.wait_ready("is_fruit_detail")
    inp.click("fruit_card_first")
    vision.wait_ready("is_fruit_eat_ready")
    for _ in range(count - 1):  # each click adds one fruit
        inp.wait(vision.MIN_CLICK_GAP)
        inp.click("fruit_card_first")
    inp.wait(vision.MIN_CLICK_GAP)
    inp.click("fruit_eat")
    vision.wait_ready("is_fruit_eat_idle")
    inp.click("growth_close")
    vision.wait_ready("is_quest_home")


def inherit_hero(count):
    """From town: raise the 繼承 level of the first hero of 成長's book tab count times, one 古代之書 each, then return to town."""
    inp.click_until("home_warehouse", "is_warehouse_menu")
    inp.click("warehouse_growth")
    # the tab may be remembered from the last visit
    if vision.wait_any("is_growth_bread_tab", "is_growth_fruit_tab", "is_growth_book_tab") != "is_growth_book_tab":
        inp.click("growth_book_tab")
        vision.wait_ready("is_growth_book_tab")
    inp.click("inherit_hero_first")
    for _ in range(count):
        vision.wait_ready("is_inherit_detail")
        inp.click("inherit_book_first")  # the list shows only books this hero can use, 古代之書 first
        vision.wait_ready("is_inherit_ready")
        inp.click("inherit_btn")
        inp.click_until("inherit_skip", "is_inherit_result")
        inp.click("inherit_result_ok")
    vision.wait_ready("is_inherit_detail")
    inp.click("growth_close")
    vision.wait_ready("is_quest_home")


def ascend_weapon():
    """From town: identify one 陳舊 weapon, then ascend the first unequipped 4★ 超凡 weapon to 6★ (1,500 大難的碎片 in all); back to town."""
    inp.click_until("equip_btn", "is_equip_list")
    # identify: a 陳舊 weapon becomes a 4★ 超凡 weapon of three offered
    inp.click("equip_filter_menu")
    vision.wait_ready("is_weapon_filter_menu")
    inp.click("weapon_filter_old")
    vision.wait_ready("is_weapon_old_on")
    inp.click_until("equip_list_first", "is_weapon_upgrade_btn")
    inp.click("weapon_upgrade")
    vision.wait_ready("is_ascend_dialog")
    inp.click("ascend_confirm")
    vision.wait_ready("is_ascend_choice")
    inp.click("ascend_choice")
    vision.wait_ready("is_ascend_choice_sel")
    inp.click("ascend_choice_confirm")
    vision.wait_ready("is_ascend_claimed")
    inp.click("ascend_claimed_ok")
    vision.wait_ready("is_equip_list")
    # ascend: the filter keeps 陳舊 on within a visit, so swap it for 超凡 + ★4 + 未裝備
    inp.click("equip_filter_menu")
    vision.wait_ready("is_weapon_old_on")
    inp.click("weapon_filter_ext")
    vision.wait_ready("is_weapon_ext_on")
    inp.click("weapon_filter_old")
    vision.wait_ready("is_weapon_filter_menu")
    inp.click("weapon_filter_star4")
    vision.wait_ready("is_weapon_star4_on")
    inp.click("weapon_filter_unequipped")
    vision.wait_ready("is_weapon_unequipped_on")
    inp.click_until("equip_list_first", "is_weapon_upgrade_btn")
    inp.click("weapon_upgrade")
    vision.wait_ready("is_ascend_dialog")
    inp.click("ascend_card6")
    vision.wait_ready("is_ascend_6star_sel")
    inp.click("ascend_confirm")
    vision.wait_ready("is_ascend_result")
    inp.click("ascend_result_ok")
    vision.wait_ready("is_equip_list")
    inp.click("quest_close")  # the 裝備 X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def train_until_great():
    """In 技能研究所 with a skill open: train with 直到大成功 checked until 大成功; ends on the result screen."""
    while True:
        vision.wait_ready("is_skill_train_btn")
        inp.click("skill_train")
        if not vision.match(vision.wait_ready("is_learn_skill_dialog"), "is_learn_until_great_on"):
            inp.click("learn_until_great")
            vision.wait_ready("is_learn_until_great_on")
        inp.click("learn_confirm")
        try:
            # a hero that already has a special skill asks once more before overwriting it
            if vision.wait_any("is_learn_skill_done", "is_skill_overwrite_dialog", timeout=LEARN_TRY_TIMEOUT) == "is_skill_overwrite_dialog":
                inp.click("learn_confirm")  # its 確認 sits where 學習技能's does
                vision.wait_ready("is_learn_skill_done", timeout=LEARN_TRY_TIMEOUT)
            break
        except TimeoutError:
            # 大成功 is luck: restart a long run, so a stuck screen still shows up as an error
            print(f"{LEARN_TRY_TIMEOUT} 秒沒有大成功，停止傳授再學一次")
            inp.click("learn_stop")
            # the stopped result has the same 確認 as a 大成功; 重新嘗試 there would only try once
            vision.wait_ready("is_learn_skill_done")
            inp.click("learn_done_confirm")


def train_times(times):
    """In 技能研究所 with a skill open: train it `times` times, 直到大成功 unchecked; ends on the result screen."""
    vision.wait_ready("is_skill_train_btn")
    inp.click("skill_train")
    if vision.match(vision.wait_ready("is_learn_skill_dialog"), "is_learn_until_great_on"):
        inp.click("learn_until_great")
        vision.wait_ready("is_learn_until_great_off")
    inp.click("learn_confirm")
    for i in range(times):
        if i:
            vision.wait_ready("is_learn_retry")
            # the old result still on screen would count as this try: go on only once it is gone
            while vision.see("is_learn_retry"):
                inp.click("learn_retry")
                inp.wait(vision.MIN_CLICK_GAP)
        # a hero that already has a special skill asks once more before overwriting it
        if vision.wait_any("is_learn_skill_done", "is_skill_overwrite_dialog", timeout=LEARN_TRY_TIMEOUT) == "is_skill_overwrite_dialog":
            inp.click("learn_confirm")
            vision.wait_ready("is_learn_skill_done", timeout=LEARN_TRY_TIMEOUT)


def learn_skill(times=None):
    """From town: train the first skill of the first ★4 hero (filtered) until 大成功, or `times` times if given, then back to town."""
    inp.click_until("hero_btn", "is_hero_list")
    inp.click("hero_filter_menu")
    frame = vision.wait_ready("is_hero_filter_menu")
    # the filter may be kept from the last visit, and a second click would clear it
    for toggle, on in (("hero_filter_star4", "is_hero_star4_on"), ("hero_filter_scroll3", "is_hero_scroll3_on")):
        if not vision.match(frame, on):
            inp.click(toggle)
            frame = vision.wait_ready(on)
    inp.click("hero_filter_menu")
    vision.wait_ready("is_hero_list")
    inp.click_until("hero_list_first", "is_hero_info")
    inp.click("hero_info_skill")
    vision.wait_ready("is_skill_lab")
    inp.click("skill_lab_first")
    if times:
        train_times(times)
    else:
        train_until_great()
    inp.click("learn_done_confirm")
    vision.wait_ready("is_skill_lab")
    inp.click("skill_lab_close")
    vision.wait_ready("is_hero_info")
    inp.click("quest_close")  # the hero info and hero list X sit where the quest panel X is
    vision.wait_ready("is_hero_list")
    inp.click("quest_close")
    vision.wait_ready("is_quest_home")


def return_heroes(count):
    """From town: 返回王國 `count` low ★ heroes (orange scroll filter, fewest ★ first), then back to town.
    The heroes are gone for good."""
    if count > RETURN_SLOTS:
        raise RuntimeError(f"返回英雄要 {count} 隻，只登記了第一排 {RETURN_SLOTS} 格")
    inp.click_until("hero_btn", "is_hero_list")
    # the sort direction is kept between visits
    was_desc = vision.match(vision.wait_ready("is_hero_list"), "is_hero_sort_desc")
    if was_desc:
        inp.click("hero_sort_dir")
        vision.wait_ready("is_hero_sort_asc")
    inp.click("hero_filter_menu")
    if not vision.match(vision.wait_ready("is_hero_filter_menu"), "is_hero_sort_star"):
        inp.click("hero_sort_star")
    frame = vision.wait_ready("is_hero_filter_menu", "is_hero_sort_star")
    # learn_skill leaves these two on; stacked with the orange scroll they also list trained ★4 heroes
    for toggle, on in (("hero_filter_star4", "is_hero_star4_on"), ("hero_filter_scroll3", "is_hero_scroll3_on")):
        if vision.match(frame, on):
            inp.click(toggle)
            frame = vision.wait_ready("is_hero_filter_menu")
    if not vision.match(frame, "is_hero_filter_none"):
        raise RuntimeError("英雄清單有不認得的篩選，手動清掉再跑")
    inp.click("hero_filter_orange")
    vision.wait_ready("is_hero_orange_on")
    inp.click("hero_filter_menu")
    vision.wait_ready("is_hero_filter_closed", "is_hero_list")
    inp.click("hero_return_btn")
    vision.wait_ready("is_hero_return_select")
    for i in range(1, count + 1):
        inp.click("hero_return_slot1", dx=round((i - 1) * HERO_CARD_PITCH))
        vision.wait_ready(f"is_hero_return_slot{i}_sel")
    inp.click("hero_return_decide")
    # confirm only when no 傳說/契約/進化/隱藏 hero is in the batch; anything else times out here
    vision.wait_ready("is_hero_return_dialog", "is_hero_return_normal", "is_hero_return_no_legend",
                      "is_hero_return_no_contract", "is_hero_return_no_evolved", "is_hero_return_no_hidden")
    inp.click("hero_return_confirm")
    vision.wait_ready("is_hero_return_honor", "is_hero_return_honor_bg")
    inp.click("hero_return_honor_ok")
    # put the list back the way it was
    vision.wait_ready("is_hero_list")
    inp.click("hero_filter_menu")
    vision.wait_ready("is_hero_filter_menu", "is_hero_orange_on")
    inp.click("hero_filter_orange")
    vision.wait_ready("is_hero_filter_menu", "is_hero_filter_none")
    inp.click("hero_filter_menu")
    vision.wait_ready("is_hero_filter_closed", "is_hero_list")
    if was_desc:
        inp.click("hero_sort_dir")
        vision.wait_ready("is_hero_sort_desc")
    inp.click("quest_close")  # the hero list X sits where the quest panel X is
    vision.wait_ready("is_quest_home")


def form_team():
    """From town: create a team named q, put 3 heroes in it, delete it again, then back to town."""
    inp.click_until("hero_btn", "is_hero_list")
    inp.click("team_open")
    vision.wait_ready("is_team_panel")
    inp.click("team_add")
    vision.wait_ready("is_team_name_dialog")
    inp.click("team_name_field")
    vision.wait_ready("is_team_name_ime")  # the phone's own keyboard
    inp.click("team_name_key_q")
    inp.wait(vision.MIN_CLICK_GAP)
    inp.click("team_name_ime_ok")
    vision.wait_ready("is_team_name_typed")
    inp.click("team_name_confirm")
    vision.wait_ready("is_team_panel", "is_team_slot1_empty", "is_team_slot2_empty", "is_team_slot3_empty")
    for i in range(1, 4):
        inp.click(f"team_hero{i}")
        vision.wait_ready(f"is_team_hero{i}_sel")
    # deleting cannot be undone: only when the team under the trash button is the new one
    if not vision.find_template(vision.grab(), "team_name_q"):
        raise RuntimeError("垃圾桶上方的隊名不是剛建的 q，不刪；請手動處理")
    inp.click("team_delete")
    vision.wait_ready("is_team_delete_dialog", "is_team_delete_ok")
    inp.click("team_delete_confirm")
    vision.wait_ready("is_team_panel")
    inp.click("quest_close")  # the 隊伍編制 X sits where the quest panel X is
    vision.wait_ready("is_hero_list")
    inp.click("quest_close")  # so does the hero list X
    vision.wait_ready("is_quest_home")


def harvest_selected_plot():
    """In 果樹園: 立即收成 the selected plot (costs 生命淨水), then close 果樹園."""
    vision.wait_ready("is_orchard")
    # the button sits under the selected plot, so its height varies; the last plots can be below the list edge
    button = vision.locate_template(vision.grab(), "orchard_harvest_btn", ORCHARD_BTN_THRESHOLD)
    if not button:
        inp.drag(*ORCHARD_DRAG, 0.6, 0.4)
        vision.wait_ready("is_orchard")
        button = vision.locate_template(vision.grab(), "orchard_harvest_btn", ORCHARD_BTN_THRESHOLD)
    if not button:
        raise RuntimeError("果樹園找不到「立即收成」按鈕")
    inp.click_xy(*button)
    vision.wait_ready("is_orchard_harvest_dialog")
    inp.click("orchard_harvest_ok")
    vision.wait_ready("is_orchard_harvest_result")
    inp.click("orchard_result_ok")
    vision.wait_ready("is_orchard")
    inp.click("orchard_close")


def support_lord_heroes(count, evolved):
    """From town: send `count` heroes, fewest ★ first, to 領主支援, then back to town.
    evolved=True sends 進化英雄 (white scroll filter alone), False sends 支援英雄 (支援英雄 filter alone)."""
    if count > SUPPORT_SLOTS:
        raise RuntimeError(f"支援英雄要 {count} 隻，只登記了第一排 {SUPPORT_SLOTS} 格")
    inp.click_until("home_lord", "is_lord_panel")
    inp.click("lord_support")
    # an unclaimed 追加支援獎勵 stalled the run at the filter menu (user: claim it first)
    if vision.match(vision.wait_ready("is_hero_support_panel"), "is_support_reward_on"):
        inp.click("support_reward")
        vision.wait_ready("is_support_reward_popup")
        inp.click("support_reward_ok")
        vision.wait_ready("is_hero_support_panel")
    inp.click("support_filter_menu")
    # filters stay as last left and stack, so set each one; a blind click can toggle one off
    frame = vision.wait_ready("is_support_filter_menu")
    for toggle, on, off, want_on in (("support_filter_hero", "is_support_filter_on", "is_support_filter_hero_off", not evolved),
                                     ("support_filter_white", "is_support_filter_white_on", "is_support_filter_white_off", evolved)):
        if vision.match(frame, on) != want_on:
            inp.click(toggle)
            frame = vision.wait_ready(on if want_on else off)
    inp.click("support_slot1")  # with the menu open, a hero click only closes the menu
    # the sort direction is kept too; ascending puts the fewest ★ first (user: send the lowest first)
    if not vision.match(vision.wait_ready("is_support_filter_closed"), "is_support_sort_asc"):
        inp.click("support_sort_dir")
        vision.wait_ready("is_support_sort_asc")
    # heroes growing fruit in 果樹園 must be harvested first, one plot per dialog; the way back clears the selection
    for _ in range(count + 1):
        for i in range(1, count + 1):
            inp.click(f"support_slot{i}")
            vision.wait_ready(f"is_support_slot{i}_sel")
        inp.click("support_decide")
        if vision.wait_any("is_support_growing_dialog", "is_support_confirm_dialog") == "is_support_confirm_dialog":
            break
        inp.click("support_growing_ok")
        harvest_selected_plot()
        vision.wait_ready("is_hero_support_panel")
    else:
        raise RuntimeError(f"收成 {count + 1} 次後，所選英雄仍在栽培中")
    inp.click("support_confirm_ok")
    vision.wait_ready("is_support_anim")
    inp.click_until("support_anim_skip", "is_hero_support_panel")
    inp.click("support_close")
    vision.wait_ready("is_lord_panel")
    inp.click("lord_close")
    vision.wait_ready("is_quest_home")
