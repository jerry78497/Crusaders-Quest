# Backlog（待處理的專案問題）

> **只收 coding 過程中發現、當下無法馬上解決的專案問題（架構、程式碼）。** 其他問題不放這裡。
> 問題解決或移進 note 後就刪掉；一個問題只放在一個地方（見 `DOC_COLLABORATION.md` §原則 1）。

---

## 規則

- **收什麼**：架構問題（模組職責不清、耦合、該拆未拆）、程式碼問題（重複邏輯、技術債、潛在 bug）。
- **不收什麼**：功能需求、操作疑問、環境設定、與專案程式碼無關的事。
- **寫法**：一條一行，寫到下次看得懂就好；細節、討論、決策一律進 `notes/<NNN>-<slug>.md`。
- **刪除時機**：
  - 已解決 → 直接刪，變更紀錄由 `DEV_LOG.md` 承擔。
  - 要正式處理 → 開 note 並把內容搬過去，這裡刪掉。
  - 部分移進 note → 只刪掉搬走的部分，不留「移到 NNN」指標（指標會隨 note 歸檔過時）。
- **收尾檢視**（`DEV_WORKFLOW.md` 步驟 6）：逐條看過，刪掉已處理的，受本次改動影響的加 `⚠` 標記並回報使用者。
- **依驗證條件分區**：每條放進「什麼時候驗得了」的區塊。歸檔 note 裡沒實機跑到的分支，也各放一行到「等任務／等狀態」，note 本身不再追。
- **開工比對**：見 `CLAUDE.md` §開工第一件事。

### 條目格式

```
- [架構|coding] 問題一句話 — `檔案:函式` — YYYY-MM-DD
```

範例：
```
- [架構] 截圖與比對邏輯散在三個模組，未集中單一入口 — `imgproc.py`, `img_matching.py`, `utils.py` — 2026-12-11
- [coding] 座標 hardcode，換解析度就失效 — `battle_tasks.py:run_battle` — 2026-12-11
- ⚠ [coding] 重試次數寫死為 3（受 003-flow-refactor 影響，待確認） — `run_flows.py` — 2026-12-11
```

---

## A. 隨時可做（不耗 RANK 次數）

- [coding] `wait_until_battle_start` 單點判讀，曾在關卡標題卡提早 5 秒放行，逾時也不 raise；目前靠 `AUTO_SHOW_TIMEOUT` 拉長到 20 秒擋住。根治：連續兩次命中才算開戰、逾時 raise，再把 Auto 逾時改回 5 秒（影響所有日常戰鬥，要實機重驗）— `battle.py:wait_until_battle_start` — 2026-12-21
- [coding] `wait_until_battle_end` 結尾看到 `is_delegated_battle_ok` 就點，但該點在 STAGE CLEAR 也命中「重新」，可能多打一場（2026-12-22 章節關卡點到 (484,425) 未觸發）；`run_goddess_quest`、`run_chain2_quest`、`play_*` 都經過它 — `battle.py:wait_until_battle_end` — 2026-12-22
- [coding] 目標比對容許數字不同：「使用3連鎖方塊」以 0.86 被認成「使用2連鎖方塊」、標題數字又剛好同為 2，排程跑了 `run_chain2_quest`（2026-12-23 剛好也完成）；3 連鎖任務還沒登記（標題、數量未知）。可考慮目標裡的數字必須相同 — `rank_quest.py:read_quest_detail` — 2026-12-23
- [架構] `battle.py` 614 行超過 600 上限：可依職責拆出「方塊／量表判讀」（read_blocks、pick_target、touch_shown、read_gauges）與「關卡導航＋委託」（goto_*、change_team、select_goddess、delegate_*），先討論再拆 — `tasks/battle.py` — 2026-12-21

- [coding] 選女神改點固定位置、不做模板辨識：選隊伍後預設女神賽拉排第一，其餘照固定順序排（使用者）；目前靠模板＋捲動，曾因捲動未停而找不到克羅諾絲 — `battle.py:select_goddess` — 2026-12-22
- [coding] 接取被拒（任務欄滿）時 `accept_daily_quests` 會一直重走、重點同一列，沒有確認接取生效 — `rank_quest.py:accept_daily_quests` — 2026-12-22
- [coding] goto 型任務接取當下就已完成時，`start_quest` 重找會跳過它回 None，排程誤以為沒有任務而結束 — `rank_quest.py:start_quest` — 2026-12-22
- [coding] `is_quest_done` 委託回城後第一次確認回 False，但任務已 30/30；之後連讀 10 次標題都正確，原因未查明（團長嗎5，`run_until_done` 會因此多跑一輪）— `rank_quest.py:is_quest_done` — 2026-12-20
- [coding] 點方塊 QTE 未求解，目前只等逾時：題目每次不同，要讀目標組與下排 8 格顏色再搜尋點法；點錯與不點同樣是張力從頭來，解出來拉得比較快（事實與 5 題樣本見 `notes/archive/005-fishing-qte.md`）— `fishing.py:pull_the_fish` — 2026-12-20

## B. 等任務（清單出現該任務時順便做）

- 煉金術工房合成（進行煉金術）：`run_alchemy_quest` 第一次實機按完設施→煉金術後仍停在任務面板，等 `is_alchemy` 逾時；同流程的生命淨水剛跑成功，疑似點擊被吞 — `rank_quest.py:run_alchemy_quest`, `misc.py:craft_success_fruit` — 2026-12-23
- 使用女神技能（與女神同行）：`run_goddess_quest` 不選女神、用隊伍原本的女神未實機 — `rank_quest.py:run_goddess_quest` — 2026-12-23
- 完成果樹園栽培（果實之王）、使用特殊技能：已登記 done_by_script 但沒有執行器；果樹園要先錄影，特殊技能要能數圓形特殊方塊（`read_blocks` 已能分辨圓形）— `rank_quests.csv` — 2026-12-23
- 派遣進化英雄支援領主：接任務後 `run_hero_support_quest` 送出 ★4 英雄、任務計數未實機（流程已分段實機）— `misc.py:support_lord_heroes` — 2026-12-22

## C. 等狀態（遊戲出現該狀態時順便做）

- 果實超過 300：`prepare_stage` → `sell_fruits` 正常賣出未實機 — `battle.py:prepare_stage`, `inventory.py` — 2026-12-20
- 已完成組裡有讀成 unknown 的列：`is_quest_done` 重讀與 raise 未實機（離線已驗）— `rank_quest.py:is_quest_done` — 2026-12-20
- 非加倍日：`is_rank_event`（排名分頁上方 EVENT 黃字）應不命中，未實機（加倍日 2026-12-21 已驗命中）— `points.json:is_rank_event` — 2026-12-21
- 釣魚中跳即興問答：`detect_cast_rod` 跳小窗提醒未實機 — `fishing.py:detect_cast_rod` — 2026-12-20

## D. 排程框架（設計題，先對齊大方向再開 note）

> 來源：013 大框架、017 處理矩陣。

- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_quest.py:reject_plain` — 2026-12-20
- 紫金任務留到加倍日才領：目前 `complete_all` 非加倍日也全領（`is_rank_event` 已能判斷加倍日）— `rank_quest.py:complete_all` — 2026-12-22
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise — `core/vision.py` — 2026-12-20
