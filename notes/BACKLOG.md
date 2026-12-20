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

## 未實作的排名任務框架（已討論、未寫成函式）

> 來源：013 大框架、017 處理矩陣與 Decisions。使用者要求暫記於此，019 完成後再逐條開 note。

- 領取依稀有度：加倍日全領，平日只領藍；目前 `complete_all` 全領（加倍日判定需 EVENT 截圖）— `rank_quest.py:complete_all` — 2026-12-20
- 放棄照處理矩陣擴大：`too_hard_to_script` 藍、無框放棄，紫金留著；目前 `reject_plain` 只看無框 — `rank_quest.py:reject_plain` — 2026-12-20
- 接取 `done_by_script` 的排程（單條接取已有 `accept_quest`）：價值高的先接，一次接一個，執行完才接下一個；無框的等放棄次數用完才執行；任務欄至少留 1 格 — `rank_quest.py` — 2026-12-20
- 每完成一條任務後，檢查並放棄新出現的無框任務 — `rank_quest.py` — 2026-12-20
- 其他 `done_by_script` 執行器（領主技能、1 連鎖方塊、捕魚、火爐、戒指、武器改造等；完成副本／章節／火山已由 021 處理），逐條用 `tools.trace` 錄製 — `rank_quest.py` — 2026-12-20
- 無人值守復原：任何一步卡住都要能回主畫面，目前 `wait_ready`/`wait_any` 只會逾時 raise；例：019 跑席魯尼絲途中跳出「即興問答時間」，盲點擊答了題，選女神時找不到模板而 raise — `core/vision.py` — 2026-12-20
- 隨機彈出「即興問答時間」：題目要看角色動態跑動作答，script 幾乎無解，可能要接 AI 判讀；至少要能偵測視窗並停下或關掉，不再盲點 — 全專案 — 2026-12-20 (我補充，目前可以偵測到視窗後先停下，彈出一個簡單視窗提醒我要驗證)
- [coding] `is_quest_done` 只比目標：已完成組裡有同目標的另一條（留到加倍日的紫金、團長嗎1/4 這類同目標不同階）會誤判完成；需讓執行器知道自己跑的是哪一列（`accept_quest` 已回傳該列，可傳給確認比標題）；章節完成1／5 同目標最容易撞 — `rank_quest.py:is_quest_done` — 2026-12-20
- [coding] 「章節完成 5」標題 OCR 時好時壞：裁切幾乎相同（平均差 0.6）一張讀到一張讀空，`--psm 7` 也一樣；讀空就認成 unknown— `rank_quest.py:read_title_number` — 2026-12-20
- [coding] 回城後寫死 `inp.wait(10.0)` 還有 7 處，應改用 `battle.TOWN_SETTLE`；更根本是 `open_rank_tab` 點任務圖示沒反應就重點，就能拿掉固定等待 — `battle.py`（goto_next_stage、restart_battle 附近）、`daily.py` — 2026-12-20
- [coding] `vision.wait_ready`/`wait_any` 逾時寫死 60 秒，`delegate_battle` 只好自寫等待迴圈（沒有 loading 檢查）；可加 `timeout` 參數 — `core/vision.py:_poll`, `battle.py:delegate_battle` — 2026-12-20
- [coding] `change_team_to_goddess`（固定等待）與 `change_team_to_delegate`（取色等待）流程相同，可合併 — `battle.py` — 2026-12-20
- [coding] 委託次數按「+」後沒回讀，肉不夠或點擊被吞時會少打而不報錯 — `battle.py:delegate_battle` — 2026-12-20
- [coding] 目標各列都沒有標題數字時不比數字，若遊戲出現同目標的新分階（如「完成第2季皇宮2」）會誤認成舊列 — `rank_quest.py:read_quest_detail` — 2026-12-20

## 架構

## Coding


- [coding] `exclamation_mark` region 舊格式與 `img_matching.rect_to_region` 不一致，寬度會變負數（目前未被呼叫）— `imgproc.py`, `img_matching.py` — 2026-12-11
