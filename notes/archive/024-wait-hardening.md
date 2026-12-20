# 024 等待機制強化：可調逾時、問答偵測、城鎮點擊重點、委託次數回讀

Status: done（2026-12-20）

## Changelog
### 等待機制強化：wait 可調逾時、即興問答跳視窗暫停、城鎮首點改點到有反應為止、委託次數回讀
- Added: `vision.wait_ready`／`wait_any` 的 `timeout` 參數；`_poll` 偵測即興問答（`QUIZ_POINTS`）時跳置頂視窗暫停，按確定後重新計時。
- Added: `inp.click_until(name, *ready)`：3 秒沒反應就重點，看到轉圈就不重點；任務圖示、「開始冒險」改用它。
- Added: 點位 `is_adventure_portal`、`is_prepare_team_btn`、`is_team_tab1_sel`、`is_team_first_sel`；座標 `team_tab1`；OCR 區域 `delegate_count`。
- Changed: `change_team_to_goddess`／`change_team_to_delegate` 合併為 `change_team(tab)`；`team_goddess_group` 改名 `team_first_slot`。
- Changed: `delegate_battle` 等結算改用 `wait_ready(timeout=...)`；按「+」後 OCR 回讀次數，不符就 raise。
- Changed: `misc.detected_question` 共用 `vision.QUIZ_POINTS`；`DIGITS_CONFIG` 移到 `vision`。
- Removed: `battle.TOWN_SETTLE` 與 7 處 `inp.wait(10.0)`；確定回城處改等 `is_quest_home`。

> 使用者指定編號 023，但 `archive/023-quest-recognition-fix.md` 已占用，依規則用 024。

## Why
BACKLOG A 區四條等待相關問題：
1. `wait_ready`／`wait_any` 逾時寫死 60 秒，`delegate_battle` 只好自寫等待迴圈（沒有 loading 檢查）。
2. 隨機「即興問答時間」彈窗會讓流程盲點下去。
3. 回城後寫死 `inp.wait(10.0)`／`TOWN_SETTLE` 共 9 處，每次白等 10 秒。
4. `change_team_to_goddess` 與 `change_team_to_delegate` 重複；委託按「+」後沒回讀次數，點擊被吞會少打。

## 大方向
- **目標一句話**：等待一律走 `vision._poll`（可調逾時、偵測問答）；城鎮第一下點擊改「點到有反應為止」，拿掉固定 10 秒。
- **範圍內**：`core/vision.py`（timeout、問答）、`core/input.py`（新 `click_until`）、`battle.py`、`daily.py`、`rank_quest.py` 的回城等待與首點、換隊合併、委託次數回讀。
- **範圍外**：戰鬥中的輪詢（`vision.see` 迴圈）不偵測問答；`misc.detected_question`（JJC 用）不動；問答自動作答。
- **主要取捨**：
  - 問答 → 暫停（跳置頂 MessageBox，使用者答完按確定才繼續），不 raise：每日流程可接著跑。
  - 回城不等主畫面，改由下一個流程的第一下用 `click_until` 重點：不必知道每個戰鬥模式返回後停在哪個畫面。
- **預期結果形式**：回城到開任務欄的時間從固定 10 秒變成「實際能點的時間」；問答出現時跳視窗而非亂點。

## 完成條件
- 離線：`_poll` 餵 009.png 會跳視窗；視窗關掉後餵一般畫面能正常返回。
- 實機：主畫面 `click_until("adventure", "is_adventure_portal")` 與 `open_rank_tab` 一次成功。
- 實機：委託一關（2 次）後立刻 `open_rank_tab`，重點機制把任務欄打開，log 記下第幾下才有反應。
- 實機：委託對話框按「+」後回讀次數正確；換隊在戰鬥準備畫面切到分頁 1／2 都確認選中。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | `_poll`/`wait_ready`/`wait_any` 加 `timeout`；`delegate_battle` 等結算改用它 | `vision.py`、`battle.py` | 已讀 | L | import + 實機委託 | 不變 |
| 2 | `_poll` 偵測問答 → MessageBox 暫停 | `vision.py` | 009.png | M | 離線餵圖 | 預期變化：問答跳視窗 |
| 3 | `inp.click_until`；任務圖示、冒險鈕改用；刪 `TOWN_SETTLE` 與 7 處 `wait(10.0)` | `input.py`、`battle.py`、`daily.py`、`rank_quest.py` | 已讀 | M | 實機委託後開任務欄 | 預期變化：少等 10 秒 |
| 4 | 合併換隊為 `change_team(tab)` | `battle.py`、`rank_quest.py`、`points.json`、`coords.json` | 需實機取點 | L | 實機戰鬥準備畫面 | 不變 |
| 5 | 委託「+」後 OCR 回讀次數 | `battle.py`、`regions.json` | 需實機取區域 | M | 實機委託對話框 | 預期變化：次數不對就補按／報錯 |

## Decisions
- 問答判斷只用四個名次鈕（`vision.QUIZ_POINTS`），`misc.detected_question` 共用同一份；1067 張存檔截圖只有 009 命中。
- 城鎮「開始冒險」打開的是**冒險入口畫面**（五個傳送門＋底部列），不是 `is_adventure_menu`（目標箭頭打開的冒險畫面）。新增 `is_adventure_portal`（上方綠色票券圖示，城鎮沒有）。`is_quest_home` 在城鎮與冒險入口都命中。
- `battle_return`（返回城鎮）後一律 `vision.wait_ready("is_quest_home")`：確定已回城，下一個 `click_until` 的第一下不會落在結算畫面。
- 換隊合併為 `change_team(tab)`：點分頁 → 點第一格 → 確認綠框；結尾等左側「隊伍」鈕（`is_prepare_team_btn`），因為古代訓練場的準備畫面不一定有委託鈕。
- 委託次數：按 count-1 次「+」後 OCR 讀一次（`delegate_count` 區域），不符就 raise，不自動補按。
- 實測：委託 2 次回城後，任務圖示第一下就有反應（2.3 秒）；模擬第一下被吞，`click_until` 5 秒內重點成功。

## Rejected alternatives
- `click_until("adventure", "is_adventure_menu")`：點位不對，重點落在冒險入口的「果樹園」（同座標）。教訓：`click_until` 的等待點錯了，重點就會點到下一個畫面的按鈕。
- 委託「+」每按一下就回讀並自動補按（/simplify 建議）：多次 OCR 且多一個常數；讀一次再 raise 已能抓到少打。
- 問答改用 hook 從 vision 移出（/simplify altitude 建議）：使用者指定放在 `_poll`，暫不搬。
