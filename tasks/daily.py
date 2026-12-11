"""Daily flows, converted from flows.json. Waits are seconds after each click."""
import random
import time

from core import input as inp
from core import overlay
from tasks import battle
from tasks.misc import choose_fruit

WAIT_JITTER = 0.3


def tap(name, wait=1.0):
    inp.click(name)
    wait += random.uniform(-WAIT_JITTER, WAIT_JITTER)
    if "show" in inp.modes:
        overlay.countdown(wait)
    else:
        time.sleep(wait)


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
    time.sleep(1.0)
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
    time.sleep(1.0)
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
    time.sleep(10.0)


def play_primal_flames():
    """進行紅蓮之力"""
    tap("adventure")
    tap("adventure_primal_flames", 3.0)
    tap("adventure_primal_flames_stage1")
    tap("adventure_primal_flames_ready", 3.0)
    battle.play_primal_flames()
    time.sleep(10.0)


def play_JJC():
    """競技場刷票"""
    tap("adventure")
    tap("adventure_fighting")
    tap("adventure_fighting_JJC", 2.0)
    battle.play_JJC()
    time.sleep(10.0)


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
    time.sleep(10.0)
