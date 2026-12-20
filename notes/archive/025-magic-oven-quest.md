# 025 「使用神奇火爐」執行器：接取後從城鎮進烘焙坊烤一次

Status: done（2026-12-20）

## Changelog
### 新增神奇火爐執行器：接取後從城鎮進烘焙坊用 FREE 烤一次
- Added: `misc.bake_magic_oven()`（FREE 用完就 raise）、`rank_quest.run_oven_quest(goal)`、`main.py` 任務 `run_oven_quest`、`bake_magic_oven`。
- Added: points `is_bakery`、`is_bakery_free`、`is_bake_result`；coords `bakery_btn`、`magic_oven`、`bake_confirm`。
- Changed: `accept_quest(goal, goto=True)`：`goto=False` 接取後回城鎮，不按綠色箭頭。

> 總覽見 [013](../013-rank-quest-automation.md)，執行器慣例見 [021](021-clear-stage-quest-runner.md)。

## Why
排名任務「火爐就拜託了4」（使用神奇火爐 ×1）是 `done_by_script`，還沒有執行器。

## What
- `misc.bake_magic_oven()`：主畫面 → 烘焙坊 → 神奇火爐（FREE）→ 確認 → X 回主畫面。
- `rank_quest.run_oven_quest(goal)`：`accept_quest(goal, goto=False)` 接取後不按綠色箭頭（不確定箭頭跳去哪），改從城鎮進烘焙坊。
- `accept_quest` 加 `goto=True` 參數；既有呼叫不變。
- 確認後等 `is_bakery`（超大型火爐白字），不等 FREE：第 5 次用完後 FREE 變灰會逾時。
- 範圍外：「麵包店修老師（使用火爐）」要等倒數；FREE 用完（圖示變灰）不處理，進烘焙坊時看不到 `is_bakery_free` 就 raise，不花鑽石。

## 完成條件
- 離線：新 point 在錄影 `runs/trace-20261220-153938` 只在該畫面命中。
- 實機：`bake_magic_oven` 從主畫面跑完，FREE 次數 +1，回到主畫面。
- `run_oven_quest` 全流程：使用者判定流程簡單，不另排實測（2026-12-20）。

## 已知事實：錄影 `runs/trace-20261220-153938`
- 點擊：烘焙坊 (297,438) → 神奇火爐 (554,212) → 確認 (757,428) → X (926,58)。
- 烘焙坊標題列 (55,64) 與任務欄同色，`is_quest_panel` 在烘焙坊也會命中，不能用來等任務欄。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|
| 1 ✅ | 加 points／coords、`bake_magic_oven`、`accept_quest(goto)`、`run_oven_quest`、`main.py` TASKS | `data/*.json`、`tasks/misc.py`、`tasks/rank_quest.py`、`main.py` | M | 離線 probe 錄影截圖；實機 `bake_magic_oven` | 新功能 |

## 驗證紀錄
- 離線：`is_bakery`、`is_bakery_free` 只在烘焙坊命中；`is_bake_result` 在烤麵包成功與接取對話框命中（流程上不會在接取框等它）。
- 實機：`bake_magic_oven` 從主畫面跑完回主畫面，無逾時；FREE 2/5 → 3/5。
