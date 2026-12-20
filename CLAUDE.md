# Crusaders Quest 專案規則

> 本檔只放「每個對話都要做的流程」與規則索引。領域規則放 `.claude/rules/`，遊戲事實放 README，放哪裡見 §規則放哪裡。

## 開工第一件事（每個對話開頭，動手前）

1. 跑 `python main.py scan_rank_quests`（只讀，不耗 RANK 次數）。遊戲不在主畫面就請使用者先回主畫面；`overnight` 模式下自己按 X 回主畫面。
2. 把清單對照 `notes/BACKLOG.md` 的 B 區（等任務）與 C 區（等狀態），列出今天能順便做的項目（最多 5 項），寫在第一則回覆。
3. 會用到「已完成、未回報」任務的驗證，排在 `manage_rank_quests`（會全部領掉）之前。

## overnight 模式（本專案補充）

使用者指令含 `overnight` 時，照全域 `AI_DELEGATION.md` §Overnight 模式自主做到底，遇到自己解決不了的問題才停。大方向由 AI 寫進 note 後直接往下做，不等對齊；只有不可逆或兩個方向都合理且影響大的決定才停下來問。本專案另加：
- 可以：實機跑只讀工具（`scan_rank_quests`、`tools.probe`、`tools.snap`）、跑目標任務的執行器、委託戰鬥（耗肉）。
- 不可以：`manage_rank_quests`／`complete_all`（領取）、放棄任務、賣物品（`sell_fruits` 除外，只在持有上限時）、commit／push 到 `main` 以外的 git 操作；這些停下來問。
- 停下時寫報告：做完哪些步驟、各步驟驗證結果、卡在哪與原因、遊戲目前停在哪個畫面。

## 自動載入的規則

開發規則以下列檔案為準，Claude 開啟此專案時會自動載入：

@notes/CODING_STYLE.md
@notes/COLLAB_EFFICIENCY.md
@notes/DEV_WORKFLOW.md
@notes/BACKLOG.md

`.claude/rules/*.md` 也會自動載入（用 `/memory` 可看到載入清單）。現有：`click-timing.md`（點擊間隔，寫任何會點擊的流程前必看）。

## 規則放哪裡

新規則先判斷類型，再決定位置。同一條規則只放一處（SSOT），其他地方用連結。

| 規則類型 | 位置 | 載入方式 |
|---|---|---|
| 每個對話都要做的流程（開工、overnight） | 本檔 | 自動 |
| 寫程式時一定要遵守的領域規則（例：點擊間隔） | `.claude/rules/<主題>.md` | 自動 |
| 開發流程、程式風格、待辦 | `notes/` + 上方 `@` | 自動 |
| 單一數值的由來（例：為何是 0.1 秒） | 程式碼常數旁一行 why 註解 | 讀到該程式碼時 |
| 遊戲機制、畫面事實、使用方式、架構地圖 | `README.md` | 要用時才讀 |
| 設計脈絡、被否決的方案、實驗數據 | `notes/<NNN>-*.md` | 要用時才讀 |
| 開發日誌（只增不減） | `notes/DEV_LOG.md`（不自動載入，收尾時讀） | 要用時才讀 |
| 使用者個人偏好與習慣 | memory | 自動（索引） |

判斷「該不該自動載入」：違反它會讓流程靜默壞掉（少做、點歪）→ 放自動；只是查資料用 → 放 README／notes。
