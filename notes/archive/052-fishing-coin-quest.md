# 052 「使用釣魚金幣」任務：到釣魚商店買 22,500 金幣 ×4，一次花 12,000

Status: 📦 done（2026-12-26）

## Changelog
### 「使用釣魚金幣」任務改由執行器到釣魚商店買金幣
- **Added**：`fishing.spend_fishing_coins`、`rank_quest.run_fishing_coin_quest`、`vision.read_pixel_number`；判定點 `is_town` 可分辨城鎮與冒險入口。
- **Changed**：「按 + 到目標次數再核對」抽成 `inp.set_count`，委託戰鬥與釣魚商店共用；貓咪與海4 改 `done_by_script`。

「貓咪與海 4」（使用釣魚金幣 10,000）由執行器完成：從城鎮進釣魚地圖的商店，買 4 份 22,500 金幣，花 12,000 釣魚金幣。實機購買成功，任務判定完成。

## Why
任務表已有這列，但標 `too_hard_to_script`，每次都要手動做。手動流程只有 11 次點擊、沒有捲動，適合自動化。

## What
- `tasks/fishing.py` 新增 `spend_fishing_coins(amount)`：城鎮 → 冒險 → 釣魚地圖 → 商店 → 購買 → 回城鎮。份數 = `ceil(amount / 3000)`。放這裡是因為入口與 `fish_from_town` 相同。
- `tasks/rank_quest.py` 新增 `run_fishing_coin_quest`，`goto=False`。
- `data/`：補商店的座標、判定點、OCR 範圍；`rank_quests.csv` 這列改 `done_by_script` 並填 runner。
- `main.py`：`TASKS` 加 `run_fishing_coin_quest`、`spend_fishing_coins`。

### 防呆
- 付款前讀三個值，任一不符就 raise：份數、品名含「金幣」、花費的釣魚金幣 = 3,000 × 份數。
- 調份數與委託戰鬥共用 `inp.set_count`（按 + 到目標次數，再 OCR 核對），從 `stage.delegate_runs` 抽出。
- 付款只點一次，不重試。付款後沒回到商店畫面就逾時 raise（金幣不足走這條）。
- 單獨執行時，`run_until_done` 判定未完成會重跑，最多 3 次，等於最多花 36,000。

### 範圍外
- 其他商品、釣魚金幣餘額檢查、貓咪與海 1～3（沒出現過，次數未知）。

## 驗證結果（2026-12-26）
- `spend_fishing_coins 10000` 實機：餘額 3,071,145 → 3,059,145，每日次數 4/50 → 8/50，結束停在城鎮。
- 之後任務顯示 10000/10000，`is_quest_done` 回 True；執行器跳過已完成的任務，沒有再付款。
- 任務應是使用者先前接的，所以「執行器接取 → 購買」沒有連續跑過；使用者同意算驗證通過。

## 完成條件
- 接任務實機跑一次，`is_quest_done` 判定完成。
- 實機花費剛好 12,000，結束時停在城鎮。

## 事實（錄影 `runs/052-fishing-coin-quest/`）
- 商品在商店左上第一格，單價 3,000，每日限購 50 次，不佔倉庫格子（使用者）。
- 購買框一開是 1 份，按 + 每次加 1 份。右下的價格鈕就是付款鈕，按下後沒有確認框，直接回商店。
- 錄影時手動買了 4 份：餘額 3,083,145 → 3,071,145。
- `is_quest_home` 在冒險入口也命中，不能用來判斷已回到城鎮。

## Rejected alternatives
- 任務詳情框的綠色箭頭：錄影沒走這條，通到哪裡未知；城鎮路徑已確認，不需要它。
- 用 `read_text` 讀花費：像素字型會讀錯（12,000 讀成 1000）。改用 `read_pixel_number`（反白、放大 2 倍、補邊、`psm 8`），3,000～12,000 四張全對；但範圍偏 1～2 px 時 9,000 會讀成 3,000，讀錯只會在付款前 raise。
