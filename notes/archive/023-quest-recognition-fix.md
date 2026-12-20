# 023 排名任務辨識修正：確認比標題、無尾數也要比、標題 OCR 先二值化

Status: done（2026-12-20）

## Changelog
### 排名任務辨識修正：確認改比標題、無尾數目標也比尾數、標題 OCR 先二值化去陰影
- Changed: `is_quest_done(quest)` 比任務表那一列的標題；`run_stage_quest`、`run_chapter_quest`、`run_goddess_quest` 回傳該列，`run_until_done` 傳給確認。
- Changed: `read_quest_detail` 一律比標題尾數，目標各列都無尾數時第一行也必須無尾數；第二行只在有尾數列時補讀。
- Fixed: 「章節完成5」標題時好時壞讀空：`vision.read_text` 加 `threshold`，標題第一行用 `TITLE_THRESHOLD = 140` 二值化。

> 總覽見 [013](../013-rank-quest-automation.md)，確認與重跑見 [019](019-quest-done-check.md)，執行器見 [021](021-clear-stage-quest-runner.md)。
> 使用者指定編號 022，但 `archive/022-rules-layout.md` 已占用，依規則用 023。

## Why
BACKLOG A 區三條辨識問題：
1. `is_quest_done(goal)` 只比目標：章節完成1／5、團長嗎1／4 同目標不同階，另一階已完成就誤判這條完成。
2. `read_quest_detail`：目標各列都沒有標題數字時不比數字，同目標新分階（如「完成第2季皇宮2」）會被認成舊列。
3. 「章節完成 5」標題 OCR 時好時壞：同一畫面一張讀到、一張讀空。

## 大方向
- **目標一句話**：確認任務完成改比任務表那一列（標題）；目標無尾數時 OCR 標題也必須無尾數；標題 OCR 前先自己二值化去掉陰影。
- **範圍內**：`rank_quest.is_quest_done`、`run_until_done`、三個執行器回傳該列；`read_quest_detail`；`vision.read_text` 加門檻參數。
- **範圍外**：`accept_quest` 只看目標選第一條未完成的（同目標兩階都未完成時選哪條）；目標列 OCR 也改二值化。
- **主要取捨**：二值化只用在標題第一行。全面二值化（Otsu）讓多數字讀錯；第二行數字二值化後讀不到。
- **預期結果形式**：`scan_rank_quests` 認得「章節完成5」；`is_quest_done(row)` 只認同一條。

## 完成條件
- 離線：存下的 30 張任務對話框，標題尾數全部讀對（含 4 張章節完成5，現行讀法 2 張讀空）。
- 離線：任務表暫時拿掉某列標題尾數，該對話框回 unknown。
- 實機：`scan_rank_quests` 認得清單所有任務（含章節完成5）。
- 實機：`is_quest_done` 對章節完成1、章節完成5 回 True；對同目標的假標題（章節完成3）回 False。

## 根因（第 3 條）
- 同一張「章節完成 5」，兩張截圖最大像素差 6／255，卻穩定一張讀到、一張讀空；左右上下移動裁切結果不變。
- Tesseract 內部二值化把標題的灰色陰影併進筆畫，字變成實心黑塊，辨識落在邊緣，整行被丟掉（`--psm 6`／`7` 都一樣，`--psm 13` 讀得到但前面多「。」）。
- 放大後自己用固定門檻二值化，只留字芯（灰階約 73）、丟掉陰影：門檻 120–160 讀對全部 30 張的尾數，100 與 180 都有讀錯 → 取 140。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 ✅ | `read_text` 加 `threshold`；標題第一行用 140 | `core/vision.py`、`tasks/rank_quest.py` | — | M | 離線 30 張尾數；實機 `scan_rank_quests` | 章節完成5 認得 |
| 2 ✅ | `read_quest_detail` 目標無尾數時，OCR 第一行也要無尾數 | `tasks/rank_quest.py` | — | H | 離線：拿掉某列尾數 → unknown；30 張其餘照常 | 新分階變 unknown |
| 3 ✅ | `is_quest_done(row)` 比標題；執行器回傳該列，`run_until_done` 傳給確認 | `tasks/rank_quest.py` | — | M | 實機：章節完成1／5 回 True，假標題回 False；`run_until_done` 配假執行器 | 只認同一條 |

## 結果
- 離線：30 張對話框標題尾數全對（現行讀法章節完成5 有 2／4 張讀空）；拿掉「準備戰鬥1」「完成雄偉的皇城！1」的尾數後兩張都回 unknown。
- 實機：`scan_rank_quests` 兩次都認得章節完成5；`is_quest_done` 章節完成5／1 回 True，假標題章節完成3 回 False；`run_until_done` 配假執行器印「已完成」。
- 精煉：第二行補讀從 `read_title_number` 參數移回 `read_quest_detail`。`/code-review` 兩條既有問題記進 BACKLOG。

## Decisions
- 第一行尾數用 `title_number(第一行)`，不走第二行：單行標題會被第二行區域讀到「第2季」的 2。
- 二值化門檻 140（可用範圍 120–160 的中間）。

## Rejected alternatives
- 全面 Otsu 二值化（原尺寸算門檻再放大）：章節完成5 讀得到，但多數標題、目標字讀錯。
- 放大倍率改 2：這張讀得到，但只是換一個邊緣點，沒解決陰影。
- `--dpi`：無效。
