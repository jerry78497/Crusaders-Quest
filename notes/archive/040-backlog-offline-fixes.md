# 040 BACKLOG 離線可修的項目：不開遊戲改完，實機驗證留在 BACKLOG

Status: done（2026-12-23，overnight）

## Changelog：BACKLOG 離線修 4 項並拆 battle.py，實機驗證留在 BACKLOG

- Fixed: `wait_until_battle_end` 只在委託結果點確認，STAGE CLEAR 不再誤點「重新」
- Fixed: 任務目標只比數字相同的 csv 目標，1/3 連鎖不再被認成 2 連鎖
- Fixed: `start_quest` 接取後用 `reopen_row` 確認生效，接取即完成時改接下一條；`accept_daily_quests` 每個標題只試一次
- Changed: `wait_until_battle_start` 連續兩次命中才放行，30 秒逾時 raise 並存圖
- Changed: `battle.py` 拆出 `battle_view.py`（畫面判讀）與 `stage.py`（選關／準備／委託）

## Why

使用者要拿走手機並去睡覺，要求在 overnight 模式下依序處理 BACKLOG 裡不用操作遊戲的項目。需要實機驗證的留在 BACKLOG，要刪檔的留到隔天確認。

## What（大方向）

- 範圍內：A 區中能靠程式閱讀＋存檔截圖離線驗證的 coding 項目，以及 `battle.py` 純搬移拆檔。
- 範圍外：
  - D 區：改放棄或領取規則會在遊戲裡放棄任務，屬於不可逆的設計決定。
  - A 區 `is_quest_done` 首讀錯：要實機查原因。
  - 點方塊 QTE 求解、連鎖打法統整：都是改邏輯，而且要實機驗證。
- 取捨：改到戰鬥或排程行為、又無法離線驗證的地方，只做「更早、更明確地失敗」這類保守修正，再把實機驗證寫回 BACKLOG。
- 每項一個 commit。

## 執行步驟

| 步驟 | 做什麼 | 檔案 | 難度 | 驗證 | 輸出 |
|---|---|---|---|---|---|
| 1 | `wait_until_battle_end` 結尾要 `is_delegate_result` 也命中才點確認 | `battle.py` | L | `runs/` 截圖離線掃描 | STAGE CLEAR 不再點「重新」 |
| 2 | 目標比對：目標裡的數字要跟 csv 一樣 | `rank_quest.py` | M | `runs/quest_dialogs` 等截圖前後比對 | 只有 2/3 連鎖混淆的那張改變 |
| 3 | `start_quest`／`accept_daily_quests`：接取後已完成、接取被拒 | `rank_quest.py` | H | 程式閱讀＋假物件單元測試 | 不再無限重點／不再誤判沒有任務 |
| 4 | `wait_until_battle_start` 連續兩次命中、逾時 raise | `battle.py` | M | 存檔截圖序列模擬 | 標題卡單幀不再放行 |
| 5 | `battle.py` 拆檔（純搬移） | `battle.py` → 新模組 | M | import／呼叫端 grep | 不變 |

## 結果

- 步驟 1：`runs/` 全部截圖中，`is_delegated_battle_ok` 單點命中 19 張：14 張是 STAGE CLEAR「重新」或委託對話框「開始」，2 張是其他畫面，3 張是真正的委託結果。加上 `is_delegate_result` 後只剩那 3 張。`run_friend_hero_quest` 原本為了避開這個 bug 不走 `wait_until_battle_end`，這次沒改它。
- 步驟 2：177 張存檔對話框（`runs/quest_dialogs`、`runs/015-quest-dialogs-10`、`data/screens/rank_*`、`quest_*`）前後比對，只有 2 張「使用1連鎖方塊」改變：原本誤認成 2 連鎖，現在是 unknown。OCR 會把 ★6 讀成「玄6／寓6」，但數字相同，不受影響。
- 步驟 3：`start_quest` 接取後不再遞迴呼叫自己，改用 `reopen_row(title)` 重開同一列：還是接取鈕就 raise，已完成就接下一條。`accept_daily_quests` 每個標題只試一次。假物件測試 5 種情境通過：正常接取＋箭頭、接取被拒、接取即完成、無箭頭任務、daily 接取被拒。
- 步驟 4：存檔截圖裡沒有標題卡，無法離線找出它為何命中。`is_battle_start` 分數：戰鬥中 486 幀都 ≥0.94，非戰鬥最高 0.86（女神技能變暗的那幀 0.858）。只做兩件事：連續兩次命中才放行、逾時 raise 並存圖；門檻與 `AUTO_SHOW_TIMEOUT` 都不改。假畫面序列測試：一閃而過的命中被濾掉、30 秒逾時會 raise、最後一刻開戰能放行。
- 步驟 5：用 `ast` 依名稱切行範圍搬移。`battle.py` 620 → 393 行，新增 `battle_view.py`（102 行，判讀）與 `stage.py`（140 行，選關／準備／委託）。判讀模組原本要叫 `blocks.py`，但連鎖打法函式裡有區域變數 `blocks`，會遮住模組，所以改名 `battle_view`。驗證：1502 張 `runs/` 截圖新舊 `read_blocks`／`read_gauges` 結果完全相同；pyflakes 沒有新增警告；步驟 2 回歸（177 張）與步驟 3 測試重跑結果不變。
