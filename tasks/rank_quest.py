"""Rank quests (排名 tab of the quest panel): accept quests, run them, schedule the runs."""
import collections
import functools
import math

from core import input as inp
from core import vision
from tasks import battle, fishing, misc, rank_list, stage

# todo: fixed margin for an unexplained overcount (席魯尼絲 counted 10, quest got 9) → find what drops TOUCH without a use
GODDESS_EXTRA_USES = 3
LORD_USES_PER_RUN = 2  # 最後的審判 STAGE 03 auto battle fires the lord about twice a run (user)
CHAIN_QUESTS = {  # 任務目標 → (block window, what chain_battle counts, target per quest count)
    "使用1連鎖方塊": (1, "chain1", 1.0),
    # only leader pairs are counted and teammates add more; ×2 (31 counted) finished at 0:27 of a 1:27 hold
    "使用2連鎖方塊": (2, "chain2", 1.3),
    "使用3連鎖方塊": (3, "chain3", 1.0),
    "使用特殊技能": (3, "special", 1.0),
}
KEYS_PER_TRAINING_RUN = 5  # 古代訓練場 costs 5 dungeon keys a run (user)
MEAT_PER_JUDGMENT_RUN = 30  # 最後的審判 STAGE 03 costs 30 meat a run with 使用推助器 on (user)
FRIEND_SLOTS = 5  # a friend hero used within the last few hours cannot join again: try the first row in turn (user)
RUN_TRIES = 3  # reruns when the game counted fewer uses than the runner, or the boss died before the goddess count (user)
GODDESS_SLOTS = {  # 任務目標 → 女神之屋 slot; the 九尾狐 team resets to 賽拉, so the order never changes (user)
    "使用女神賽拉": 1,
    "使用女神菲蕾絲蒂娜": 2,
    "使用女神亞努特": 3,
    "使用女神阿勒芙蕾": 4,
    "使用女神貝拉": 5,
    "使用女神迪歐奈": 6,
    "使用女神克羅諾絲": 7,
    "使用女神席魯尼絲": 8,
}


def accept_daily_quests():
    """接取 DAILY 會順手完成的排名任務（done_by_daily）"""
    def accept_row(y):
        dialog, row = rank_list.open_row(y)
        # before the filter below: a quest accepted earlier but unfinished needs the buffs too
        if row and "競技場額外增加效果" in row["goal"]:
            battle.want_JJC_buffs = True
        if dialog != "is_rank_accept_dialog" or not row or row["handling"] != "done_by_daily":
            rank_list.close_dialog()
            return False
        inp.click("rank_accept")
        vision.wait_ready("is_quest_panel")
        print(f"accepted {row['title']}")
        return True

    rank_list.open_rank_tab()
    # accepting re-sorts the list and jumps it to the top, so walk again from the top after each one
    while any(accept_row(y) for y in rank_list.walk_rank_rows(skip_finished=True)):
        pass
    rank_list.close_quest_panel()


def start_quest(wanted, goto=None):
    """In the open rank tab: accept the topmost unfinished quest with wanted(row), then press its goal arrow if goto
    (None: as its runner says), else go back to town; return its table row, None (panel closed) if there is none."""
    for y in rank_list.walk_rank_rows(skip_finished=True):
        dialog, row = rank_list.open_row(y)
        # finished quests have no arrow; an accepted quest opens its detail (拒絕, grey at the reject cap)
        if row and wanted(row) and dialog not in rank_list.FINISHED_DIALOGS:
            break
        rank_list.close_dialog()
    else:
        rank_list.close_quest_panel()
        return None
    arrow = globals()[row["runner"]].goto if goto is None else goto
    if dialog == "is_rank_accept_dialog":
        inp.click("rank_accept")
        vision.wait_ready("is_quest_panel")
        if not arrow:
            rank_list.close_quest_panel()
            return row
        # accepting closes the dialog and re-sorts the quest upward: reopen it for the arrow
        reopen_row(row["title"])
    if arrow:
        inp.click("rank_goto")
    else:
        rank_list.close_dialog()
        rank_list.close_quest_panel()
    return row  # count comes from this row: 完成章節關卡 has two rows (3 and 9)


def reopen_row(title):
    """In the open rank tab: open the dialog of the quest with this title and return its dialog point name."""
    for y in rank_list.walk_rank_rows(skip_finished=True):
        dialog, row = rank_list.open_row(y)
        if row and row["title"] == title:
            return dialog
        rank_list.close_dialog()
    raise RuntimeError(f"排名清單找不到剛接取的 {title}")


def runner(goto, max_tries=RUN_TRIES):
    """Turn body(row), which starts at the goal arrow's target (goto) or in town, into a runner(goal) that accepts the quest itself.

    max_tries: runs allowed while the quest stays unfinished.
    run_script_quests starts the quest inside its own panel visit and calls runner.body(row) instead."""
    def wrap(body):
        @functools.wraps(body)
        def run(goal):
            rank_list.open_rank_tab()
            row = start_quest(lambda row: row["goal"] == goal, goto)
            if not row:
                raise RuntimeError(f"排名清單找不到可執行的任務 {goal!r}")
            body(row)
            return row
        run.body, run.goto, run.max_tries = body, goto, max_tries
        return run
    return wrap


@runner(goto=True)
def run_stage_quest(row):
    """Rank quest 完成某副本: the goal arrow opens the stage select; delegate the required runs."""
    vision.wait_ready("is_stage_boss_header", "is_stage_list_btn")
    stage.delegate_battle(int(row["count"]))


@runner(goto=True)
def run_chapter_quest(row):
    """Rank quest 完成章節關卡: the goal arrow opens 冒險; delegate the required runs at the 1-meat stage."""
    stage.goto_cheapest_chapter_stage()
    stage.delegate_battle(int(row["count"]))


@runner(goto=False)
def run_oven_quest(row):
    """Rank quest 使用神奇火爐: the goal arrow's target is untested, so go to the bakery from town."""
    misc.bake_magic_oven()


@runner(goto=False)
def run_skill_quest(row):
    """Rank quest 學習技能大成功: the goal arrow's skill lab makes picking a hero hard, so go through 英雄 from town."""
    misc.learn_skill()


@runner(goto=False)
def run_skill_train_quest(row):
    """Rank quest 技能修練: train a skill count times from town, any result counts."""
    misc.learn_skill(int(row["count"]))


@runner(goto=True)
def run_ring_quest(row):
    """Rank quest 轉換戒指選項: the goal arrow opens 裝備's ring tab; convert a ring option count times."""
    misc.convert_ring_option(int(row["count"]))


@runner(goto=False)
def run_fruit_quest(row):
    """Rank quest 餵食果實: feed 成功的果實 from town; the goal arrow is not needed."""
    misc.feed_success_fruits(int(row["count"]))


@runner(goto=False, max_tries=1)  # used books cannot be recovered: a misread finish must not use more
def run_inherit_quest(row):
    """Rank quest 繼承: raise a hero's 繼承 level count times from town; the goal arrow is not needed."""
    misc.inherit_hero(int(row["count"]))


@runner(goto=False)
def run_weapon_mod_quest(row):
    """Rank quest 改造武器大成功: modify the first 4★ weapon from town until 大成功; the goal arrow is not needed."""
    misc.modify_weapon()


@runner(goto=False, max_tries=1)  # dismantled weapons cannot be recovered: a misread finish must not dismantle again
def run_weapon_dismantle_quest(row):
    """Rank quest 武器分解: dismantle the lowest-★ weapons from town; the goal arrow is not needed."""
    misc.dismantle_weapons(int(row["count"]))


@runner(goto=False)
def run_life_water_quest(row):
    """Rank quest 使用生命淨水: craft enough 成功的果實 from town; the goal arrow is not needed."""
    misc.craft_success_fruit(math.ceil(int(row["count"]) / misc.LIFE_WATER_PER_FRUIT))


@runner(goto=False)
def run_alchemy_quest(row):
    """Rank quest 煉金術工房合成: craft one 成功的果實 per count from town, the same flow as 使用生命淨水."""
    misc.craft_success_fruit(int(row["count"]))


@runner(goto=False)
def run_fishing_quest(row):
    """Rank quest 捕魚: catch the required fish from town; the goal arrow is not needed."""
    fishing.fish_from_town(int(row["count"]))


@runner(goto=False, max_tries=1)  # spent coins cannot be recovered: a misread finish must not pay again
def run_fishing_coin_quest(row):
    """Rank quest 使用釣魚金幣: buy 金幣 in the fishing shop from town; the goal arrow's target is untested."""
    fishing.spend_fishing_coins(int(row["count"]))


@runner(goto=False)
def run_lord_quest(row):
    """Rank quest 使用領主技能: delegate 最後的審判 STAGE 03, whose auto battle fires the lord."""
    stage.goto_judgment(3)
    stage.delegate_battle(math.ceil(int(row["count"]) / LORD_USES_PER_RUN))


@runner(goto=False)
def run_booster_quest(row):
    """Rank quest 使用加速器: delegate 最後的審判 STAGE 03 with 使用推助器 on, one run per use."""
    stage.goto_judgment(3)
    stage.delegate_battle(int(row["count"]), booster=True)


@runner(goto=False)
def run_meat_quest(row):
    """Rank quest 使用肉: delegate 最後的審判 STAGE 03 until the meat spent covers the goal."""
    stage.goto_judgment(3)
    # a run costs MEAT_PER_JUDGMENT_RUN only with 使用推助器 on (user)
    stage.delegate_battle(math.ceil(int(row["count"]) / MEAT_PER_JUDGMENT_RUN), booster=True)


@runner(goto=False, max_tries=1)  # returned heroes cannot be recovered: a misread finish must not return more
def run_return_hero_quest(row):
    """Rank quest 英雄返回: return count low ★ heroes to the kingdom from town."""
    misc.return_heroes(int(row["count"]))


@runner(goto=False, max_tries=1)  # a misread finish must not create teams again
def run_team_quest(row):
    """Rank quest 編制隊伍: create, fill and delete a team from town."""
    misc.form_team()


@runner(goto=False)
def run_hero_support_quest(row):
    """Rank quests 派遣進化/支援英雄支援領主: send heroes to the lord from town; the goal arrow is not needed."""
    misc.support_lord_heroes(int(row["count"]), evolved="進化" in row["goal"])


@runner(goto=False)
def run_friend_hero_quest(row):
    """Rank quest 使用好友的英雄: clear the 1-meat chapter stage once with a friend hero in place of member 1, on Auto."""
    inp.click_until("adventure", "is_adventure_portal")
    inp.click("adventure_portal_adventure")
    stage.goto_cheapest_chapter_stage()
    stage.prepare_stage()
    stage.change_team(2)
    inp.click("prepare_member1")
    vision.wait_ready("is_prepare_member1_empty")
    inp.click_until("prepare_friend_tab", "is_friend_tab_sel")  # a first tap here was lost once (2026-12-22)
    # 開始 greys out with a member missing and turns blue again once a friend joins
    for i in range(1, FRIEND_SLOTS + 1):
        inp.click(f"friend_slot{i}")
        inp.wait(vision.MIN_CLICK_GAP)
        if vision.see("is_blue_ready_btn"):
            break
    else:
        raise RuntimeError(f"好友第一排 {FRIEND_SLOTS} 格都加不進隊伍（可能都在冷卻）")
    inp.click("battle_start")
    battle.wait_until_battle_start()
    battle.set_auto(True)
    # not wait_until_battle_end: its 委託 確認 check also hits STAGE CLEAR's 重新
    vision.wait_any("is_blue_next_stage_btn", "is_red_next_stage_btn", "is_gray_next_stage_btn")
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")


@runner(goto=False)
def run_dungeon_key_quest(row):
    """Rank quest 使用地牢鑰匙: delegate 古代訓練場-4 with the 全自動 team (tab 1, second slot)."""
    stage.goto_ancient_training_4()
    stage.change_team(1, "second")
    stage.delegate_runs(math.ceil(int(row["count"]) / KEYS_PER_TRAINING_RUN), dialog="delegate_training")


@runner(goto=False)
def run_shard_quest(row):
    """Rank quest 使用大難的碎片: identify and ascend a weapon from town (1,500 shards, more than any tier asks so far)."""
    misc.ascend_weapon()


def fight_training_4(window, kind, target, goddess_slot=None):
    """Fight 古代訓練場-4 by hand with team 1, holding the lord until `kind` reaches target; back in town, return the count."""
    stage.goto_ancient_training_4()
    stage.change_team(1)
    if goddess_slot:
        stage.select_goddess(goddess_slot)
    battle.check_battle_ready()
    battle.wait_until_battle_start()
    battle.set_auto(False)
    counted = battle.chain_battle(window, "green", kind, target, battle.AUTO_LAYOUT_DX)  # leader 九尾狐 is green
    battle.wait_until_battle_end()
    inp.click("battle_return")
    vision.wait_ready("is_quest_home")
    return counted


@runner(goto=False)
def run_goddess_quest(row):
    """Rank quest 使用女神○○ / 使用女神技能: use a goddess enough times at 古代訓練場-4, then let the lord clear the stage."""
    count = int(row["count"])
    # 使用女神技能 takes any goddess: keep the team's own
    used = fight_training_4(3, "goddess", count + GODDESS_EXTRA_USES, GODDESS_SLOTS.get(row["goal"]))
    if used < count:  # the boss died early (some goddesses deal damage): run_until_done fights again, progress adds up
        print(f"戰鬥結束但女神只用 {used}/{count} 次，回城重打")


@runner(goto=False)
def run_chain_quest(row):
    """Rank quest 使用1/2/3連鎖方塊 / 使用特殊技能: fire enough of them at 古代訓練場-4, then let the lord clear the stage."""
    count = int(row["count"])
    window, kind, factor = CHAIN_QUESTS[row["goal"]]
    fired = fight_training_4(window, kind, math.ceil(count * factor))
    if fired < count:  # progress adds up: run_until_done fights again
        print(f"戰鬥結束但 {kind} 只點 {fired}/{count} 次，回城重打")


def run_until_done(goal, quest_runner):
    """Run quest_runner(goal) until the quest it ran is finished, at most its max_tries times; it returns its rank_quests.csv row."""
    for _ in range(quest_runner.max_tries):
        row = quest_runner(goal)
        rank_list.open_rank_tab()
        done = rank_list.is_quest_done(row)
        rank_list.close_quest_panel()
        if done:
            print(f"{goal} 已完成")
            return
    raise RuntimeError(f"{goal} 跑了 {quest_runner.max_tries} 次仍未完成")


def run_script_quests():
    """排名任務：每條任務只開一次任務欄（領每日/週、領取與放棄、接下一條並出發），直到沒有有執行器的任務"""
    tries = collections.Counter()  # runs per title
    while True:
        rank_list.open_rank_tab(claim_tabs=True)  # runs often finish daily/weekly quests too
        # claims side completions too; claims past the daily cap wait for tomorrow's first manage_rank_quests
        rank_list.tidy_rank_list()
        # the list's own order (finished, accepted, unaccepted; rarer first) is the run priority
        quest = start_quest(lambda row: row["runner"])
        if not quest:
            break
        quest_runner = globals()[quest["runner"]]
        if tries[quest["title"]] >= quest_runner.max_tries:
            raise RuntimeError(f"{quest['title']} 跑了 {quest_runner.max_tries} 次仍未完成")
        if tries[quest["title"]]:  # a finished quest is never picked again
            print(f"{quest['title']} 未完成，重跑")
        tries[quest["title"]] += 1
        try:
            quest_runner.body(quest)
        except Exception as e:
            raise RuntimeError(f"排程停在 {quest['title']}（{quest['runner']}）") from e
    print("沒有可執行的任務")
