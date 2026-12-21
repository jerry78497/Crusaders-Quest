# 036 城鎮首點不在載入中點下：總力戰回城等主畫面，click_until 點前先等轉圈消失

Status: done（2026-12-21，實機待驗，見 BACKLOG A 區）

## Changelog
### 城鎮首點不在載入中點下：總力戰回城等主畫面，click_until 點前先等轉圈消失
- Fixed: `battle.play_MaximumAttack` 點「回到城鎮」後等 `is_quest_home`。
- Changed: `input.click_until` 開頭由 `wait(MIN_CLICK_GAP)` 改成 `vision.wait_ready()`（等間隔後再等到無轉圈）。

總力戰回城後點任務圖示卡死，原因是點擊落在回城載入中。修兩層：A 總力戰回城補等 `is_quest_home`；B `click_until` 點擊前先等轉圈消失。

## Why

2026-12-21 DAILY 實機：`battle.play_MaximumAttack` 點「回到城鎮」後立刻 return，`open_rank_tab` 的 `click_until("quest_home")` 只等 1 秒就點，畫面還在轉圈，點擊被吞掉。3 秒沒反應後 `click_until` 看到轉圈，判定「點擊已生效」改等 60 秒不重點，城鎮載入完也沒人再點，逾時。

轉圈分支本身是對的（點「開始冒險」後進入載入，不能再點），錯在它分不出「點之前就已在載入」。

## What

- A：`tasks/battle.py:play_MaximumAttack` 點 `MaximumAttack_Return` 後加 `vision.wait_ready("is_quest_home")`，與其他回城流程一致。
- B：`core/input.py:click_until` 開頭 `wait(MIN_CLICK_GAP)` 改成 `vision.wait_ready()`。不給點名時 `match` 恆真，`wait_ready` 就等於「等 MIN_CLICK_GAP 後等到沒有轉圈」，不需新程式碼。
- 範圍外：回城後尚未出現轉圈的過場（黑畫面）；A 已讓總力戰不依賴 B。

## 完成條件

1. 離線：主畫面上 `vision.wait_ready()` 約 1 秒內返回。→ 1.09 秒 ✅
2. 實機：總力戰回城後打開任務面板正常（`play_MaximumAttack` → `manage_rank_quests`）。→ 當日總力戰次數已用完，移到 BACKLOG

## 步驟

| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證 | 輸出 |
|---|---|---|---|---|---|
| 1 | A：回城等主畫面 | `tasks/battle.py` | L | 讀 diff | 不變（其他流程） |
| 2 | B：點前等轉圈消失 | `core/input.py` | L | 主畫面跑 `wait_ready()` | 首點前多等至轉圈消失 |
| 3 | 實機 | — | — | 總力戰 → 任務面板 | 面板打開 |
