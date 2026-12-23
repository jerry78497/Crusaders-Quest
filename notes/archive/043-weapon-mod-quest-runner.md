# 043 排名任務「唉唷…不小心手滑了」：從城鎮進武器改造，勾「至大成功為止連續改造」交給遊戲跑

Status: done

### 新增武器改造大成功執行器 run_weapon_mod_quest，舊的連點函式刪除

- **Added**：`misc.modify_weapon()`（★4 第一把 → 攻擊改造 → 一般改造 → 勾至大成功為止連續改造 → 保留改造後 → 回城）；`rank_quest.run_weapon_mod_quest`；`main.py` TASKS `run_weapon_mod_quest`、`modify_weapon`；`coords.json` 7 個、`points.json` 6 個。
- **Changed**：`rank_quests.csv` 唉唷…不小心手滑了 填 runner。
- **Removed**：`misc.click_until_weapon_modification_seccess`（遊戲勾選框已會自己連續改造）與 `main.py` 引用。

## Why

`唉唷…不小心手滑了`（改造武器大成功 ×1）沒有 runner，`run_script_quests` 每次都跳過。

## 流程（錄影 `runs/043-weapon-mod/`，14 次點擊）

主畫面 裝備 → 篩選選單 → ★4 → 清單第一把 → 武器改造 → 攻擊改造「武器改造」→ 選擇改造方式（預設一般改造 10,000 金）確認 → 勾「至大成功為止連續改造」→ 確認 → 遊戲自動連續改造（錄影時 11 次約 30 秒）→ 選擇改造選項：點「改造後」→ 確認 → 普勾斯對話 確認 → 武器改造 X → 裝備 X。

## Decisions（2026-12-24 使用者）

- 每次改 ★4 清單第一把（裝在英雄身上也可以）。
- 「至大成功為止連續改造」不會被記住，每次都要勾。
- 任何大成功都算，「請選擇希望的選項」不動。
- 接任務後回城再跑（`goto=False`）。

## 驗證

- 新判讀點對錄影 14 張截圖：每張只命中自己的畫面。
- 實機 `python main.py modify_weapon`（不接任務）從主畫面跑完回主畫面，使用者目視確認大成功。
- 接任務 → `is_quest_done` 未實機，留 BACKLOG B 區。
