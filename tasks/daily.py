"""Daily flows, converted from flows.json. Waits are seconds after each click."""
import random
import time

from core import input as inp
from core import vision
from tasks import battle
from tasks.misc import choose_fruit

WAIT_JITTER = 0.3
LOADING_BOX = (slice(225, 295), slice(445, 515))  # y, x: center spinner box
LOADING_MIN_GREEN = 200  # spinner frames have ~520 green px, other screens 0
READY_TIMEOUT = 60  # claiming many rewards shows one popup each
MIN_CLICK_GAP = 1.0  # non-battle screens may ignore a click sent too soon after the last


def is_loading(frame):
    """True if the green loading spinner shows at screen center."""
    b, g, r = (frame[LOADING_BOX][..., i].astype(int) for i in range(3))
    return int(((g > r + 60) & (g > b + 20)).sum()) > LOADING_MIN_GREEN


def wait_ready(*names):
    """Wait MIN_CLICK_GAP, then poll until every named point hits and no spinner shows; return that frame."""
    inp.wait(MIN_CLICK_GAP)
    deadline = time.time() + READY_TIMEOUT
    while time.time() < deadline:
        frame = vision.grab()
        if vision.match(frame, *names) and not is_loading(frame):
            return frame
        time.sleep(0.1)
    raise TimeoutError(f"wait_ready: {names} not ready after {READY_TIMEOUT}s")


def tap(name, wait=1.0):
    inp.click(name)
    inp.wait(wait + random.uniform(-WAIT_JITTER, WAIT_JITTER))


def collect_friends_reward():
    """每日領好友獎勵"""
    tap("friend", 5.0)
    tap("friend_send_gift", 5.0)
    tap("friend_tab_received", 2.0)
    tap("friend_accept_all", 2.0)
    tap("friend_close")


def collect_shop_reward():
    """每日領商店獎勵"""
    def claim(times):
        for _ in range(times):
            tap("shop_free_gift", 2.0)
            tap("get_item")

    tap("shop", 5.0)
    tap("shop_free")
    tap("shop_free_gift", 20.0)
    tap("gacha_skip")
    tap("gacha_skip_confirm")
    tap("gacha_confirm")
    claim(8)
    tap("shop_free_equipment")
    claim(7)
    tap("shop_free_items")
    claim(5)
    tap("shop_close")


def orchard_harvest():
    """果樹園收成"""
    tap("adventure")
    tap("adventure_orchard", 3.0)
    tap("orchard_harvestAll", 3.0)
    tap("orchard_harvestAll_ok")
    tap("orchard_growing0")
    tap("orchard_growing_chooseFruit")
    choose_fruit()
    inp.wait(1.0)
    tap("chooseFruit_choose")
    tap("orchard_growing_heros")
    tap("orchard_growing_growing", 2.0)
    for slot in ["orchard_growing1", "orchard_growing2", "orchard_growing3"]:
        tap(slot)
        tap(slot)
        tap("orchard_growing_heros")
        tap("orchard_growing_growing", 2.0)
    # Scroll the slot list up to reveal the last slot
    inp.drag(766, 358, 766, 188, 0.5)
    inp.wait(1.0)
    tap("orchard_growing3")
    tap("orchard_growing3")
    tap("orchard_growing_heros")
    tap("orchard_growing_growing", 2.0)
    tap("orchard_close")
    tap("hometown")


def play_soul_fortress():
    """進行靈魂要塞"""
    tap("adventure")
    tap("adventure_soulFortress", 3.0)
    tap("adventure_soulFortress_easymode")
    tap("soulFortress_easymode_darkMarch")
    tap("adventure_soulFortress_ready", 3.0)
    battle.play_soul_fortress()
    inp.wait(10.0)


def play_primal_flames():
    """進行紅蓮之力"""
    tap("adventure")
    tap("adventure_primal_flames", 3.0)
    tap("adventure_primal_flames_stage1")
    tap("adventure_primal_flames_ready", 3.0)
    battle.play_primal_flames()
    inp.wait(10.0)


def play_JJC():
    """競技場刷票"""
    tap("adventure")
    tap("adventure_fighting")
    tap("adventure_fighting_JJC", 2.0)
    battle.play_JJC()
    inp.wait(10.0)


def play_MaximumAttack():
    """總力戰"""
    tap("adventure")
    tap("adventure_MaximumAttack", 3.0)
    tap("MaximumAttack_SupportArmy")
    tap("MaximumAttack_SupportArmy_cancel")
    tap("MaximumAttack_SupportArmy_AutoChoose")
    tap("MaximumAttack_SupportArmy_Return", 5.0)
    tap("MaximumAttack_Start", 5.0)
    battle.play_MaximumAttack()
    inp.wait(10.0)


def collect_quest_reward():
    """任務欄領每日、週獎勵"""
    def claim(tab, tab_selected):
        inp.click(tab)
        if vision.match(wait_ready(tab_selected), "is_quest_all_grey"):
            return  # nothing left to claim on this tab
        inp.click("quest_all_complete")
        wait_ready(tab_selected, "is_quest_all_grey", "is_quest_no_popup")

    inp.click("quest_home")
    wait_ready("is_quest_panel")
    claim("quest_daily_tab", "is_quest_daily_tab_sel")
    claim("quest_week_tab", "is_quest_week_tab_sel")
    inp.click("quest_close")
    wait_ready("is_quest_home")
