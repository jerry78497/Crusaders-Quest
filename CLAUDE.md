# Crusaders Quest 專案規則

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
