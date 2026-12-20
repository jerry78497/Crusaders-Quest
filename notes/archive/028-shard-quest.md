# 028 「使用大難的碎片」執行器：鑑定一把陳舊武器，再把 4★ 超凡武器升到 6★

Status: done（2026-12-20）

## Changelog
### 新增大難的碎片執行器：從城鎮進裝備，鑑定陳舊武器後把 4★ 超凡武器升到 6★
- Added: `misc.ascend_weapon()`、`rank_quest.run_shard_quest(goal)`、`main.py` 任務 `run_shard_quest`、`ascend_weapon`。
- Added: 武器篩選、超凡化各畫面的 points 與 coords。
- Changed: 武器頁與戒指頁共用的 `is_ring_list`、`ring_filter_menu`、`ring_list_first` 改名為 `is_equip_list`、`equip_filter_menu`、`equip_list_first`。

> 總覽見 [013](../013-rank-quest-automation.md)，同類執行器見 [026](026-ring-option-quest.md)。

## Why
排名任務「逐漸變強的超凡武器1」（使用大難的碎片 ×500，`done_by_script`）還沒有執行器。

## What
- 照使用者錄的做法：裝備（武器頁）→ 篩選陳舊 → 第一把 → 武器升級 → 確認（250 碎片）→ 三選一選中間 → 確認 → 領取完成；再篩選超凡＋★4＋未裝備 → 第一把 → 武器升級 → 選 ★6 → 確認（1,250 碎片）→ 確認 → X。
- 共用 1,500 碎片，多於任務的 500；只升 4★→5★ 就花 500，鑑定 250（使用者選擇照錄製做）。
- 不用綠色箭頭，`accept_quest(goal, goto=False)`。

## 已知事實：錄影 `runs/trace-20261220-162350`
- 城鎮「裝備」鈕開武器頁；篩選在同一次進入內保留（第二次開選單時陳舊仍是開的）。
- 鑑定與升級的動畫不點也會自己結束（實機沒點跳過也跑通）。
- 超凡化完成的三選一，按「重新嘗試」要花 100 金色票券，腳本不按。

## 驗證紀錄
- 離線：新 point 只在預期畫面命中（`is_ascend_claimed` 也命中超凡化確認框、`is_ascend_6star_sel` 也命中清單某畫面，流程上不會在那時等它們）。
- 實機：`run_shard_quest('使用大難的碎片')` 接取 → 鑑定 → 升 6★ → 回城 → `is_quest_done` 印「已完成」。
