# 037 排名任務排程：daily 之後從清單頂端往下，接一條跑一條，跑完就回報與放棄

Status: done（2026-12-22 實機：3 條任務之間各開關一次任務欄，跑到「沒有可執行的任務」）

## Changelog
### 新增排名任務排程 run_script_quests：每條任務只開關一次任務欄，接一條跑一條到沒有執行器任務為止
- Added: `rank_quests.csv` 的 `runner` 欄；`run_script_quests`、`start_quest`、`@runner(goto)`；執行器 `run_booster_quest`、`run_dungeon_key_quest`；`battle.touch_shown`（女神 TOUCH!! 字形判讀）、`GODDESS_RETRY_GAP`；`scroll_to_top`；`daily.claim_quest_tabs`、`tidy_rank_list`。
- Changed: `walk_rank_rows`、`is_quest_done` 不再自己開關任務欄；`sort_list` 結尾回清單頂端；執行器改為 `body(row)`，單獨跑照舊自己接取；`run_goddess_quest` 王提早死掉改為回城重打。
- Fixed: `accept_daily_quests` 接取後清單跳回頂端，舊版重讀同一列 y 會讀錯列；女神之屋拖動後等列表停下再比對。
- Removed: `next_script_quest`、`accept_quest`。

## Why

已有掃描、領取、放棄、單條執行器，但每條 done_by_script 都要手動指定目標。`RUN` 在 daily 後的 `manage_rank_quests` 回報完就結束，done_by_script 任務沒人接。

## 事實與規則（使用者 2026-12-21）

- 任務欄自己排好序：已完成 → 已接受 → 未接受，組內金 > 紫 > 藍 > 無框（見 [013](../013-rank-quest-automation.md) §任務欄 UI）。排程不另算優先序，從上往下找第一條可跑的即可。
- 回報不只一條：執行器常順便完成別的任務，回報時用 `manage_rank_quests` 把已完成的全領掉。
- **隔天會接手**：領取上限到了仍繼續解任務；已完成未領的留在清單，隔天第一個 `manage_rank_quests` 會領。今天領不到不算失敗。
- 無框低價值任務先放棄以刷新出高價值任務；放棄次數用完後，剩下的無框任務照樣執行。
- 任務欄至少留 1 格：一次只接一條、跑完才接下一條，自然滿足，不另寫檢查。

## What：大方向

- **目標**：新增 `rank_quest.run_script_quests()`，接在 `RUN` daily 後的 `manage_rank_quests` 之後，跑完清單上所有有執行器的 done_by_script 任務。
- **迴圈**：用 `walk_rank_rows` 從上往下找第一條「未完成、handling=done_by_script、有執行器」的任務 → `run_until_done(goal, runner)` → `manage_rank_quests`（領取全部已完成的，再放棄無框任務）→ 回到清單頂端重找；找不到就結束。
- **目標 → 執行器對應**：`data/rank_quests.csv` 加 `runner` 欄，填函式名（如 `run_stage_quest`），在 `rank_quest.py` 內用 `globals()[name]` 取得。一條任務的處理方式集中在同一列；空白表示還沒有執行器，跳過。
- **範圍內**：`runner` 欄、`run_script_quests`、`RUN` 接線（拿掉 daily 後的 `scan_rank_quests`）。
- **範圍外**：執行器失敗後回主畫面再跳下一條（BACKLOG D「無人值守復原」，另開 note）。本輪遇到失敗就照現狀 raise、整支停下。
- **預期結果形式**：`python main.py run_script_quests` 依序印出每條任務「已完成」，最後印出「沒有可執行的任務」並停在主畫面。

## 大方向 2：一條任務只開關一次任務欄（2026-12-22，待對齊）

- **目標**：`run_script_quests` 每條任務之間只開關一次任務欄（現況 5–6 次：`collect_quest_reward`、`manage_rank_quests`、`next_script_quest`、`accept_quest` 1–2 次、`is_quest_done`）。
- **一次開欄做完**：開欄 → 領每日、每週分頁 → 切 RANK → 按標題確認上一條是否完成 → 放棄無框／領取已完成／再放棄（`manage_rank_quests` 的欄內部分）→ 切回正序 → 從頂端找第一條「未完成、有 runner」→ 接取 → 按箭頭前往（或關欄回城）→ 執行器本體。
- **完成判定**：照 [019](019-quest-done-check.md) 認目標標題，不看頂端；`is_quest_done` 改成欄內版本，排在領取之前（領掉就找不到了）。沒完成 → 這輪的目標就是同一條，重跑；連續超過 `RUN_TRIES` 次就 raise。
- **欄內換步驟要回頂端**：確認完成、放棄、找目標都假設清單在頂端；接取與換排序後清單停在哪，步驟 3 實機看（使用者 2026-12-22：不確定）。
- **領取策略不變**：`complete_all` 照舊全領；紫金留到加倍日另議（使用者 2026-12-22 提出，範圍外）。
- **執行器拆兩半**：`@runner(goto=...)` 裝飾器。單獨跑 `run_x_quest(goal)` 自己開欄、用 `start_quest` 依目標接取；排程在欄內用 `start_quest` 接取後呼叫 `run_x_quest.body(row)`。goto 只寫在裝飾器一處。
- **欄內輔助函式不再自己開關欄**：`walk_rank_rows` 不開不關，由呼叫端（`scan_rank_quests`、`accept_daily_quests`、`runner` 的單獨跑入口、`run_until_done`）開關；`collect_quest_reward`、`manage_rank_quests` 各拆出欄內版本，原函式包一層開關照舊可單獨跑。
- **一併修**：`accept_daily_quests` 接取後清單跳回頂端，舊版重讀同一列 y 會讀錯列；改成每接一條就從頂端重走（使用者 2026-12-22：本輪範疇）。
- **範圍外**：登記今天 7 條 unknown 任務（使用者等本輪做完再登記；完成伊甸瓦克舊城＝stage、完成靈魂要塞＝daily）。
- **預期結果**：log 中兩條任務之間只有 1 次 `click quest_home`。

### 執行步驟 2

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | 純搬移：`walk_rank_rows` 不開不關欄，呼叫端自己開關；拆出 `collect_quest_reward`、`manage_rank_quests`、`is_quest_done` 的欄內版本，原函式包開關 | `tasks/rank_quest.py`, `tasks/daily.py` | — | L | 實機 `scan_rank_quests`，印出與今天開工時相同 | 不變 |
| 2 | `@runner(goto)` 裝飾器套 13 個執行器；單獨跑照舊 `accept_quest` | `tasks/rank_quest.py` | — | M | `python main.py --list`；import 無誤 | 不變 |
| 3 | 實機看：接取後、切排序後，清單停在哪；決定回頂端的方法 | 不改碼 | 接取完成伊甸瓦克舊城（要登記成 stage，接了無妨） | H | `tools.snap` 截圖 | 事實寫進 Decisions |
| 4 | 新 `run_script_quests`：一次開欄做完全部；欄內接取與前往 | `tasks/rank_quest.py` | 步驟 3 結果 | H | 離線讀程式 | — |
| 5 | 使用者登記新任務後，實機跑 `run_script_quests` | — | 使用者登記 | M | log 數 `click quest_home`；清單上沒有剩「未完成、有 runner」 | 每條之間 1 次 |

## Decisions（實機跑時發現）

- `run_goddess_quest` 改用 `accept_quest(goal, goto=False)` 取列：舊版用目標查唯一列，席魯尼絲有 2、4 兩階就 raise，且要求手動先接取。
- 女神連點：點了沒生效（TOUCH 仍讀成亮）時，2 秒內不再點女神（`battle.GODDESS_RETRY_GAP`），繼續消方塊。實測連點 3–5 下期間沒消方塊，補師改普攻，王在 14/30 死掉（使用者：補師一直放技能就不會普攻）。
- 女神可點改看 `TOUCH!!` 字形（`battle.touch_shown`，模板 `data/img/goddess_touch.png`）：舊判讀框在女神條第 3 段上，九尾狐隊 CD 中條已滿藍，被當成可點，次數高估。新判讀要白字與黑外框同時命中，476 幀離線分界 0.28／0.40，門檻 0.35。
- 新增 `run_booster_quest`（使用加速器）：路線同領主任務（最後的審判 STAGE 03 委託），委託時打開「使用推助器」，場數＝任務次數（使用者）。`delegate_battle` 加 `booster` 參數，預設關，既有呼叫不變。
- `run_script_quests` 每輪開頭先 `collect_quest_reward` 再 `manage_rank_quests`：執行器常順便完成每日／週任務（使用者）。`RUN` 改由它接手，不再單獨放 `manage_rank_quests`、`collect_quest_reward`。不放進 `open_rank_tab`：那會讓只讀的 `scan_rank_quests` 也領獎，且 `accept_daily_quests` 接「完成每日任務」前就先領掉每日獎勵（code-review）。
- 新增 `run_dungeon_key_quest`（使用地牢鑰匙）：古代訓練場-4、第 1 分頁第 2 格全自動隊、委託場數＝鑰匙數 ÷ 5（使用者）。訓練場委託視窗位置不同且沒有推助器，`delegate_runs(dialog="delegate_training")` 用另一組座標。
- 欄內換步驟回頂端（2026-12-22 實機）：接取後清單重排並跳回頂端；切排序 4 次中 3 次回頂端，但接取後捲 2 列再切倒序時停在底端。切排序不可靠，`sort_list` 結尾改為往下拖到清單不動（`scroll_to_top`），所有從頂端讀的流程都先經過它。
- 女神之屋往下拖後只等 0.5 秒就截圖，克羅諾絲標籤還在滑動、沒進比對範圍而 raise；停下後分數 0.0001。改等 `battle.GODDESS_SCROLL_SETTLE`（2026-12-22 排程實機第 3 條）。
- 王提早死掉：`run_goddess_quest` 不 raise，回城交給 `run_until_done` 再打一場，遊戲內進度會累加。

## 完成條件

- 實機跑 `run_script_quests` 一次：清單上每條有 `runner` 的 done_by_script 任務都跑完並回報，沒有重跑已完成的任務。
- 跑完後清單上找不到「未完成、有 runner 的 done_by_script」任務。

## 執行步驟

| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | `rank_quests.csv` 加 `runner` 欄，依 `main.py` TASKS 現有的 `run_*_quest` 與各執行器 docstring 填入 | `data/rank_quests.csv` | 使用者：哪些 goal 用哪個執行器有沒有例外 | L | `scan_rank_quests` 照常印出（只讀 csv 不受影響） | 不變 |
| 2 | 新增 `run_script_quests()`：找目標 → `run_until_done` → `manage_rank_quests` → 重找 | `tasks/rank_quest.py` | — | H | 離線讀程式；實機跑一次 | 任務被接取並完成 |
| 3 | `main.py`：TASKS 加 `run_script_quests`；`RUN` 中 daily 後的 `scan_rank_quests` 換成它 | `main.py` | — | L | `python main.py --list` 看得到 | 不變 |
