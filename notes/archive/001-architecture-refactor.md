# 001 架構重構：座標改為 Vysor 視窗相對座標，開發改以截圖驅動

Status: done

重構完成前不加新功能。完成後：Vysor 放任一螢幕都能跑；`python main.py <flow>` 取代手改各 script 的 main；新增畫面判斷走「截圖 → 標點 → 離線驗證」。

---

## Why

- 座標存螢幕絕對值，並寫死 `x -= 1920`。Vysor 從副螢幕移到主螢幕後全部失效。
- `import utils` 就找視窗、讀 JSON，找不到視窗也不報錯。
- 執行方式是手改各 script 的 `__main__`，沒有單一入口。
- 取點、取色靠 `get_pos.py` 手動移滑鼠，慢且無法重現。
- 開發主力改為 Claude：Claude 看不到即時畫面，但能讀 PNG。開發流程要繞著「截圖檔」設計。

## What（大方向）

**目標**：讓座標與 Vysor 位置無關，並建立 Claude 能自行完成的取點／驗證流程。

**範圍內**
1. 座標改存「Vysor 視窗 client area 的相對座標」；點擊直接用，取色時加上視窗原點。
2. 目錄重整為 `core/`（視窗、輸入、視覺）、`tasks/`、`data/`、`tools/`、`main.py`。
3. 初始化集中在一個入口；找不到視窗直接報錯。
4. 視覺判斷改為「先截一張圖，再查多個點」：同一函式可吃即時畫面或存檔截圖，後者用來離線驗證。
5. 開發工具：`tools/snap.py`（存 Vysor 截圖）、`tools/probe.py`（列出某截圖或即時畫面上各 point 是否命中）。
6. `main.py` 用參數選 flow；全域 `esc` 中斷。
7. 刪除重複與死碼（`detected_pause` 兩份、`*_old`、實驗碼）。

**範圍外**
- 新功能。
- 各關卡的等待條件與戰鬥邏輯：只搬移不改行為，之後逐個 flow 檢視。

**主要取捨**
- flow 改寫成 Python 函式，捨棄 `flows.json` 的 `run_func` 間接呼叫。理由：Claude 寫 Python 比寫 JSON + 註冊表直接，且能用迴圈取代商店那段 20 次重複點擊。
- 取色仍為主，模板比對只用在位置會變動的圖示（如 `cast_rod`）。
- 截圖用 `mss`，Vysor 必須可見（不被遮住）。

**預期結果形式**：新目錄結構 + 2 個 tools + 遷移後的 `data/*.json`，舊檔刪除。

## 完成條件 (DoD)

- [x] Vysor 放主螢幕與副螢幕，`python -m tools.probe` 對同一畫面的命中結果相同。（副螢幕實測，命中集合與主螢幕一致）
- [x] 現有 7 個 flow 都能用 `python main.py <flow>` 啟動。（`main.py` 列表與 7 個 flow 離線比對通過；`collect_friends_reward` 實機跑完）
- [x] 至少 1 個 flow（`collect_friends_reward`）實機跑完。
- [x] 專案內不再出現 `1920`（`*.py` 內無結果）。

## Decisions

- 2026-12-11 flow 改寫成 Python 函式；等待條件只搬不改。
- 2026-12-11 視窗以標題關鍵字找（預設 `XQ`，放 config 以便換手機）。
- 2026-12-11 Vysor 為無邊框視窗（`Chrome_WidgetWin_1`），client 原點 = 視窗左上角。舊座標換算：`x - 1920`，`y` 不變。
- 2026-12-11 啟動時把視窗調回固定尺寸（`SetWindowPos`），調完檢查 client 大小，不符就報錯。
- 2026-12-11 工作在 branch `refactor/architecture`。
- 2026-12-11 參考尺寸改為 `CLIENT_SIZE = (960, 529)`（使用者手動調定，手機上較好操作）。舊座標錄於 1040×566。Vysor 鎖長寬比；標題列 38px、導航列 48px 固定，遊戲區（960×443）等比縮放。換算：`x' = (x-1920)×960/1040`，`y' = 38 + (y-38)×443/480`（主畫面 4 個按鈕已疊圖確認）。
- 2026-12-11 步驟 2 驗證：新 `similarity()` 與舊 1×1 取色公式在 2000 個隨機像素上差值為 0；完整截圖與 1×1 截圖在靜態區（標題列、導航列）完全一致。主畫面背景有動畫，驗證點不可選在背景。
- 2026-12-11 步驟 3 完成：`data/coords.json`（81 筆）、`data/points.json`（56 筆）已換算，全部座標在 960×529 內。
- 2026-12-11 模板縮小（`cast_rod` 23×20 → 21×18）**未實機驗證**：目前沒有含 cast_rod 的截圖。步驟 6 釣魚 flow 實機跑時確認；若比對失敗，改為到釣魚畫面重拍模板。
- 2026-12-11 `exclamation_mark` region 舊值 `(2111,253,55,53)` 原本被當成 (左,上,右,下)，會讓寬度變負數（見 BACKLOG）。新檔用 (x,y,w,h)。目前只有 `cast_rod` 會用到模板比對，此項暫不影響。
- 2026-12-11 主畫面背景會換主題（活動、季節），按鈕與 UI 位置不變。座標不受影響；取點仍避開背景。
- 2026-12-11 `probe home` 出現 2 個假命中（`is_lord_ready`、`is_JJC_start`）。原因是既有相似度公式對深色寬鬆（見 BACKLOG），與換算無關。依「只搬不改」不動公式。
- 2026-12-11 `flows.json` 的 drag 座標（`[2750,385,2750,200]`）與 `fishing.py` 內的 `2786-1920`、`2618-1920` 仍是舊值，留到步驟 4、6 改寫時一併換算。
- 2026-12-11 步驟 4 完成：`core/input.py`（`click`/`click_xy`/`drag`/`press`/`release`，行為同舊版，去掉 1920 偏移）；模板比對改為 `vision.find_template(frame, name)`。離線驗證：模板貼進截圖可找到、原圖找不到；未 `attach()` 就點擊會報錯。實機點擊留到步驟 6。
- 2026-12-11 步驟 5 完成：`tasks/battle.py`、`tasks/misc.py`、`tasks/fishing.py`。舊 81 個函式全部搬入，`detected_pause` 去重（保留 `tasks/misc.py`）。`fishing.py` 的 `2786-1920` 與 `bingo` 的格子角點已換算（釣魚點 `(799,415)`、拖曳終點 `(644,415)`、bingo `(262,160)`–`(518,418)`）。舊 `__main__` 區塊未搬，留給步驟 6 的 `main.py`。舊根目錄檔案保留到步驟 7 才刪，舊流程仍可用。
- 2026-12-11 步驟 6 完成：`tasks/daily.py` 7 個 flow（名稱沿用 `flows.json` key）；`main.py <name> [args...]` 可跑 flow 與單一任務（如 `fishing 50`），參數用 `ast.literal_eval` 解析；`all` 依舊 `main.py` 順序跑 7 個 flow；全域 `esc` 用 `os._exit` 立即結束。等待隨機誤差由「每個 flow 一個」改為「每次點擊一個」（範圍同為 ±0.3 秒）。離線比對 7 個 flow 的動作與等待序列與 `flows.json` 完全一致；實機 `collect_friends_reward` 成功（金幣 +20,000）。
- 2026-12-11 步驟 7 完成：刪除舊 `*.py`（含 `get_pos.py`，由 `tools/probe.py` 取代）與舊 `*.json`。保留 `rect_capture.png`、`img/`（`blue_block`、`orange_block` 無程式引用，待使用者決定）。
- 2026-12-11 換手機不寫遷移工具。同長寬比 → 套上式；不同長寬比 → UI 重排，依截圖重新取點。逐個 flow 檢視時為每個點補 `screen` 欄位（取點的截圖名），讓重拍清單可查。

## 執行步驟

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | 找視窗、調固定尺寸、取 client 原點；存截圖工具 | `core/window.py`, `tools/snap.py`, `config.py` | 橫向參考尺寸（使用者開遊戲後量） | M | 跑 `snap`，Claude 讀 PNG 確認是遊戲畫面 | 新檔，舊行為不變 |
| 2 | 截一張圖查多點；點位可對即時畫面或 PNG | `core/vision.py`, `tools/probe.py` | — | H | `probe` 對步驟 1 截圖，命中點與畫面內容一致 | 新檔，舊行為不變 |
| 3 | 遷移資料：座標依 Decisions 換算公式轉成 960×529，搬到 `data/`；模板圖同比例縮小；region 改 `data/regions.json` | `data/coords.json`, `data/points.json`, `data/regions.json`, `data/img/` | — | L | 反算比對新舊每筆誤差 ≤1px（實測 0.53px）；target_rgb、tolerance 不變（實測相同） | 資料數值改變 |
| 4 | 點擊、拖曳、按下／放開改用相對座標 | `core/input.py`, 模板比對移入 `core/vision.py` | — | M | `python -c` import 通過；步驟 6 實機驗 | 新檔 |
| 5 | 任務函式搬到 `tasks/`，改 import，刪重複與 `*_old` | `tasks/*.py` | — | L | 全部模組 import 通過；`grep 1920` 無結果 | 不變（純搬移） |
| 6 | flow 改 Python；`main.py <flow>`；全域 `esc` 中斷 | `tasks/daily.py`, `main.py` | — | M | `main.py --list` 列出 7 個 flow；實機跑 `collect_friends_reward` | 執行方式改變 |
| 7 | 刪舊檔，跑 DoD | 根目錄舊 `.py`/`.json` | — | L | DoD 全勾 | 不變 |

## Rejected alternatives

（目前無）
