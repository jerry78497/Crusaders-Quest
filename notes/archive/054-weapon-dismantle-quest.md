# 054 排名任務「武器分解」：每輪選清單前 4 把以內，分解多輪，不需要滑動

Status: 📦 done（2026-12-26）

## Changelog
### 「武器分解」任務改由執行器分解低星武器，每輪最多 4 把
- **Added**：`misc.dismantle_weapons(count)`；`rank_quest.run_weapon_dismantle_quest`（`max_tries=1`）；`main.py` TASKS `run_weapon_dismantle_quest`、`dismantle_weapons`；`coords.json` 11 個、`points.json` 11 個。
- **Changed**：`rank_quests.csv` 武器分解1～4 改 `done_by_script`。

`dismantle_weapons(count)` 從主畫面進裝備，篩「未裝備＋一般」、星級由低到高，每輪最多分解 4 把（清單一頁看得到的列數），直到滿 count 把再回城。武器分解1～4（1、2、3、10 把）改由 `run_weapon_dismantle_quest` 執行。

## Why
武器分解原本是 `too_hard_to_script`，因為一次選多把要滑動清單，而滑動不穩定。分解後清單會往上補，所以重複選前 4 列就不用滑。

## What
- 範圍內：`tasks/misc.py`（流程，和其他裝備流程同檔）、`tasks/rank_quest.py`（執行器）、`main.py`、`data/coords.json`、`data/points.json`、`data/rank_quests.csv`。
- 範圍外：戒指與刻印石的分解、中級分解（2,500 金幣）。

## 流程（錄影 `runs/054-weapon-dismantle/`，19 次點擊）
裝備 → 篩選選單 → 未裝備 → 一般 → 關選單 → 排序改 ▲ →〔選擇分解 → 點前 N 列 → 分解 → 確認普通分解 → 跳過動畫 → 結果確認〕重複 → X 回城。

## Decisions（2026-12-26 使用者）
- 每輪最多 4 把：10 把 = 4＋4＋2。
- 不限制星級：低星用完就照順序分解 ★4、★5。
- 離開裝備後篩選會重置；同一次進入內，分解後篩選與排序都保留（錄影 019），所以只設一次。
- `max_tries=1`：武器分解後拿不回來，判定讀錯時不重做（同 053）。
- 實機測試用 5 把（4＋1）。

## Rejected alternatives
- OCR「已選取的裝備」數字：讀取範圍偏 5 px 就把 3 讀成 34。改成逐列看底色變藍，被吞的點擊一樣會停下。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 線索 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|---|
| 1 | 座標、判讀點、流程、執行器、任務表 | 上列 6 檔 | 錄影 | M | 判讀點對錄影 19 張；離線重播點擊順序 | 4 列任務有執行器；其他不變 |
| 2 | 實機分解 5 把 | — | — | L | 持有數 -5、回到主畫面 | 武器少 5 把 |
| 3 | 收尾 | `notes/`、README | — | L | `git status` | — |

## 完成條件
- [x] 判讀點在錄影 19 張只命中該命中的畫面。
- [x] 實機 `python main.py dismantle_weapons 5` 跑完 4＋1 並回主畫面，持有數 421 → 416（2026-12-26，49 秒；第一輪是「分解大成功」，同一顆確認鈕）。
- [x] 接任務實機：武器分解1 計數 0/1 → 1/1，`is_quest_done` 判定完成（2026-12-26）。
