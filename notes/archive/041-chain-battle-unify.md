# 041 連鎖打法統整：chain1/2/3 併成一個 `chain_battle`，1/2/3 連鎖與特殊技能共用一個執行器

Status: done（2026-12-23）

## Changelog
### 連鎖打法統整成 chain_battle，1/2/3 連鎖與特殊技能共用 run_chain_quest
- Added: `battle.chain_battle` + `CLICK_COUNTS`（1/2/3 連鎖、特殊方塊計數；特殊方塊優先點）；`rank_quest.fight_training_4`、`run_chain_quest` + `CHAIN_QUESTS`；csv「使用特殊技能3」填 runner。
- Changed: 靈魂要塞從盲點改成讀畫面；`run_goddess_quest` 走 `fight_training_4`；次數不夠一律回城重打（2 連鎖原本 raise）。
- Removed: `chain1_battle`、`chain2_battle`、`chain3_battle`、`run_chain2_quest`（`main.py` 任務改名 `run_chain_quest`）。

> 方塊判讀見 [008](008-block-queue-reading.md)，2 連鎖見 [029](029-chain2-quest.md)，女神任務見 [018](018-goddess-quest-runner.md)。

## Why
- `chain1_battle`、`chain2_battle`、`chain3_battle` 各寫一套迴圈，結束判斷、空格等待、女神領主點法都重複，且行為不一致：chain1 盲點不讀畫面；chain2 女神不驗證、不重試；chain3 只有帶目標時才驗證女神。
- 排名任務「使用特殊技能」（×15）已登記 done_by_script，但沒有打法：要點圓形特殊方塊並計數。

## What
- `battle.chain_battle(window, leader_color=None, kind=None, target=0, block_dx=0)` 取代三個函式。
  - `window`（點哪種）：1 / 2 / 3 格視窗內留隊長色、其他先點；視窗內全是隊長色就點 block0 發動。window 1 永遠點 block0，不看隊長色。
  - `kind`（怎麼數）：`"goddess"`（女神點下去有生效才算），或 `CLICK_COUNTS` 的鍵：`chain1`（block0 單獨一塊）、`chain2`（剛好 2 個隊長色）、`chain3`（3 個隊長色）、`special`（點掉一個 `s`；前 3 格有 `s` 就先點它）。
  - `target`（數到幾）：數到之前不放領主；回傳計數。
- `rank_quest.fight_training_4(window, kind, target, goddess_slot)`：古代訓練場-4、隊伍 1、（選女神）、關 Auto、打、回城，回傳計數。
- `rank_quest.run_chain_quest`：`CHAIN_QUESTS` 目標 → (window, kind, 倍率)，涵蓋 使用1/2/3連鎖方塊、使用特殊技能；取代 `run_chain2_quest`。`run_goddess_quest` 也走 `fight_training_4`。
- 範圍外：`JJC_battle`（畫面與結束判斷不同）、`read_blocks`／`pick_target`、1/3 連鎖任務的標題與數量登記（等任務出現）。

## 完成條件
- 三種連鎖、女神任務、特殊技能共用 `chain_battle`。
- 女神戰鬥、靈魂要塞、原初之火、2 連鎖、特殊技能各實機一次正常。
- BACKLOG 統整條、2 連鎖條、使用特殊技能條驗完一起刪。

## Decisions（使用者 2026-12-23）
- 靈魂要塞改讀畫面（不再盲點）；女神生效驗證只在女神任務做。
- 特殊技能任務打和 1/2/3 連鎖任務同一關（古代訓練場-4、隊伍 1、隊長九尾狐綠）；點掉一個圓形方塊算一次。
- 1/3 連鎖任務順便接上同一個執行器（計數規則未經真任務驗證）。
- 次數不夠一律印訊息回城、交給 `run_until_done` 重打（2 連鎖原本 raise）。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|
| 1 ✅ | `chain_battle`，呼叫端改用它，刪 chain1/2/3；抽 `fight_training_4` | `battle.py`、`rank_quest.py` | H | 離線假畫面選塊：通過 | 行為不變，靈魂要塞改讀畫面 |
| 2 ✅ | `CLICK_COUNTS`（1/2/3 連鎖、特殊）；`run_chain_quest`；csv、`main.py` | `battle.py`、`rank_quest.py`、`rank_quests.csv`、`main.py` | H | 離線假畫面計數：通過 | 新功能 |
| 3 ✅ | 實機：女神、特殊技能、2/1/3 連鎖，都用 `.body(row)` 不接任務（使用者 2026-12-23） | — | — | 跑完回城、計數達標 | — |
| 4 | 實機：靈魂要塞、原初之火（2026-12-23 已打過，移到 BACKLOG A 區） | — | L | 日常跑完 | 不變 |

## 驗證紀錄
- 離線：假畫面序列測 1/2/3 格選塊、女神／2 連鎖／1 連鎖／3 連鎖／特殊計數，與舊邏輯及預期一致。
- 實機 2026-12-23，5 場都用 `.body(row)` 不接任務，全部跑完回城：

| 戰鬥 | 計數／目標 | 時間 |
|---|---|---|
| 女神（席魯尼絲 10） | 13/13 | 157 s |
| 特殊技能 15 | 16/15 | 96 s |
| 2 連鎖 15 | 23/20 | 114 s |
| 1 連鎖 15 | 27/15 | 82 s |
| 3 連鎖 15 | 16/15 | 182 s |

- 腳本計數沒有和遊戲的任務計數對過（不接任務）。
- `/code-review` 疑慮「圓形方塊點後重讀仍是 `s`、一下算兩次」：特殊技能目標 10 實機，使用者目視放領主前點掉 10 個，與 log `special 10/10` 一致，沒有多算。
- 中途失敗兩次，都和改動無關：兩條席魯尼絲已完成待領，`start_quest` 找不到；`change_team` 時跳即興問答，60 秒逾時。
