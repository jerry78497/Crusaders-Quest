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

- [coding] 點方塊 QTE 未求解，目前只等逾時：題目每次不同，要讀目標組與下排 8 格顏色再搜尋點法；點錯與不點同樣是張力從頭來，解出來拉得比較快（事實與 5 題樣本見 `notes/archive/005-fishing-qte.md`）— `fishing.py:pull_the_fish` — 2026-12-20
- [coding] 煉金術工房自己寫了一份按 + 的迴圈，且沒核對數量，點擊被吞會少做；改用 `inp.set_count`，要先截圖定出數量的 OCR 範圍 — `misc.py:craft_success_fruit` — 2026-12-26

## B. 等任務（清單出現該任務時順便做）

- ⚠ 派遣進化英雄支援領主：接任務後 `run_hero_support_quest` 送出 ★4 英雄、任務計數未實機；047 起篩選依 `evolved` 切換並改排序 ▲，篩選與排序的點擊都沒實機（專業支援英雄1 跑時狀態已對，沒點到）。跑過進化英雄後，下次專業支援英雄也要看切回支援英雄篩選 — `misc.py:support_lord_heroes` — 2026-12-25
- 使用1連鎖方塊：`run_chain_quest` 計數規則沒和遊戲對過（3連鎖 2026-12-24 接任務實機完成）；1連鎖方塊的基本功很重要1、3、4 照 wiki 補，未實機，接任務跑一次看 `is_quest_done` — `rank_quests.csv`, `battle.py:CLICK_COUNTS` — 2026-12-23
- 正在繼承中。團長2、3：照 wiki 補（升 2、3 級），目標文字沒看過，若不是「繼承」會變 unknown；`inherit_hero` 連續繼承 2 次以上也未實機 — `rank_quests.csv`, `misc.py:inherit_hero` — 2026-12-28
- 編制隊伍（目標「編制隊伍」1 次）：沒有執行器，表裡暫記 `too_hard_to_script`；任務出現時錄一次操作再寫 — `rank_quests.csv` — 2026-12-30
- 造訪故鄉4（目標「英雄返回」1 次）：沒有執行器，表裡暫記 `too_hard_to_script`；要先確認「英雄返回」會不會失去英雄，再決定要不要寫 — `rank_quests.csv` — 2026-12-30

## C. 等狀態（遊戲出現該狀態時順便做）

- [coding] 委託次數已是 5 卻讀成空白，原因不明（24 次重試重現不了）；`set_count` 已改成重讀 3 次並存 `runs/count_misread-*.png`，再出現時看截圖找原因 — `input.py:set_count` — 2026-12-29
- popo 賣入場券時：`buy_from_popo` 買入場券未實機（鑰匙付款已實機）— `popo_merchant.py:buy_visible` — 2026-12-28
- 委託提早結束、popo 沒出現（滿倉或肉不足）：`farm_popo` 逾時 raise、不重刷，未實機 — `popo_merchant.py:farm_popo` — 2026-12-28
- 加倍日：`complete_all` 加倍日分支（紫金一起領）未實機；非加倍日留紫金已實機（046）— `rank_list.py:complete_all` — 2026-12-25
- 換行標題（團長嗎4）出現時：實機標題分數若低於 0.5 會變 unknown（表外任務擋下回 unknown 已於 2026-12-24 實機正常）— `rank_list.py:read_quest_detail, TITLE_MIN_RATIO` — 2026-12-24

- [coding] 「Hot time 獎勵」視窗會蓋住主畫面，流程在 `wait_ready` 逾時中斷（2026-12-27 18:00 出現一次；時段另有 08:00、12:00）— `core/vision.py:wait_ready` — 2026-12-27
- 果實超過 300：`prepare_stage` → `sell_fruits` 正常賣出未實機 — `stage.py:prepare_stage`, `inventory.py` — 2026-12-20
- 釣魚中跳即興問答：`detect_cast_rod` 跳小窗提醒未實機 — `fishing.py:detect_cast_rod` — 2026-12-20
- 打關卡／競技場時跳即興問答：`check_battle_ready`、`check_JJC_tickets` 的暫停未實機（古代訓練場進場已實機）— `battle.py` — 2026-12-25

## D. 排程框架（設計題，先對齊大方向再開 note）

> 來源：013 大框架、017 處理矩陣。

- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_list.py:reject_plain` — 2026-12-20
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise — `core/vision.py` — 2026-12-20
