# 053 執行器自訂重跑上限：釣魚金幣只跑 1 次，其他維持 3 次

Status: 📦 done（2026-12-26）

## Changelog
### 執行器可自訂重跑上限，釣魚金幣任務只跑 1 次
- **Added**：`@runner` 的 `max_tries` 參數，預設 `RUN_TRIES`（3）。
- **Changed**：`run_until_done`、`run_script_quests` 改讀執行器的上限；`run_fishing_coin_quest` 設 1；「未完成，重跑」改在上限檢查之後才印。

`@runner` 加參數 `max_tries`，預設 `RUN_TRIES`（3）；`run_fishing_coin_quest` 設 1。判定未完成時，最多花費從 36,000 降到 12,000 釣魚金幣。

## Why
`run_until_done` 和 `run_script_quests` 都固定用 `RUN_TRIES = 3`。戰鬥類任務重跑能累加進度，但釣魚金幣付了就拿不回來；若是判定讀錯，重跑等於重複付款。

## What
- 範圍內：`tasks/rank_quest.py`
  - `runner(goto, max_tries=RUN_TRIES)`，存成 `run.max_tries`，做法同現有的 `run.goto`。
  - `run_until_done` 讀 `quest_runner.max_tries`；`run_script_quests` 讀 `globals()[quest["runner"]].max_tries`。錯誤訊息的次數跟著上限變。
  - `run_fishing_coin_quest` 改 `@runner(goto=False, max_tries=1)`，旁邊一行 why 註解。
- 範圍外：其他任務的上限、`is_quest_done` 的判定、跨次執行的付款紀錄。

### 主要取捨
- 上限寫在裝飾器，不加進 `rank_quests.csv`：上限取決於執行器花什麼，不是任務列的屬性。
- `run_script_quests` 達上限時照舊 raise，整個排程停下，後面的任務不跑。讓使用者先看是判定錯還是真的沒完成。
- 「未完成，重跑」移到上限檢查之後才印。否則釣魚金幣會先印「重跑」再 raise，但其實沒重跑。其他任務只差在第 4 次 raise 前少印這一行。
- 上限只管同一次執行：raise 後再下一次指令，會再付一次。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 ✅ | `runner` 加 `max_tries`，兩個迴圈讀它，釣魚金幣設 1，調整印出順序 | `tasks/rank_quest.py` | 已定位 | M | 離線測試（見下） | 釣魚金幣 3 次 → 1 次；其他不變 |
| 2 ✅ | 收尾：刪 BACKLOG 條目、更新 DEV_LOG、歸檔本 note、commit 並 push | `notes/` | — | L | `git status` | — |

## 驗證方式
臨時腳本換掉任務欄函式與執行器 body（假物件），不連遊戲、不花釣魚金幣，跑完即刪：
1. 釣魚金幣、一直未完成：兩個迴圈各只呼叫 body 1 次就 raise。
2. 其他執行器（例：`run_stage_quest`）、一直未完成：兩個迴圈各呼叫 3 次才 raise。
3. 釣魚金幣第 1 次就完成：不 raise。
4. 列出所有執行器的 `max_tries`：只有釣魚金幣是 1。

## 完成條件
- [x] 上面 4 個情境都通過（2026-12-26，離線；未實機）。
- [x] BACKLOG 對應條目已刪，已 commit 並 push 到 `main`。
