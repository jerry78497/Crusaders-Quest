"""Stage navigation: reach a stage, set up the battle prepare screen (team, goddess), delegate runs."""
from core import input as inp
from core import vision
from tasks import inventory


GODDESS_LIST_X = 240  # x of the drag that scrolls the 女神之屋 list (inside the left column; 288 is the gap between columns)
GODDESS_SCROLL = (270, 450)  # y of a 180 px drag; the list scrolls at most 165 px
GODDESS_SCROLL_HOLD = 0.4  # hold before release so the list stops where the finger stops
GODDESS_SCROLL_SETTLE = 1.5  # after 0.5 s the list was still sliding (2026-12-22)
GODDESS_TOP_SLOTS = 4  # slots 1-4 show when the 女神之屋 opens; 5-8 need the list scrolled to the bottom


def goto_ancient_training_4():
    """Home screen -> battle prepare of 古代訓練場-4 (path recorded in 018)."""
    inp.click_until("adventure", "is_adventure_portal")
    for name in ["adventure_dungeon", "dungeon_resource", "dungeon_ancient", "ancient_stage4"]:
        inp.click(name)
        inp.wait(2.0)
    inp.click("ancient_battle_prepare")
    vision.wait_ready("is_prepare_vs")  # the 即興問答 popup can show here and would swallow the next click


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


CHAPTER_LIST_X = 705
CHAPTER_LIST_SCROLLS = 4  # drags to reach the top of the chapter list from any chapter
DELEGATE_RUN_TIMEOUT = 180  # s allowed per delegated run; 皇宮 took ~32 s a run, 天界外圍 over 60 s
DELEGATE_SLIDER = (332, 660, 230)  # x from, x to (past the right end), y; pressing + up to 999 takes over 16 min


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


def goto_judgment(stage):
    """Home screen -> 挑戰 / 最後的審判 / STAGE 1-3 stage select (auto battle fires the lord about twice a run)."""
    # todo: 最後的審判 is the first EVENT card now → find it by name if the challenge list order changes
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_portal_adventure")
    vision.wait_ready("is_adventure_menu")
    inp.click("adventure_challenge")
    vision.wait_ready("is_challenge_list")
    inp.click("challenge_judgment")
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    inp.click(f"judgment_stage{stage}")
    vision.wait_ready(f"is_judgment_stage{stage}_sel")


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


def delegate_battle(count=None, booster=False, until_merchant=False):
    """Stage select -> delegate `count` runs with the delegate team, 使用推助器 set to booster -> back to town."""
    prepare_stage()
    change_team(2)
    delegate_runs(count, booster, until_merchant=until_merchant)


def delegate_runs(count=None, booster=False, dialog="delegate", until_merchant=False):
    """Battle prepare screen -> delegate `count` runs with the team set there, 使用推助器 set to booster -> back to town.

    dialog: "delegate" for stages, "delegate_training" for 古代訓練場 (its dialog sits elsewhere and has no booster).
    until_merchant (stages only): ignore count, delegate the maximum and stop when 流浪商人 popo shows up."""
    vision.wait_ready("is_battle_prepare")
    inp.click("delegate_battle")
    vision.wait_ready(f"is_{dialog}_dialog")
    if until_merchant:
        x1, x2, y = DELEGATE_SLIDER
        inp.drag(x1, y, x2, y, 0.6)
        inp.wait(vision.MIN_CLICK_GAP)
        shown = vision.read_text(vision.grab(), f"{dialog}_count", "eng", vision.DIGITS_CONFIG)
        if not shown.isdigit() or int(shown) <= 1:
            raise RuntimeError(f"委託次數拉到底後應大於 1，畫面是 {shown!r}")
        count = int(shown)
        inp.click("delegate_merchant")  # the dialog always opens with it off (user)
        inp.wait(vision.MIN_CLICK_GAP)
        if not vision.see("is_merchant_on"):
            raise RuntimeError("「流浪商人出現時，將終止委任」沒勾上")
        print(f"委託上限 {count} 場，popo 出現就停")
    else:
        inp.set_count(dialog, count)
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
