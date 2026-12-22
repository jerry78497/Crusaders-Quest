# 032 換行標題第二行的數字讀不到：`quest_title_line2` 上緣切掉了 5 的頂槓

Status: done（2026-12-20）

## Changelog
### 換行標題第二行數字區域上移到 y=94，團長嗎5 不再讀成 unknown
- Fixed: `quest_title_line2` 上緣 y 98 → 94，5 的頂槓不再被切掉。

## Why
BACKLOG A 區：「我問你，你就是我的團長嗎?5」第二行的 5 原圖讀空、二值化讀成 2，團長嗎5 一直是 unknown。

## 大方向
- **目標一句話**：`quest_title_line2` 上移到 y=94，讓數字整個落在區域內。
- **範圍內**：`data/regions.json` 的 `quest_title_line2`。
- **範圍外**：`read_quest_detail` 的邏輯、第二行二值化、單行標題讀到「第2季」的 2（另一條 BACKLOG）。
- **預期結果形式**：`scan_rank_quests` 認得團長嗎5。

## 完成條件
1. 團長嗎5 的離線樣本讀成 5。
2. 存檔對話框的尾數不退步（含團長嗎4 `data/screens/rank_detail_04.png`）。
3. 實機 `scan_rank_quests` 認得團長嗎5。

## 根因
- 第二行數字占 y 95–109，區域從 y=98 開始，5 的頂槓（y 96）被切掉。剩下的形狀讀空或像 2。
- 4 的頂端是斜線，被切 3 列仍讀得出來，所以團長嗎4 一直正常。
- 第一行的陰影到 y 93：區域從 93 開始會整行讀空；94、95 都讀對。取 94。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 ✅ | `quest_title_line2` y 98 → 94（h 18 不變） | `data/regions.json` | — | L | 離線：`data/screens` + `runs` 55 張比新舊；實機 `scan_rank_quests` | 團長嗎5 認得，其餘不變 |

## 結果
- 離線：55 張截圖只有 4 張變了，全是團長嗎5（unknown → 團長嗎5，含 `runs/quest_dialogs/unknown_quest-20261220-171831.png`）；其餘 23 張已認得的對話框不變，含團長嗎4。
- 實機：`scan_rank_quests` 10 條全認得，含團長嗎5，沒有新的 unknown 截圖。
- 023 的 30 張樣本沒有整組保存；本輪用現存的 27 張對話框回歸。

## Rejected alternatives
- 區域 y=93：吃到第一行陰影，4 張全讀空。
