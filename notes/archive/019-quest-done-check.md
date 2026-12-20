# 019 執行器跑完回任務欄確認，未完成就重跑（上限 N 次）

Status: done（2026-12-20）

## Changelog
### 新增 run_until_done：排名任務執行器跑完回清單確認，未完成就整條重跑（最多 2 次）
- Added: `rank_quest.is_quest_done(goal)`：從清單頂端的已完成組比對目標，只認不領。
- Added: `rank_quest.run_until_done(goal, runner)`，`RUN_TRIES = 2`；`main.py` 的 `run_goddess_quest` 改走它。
- Changed: 走訪清單抽成 `walk_rank_rows()`（開頭改預設排序），`scan_rank_quests`、`accept_daily_quests` 改用。
- Changed（精煉）: 關任務欄抽成 `close_quest_panel()`；`walk_rank_rows` 排序後等清單重繪再捲動（`/code-review`）。

> 總覽見 [013](../013-rank-quest-automation.md)，起因見 [018](018-goddess-quest-runner.md)。

## Why
- 018 席魯尼絲：程式計到 10，遊戲只算 9。執行器只看自己的計數，任務停在「已接受」，不會重跑。
- 計數不準的原因未知（女神點擊會被吞），之後的 `done_by_script` 執行器也可能少算。確認要以遊戲畫面為準。

## 大方向
- **目標一句話**：執行器跑完，在清單頂端的「已完成」組裡找這條任務的目標；找到就算完成，找不到就整條重跑；最多跑 2 次，仍未完成就 raise。
- **只認不領**：確認時不按「結束」。領取歸 `manage_rank_quests`，由它依稀有度決定（紫金留到加倍日）。
- **範圍內**：
  - `rank_quest.is_quest_done(goal)`：用 `walk_rank_rows` 從頂端開對話框，`read_quest_detail` 比目標；碰到第一條不是已完成的就停。
  - `rank_quest.run_until_done(goal, runner)`：跑 `runner(goal)` → `is_quest_done` → 沒完成再跑一次。所有 `done_by_script` 共用。
  - `main.py` TASKS 的 `run_goddess_quest` 改走 `run_until_done`。
- **範圍外**：讀進度數字補差額、女神少算的原因、領取依稀有度（見 BACKLOG）。
- **預期結果形式**：任務少算時自動再打一場；正常時多花約 30 秒確認。

## 完成條件
- 實機跑一條女神任務：跑完自動回任務欄，印出「已完成」，回到主畫面。
- 未完成路徑：對一條已接受、未完成的任務呼叫 `is_quest_done`，回傳 False。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 ✅ | 抽 `walk_rank_rows()`；`scan_rank_quests`、`accept_daily_quests` 改用 | `tasks/rank_quest.py` | — | M | 實機 `scan_rank_quests`：16 次讀取全認得，走到底關閉 | 不變 |
| 2 ✅ | `is_quest_done(goal)`；`walk_rank_rows` 開頭改預設排序 | `tasks/rank_quest.py` | 清單上有已完成與已接受未完成的任務 | M | 實機：克羅諾絲（已完成第 4 條）回 True；席魯尼絲（9/10）在第 1 條未完成處停下回 False；兩次都回主畫面 | 不變（新函式） |
| 3 ✅ | `run_until_done(goal, runner)` + `main.py` 接線 | `tasks/rank_quest.py`、`main.py` | — | H（重跑判斷）／L（接線） | 實機跑席魯尼絲（原 9/10）：打一場後確認完成、沒有重跑；事後再查 `is_quest_done` 回 True | 跑完多一段確認 |

- 重跑路徑（第 2 次）未實機觸發；「未完成」判斷已在步驟 2 驗證。
- 第一次實跑途中跳出「即興問答時間」打斷流程，見 BACKLOG。

## Decisions
- 未完成 → 整條重跑（再打 count+3 次），不讀進度補差額（使用者，2026-12-20）。
- 最多跑 2 次（第一次 + 重跑一次），仍未完成 raise（使用者）。
- `GODDESS_EXTRA_USES = 3` 保留（使用者）。
- 走訪清單抽成共用函式（使用者）。提早結束的呼叫端自己關任務欄。
- 判斷要認目標，不能只看頂端有沒有已完成：頂端可能是沒回報的順帶任務、這場順帶完成的別條任務、或留到加倍日的紫金任務（使用者補）。
- 已完成組包含「結束」變灰（RANK 每日完成數已滿，如 10/10）的對話框，照樣能認，不受完成上限影響。

## Rejected alternatives
- 跑完用 `complete_all` 回報，領到就算完成：會領掉留到加倍日的紫金任務，也分不出領到的是不是這條。
- 跑之前先回報清空清單：擋不住這場順帶完成別條任務的情況。
