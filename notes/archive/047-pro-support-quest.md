# 047 排名任務「專業支援英雄」：共用 038 的領主支援流程，只換篩選與排序

## Changelog

### 專業支援英雄：領主支援流程加 evolved 參數切篩選，排序一律 ▲ 先送低星
- Added: 專業支援英雄1 csv 列；`support_sort_dir`、`is_support_sort_desc/asc`、`is_support_filter_star4_off`
- Changed: `misc.support_lord_heroes(count, evolved)`：篩選依 `evolved` 設成「★4」或「支援英雄」單獨開，排序切到 ▲；`run_hero_support_quest` 依 goal 有無「進化」分派

Status: done

## Why

新任務「專業支援英雄」與「派遣進化英雄支援領主」（038）走同一個英雄支援頁，只差派哪種英雄。

## What

- `misc.support_lord_heroes(count)` → `support_lord_heroes(count, kind)`，`kind`（實作為 `evolved: bool`）決定篩選：
  - `evolved`（進化英雄）：支援英雄關、★4 開（現況不變）。
  - `support`（專業支援英雄）：支援英雄開、★4 關。
  - 兩種都把排序切到升冪（▲），從星數最低的送（使用者：一律從最低開始，可能有 4～6 星）。
- 執行器：`run_hero_support_quest` 依 csv `goal` 選 `kind`，不新增執行器。
- 新點：`support_sort_dir`（508,421）、`is_support_sort_desc`（504,418 ▼黃 (231,193,51)；▲ 時暗）。
- 範圍外：第二排以後的格子（仍只登記第一排 5 格）。

錄影：`runs/trace-20261225-015742`（使用者手動，選 5 隻，篩支援英雄＋排序改 ▲）。

### 畫面事實

- 任務目標原文「派遣支援英雄支援領主」（OCR 讀成「派遺」，比對仍過）。
- 篩選與排序方向都保留到下次進來。
- 支援英雄篩選後預設 ▼：第一排是 ★5（250 友好度）；改 ▲ 後第一排是 ★3（25）。

## 完成條件

- `tools.probe` 離線：`is_support_sort_desc` 在 006（▼）命中、007（▲）不命中。
- 離線：通過（006/007/012 截圖，新點只在對應畫面命中）。
- 實機（2026-12-25）：專業支援英雄1 接任務→送 1 隻→`已完成`。篩選與排序當時已是目標狀態，切換點擊未實機 → BACKLOG B。

## 步驟

| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證 | 輸出 |
|---|---|---|---|---|---|
| 1 | 座標與取色點 | coords.json, points.json | L | probe 錄影截圖 | 新點只在對應畫面命中 |
| 2 | `kind` 參數＋執行器分派＋csv 列 | misc.py, rank_quest.py, rank_quests.csv, main.py | M | 實機跑 | 任務計數達標 |
