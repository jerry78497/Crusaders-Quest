# 033 「捕魚」執行器：從城鎮進釣魚場，用 `fishing.fishing` 釣到任務次數

Status: done（2026-12-20）

## Changelog
### 新增捕魚執行器，並修正釣魚流程三處點擊被吃掉
- Added: `fishing.fish_from_town(count)`、`rank_quest.run_fishing_quest(goal)`、`main.py` 任務 `run_fishing_quest`、`fish_from_town`；進出釣魚場的 coords 與 points（`is_fishing_map`、`is_fishing_spot`、`is_fishing_leave_confirm`）。
- Changed: `vision._poll` 命中後再等 `MIN_CLICK_GAP` 才回傳（`wait_ready`／`wait_any` 全套用），規則寫進 `.claude/rules/click-timing.md`。
- Fixed: `pull_the_fish` 結束時放開觸控；`get_fish` 改等結算或回到等待，「繼續」用 `click_until`；`detect_cast_rod` 3 秒沒下竿就重點。

> 總覽見 [013](../013-rank-quest-automation.md)，同類執行器見 [027](027-life-water-quest.md)，稀有魚 QTE 見 [005](../005-fishing-qte.md)。

## Why
排名任務「海瑟拉最佳垂釣者!2／4」（捕魚 ×3／×7，`done_by_script`）還沒有執行器。

## What
- `run_fishing_quest(goal)`：`accept_quest(goal, goto=False)` → `fish_from_town(count)`。
- `fish_from_town`：開始冒險 → 釣魚 → 入場 → `fishing(count)` → 暫停 → 離開 → 確認 → 城鎮。

## 已知事實：錄影 `runs/trace-20261220-183559`
- 釣魚地圖記住上次選的釣魚場（南海），直接按「入場」即可。
- `is_waiting_fishing`（左邊裝備欄）在釣魚地圖也命中，要搭配 `is_fishing_spot`（右上暫停鈕）。
- 暫停 → 離開 → 確認後直接回城鎮主畫面，載入超過 `RETRY_AFTER`。
- 暫停選單中間的綠色「設定」鈕會被 `vision.is_loading` 當成 spinner，`wait_ready` 在暫停選單上永遠不會就緒。

## 實機中點擊被吃掉的三處
1. 結算「繼續」：`pull_the_fish` 可能在 `inp.press` 後 break，觸控沒放開。放開後第一下就點到。
2. 進釣魚場第一下「開始釣魚」：畫面剛畫出來 UI 未就緒（使用者判斷）。改成命中後再等 1 秒，最後一次實機不用重點。
3. 暫停選單「離開」：其實沒點，卡在 `wait_ready('is_pause3')`（見上方 spinner 誤判）。

## Rejected alternatives
- 確認離開也用 `click_until`：城鎮載入超過 3 秒，重點會點到城鎮。

## 驗證紀錄
- 離線：新 point 只在預期畫面命中（錄影 15 張 + 回城截圖）。
- 實機：任務「海瑟拉最佳垂釣者!4」經多次中斷累計 7 隻，`is_quest_done` 回 True（已完成未領）。最終版 `fish_from_town(2)` 一次跑完：進場、2 隻結算、離開回城，無任何重點。
- 未實機：最終版從接取一路跑到完成（任務已完成，等「捕魚」再出現）。
