# 003 點擊 overlay：在 Vysor 上即時顯示點擊位置與等待倒數，另可只預覽不點

Status: done

## Changelog：新增 `--show` 與 `tools.show`，在 Vysor 上即時標出點擊位置與等待倒數

**Added**
- `core/overlay.py`：透明、可點穿、置頂的 tkinter overlay（`mark`、`clear`、`countdown`）。
- `tools/show.py`：`python -m tools.show <name|x,y> [...]`，只標位置不點擊，按 Enter 結束。
- `--show`：每次點擊前畫圈 1 秒；`tap` 等待期間在右上角倒數。

**Changed**
- `core/input.py`：`mode` 改為 `modes` set，`--record` / `--step` / `--show` 可任意並用。

在 Vysor client area 上蓋一層透明、可點穿、置頂的視窗。`--show` 在每次點擊前畫圓圈預覽、點完顯示等待倒數；`tools.show` 只標位置不點擊，用來快速確認座標。

## Why

- Android「顯示觸控」不顯示 Vysor 注入的點擊，跑 task 時看不到點在哪。
- `--step` 每步要按 Enter，慢；`--record` 要事後翻圖，不即時。
- 開發新步驟時，描述按鈕 → AI 標出位置 → 使用者馬上確認，比截圖量座標快。

## What

**範圍內**
- `core/overlay.py`：tkinter 視窗在獨立執行緒跑，主執行緒用 queue 送指令。對外三個函式：`mark(xys)`、`clear()`（同步，等重畫完才返回）、`countdown(seconds)`（精確等待 seconds）。
- `tools/show.py`：`python -m tools.show <name|x,y> [...]`，標出位置，終端機按 Enter 後結束，不點擊。
- `core/input.py`：`mode` 改為 `modes`（set），讓 `--show --record` 可並用；`_checkpoint` 在 show 模式畫圓並停 `PREVIEW_SECONDS`（1 秒）再點。
- `tasks/daily.py:tap`：show 模式下，等待期間在 client area 右上角顯示倒數。

**範圍外**
- `battle.py` 等直接寫 `time.sleep` 的等待不顯示倒數。
- Vysor 視窗移動或縮放時 overlay 不跟隨（執行期間不拖視窗）。

**三個模式的分工**：`--show` 給使用者即時看；`--step` 用在不能重來的步驟；`--record` 給 AI 事後看圖。

**風險**：
- DPI：Windows 顯示縮放不是 100% 時，tkinter 與 `client_rect` 的座標可能不一致。`mss` 截圖與 overlay 都要用同一種 DPI 設定，先在步驟 1 確認。
- 真實點擊：`--show` 的驗證會真的點擊。好友流程會送禮物、消耗每日次數，所以驗證時只用 `tools.show`（不點擊），或先取得使用者同意再跑 `--show`。
- 計時：`--show` 每次點擊多 1 秒，會改變 `battle.py` 的戰鬥時序。用 `--show` 驗證戰鬥流程沒有意義，戰鬥驗證仍用 `--record` / 無旗標。
- 執行緒：overlay 必須是 daemon thread，`esc` 的 `os._exit` 才能正常結束程式。

## 完成條件

1. `tools.show friend_close` 在好友視窗的關閉鈕上畫圈；滑鼠點圓圈中心能關掉好友視窗（證明可點穿）。
2. `--record`、`--step` 行為不變。
3. `collect_friends_reward --show`：每次點擊前 1 秒出現圓圈，點完顯示倒數，task 正常完成。
4. `--show --record` 可並用。

## 執行步驟

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | overlay 模組 + 只預覽工具 | `core/overlay.py`, `tools/show.py` | 已定位 | H | 完成條件 1（使用者目視） | 新工具；既有行為不變 |
| 2 | `mode` → `modes` set | `core/input.py`, `main.py` | 已定位 | L | 完成條件 2：`--step` 全跳過 + `--record` 跑一次 | 不變 |
| 3 | `--show`：點擊前畫圈 + 預覽停頓 | `core/input.py`, `main.py` | 已定位 | M | 完成條件 3、4 前半 | 加 `--show` 時每次點擊多 1 秒 |
| 4 | `tap` 等待倒數（含 `overlay.countdown`） | `core/overlay.py`, `tasks/daily.py` | 已定位 | L | 完成條件 3、4 | 加 `--show` 時顯示倒數 |

## Decisions

- 2026-12-11：`--show` 不取代 `--step`，三模式並存；預覽在「點擊當下」而非預告下一步（task 是一般函式，無法預知下一步）。
- 2026-12-11：DPI 確認為 96（100%），overlay 與 `mss` 座標一致（截圖驗證圓圈像素在 (569,464)），不另設 DPI awareness。
- 2026-12-11：`overlay.countdown` 延到步驟 4 才加，步驟 1 無法單獨驗證它（不留鷹架）。
- 2026-12-11：`_checkpoint` 順序為 record 截圖 → show 畫圈 → step 詢問；先截圖才不會把圓圈拍進 record 圖。`--show` 單獨使用時不寫 `runs/`。
- 2026-12-11：`clear()` 為同步（等 overlay 重畫完才返回），否則下一次 `vision.grab()` / `see()` 可能拍到殘留圓圈或倒數（code review 發現）。
- 2026-12-11：`--step --show` 並用時，圓圈保留到 Enter/s/q 回答後才清；`mark` 不再自帶秒數，停頓由 `_checkpoint` 控制。
- 2026-12-11：`countdown` 等待精確秒數（非整數秒），`--show` 的時序與無旗標相同，只多每次點擊前的 1 秒。
- 2026-12-11：預設值拍板 — 預覽停頓 1 秒；`tools.show` 停到按 Enter（不限時）；倒數固定在 client area 角落（不蓋按鈕）。

## Rejected alternatives

- 開啟 Android「顯示觸控」：只顯示實體觸控，看不到 Vysor 注入的點擊，無法設定改變。
- 倒數顯示在點擊位置旁：會蓋住剛點的按鈕附近畫面，改用固定角落。
- 預告「下一步」的位置：task 是一般 Python 函式，執行到點擊時才知道要點哪裡，無法提前得知。
- `inp.wait(seconds)` 共用等待 helper（把 show 倒數下沉到 input 層）：目前只有 `daily.tap` 一處用，違反「helper ≥2 處」；待 battle/misc 要倒數時再抽，見 BACKLOG。
- `--show` 取代 `--step`：`--show` 會自動往下跑，無法用在不能重來的副本（每日一次）。
