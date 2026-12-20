# 027 「使用生命淨水」執行器：從城鎮進煉金術工房合成成功的果實

Status: done（2026-12-20）

## Changelog
### 新增生命淨水執行器：接取後從城鎮進煉金術工房，按次數合成成功的果實
- Added: `misc.craft_success_fruit(count)`、`rank_quest.run_life_water_quest(goal)`、`main.py` 任務 `run_life_water_quest`、`craft_success_fruit`。
- Added: 設施選單、煉金術工房、合成確認與結果的 points 與 coords。

> 總覽見 [013](../013-rank-quest-automation.md)，同類執行器見 [025](025-magic-oven-quest.md)、[026](026-ring-option-quest.md)。

## Why
排名任務「使用生命淨水2」（使用生命淨水 ×10，`done_by_script`）還沒有執行器。

## What
- 合成「成功的果實」一次用 10 個生命淨水，合成數 = ⌈任務次數 ÷ 10⌉（使用者提供）。
- 流程：設施 → 煉金術工房 → 果實分頁 → 拖到清單底 → 最後一格「成功的果實」→ 數量 +（從 1 開始）→ 合成 → 確認 → 確認 → X。
- 不用綠色箭頭（使用者判斷從城鎮進最方便），`accept_quest(goal, goto=False)`。

## 已知事實：錄影 `runs/trace-20261220-161554`
- 「成功的果實」在果實分頁最後一格；捲到底時捲軸黃條在 (538,445)，實機拖 3 次到底。
- 設施選單與主畫面同時命中 `is_quest_home`（選單沒蓋住任務圖示）。

## 驗證紀錄
- 離線：新 point 只在預期畫面命中。
- 實機：`run_life_water_quest('使用生命淨水')` 接取 → 合成 1 個 → 回城 → `is_quest_done` 印「已完成」。數量 + 鈕（次數 > 10 時才用到）未實機。
