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

- [coding] `is_quest_done` 只比目標：同目標不同階（章節完成1／5、團長嗎1／4）或留到加倍日的紫金會誤判完成；`accept_quest` 已回傳該列，可改比標題（清單有已完成未回報的同目標任務即可實機驗）— `rank_quest.py:is_quest_done` — 2026-12-20
- [coding] 「章節完成 5」標題 OCR 時好時壞：裁切幾乎相同一張讀到一張讀空，`--psm 7` 也一樣（清單有這條就能掃描重現）— `rank_quest.py:read_title_number` — 2026-12-20
- [coding] 目標各列都沒有標題數字時不比數字，遇到同目標新分階（如「完成第2季皇宮2」）會誤認（離線截圖可驗）— `rank_quest.py:read_quest_detail` — 2026-12-20
- [coding] 回城後寫死 `inp.wait(10.0)` 還有 7 處，應改用 `battle.TOWN_SETTLE`；更根本是 `open_rank_tab` 點任務圖示沒反應就重點，就能拿掉固定等待（主畫面即可驗）— `battle.py`、`daily.py`、`rank_quest.py:open_rank_tab` — 2026-12-20
- [coding] `vision.wait_ready`/`wait_any` 逾時寫死 60 秒，`delegate_battle` 只好自寫等待迴圈（沒有 loading 檢查）；可加 `timeout` 參數（委託任一關即可驗，耗肉不耗次數）— `core/vision.py:_poll` — 2026-12-20
- [coding] `change_team_to_goddess`（固定等待）與 `change_team_to_delegate`（取色等待）流程相同，可合併（戰鬥準備畫面即可驗）— `battle.py` — 2026-12-20
- [coding] 委託次數按「+」後沒回讀，肉不夠或點擊被吞時會少打而不報錯（委託任一關即可驗）— `battle.py:delegate_battle` — 2026-12-20
- 隨機彈出「即興問答時間」：至少偵測到就停下並跳提醒視窗，不再盲點（離線可用 `runs/trace-20261220-111853/009.png`）；作答可能要接 AI 判讀 — 全專案 — 2026-12-20
- [coding] `exclamation_mark` region 舊格式與 `img_matching.rect_to_region` 不一致，寬度會變負數（目前未被呼叫）— `imgproc.py`, `img_matching.py` — 2026-12-11

## B. 等任務（清單出現該任務時順便做）

- 錄製執行器（`tools.trace`）：使用領主技能（團長嗎1／4）、使用1連鎖方塊、捕魚、使用火爐、使用神奇火爐、轉換戒指選項、改造武器大成功 — `rank_quest.py` — 2026-12-20
- 021 精煉後「章節清單看到頂端就停」未實機（任一「完成章節關卡」任務）— `battle.py:goto_cheapest_chapter_stage` — 2026-12-20
- 「完成火山關卡」走 `run_stage_quest` 未實機 — `rank_quest.py:run_stage_quest` — 2026-12-20

## C. 等狀態（遊戲出現該狀態時順便做）

- 果實超過 300：`prepare_stage` → `sell_fruits` 正常賣出未實機 — `battle.py:prepare_stage`, `inventory.py` — 2026-12-20
- 委託時「使用推助器」有勾（加速器 ON 的關卡）：取消勾選未實機 — `battle.py:delegate_battle` — 2026-12-20
- 加倍日：領取依稀有度（加倍日全領，平日只領藍；目前 `complete_all` 全領），需 EVENT 截圖 — `rank_quest.py:complete_all` — 2026-12-20

## D. 排程框架（設計題，先對齊大方向再開 note）

> 來源：013 大框架、017 處理矩陣。

- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_quest.py:reject_plain` — 2026-12-20
- 接取 `done_by_script` 的排程（單條接取已有 `accept_quest`）：價值高的先接，一次接一個，執行完才接下一個；無框的等放棄次數用完才執行；任務欄至少留 1 格 — `rank_quest.py` — 2026-12-20
- 每完成一條任務後，檢查並放棄新出現的無框任務 — `rank_quest.py` — 2026-12-20
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise — `core/vision.py` — 2026-12-20
