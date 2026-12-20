# 030 每日完成數用完：認「用鑽石完成？」框按取消當 cap

Status: done（2026-12-20）

## Changelog
### 領取額度用完時認「用鑽石完成？」框按取消，不再卡住
- Added: point `is_rank_claim_diamond`（取消鈕橘色 (340,365)）、coord `rank_claim_cancel`（385,375）。
- Fixed: `claim_first` 點結束後多等這個框；出現就按取消、關詳情框、回傳 `"cap"`。

## Why
每日完成數用完後「結束」鈕仍是藍的，`claim_first` 照點會跳「任務新增完成：每日完成數已全部使用完畢，要使用鑽石來完成嗎？」框，原本的 `wait_any` 等不到而卡住。

## What
- 框的取消鈕橘 (255,128,80)；同一畫面原本 `is_rank_claim_dialog` 的點被壓暗成 (8,20,24)，兩者不會互認。
- 按取消後回到詳情框（`is_rank_claim_dialog`），再按 X 回任務欄。不按確認：會花 1 鑽石。
- `is_rank_claim_grey`（結束變灰）在額度用完時沒出現；保留分支，未刪。

## 完成條件與驗證
- 實機 2026-12-20（額度已用完）：`manage_rank_quests` 印 `daily completion cap reached` 並回主畫面；log 只有 `rank_claim_cancel`，沒有確認點擊。
