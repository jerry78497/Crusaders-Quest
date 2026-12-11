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

- [coding] 相似度公式對深色寬鬆，暗色背景易假命中（`is_JJC_start`、`is_lord_ready` 在主畫面皆命中）— `core/vision.py:similarity` — 2026-12-11
- [coding] 方塊顏色單點取色，primal_flames 戰鬥中 block0/1/2 有 20%/29%/40% 取樣判不出顏色（多在動畫/特效時），第 2 關多次點錯；圓形技能方塊（邊緣閃爍）幾乎無法判讀（該次 SHOW=True，但無點擊延遲、洋紅圈不蓋取色點；明天重測確認）— `tasks/battle.py:chain3_battle`, `data/points.json:is_block*` — 2026-12-11
- [coding] primal_flames 隊長判成藍，實際是綠色中間位，chain3 全程累積錯色；判不出時還會靜默回傳 orange — `tasks/battle.py:get_leader_color` — 2026-12-11
- [coding] 稀有魚「點方塊」QTE 未實作：目前只點魚竿 5 次；需依目標序列點下方 8 格（相鄰同色最多 3 消），樣本在 `runs/fishing_qte/` — `tasks/fishing.py:pull_the_fish` — 2026-12-12
- [coding] 稀有魚「往左拉」QTE 不一定成功，點方塊 QTE 期間 `is_need_pull_rod2left` 會誤判觸發拖曳 — `tasks/fishing.py:pull_the_fish` — 2026-12-12
- [coding] 手動介入 QTE 後疑似卡在 mouse down（press 後沒 release）；`ROD_POS` 硬編碼且已與 `fishing_rod`(789,401) 不同 — `tasks/fishing.py` — 2026-12-12
- [coding] `exclamation_mark` region 舊格式與 `img_matching.rect_to_region` 不一致，寬度會變負數（目前未被呼叫）— `imgproc.py`, `img_matching.py` — 2026-12-11
