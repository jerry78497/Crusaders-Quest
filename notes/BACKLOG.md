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

## 架構

## Coding

- ⚠ [coding] 相似度公式對深色寬鬆，暗色背景易假命中（`is_JJC_start`、`is_lord_ready` 在主畫面皆命中；008 改用色相後方塊判定不再依賴它）— `core/vision.py:similarity` — 2026-12-11
- [coding] 有 Auto 按鈕的關卡方塊整排右移約 27 px，`is_block*` 取色點與 `battle_block*` 點擊點都對不上 — `data/points.json`, `data/coords.json`, `tasks/battle.py:play_dungeon` — 2026-12-12
- [coding] `exclamation_mark` region 舊格式與 `img_matching.rect_to_region` 不一致，寬度會變負數（目前未被呼叫）— `imgproc.py`, `img_matching.py` — 2026-12-11
