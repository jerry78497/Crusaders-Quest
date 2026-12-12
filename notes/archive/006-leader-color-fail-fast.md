# 隊長判不出時直接停下報錯

Status: done

## Changelog：隊長判不出時改為拋錯停下，不再靜默回傳 orange
### Changed
- `get_leader_color()` 三個點都不命中時 `raise RuntimeError`，取代回傳 `orange`。

## Why
`get_leader_color()` 三個點都沒命中時印「無法判斷隊長位」並回傳 `orange`。chain3 會用錯的顏色打完整場，錯誤被藏起來，事後才發現。

## What
- 改動範圍：[tasks/battle.py](../../tasks/battle.py) `get_leader_color()`，只改最後一行的 fallback。
- 判不出時 `raise RuntimeError`，訊息帶三個點名稱，風格同 `core/window.py`。
- 範圍外：不加重試、不改偵測點與門檻。

## 完成條件 (DoD)
- 三個點都不命中時拋 `RuntimeError`。
- 三個點命中時仍回傳 blue / green / orange。

## 步驟
| 步驟 | 做什麼 | 檔案 | 難度 | 驗證 | 輸出 |
|---|---|---|---|---|---|
| 1 | fallback 改 raise | `tasks/battle.py` | L | monkeypatch `vision.see` 為 False，確認拋錯 | 判不出時行為改變，其餘不變 |

## Decisions
- 判不出時停下報錯，不重試（使用者 2026-12-12 拍板）。
