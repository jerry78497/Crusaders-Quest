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

- [coding] `is_battle_start` 曾在關卡標題卡命中、提早 5 秒放行：門檻 0.85 偏寬（存檔截圖戰鬥中 ≥0.94、非戰鬥最高 0.86），但沒有標題卡截圖。已改連續兩次命中（間隔 0.5 秒）＋30 秒逾時 raise（日常靈魂要塞、原初之火 2026-12-23 實機正常放行、沒逾時；有沒有擋掉標題卡看不出來）；標題卡停超過 0.5 秒仍擋不住。下一步：`tools.snap` 存一張標題卡，再決定提高門檻或換點，之後把 `AUTO_SHOW_TIMEOUT` 改回 5 秒 — `battle.py:wait_until_battle_start`, `points.json:is_battle_start` — 2026-12-23
- [架構] 連鎖打法統整：`chain1_battle`、`chain2_battle`、`chain3_battle`（女神任務、使用女神技能、3 連鎖任務都走它）各寫一套，特殊技能（圓形方塊）還沒有打法；整理成同一套「點哪種、點幾次、怎麼數」的邏輯，再對應 1/2/3 連鎖、特殊技能、女神各任務，`battle.py` 已拆出 `battle_view.py`／`stage.py`（2026-12-23） — `battle.py:chain*_battle`, `rank_quest.py:run_goddess_quest/run_chain2_quest` — 2026-12-23

- [coding] `is_quest_done` 委託回城後第一次確認回 False，但任務已 30/30；之後連讀 10 次標題都正確，原因未查明（團長嗎5，`run_until_done` 會因此多跑一輪）— `rank_quest.py:is_quest_done` — 2026-12-20
- [coding] `scan_rank_quests` 同一天兩次掃描結果不同：第一次 8 條，約 10 分鐘後重掃 10 條（多了使用特殊技能3、海瑟拉最佳垂釣者!3，都在清單尾端）。可能是捲動漏讀，也可能是新任務剛好出現；另外掃描結果沒印已完成或未接取 — `rank_quest.py:walk_rank_rows/scan_rank_quests` — 2026-12-23
- [coding] 點方塊 QTE 未求解，目前只等逾時：題目每次不同，要讀目標組與下排 8 格顏色再搜尋點法；點錯與不點同樣是張力從頭來，解出來拉得比較快（事實與 5 題樣本見 `notes/archive/005-fishing-qte.md`）— `fishing.py:pull_the_fish` — 2026-12-20

## B. 等任務（清單出現該任務時順便做）

- 使用特殊技能：已登記 done_by_script 但沒有執行器，要能數圓形特殊方塊（`read_blocks` 已能分辨圓形；打法併入 A 區連鎖統整）— `rank_quests.csv` — 2026-12-23
- 派遣進化英雄支援領主：接任務後 `run_hero_support_quest` 送出 ★4 英雄、任務計數未實機（流程已分段實機）— `misc.py:support_lord_heroes` — 2026-12-22
- 使用2連鎖方塊：`run_chain2_quest` 結尾的 `wait_until_battle_end` 未實機（同樣結尾的女神戰鬥 2026-12-23 已實機：STAGE CLEAR 不點、按返回回城）— `rank_quest.py:run_chain2_quest` — 2026-12-23
- 使用1連鎖方塊、使用3連鎖方塊：目標數字不同後改認成 unknown（以前會誤認成 2 連鎖），標題與數量未登記；出現時錄製並登記 — `rank_quests.csv` — 2026-12-23

## C. 等狀態（遊戲出現該狀態時順便做）

- 果實超過 300：`prepare_stage` → `sell_fruits` 正常賣出未實機 — `stage.py:prepare_stage`, `inventory.py` — 2026-12-20
- 已完成組裡重讀仍讀不出來的列：`is_quest_done` raise 未實機（重讀成功 2026-12-23 已實機）— `rank_quest.py:is_quest_done` — 2026-12-20
- 非加倍日：`is_rank_event`（排名分頁上方 EVENT 黃字）應不命中，未實機（加倍日 2026-12-21 已驗命中）— `points.json:is_rank_event` — 2026-12-21
- 任務欄滿時接取：`accept_daily_quests` 每個標題只試一次、`start_quest` 重開仍是接取鈕就 raise，未實機；被拒時跳什麼畫面未知，`wait_ready("is_quest_panel")` 可能先卡住 — `rank_quest.py:accept_daily_quests/start_quest` — 2026-12-23
- goto 型任務接取當下就已完成：`start_quest` 改為跳過它、接下一條，未實機（假物件測試過）；單獨跑 runner 時仍會 raise「找不到可執行的任務」 — `rank_quest.py:start_quest` — 2026-12-23
- 釣魚中跳即興問答：`detect_cast_rod` 跳小窗提醒未實機 — `fishing.py:detect_cast_rod` — 2026-12-20

## D. 排程框架（設計題，先對齊大方向再開 note）

> 來源：013 大框架、017 處理矩陣。

- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_quest.py:reject_plain` — 2026-12-20
- 紫金任務留到加倍日才領：目前 `complete_all` 非加倍日也全領（`is_rank_event` 已能判斷加倍日）— `rank_quest.py:complete_all` — 2026-12-22
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise — `core/vision.py` — 2026-12-20
