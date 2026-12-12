# 012 新增每日 task：任務欄「全部完成」領每日、週獎勵

Status: done（2026-12-12）

## Changelog：新增 collect_quest_reward，任務欄等畫面特徵領每日、週獎勵
### Added
- `daily.collect_quest_reward`：主畫面 → 任務 → 每日、週各按「全部完成」→ X，排在 `DAILY` 最後。按鈕已灰就跳過。
- `daily.wait_ready(*names)`：先等 1 秒，再每 0.1 秒查「取色點全命中且無 loading」，60 秒逾時 raise。
- `daily.is_loading(frame)`：數中央方框綠色像素判斷 loading 轉圈。
- `coords.json` 5 個 `quest_*` 座標；`points.json` 6 個 `is_quest_*` 取色點。

### 結果
- 實跑有獎可領（每日）：點全部完成，等到按鈕灰、小窗消失才切週，完成數 10→11/16。
- 實跑已領完（每日、週）：兩邊都跳過，回主畫面，4 次點擊共 5 秒。

## Why
- 每天手動進任務欄按兩次「全部完成」。
- 試做「等畫面特徵再點」取代固定秒數。

## 已知事實（截圖 `data/screens/quest_*.png`、`loading.png`）
- 綠色轉圈出現時，就算特徵已出現也不能操作。
- loading：方框 x445~515、y225~295 內綠色像素（g>r+60 且 g>b+20）516~531 個（三張轉圈角度不同）；其他畫面 0。門檻 200。
- 「全部完成」(760,165)：全領完才變灰 (155,151,138)；領獎過程中（`quest_claiming1/2`）仍是可按色。
- reward 小窗從 X 下方跳出再淡出；(850,240) 無小窗是 (86,70,56)，有小窗是 (18,14,11)。
- 非戰鬥畫面點擊後至少隔 1 秒再動作，比較保險（使用者經驗）。

## Decisions
- `wait_ready` 先放 `tasks/daily.py`；第二個 task 要用時再搬 `core/vision.py`。
- 小窗用「已消失」的正向點，讓 `wait_ready` 只需處理全命中。

## Rejected alternatives
- 單點判 loading（`is_loading_ring`）：轉圈會旋轉，單點可能漏判。
