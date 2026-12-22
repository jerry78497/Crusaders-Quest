# 018 排名任務執行器 1：「使用女神○○」三條共用 `run_goddess_quest`

Status: done（2026-12-20）

## Changelog
### 新增 run_goddess_quest：排名任務「使用女神」三條共用執行器，女神計數達標才放領主
- Added: `rank_quest.run_goddess_quest(goal)`，流程為古代訓練場-4 → 換女神隊 → 選女神 → 開戰 → 關 Auto → 三消到女神達標（+3 緩衝）→ 領主過關 → 返回城鎮。
- Added: `battle.goto_ancient_training_4`、`change_team_to_goddess`、`select_goddess`、`disable_auto`、`goddess_used`。
- Added: 8 個女神名字模板 `data/img/goddess_*.png`；`vision.locate_template`（回傳位置，`blur=True` 容忍半像素位移）；`inp.save_frame`。
- Changed: `chain3_battle` 加 `goddess_target`（女神計數、達標前不放領主）與 `block_dx`；`read_blocks` 加 `block0_right`；`inp.click` 加 `dx`。預設值行為與舊版相同。

> 總覽見 [013](../013-rank-quest-automation.md)，任務分類見 [017](../017-rank-quest-accept.md)。這是第一個 `done_by_script` 執行器。

## 結果
- 用法：`python main.py run_goddess_quest "'使用女神席魯尼絲'"`（需在主畫面、任務已接受）。參數是任務目標字串，次數查 `rank_quests.csv`，女神查 `rank_quest.GODDESS_TEMPLATES`。
- 實機：克羅諾絲（分步）、席魯尼絲（整條）跑通。亞努特（30 次）未實機跑過。
- 未決：席魯尼絲計到 10、任務只算 9，原因不明。先用 `GODDESS_EXTRA_USES = 3` 緩衝（`todo:` 標記在 `rank_quest.py`）。

## Why
- 任務表 3 條女神任務流程相同，只差女神與次數，寫一個執行器共用。
- 順便切出之後任務可共用的零件：換隊、選女神、關 Auto、可控技能的戰鬥迴圈（「使用領主技能」可沿用）。

## 已知事實
- 關卡：古代訓練場-4。路徑 開始冒險 → 地牢 → 資源地牢 → 古代訓練場 → 第 4 關 → 戰鬥準備（錄製 `runs/018-ancient-training-4`）。
- 隊伍：第 1 分頁第 1 格「女神」補師隊，隊長九尾狐（綠色）。攻擊力低，Boss 在放領主前不會死；關卡無時間限制。
- 女神之屋：開啟時列表在頂端。頂端 sera、prestina、anut、aubrey；往下滑後 bella、dionne、chronos、sylunis。被選中的女神會移到第一格，所以用名字模板找，不用固定座標。照點「夥伴邀請」，不判斷「同行中」。
- Auto：遊戲沿用上一場設定。開＝綠、關＝棕，判定點 (118,431)。開戰時技能列可能還在滑入，同一狀態要連續讀到兩次才採信。
- 方塊列：這關左邊有 Auto 鈕，整排右移 28 px（block0 右緣 854，一般關卡 826），`AUTO_LAYOUT_DX`。
- 女神點擊會被吞（錄製 13 次只生效 10 次）。生效時 TOUCH 約 0.5 秒內消失；後半場約 0.5 秒又充滿，所以點完要立刻輪詢，不能等下一輪。

## Decisions
- 入口走主畫面固定路徑，不用任務詳情的綠色箭頭：不是每條任務都有，且女神任務在這關最好打（使用者）。
- 一場打滿；女神計數＝點了且 TOUCH 1 秒內消失。輪詢後重新抓畫面再點方塊，避免用 1 秒前的判讀。
- 領主在女神計數達標前不放。目標＝任務次數 + 3；計數低於任務次數才 raise。
- 隊長顏色寫死綠色，不跑 `get_leader_color`（固定隊伍，使用者確認）。
- 名字模板一律英文檔名（cv2 讀不了中文路徑），英文名採英文站官方寫法；比對前 3×3 模糊：對的 ≤ 0.0039、錯的 ≥ 0.0152，門檻 0.01。
- 女神打完不換回（使用者）。

## Rejected alternatives
- 逐像素模板比對：同一名字在不同格差半像素，漏判。
- 選女神先往上滑再往下滑：列表開啟時一定在頂端，往上滑多餘；滑動起點 x=288 落在兩欄間縫，改 240。
- `disable_auto` 改用 `vision.wait_any`：`_poll` 會把畫面中央的綠色治療特效當成 loading 圈，可能卡 60 秒。
- 方塊點擊改 `inp.click_xy`：會多按住 0.05–0.1 秒，拖慢既有戰鬥。
- 依 Auto 鈕自動判斷方塊列位移、`blur` 與共用 region 寫進資料：要動共用機制，其他關卡未驗證，留待有第二個 Auto 關卡時再做。
