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

- 每日流程回城後首點改 `click_until` 未實機：靈魂要塞／紅蓮之力回城等 `is_quest_home`，JJC／總力戰結束後直接點「開始冒險」或任務圖示（跑一次 DAILY 即可驗）— `daily.py`、`battle.py:goto_next_stage` — 2026-12-20
- [coding] `is_loading` 把畫面中央的綠色物件當成 spinner，`wait_ready` 在那種畫面永遠不就緒：釣魚暫停選單「設定」鈕、委託結果的綠色獎勵（綠色書，卡住 `delegate_battle`）— `core/vision.py:is_loading` — 2026-12-20
- [coding] `is_quest_done` 委託回城後第一次確認回 False，但任務已 30/30；之後連讀 10 次標題都正確，原因未查明（團長嗎5，`run_until_done` 會因此多跑一輪）— `rank_quest.py:is_quest_done` — 2026-12-20

## B. 等任務（清單出現該任務時順便做）

- 錄製執行器（`tools.trace`）：使用火爐、改造武器大成功 — `rank_quest.py` — 2026-12-20
- 捕魚最終版從接取跑到完成未實機（分段已驗）— `rank_quest.py:run_fishing_quest` — 2026-12-20
- `run_lord_quest` 從主畫面完整跑一次（主畫面 → 挑戰那段未實機；團長嗎1／4 也用它）— `battle.py:goto_judgment_stage3` — 2026-12-20
- 「完成火山關卡」走 `run_stage_quest` 未實機 — `rank_quest.py:run_stage_quest` — 2026-12-20

## C. 等狀態（遊戲出現該狀態時順便做）

- 果實超過 300：`prepare_stage` → `sell_fruits` 正常賣出未實機 — `battle.py:prepare_stage`, `inventory.py` — 2026-12-20
- 委託時「使用推助器」有勾（加速器 ON 的關卡）：取消勾選未實機 — `battle.py:delegate_battle` — 2026-12-20
- 已完成組裡有讀成 unknown 的列：`is_quest_done` 重讀與 raise 未實機（離線已驗）— `rank_quest.py:is_quest_done` — 2026-12-20
- 加倍日：領取依稀有度（加倍日全領，平日只領藍；目前 `complete_all` 全領），需 EVENT 截圖 — `rank_quest.py:complete_all` — 2026-12-20

## D. 排程框架（設計題，先對齊大方向再開 note）

> 來源：013 大框架、017 處理矩陣。

- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_quest.py:reject_plain` — 2026-12-20
- 接取 `done_by_script` 的排程（單條接取已有 `accept_quest`）：價值高的先接，一次接一個，執行完才接下一個；無框的等放棄次數用完才執行；任務欄至少留 1 格 — `rank_quest.py` — 2026-12-20
- 每完成一條任務後，檢查並放棄新出現的無框任務 — `rank_quest.py` — 2026-12-20
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise — `core/vision.py` — 2026-12-20
