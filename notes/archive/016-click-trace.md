# 016 tools.trace：手動玩時每次點擊自動存截圖與座標

Status: done（2026-12-12）

## Changelog：新增 tools.trace，手動玩時每次點擊自動存截圖與座標
### Added
- `tools/trace.py`：Vysor client 區內左鍵按下時，存 `NNN.png`（乾淨）、`NNN_mark.png`（準星），並在 `trace.csv` 記 `n, x, y, dt`；Ctrl+C 結束。
- README 指令表與架構地圖加上 `tools.trace`。
### Changed
- `core/input.py`：畫準星抽成 `mark_frame(frame, xys)`，`_checkpoint` 與 trace 共用（輸出 pixel 不變）。

### 結果
- 使用者實點測試通過：每次點擊都有兩張圖與一筆紀錄，準星位置正確，VS Code 上的點擊不記。

## Why
- 收集新 task 的流程畫面，目前靠 `tools.snap` 手動截圖加口述座標，慢且容易漏。
- 第一個用途：[015](015-rank-quest-recognition.md) 要收 10~20 張任務詳情框截圖。

## What（大方向）
- **目標**：`python -m tools.trace` 執行後，使用者在 Vysor 上每按一次左鍵，就存一張截圖並記一筆「座標 + 距上次秒數」。
- **作法**：輪詢 `win32api.GetAsyncKeyState(VK_LBUTTON)`（每 10 ms），偵測到按下就 `vision.grab()`。不加新套件（`pynput` 未安裝）。
  - 截圖時機 = 按下瞬間，畫面是「被點的那一頁」，遊戲還沒反應。
- **放哪**：`tools/trace.py`，與 `snap`、`probe` 同層；座標換算用 `window.client_rect`。
- **範圍內**：左鍵按下、Vysor client 區內的點擊（區外忽略）；每次存乾淨圖 + 準星圖；Ctrl+C 結束。
- **範圍外**：拖曳軌跡、長按時間、右鍵、鍵盤；自動轉成 `coords.json` / task 程式碼。
- **預期結果**：`runs/trace-YYYYMMDD-HHMMSS/` 內有 `001.png`（乾淨）、`001_mark.png`（準星）…，以及 `trace.csv`（`n, x, y, dt`）。

## 完成條件
- 使用者實際點幾下，每次點擊都有一張截圖和一筆座標/時間紀錄，座標與截圖上的位置一致。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|
| 1 | 把 `_checkpoint` 的畫準星迴圈抽成 `inp.mark_frame(frame, xys)`（trace 是第 2 處用到） | `core/input.py` | L | 同一張圖新舊寫法輸出 pixel 相同 | 不變 |
| 2 | 新增 `tools/trace.py`：輪詢左鍵 → grab → 存兩張圖 + 寫 csv | `tools/trace.py` | M | 使用者實點 5 下，對照 csv 與準星圖 | 新工具 |

## Decisions
- 每次點擊存乾淨圖 + 準星圖兩張；輸出放 `runs/trace-時間/`；Ctrl+C 結束；Vysor 外點擊忽略（使用者決定，2026-12-12）。

## Rejected alternatives
