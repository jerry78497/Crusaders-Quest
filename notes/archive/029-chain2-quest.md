# 029 「使用2連鎖方塊」執行器：古代訓練場-4 點「剛好兩個相鄰同色」的方塊並計數

Status: done（2026-12-20）

## Changelog
### 新增二消執行器：古代訓練場-4 留一個隊長方塊湊二消；換隊後改等 VS
- Added: `battle.chain2_battle(leader_color, target, block_dx)`、`rank_quest.run_chain2_quest(goal)`（目標 = 任務次數 × `CHAIN2_TARGET_FACTOR` 1.3）、`main.py` 任務 `run_chain2_quest`。
- Fixed: `change_team` 換隊後等 `is_prepare_vs`（VS 紅字）；原本等的左側隊伍鈕換隊後變紫，古代訓練場逾時。`is_prepare_team_btn` 移除。
- Fixed: 任務表「1連鎖方塊的基本功很重要2」改正為「2連鎖方塊的基本功很重要2／使用2連鎖方塊」。

> 總覽見 [013](../013-rank-quest-automation.md)，女神任務流程見 [018](018-goddess-quest-runner.md)，方塊讀取見 [008](008-block-queue-reading.md)。

## Why
排名任務「2連鎖方塊的基本功很重要2」（使用2連鎖方塊 ×15）沒有執行器；任務表原本誤登為「1連鎖」，已改正。

## What
- `battle.chain2_battle(leader_color, target, block_dx)`：使用者的做法，等於三消邏輯縮成 2 格視窗：前 2 格非隊長色先點掉，留 1 個隊長色；前 2 格都是隊長色就點 block0 發動並計數（第 3 格也是隊長色會成 3 連鎖，不計）。領主等計數達標才放，女神照常用。
- `rank_quest.run_chain2_quest(goal)`：照 `run_goddess_quest` 的流程（古代訓練場-4、隊伍 1、關 Auto），目標 = ⌈任務次數 × 1.3⌉（例：15 → 20）。原本 × 2，實機任務在開場 27 秒就完成，但領主一直留到 1:27，使用者改成 1.3。
- 3 連鎖不算 2 連鎖（使用者確認），戰鬥長度一定夠。
- 只計隊長色二消；點掉的非隊長方塊也常成二消，遊戲實際次數比計數多（使用者觀察）。

## 完成條件
- 實機：`run_chain2_quest('使用2連鎖方塊')` 跑完，`is_quest_done` 回 True。
- 任務完成後在練習模式再測（使用者建議），看計數與遊戲實際次數差多少。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|
| 1 ✅ | `chain2_battle`、`chain2_battle`、`run_chain2_quest`、`main.py` TASKS | `tasks/battle.py`、`tasks/rank_quest.py`、`main.py` | H | 實機跑任務 | 新功能 |

## Rejected alternatives
- 「看到單獨一對（任何顏色）就點，否則點 block0」：練習模式 345 次點擊只數到 39 對，大部分時間在點 block0 推進，使用者看了判定沒效率。新做法 183 次點擊數到 23 對隊長二消，另有不計數的隊友二消。

## 驗證紀錄
- 練習模式（無 Auto 鈕，`block_dx` 0）：兩種做法各跑一場，數字見上。
- 實機：接取 → 古代訓練場-4 → 換隊卡在等綠色隊伍鈕（已修為等 VS）→ 從準備畫面續跑：計數 31（點 218 下），回城 `is_quest_done` 回 True。
- `change_team` 修正後在古代訓練場準備畫面確認 `is_prepare_vs` 命中；完整從頭跑 `run_chain2_quest` 未再跑一次。
