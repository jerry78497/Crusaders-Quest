# 057 排名任務「編制隊伍」：建一隊、放 3 隻、再刪掉

Status: 📦 done（2026-12-31）

## Changelog
### 「編制隊伍」任務改由執行器建立隊伍後刪除
- **Added**：`misc.form_team()`；`rank_quest.run_team_quest`（`max_tries=1`）；`main.py` TASKS `run_team_quest`、`form_team`；隊名範本 `data/img/team_name_q.png`；`coords.json` 11 個、`points.json` 13 個。
- **Changed**：`rank_quests.csv` 編制隊伍改 `done_by_script`。

## 流程（錄影 `runs/057-form-team/`）
英雄 → 隊伍編制 → ＋ → 手機鍵盤打 q → 確定 → 確認 → 放前 3 隻 → 垃圾桶 → 刪除 → X → X 回城。

## Decisions（2026-12-31 使用者）
- 完成條件不明：使用者照錄影做到放完英雄，任務有完成。
- 加刪除步驟，避免重複解任務讓隊伍滿 16 隊。刪除是否影響完成判定未驗證（見 BACKLOG）。
- 刪除不能復原：垃圾桶上方隊名比對到 `q` 才刪。
- 驗證不接任務，只重複動作。

## 驗證
- 離線：隊名範本對 `q` 0.0，對「女神」「全自動」約 0.13（門檻 0.01）。
- 實機跑 `form_team`：建隊、放 3 隻、刪除、回城。
