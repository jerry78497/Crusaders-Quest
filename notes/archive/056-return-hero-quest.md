# 056 排名任務「英雄返回」：只送低星一般英雄回王國

Status: 📦 done（2026-12-30）

## Changelog
### 「造訪故鄉」任務改由執行器送低星英雄返回王國
- **Added**：`misc.return_heroes(count)`；`rank_quest.run_return_hero_quest`（`max_tries=1`）；`main.py` TASKS `run_return_hero_quest`、`return_heroes`；`coords.json` 8 個、`points.json` 23 個。
- **Changed**：`rank_quests.csv` 造訪故鄉4 改 `done_by_script`。

## Why
原本是 `too_hard_to_script`。使用者低階英雄很多，可以送回；錄影示範送 5 隻，實際隻數看任務。

## 流程（錄影 `runs/056-return-hero/`）
英雄 → 排序 ▲ → 篩選：星級＋橘色卷軸 → 返回王國 → 點第一排前 N 隻 → 決定返回 → 確認 → 榮譽確認 → 還原篩選與排序 → X 回城。

## Decisions（2026-12-30）
送回不能復原，所以有三道檢查，任一不符就停住：
- 篩選疊加：`learn_skill` 會留下 ★4 與卷軸篩選，疊上橘色卷軸會列出 LV40 ★4。先關這兩個，左下鈕確認是「無篩選」圖示才開橘色卷軸。
- 排序 ▲：最少星的先送（比照支援英雄）。錄影用的是 ▼（送 ★3）。
- 確認框：一般英雄列亮，傳說／契約／進化／隱藏列都是 0 位才按確認。

## 驗證
- 離線：錄影與實機截圖的色點判讀符合各畫面。
- 實機預演停在確認框：選到 ★1 LV1，一般英雄 1 位。
- 實機完整跑 `run_return_hero_quest`：接取、送回 1 隻、任務判定完成。
- 實機停在確認框：先開 ★4 與卷軸篩選，執行器自己關掉；選第一排 8 隻，一般英雄 8 位、其他 0 位（使用者確認通過，未按確認）。

## Rejected alternatives
- 篩選選單的「初始化」：只清搜尋文字，不清篩選。
