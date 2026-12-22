# 038 排名任務「派遣進化英雄支援領主」：從領主頁篩選 ★4 進化英雄，選第一排前 N 隻送出

## Changelog

### 登記 18 條排名任務，新增進化英雄支援、好友英雄、使用肉、煉金術執行器，修正接取對話框誤判與準備畫面卡住
- Added: `misc.support_lord_heroes`／`run_hero_support_quest`（領追加支援獎勵、篩 ★4、選第一排、確認、跳動畫）；`run_friend_hero_quest`（章節 1 肉關，換隊伍 2 後第 1 格換好友，依序試 5 格，Auto 打完）；`run_meat_quest`；`run_alchemy_quest`；rank_quests.csv 18 列；main.py `support_lord_heroes`、`friend_hero_battle` 等入口
- Changed: `battle.disable_auto()` → `set_auto(on)`
- Fixed: `is_rank_accept_dialog` 改取「受」字筆畫（舊點在字緣，未接任務被當成可領取）；`is_chapter_list_top` 改取標題框暗底（花紋點只剩 0.89）；`prepare_stage` 改等 VS 紅字（陣容缺好友空位時委託鈕變灰會卡住）

Status: done

## Why

新登記的「進化英雄前往支援2」（派遣進化英雄支援領主 ×2）沒有執行器，數量會隨階數變多。

## What

- 流程 `misc.support_lord_heroes(count)`：主畫面 領主 → 領主支援 → 篩選「支援英雄」→ 選第一排左起 count 隻 → 決定支援 → 確認 → 跳過動畫 → X → X 回主畫面。放 `misc.py`（其他小任務，301 行）。
- 執行器 `rank_quest.run_hero_support_quest`（goto=False，從主畫面走）；csv 補 runner。
- 不在範圍：「追加支援獎勵」按鈕（使用者：不管它）。

錄影：`runs/trace-20261222-212227`（使用者手動，未接任務）。

### 畫面事實

- 進化英雄 = 篩選 ★4（LV40 四星），不是「支援英雄」（雜魚戰鬥機器人；使用者第一次錄錯）。進化英雄派一隻少一隻，試跑只到「決定支援」前。
- 篩選可疊加、狀態有時保留有時重置（錄影 1 支援英雄原本就亮；錄影 2 結束時 ★4 亮，下次進來卻暗）→ 支援英雄亮就關、★4 暗才開，點完等狀態。
- 「追加支援獎勵」亮著時篩選面板打不開，先領（獲得獎勵視窗按確認）。
- 篩選面板開著時，點英雄格只會關面板、不選英雄。
- 選到的格子出現橘框；只登記第一排 5 格，count > 5 就 raise（使用者：選第一排左起）。

## 完成條件

- 實機：支援英雄版整條跑通（領獎、篩選、選格、確認、動畫、回主畫面）；★4 版試跑到選好 2 隻（2026-12-22）。使用者：換成正確英雄即可，不再驗。
- 未實機：接任務後 `run_hero_support_quest` 計數 2/2（今天任務已用掉）→ BACKLOG B。

## 步驟

| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證 | 輸出 |
|---|---|---|---|---|---|
| 1 | 座標與取色點 | coords.json, points.json | L | probe 錄影截圖 | 新點只在對應畫面命中 |
| 2 | 流程＋執行器＋csv runner | misc.py, rank_quest.py, rank_quests.csv, main.py | M | 實機跑 | 任務 2/2 |
