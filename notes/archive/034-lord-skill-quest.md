# 034 「使用領主技能」執行器：委託最後的審判 STAGE 03，自動戰鬥會放領主

Status: done（2026-12-20）

## Changelog
### 新增領主技能執行器：委託挑戰「最後的審判」STAGE 03，每場約放 2 次領主
- Added: `battle.goto_judgment_stage3()`（主畫面 → 冒險 → 挑戰 → 最後的審判 → STAGE 03）、`rank_quest.run_lord_quest(goal)`（委託 ⌈次數 / `LORD_USES_PER_RUN` 2⌉ 場）、`main.py` 任務 `run_lord_quest`。
- Added: 座標 `adventure_portal_adventure`、`adventure_challenge`、`challenge_judgment`、`judgment_stage3`；取色點 `is_challenge_list`、`is_judgment_stage3_sel`。

## Why
排名任務「我問你，你就是我的團長嗎?5」（使用領主技能 ×30）沒有執行器。

## What
- 使用者錄影 `runs/trace-20261220-205935`：委託戰鬥時自動戰鬥會放領主，一場約 2 次（使用者），所以 30 次 = 15 場，每場 15 肉。
- 戰鬥段沿用 `battle.delegate_battle`；新增的只有進關卡的路線。綠色箭頭不用（`accept_quest(goal, goto=False)`）。
- `is_challenge_list` 取第一張卡（最後的審判）的卡圖暗藍，同時確認第一張卡還是它；標題旁問號筆畫只有 2 px，實機顏色偏移就漏判（第一次逾時 60 秒）。
- `is_judgment_stage3_sel` 取金色列的平坦處；原本的點落在紋理亮點上，平常色差就會超過容差。

## 驗證
- 實機：15 場委託跑完，任務 30/30 已完成（未回報）。
- 從挑戰畫面接續跑，「主畫面 → 挑戰」整段未完整跑過（第一次卡在問號判斷點，修正後沒再從頭跑）。
- 卡住兩次，不屬於本執行器：委託結果有綠色獎勵（綠色書）時 `is_loading` 誤判成 spinner，`delegate_battle` 等不到結果；跑完後第一次 `is_quest_done` 回 False，之後連讀 10 次標題都正確，原因未查明。兩者都已記進 BACKLOG。
