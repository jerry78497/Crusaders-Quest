# 039 選女神改點固定位置，不再模板比對＋捲動

Status: done

## Changelog：選女神改點固定格，刪除 8 張女神名字模板

- Changed: `battle.select_goddess(slot)` 點 `coords.json` 的 `goddess_slot_1`～`8`，5–8 先拉到底；`rank_quest.GODDESS_TEMPLATES` → `GODDESS_SLOTS`（任務目標 → 格號）
- Added: `coords.json` 8 格座標；`GODDESS_TOP_SLOTS`
- Removed: 8 張 `data/img/goddess_<name>.png`、`regions.json` 對應 8 條、`GODDESS_CELL_DY`、`vision.locate_template` 的 `blur` 參數（只有選女神用）
- 驗證：古代訓練場-4 準備畫面，每輪 `change_team(1)` + `select_goddess(slot)`，重開女神之屋第一格模板比對，8/8 正確（2026-12-23，順帶確認選九尾狐隊會換回賽拉）；使用者實機跑完整 `run_goddess_quest`，席魯尼絲3、席魯尼絲2 完成

## Why

`select_goddess` 用模板找女神名字，找不到就捲動再找；曾因捲動未停而找不到克羅諾絲（2026-12-22）。

## 女神順序（列表固定位置，複製用）

| 格 | 位置 | 中文名 | 模板名 | 任務目標 |
|---|---|---|---|---|
| 1 | 上半 左上 | 賽拉 | sera | 使用女神賽拉 |
| 2 | 上半 右上 | 菲蕾絲蒂娜 | prestina | 使用女神菲蕾絲蒂娜 |
| 3 | 上半 左下 | 亞努特 | anut | 使用女神亞努特 |
| 4 | 上半 右下 | 阿勒芙蕾 | aubrey | 使用女神阿勒芙蕾 |
| 5 | 下半 左上 | 貝拉 | bella | 使用女神貝拉 |
| 6 | 下半 右上 | 迪歐奈 | dionne | 使用女神迪歐奈 |
| 7 | 下半 左下 | 克羅諾絲 | chronos | 使用女神克羅諾絲 |
| 8 | 下半 右下 | 席魯尼絲 | sylunis | 使用女神席魯尼絲 |

「上半」= 女神之屋打開時看得到的 4 格；「下半」= 拉到底後的 4 格。

## 遊戲事實

- 隊伍會記住上次邀請的女神，且那位排第一格；但選九尾狐隊（`change_team(1)`）會自動換回賽拉，所以 `run_goddess_quest` 裡賽拉一定在第一格，順序就是上表。

## What

- `select_goddess(name)`：查上表的格號，1–4 直接點，5–8 先拉到底（拖 180 px > 最多捲 165 px，位置固定）再點。
- 8 格座標放 `data/coords.json`（`goddess_slot_1`～`goddess_slot_8`）。
- 刪除 8 張 `data/img/goddess_*.png`、`regions.json` 對應 8 條、`GODDESS_CELL_DY`。
- 範圍外：戰鬥中的女神判讀（`goddess_touch`）、`GODDESS_TEMPLATES` 的任務目標對照（值沿用模板名當 key）。

## 完成條件

- 在古代訓練場-4 準備畫面依序選 8 位女神各一次，每次都邀請到正確的女神；選完就停，不打戰鬥。
- `select_goddess` 不再用模板與捲動判讀。

## 執行步驟

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | 量 8 格座標（上半 1 張、拉到底 1 張截圖） | `data/coords.json` | AI 自己導航到女神之屋截圖 | L | 看截圖，座標落在頭像上 | 不變（只加座標） |
| 2 | `select_goddess` 改查順序表點固定格 | `tasks/battle.py`, `tasks/rank_quest.py` | — | M | 步驟 3 | 選女神行為改變 |
| 3 | 實機：臨時腳本依序選 8 位，每次選完重開女神之屋，用舊模板比對第一格是不是目標 | 臨時腳本（scratchpad） | — | M | 8/8 命中 | 預期 8/8 |
| 4 | 刪模板、`regions.json` 8 條、`GODDESS_CELL_DY`；更新 README 女神之屋那行 | `data/img`, `data/regions.json`, `tasks/battle.py`, `README.md` | — | L | `grep goddess_` 只剩 touch 與 slot | 不變 |
