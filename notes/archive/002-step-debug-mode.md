# 002 逐步 / 錄影模式：每次點擊前存一張帶準星的截圖

Status: done

## Changelog：新增 --record / --step：每次點擊前存帶準星截圖，可逐步確認

- Added: `core/input.py:_checkpoint`，`click`/`click_xy`/`drag` 送出前存 `runs/<時間>/<NNN>_<name>.png`
- Added: `main.py` 旗標 `--record`（只存圖）、`--step`（存圖後 Enter 點 / s 跳過 / q 結束）
- Changed: `.gitignore` 加 `runs/`

在 `core/input.py` 的點擊入口加檢查點。`--record` 存截圖後照常點；`--step` 存截圖後停下等確認。解決「點歪後後面連鎖出錯，查不出是哪一步」的問題。

---

## Why

- `tasks/daily.py` 的流程是「點 → 固定 sleep → 點」，中間不檢查畫面。一步點歪，後面每步都在錯的畫面上點。
- 重構後要驗證全部 task。目前缺工具定位「第幾步歪、歪多少」。
- 新增 task 時也需要同一套工具（見 §How）。

## What

**範圍內**
- `core/input.py`：`click`、`click_xy`、`drag` 送出輸入前先呼叫檢查點。
- 檢查點：抓畫面 → 在實際點擊座標畫十字準星（黑框加洋紅，任何按鈕顏色上都看得見）→ 存成 `runs/<YYYYMMDD-HHMMSS>/<NN>_<name>.png`。
- `--record`：存圖後照常點。`--step`：存圖後等終端輸入，Enter 執行、`s` 跳過、`q` 結束。
- `main.py`：解析並移除 `--step` / `--record`，有指定 task 名稱或跑 `RUN` 清單都適用。
- `.gitignore` 加 `runs/`。

**範圍外**
- 畫面斷言（點完檢查畫面是否符合預期）：有些副本一天只能打一次，無法反覆試錯。
- `press` / `release`（fishing 按住收竿）：它們是連續的時序操作，停下來確認會改變行為。

**位置**：檢查點放在 `core/input.py`。全部點擊都經過這裡，不另開模組。

## 完成條件

1. `python main.py collect_friends_reward --record` 跑完，產生 3 張圖，準星落在對應按鈕上。
2. `--step` 能逐張停下，`s` 跳過不點，`q` 結束程式。
3. 不帶旗標時行為與現在相同，不產生任何檔案。
4. `python main.py --list` 與帶參數的 task（例：`fishing 50`）照常運作。

## 驗證方式

在實機上跑 `collect_friends_reward`（3 次點擊、可重跑），打開 `runs/` 的圖目視檢查。
一天只能打一次的副本，不在本輪驗證；等每日例行跑的時候帶 `--record` 收圖。

## 執行步驟

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | 錄影模式：檢查點 + `--record` 旗標 + `.gitignore` | `core/input.py`, `main.py`, `.gitignore` | 已定位 | M | 完成條件 1、3、4 | 加 `--record` 時新增 `runs/` 截圖；沒加時不變 |
| 2 | 逐步模式：`--step` 停下等輸入 | `core/input.py`, `main.py` | 已定位 | L | 完成條件 2 | 已完成：s 跳過、q 結束、Enter 點擊均實測 |

## How：用這套工具校正與開發新 task

1. 先用 `--record` 跑，再依序翻 `runs/` 的圖，找出第一張準星偏掉的圖。
2. 用 `python -m tools.probe <截圖> --xy x,y` 量出正確座標，改 `data/coords.json`。
3. 新 task 先用 `--step` 逐步寫，跑順後再用 `--record` 留一份基準圖，存到 `data/screens/<task>/`。

## Decisions

- 2026-12-11：只做錄影與逐步兩種模式，不做畫面斷言；用 CLI 旗標切換；`runs/` 不進 git。

## Rejected alternatives

- 畫面斷言（點完輪詢 `vision.see`）：每日一次的副本無法反覆重試，補 points 的成本也高。
