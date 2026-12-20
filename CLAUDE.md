# Crusaders Quest 專案規則

## 開工第一件事（每個對話開頭，動手前）

1. 跑 `python main.py scan_rank_quests`（只讀，不耗 RANK 次數）。遊戲不在主畫面就請使用者先回主畫面；`overnight` 模式下自己按 X 回主畫面。
2. 把清單對照 `notes/BACKLOG.md` 的 B 區（等任務）與 C 區（等狀態），列出今天能順便做的項目（最多 5 項），寫在第一則回覆。
3. 會用到「已完成、未回報」任務的驗證，排在 `manage_rank_quests`（會全部領掉）之前。

## overnight 模式（本專案補充）

使用者指令含 `overnight` 時，照全域 `AI_DELEGATION.md` §Overnight 模式自主做到底，遇到自己解決不了的問題才停。大方向由 AI 寫進 note 後直接往下做，不等對齊；只有不可逆或兩個方向都合理且影響大的決定才停下來問。本專案另加：
- 可以：實機跑只讀工具（`scan_rank_quests`、`tools.probe`、`tools.snap`）、跑目標任務的執行器、委託戰鬥（耗肉）。
- 不可以：`manage_rank_quests`／`complete_all`（領取）、放棄任務、賣物品（`sell_fruits` 除外，只在持有上限時）、commit／push 到 `main` 以外的 git 操作；這些停下來問。
- 停下時寫報告：做完哪些步驟、各步驗證結果、卡在哪與原因、遊戲目前停在哪個畫面。

開發規則以下列檔案為準，Claude 開啟此專案時會自動載入：

@notes/CODING_STYLE.md
@notes/COLLAB_EFFICIENCY.md
@notes/DEV_WORKFLOW.md
@notes/DEV_LOG.md
@notes/BACKLOG.md

## 遊戲操作規則（寫新流程前必看）

- **非戰鬥畫面的兩次點擊至少隔 1 秒**：太快的點擊會被遊戲忽略。用 `vision.MIN_CLICK_GAP`，不要寫死 0.5 之類的數字；`wait_ready`／`wait_any` 開始等之前已含這 1 秒。
- **剛回到主畫面時，點擊也會被忽略超過 1 秒**：回城後先等 `battle.TOWN_SETTLE`（10 秒）再點。
- 戰鬥中的連續點擊另有規則（間隔 0.1 秒），見 README §戰鬥：連續點擊要留間隔。
