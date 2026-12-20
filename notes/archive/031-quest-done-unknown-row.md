# 031 已完成組裡讀成 unknown 的列：重讀一次，仍 unknown 就停下

Status: done（2026-12-20）

## Changelog
### 確認任務完成時，已完成組裡讀不出的列重讀一次，仍讀不出就停下，不再當成未完成而重跑
- Changed: `is_quest_done` 已完成對話框讀成 unknown 時重抓畫面再讀一次；仍 unknown 就 raise `RuntimeError`。

> 確認流程見 [019](019-quest-done-check.md)，比標題見 [023](023-quest-recognition-fix.md)。

## Why
`is_quest_done` 走已完成組時，`read_quest_detail` 回 None 的列會被跳過。目標那條剛好讀錯，走到未完成組就回 False，`run_until_done` 整條重跑而多打（耗肉、耗時）。

## 大方向
- **目標一句話**：已完成組裡讀到 unknown → 重讀一次；仍 unknown 就 raise，不當成未完成。
- **範圍內**：`rank_quest.is_quest_done`。
- **範圍外**：`read_quest_detail` 本身的辨識率（團長嗎5 第二行數字另在 BACKLOG）；未完成組的 unknown（走到未完成就停，不影響判斷）。
- **主要取捨**：寧可停下也不重跑。代價：已完成組有任何一條穩定 unknown（如團長嗎5），所有確認都會停，直到任務表或辨識修好。
- **預期結果形式**：unknown 時印重讀；仍讀不到 raise `RuntimeError`，訊息帶截圖路徑（`read_quest_detail` 已印）。

## 完成條件
- 離線：已完成對話框 + unknown 截圖 → raise；第一次 None、重讀讀到目標 → True；讀到別條 → 繼續走。
- 實機：對一條已完成未回報的任務跑 `is_quest_done` 回 True，不領取。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 ✅ | `is_quest_done` 已完成且 row 為 None 時重讀，仍 None 就 raise | `tasks/rank_quest.py` | — | M | 離線：替換 `walk_rank_rows`／`open_row`／`close_dialog`，`vision.grab` 回 `data/screens` 截圖；實機一條已完成任務 | 讀錯時停下 |

## 結果
- 離線（團長嗎5 的 unknown 截圖 + 英雄淨化4 截圖，替換走訪與抓圖）：兩次 unknown → raise；重讀讀到目標 → True；重讀讀到別條 → 繼續走、遇未完成回 False；正常讀到 → True 不重讀。
- 實機：`is_quest_done(變更戒指副選項1)` 回 True（已完成未回報，沒領取）；`海瑟拉最佳垂釣者` 走到第 3 列未完成回 False。今天已完成組沒有 unknown，raise 分支實機未跑到（BACKLOG C 區）。
- 精煉：比對拿掉多餘的 `row and`。`/simplify` 其餘建議跳過（見 Decisions）；`/code-review` 無發現。

## Decisions
- 重讀抓新畫面，不重用 `open_row` 的那張：同畫面兩張截圖 OCR 結果會不同（023）。
- 重讀放在 `is_quest_done`，不給 `open_row` 加旗標：只有確認需要停下，掃描與接取照常容忍 unknown。
