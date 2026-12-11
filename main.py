"""Press Run to execute RUN below; or: python main.py <name> [args...] | --list   (esc stops anytime)"""
import ast
import os
import sys
from pathlib import Path

import keyboard

from core import window
from tasks import battle, daily, fishing, misc

# Edit this list, then press Run. Comment out what you don't want; use lambda for arguments.
RUN = [
    daily.collect_friends_reward,
    # daily.collect_shop_reward,
    # daily.orchard_harvest,
    # daily.play_soul_fortress,
    # daily.play_primal_flames,
    # daily.play_JJC,
    # daily.play_MaximumAttack,
    # lambda: fishing.fishing(50),
    # lambda: misc.bingo(1.5),
    # lambda: misc.auto_click(1000),
    # lambda: misc.get_revive_ring(100, 2),
    # misc.click_until_weapon_modification_seccess,
    # battle.play_dungeon,
]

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
    os.chdir(Path(__file__).parent)  # data/ paths are relative; the Run button may start elsewhere

    if len(sys.argv) > 1 and sys.argv[1] not in TASKS:
        print(__doc__)
        for name, func in TASKS.items():
            print(f"  {name:22s} {(func.__doc__ or '').strip()}")
        sys.exit(0 if sys.argv[1] == "--list" else 1)

    keyboard.add_hotkey("esc", stop)
    window.attach()
    if len(sys.argv) > 1:
        TASKS[sys.argv[1]](*[ast.literal_eval(a) for a in sys.argv[2:]])
    else:
        for task in RUN:
            task()
