"""Press Run to execute RUN below; or: python main.py [<name> [args...]] [--record] [--step] [--show] | --list   (esc stops anytime)
--record saves a marked screenshot to runs/ before every click; --step also waits for Enter/s/q;
--show rings each click on Vysor without delaying it."""
import ast
import os
import sys
from pathlib import Path

import keyboard

from core import input as inp
from core import window
from tasks import battle, daily, fishing, inventory, misc, popo_merchant, rank_list, rank_quest, stage

MODE_FLAGS = {"--record": "record", "--step": "step", "--show": "show"}
SHOW = True  # True: magenta ring on each click + countdown on each wait, on Vysor (same as --show)

# Edit this list, then press Run. Comment out what you don't want; use lambda for arguments.
RUN = [
    rank_list.manage_rank_quests,  # claim finished + reject plain, frees slots before accepting
    rank_quest.accept_daily_quests,
    daily.collect_friends_reward,
    daily.collect_shop_reward,
    daily.orchard_harvest,
    daily.play_soul_fortress,
    daily.play_primal_flames,
    daily.play_JJC,
    daily.play_MaximumAttack,
    rank_quest.run_script_quests,  # claims 每日/每週 and rank quests, rejects plain ones, then runs scripted quests
    # lambda: fishing.fishing(50),
    # lambda: misc.bingo(1.5),
    # lambda: misc.get_revive_ring(100, 2),
    # lambda: battle.play_dungeon(6),
    # lambda: popo_merchant.farm_popo(3, 1),  # 最後的審判 stage 1-3, number of popos
    # popo_merchant.buy_from_popo,  # popo already standing in town
]

DAILY = [rank_list.manage_rank_quests, rank_quest.accept_daily_quests, daily.collect_friends_reward,
         daily.collect_shop_reward, daily.orchard_harvest, daily.play_soul_fortress, daily.play_primal_flames,
         daily.play_JJC, daily.play_MaximumAttack, daily.collect_quest_reward, rank_quest.run_script_quests]

TASKS = {f.__name__: f for f in DAILY} | {
    "all": lambda: [f() for f in DAILY],
    "fishing": fishing.fishing,
    "bingo": misc.bingo,
    "get_revive_ring": misc.get_revive_ring,
    "play_dungeon": battle.play_dungeon,
    "sell_fruits": inventory.sell_fruits,
    "delegate_battle": stage.delegate_battle,
    "farm_popo": popo_merchant.farm_popo,
    "buy_from_popo": popo_merchant.buy_from_popo,
    "run_goddess_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_goddess_quest),
    "run_stage_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_stage_quest),
    "run_chapter_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_chapter_quest),
    "run_oven_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_oven_quest),
    "bake_magic_oven": misc.bake_magic_oven,
    "run_skill_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_skill_quest),
    "run_skill_train_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_skill_train_quest),
    "learn_skill": misc.learn_skill,
    "support_lord_heroes": misc.support_lord_heroes,
    "run_return_hero_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_return_hero_quest),
    "return_heroes": misc.return_heroes,
    "run_team_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_team_quest),
    "form_team": misc.form_team,
    "run_friend_hero_quest":lambda goal: rank_quest.run_until_done(goal, rank_quest.run_friend_hero_quest),
    "friend_hero_battle": lambda: rank_quest.run_friend_hero_quest.body(None),
    "run_hero_support_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_hero_support_quest),
    "run_ring_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_ring_quest),
    "convert_ring_option": misc.convert_ring_option,
    "run_fruit_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_fruit_quest),
    "feed_success_fruits": misc.feed_success_fruits,
    "run_inherit_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_inherit_quest),
    "inherit_hero": misc.inherit_hero,
    "run_weapon_mod_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_weapon_mod_quest),
    "modify_weapon": misc.modify_weapon,
    "run_weapon_dismantle_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_weapon_dismantle_quest),
    "dismantle_weapons": misc.dismantle_weapons,
    "run_life_water_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_life_water_quest),
    "craft_success_fruit": misc.craft_success_fruit,
    "run_fishing_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_fishing_quest),
    "fish_from_town": fishing.fish_from_town,
    "run_fishing_coin_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_fishing_coin_quest),
    "spend_fishing_coins": fishing.spend_fishing_coins,
    "run_shard_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_shard_quest),
    "ascend_weapon": misc.ascend_weapon,
    "run_chain_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_chain_quest),
    "run_lord_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_lord_quest),
    "run_booster_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_booster_quest),
    "run_dungeon_key_quest": lambda goal: rank_quest.run_until_done(goal, rank_quest.run_dungeon_key_quest),
    "manage_rank_quests": rank_list.manage_rank_quests,
    "scan_rank_quests": rank_list.scan_rank_quests,
    "run_script_quests": rank_quest.run_script_quests,
}


def parse_arg(arg):
    """Read a CLI argument as a Python literal (50, 1.5); bare text such as a quest goal stays a string."""
    try:
        return ast.literal_eval(arg)
    except (ValueError, SyntaxError):
        return arg


def stop():
    print("\nesc pressed, stopping")
    os._exit(1)  # hard exit: the hotkey runs on keyboard's thread, so raising here would not stop main


if __name__ == "__main__":
    os.chdir(Path(__file__).parent)  # data/ paths are relative; the Run button may start elsewhere

    args = [a for a in sys.argv[1:] if a not in MODE_FLAGS]
    inp.modes = {MODE_FLAGS[a] for a in sys.argv[1:] if a in MODE_FLAGS}
    if SHOW:
        inp.modes.add("show")

    if args and args[0] not in TASKS:
        print(__doc__)
        for name, func in TASKS.items():
            print(f"  {name:22s} {(func.__doc__ or '').strip()}")
        sys.exit(0 if args[0] == "--list" else 1)

    keyboard.add_hotkey("esc", stop)
    window.attach()
    if args:
        TASKS[args[0]](*[parse_arg(a) for a in args[1:]])
    else:
        for task in RUN:
            task()
