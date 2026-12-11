"""Run a flow or task: python main.py <name> [args...]   (no name: list all; press esc anytime to stop)"""
import ast
import os
import sys

import keyboard

from core import window
from tasks import battle, daily, fishing, misc

DAILY = [daily.collect_friends_reward, daily.collect_shop_reward, daily.orchard_harvest,
         daily.play_soul_fortress, daily.play_primal_flames, daily.play_JJC, daily.play_MaximumAttack]

TASKS = {f.__name__: f for f in DAILY} | {
    "all": lambda: [f() for f in DAILY],
    "fishing": fishing.fishing,
    "bingo": misc.bingo,
    "auto_click": misc.auto_click,
    "get_revive_ring": misc.get_revive_ring,
    "weapon_modification": misc.click_until_weapon_modification_seccess,
    "play_dungeon": battle.play_dungeon,
    "fast_click": battle.fast_click,
    "ran_shoot": battle.ran_shoot,
}


def stop():
    print("\nesc pressed, stopping")
    os._exit(1)  # hard exit: the hotkey runs on keyboard's thread, so raising here would not stop main


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in TASKS:
        print(__doc__)
        for name, func in TASKS.items():
            print(f"  {name:22s} {(func.__doc__ or '').strip()}")
        sys.exit(0 if len(sys.argv) < 2 else 1)

    name, args = sys.argv[1], [ast.literal_eval(a) for a in sys.argv[2:]]
    keyboard.add_hotkey("esc", stop)
    window.attach()
    TASKS[name](*args)
