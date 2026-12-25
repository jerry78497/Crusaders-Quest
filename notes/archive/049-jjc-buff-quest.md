# 049 準備戰鬥1/2/3 改成 done_by_daily：有任務才在競技場第一場買 3 個額外效果

Status: 📦 done（2026-12-25）

## Changelog
### 準備戰鬥任務改由 DAILY 順便完成，競技場第一場買 3 個額外效果
- **Added**：`battle.select_JJC_buffs`、`battle.want_JJC_buffs`；偵測點 `is_JJC_add_block_on`、`is_JJC_block_create_speedup_on`、`is_JJC_SP_recover_on`。
- **Changed**：準備戰鬥1/2/3 改 `done_by_daily`；`accept_daily_quests` 看到未完成的準備戰鬥就設 `want_JJC_buffs`；`check_JJC_tickets` 在第一場進場前購買。

DAILY 開頭看到未完成的準備戰鬥任務（剛接的或以前接的），`play_JJC` 就在第一場進場前買齊 3 個效果，之後各場不買。沒有這條任務時不買。準備戰鬥2 已實機完成。

## Why
DAILY 每天都打競技場，進場前多點三下就能順便完成這三條任務，原本標 `too_hard_to_script` 沒人做。

## 已知事實
- 購買在競技場面板上，第一次按「進入戰鬥」之前。樣本：`runs/049-jjc-buff/`。
- 三種效果各限選一次，只在下一場有效：增加方塊 500、加速方塊 500、SP 恢復 300 榮譽。
- 點選時圖示由灰變藍，榮譽餘額不變；面板關掉再開，選取會清空。
- 偵測點分數：已選 ≥0.996，未選 ≤0.644（門檻 0.95）。

## 驗證
- 不進戰鬥：三個都選上，再呼叫一次不會多點。
- 實機 `accept_daily_quests` → `play_JJC` 3 場：接取準備戰鬥2；第一場榮譽淨減 1,240（−1,300，勝利獎勵 +60）；第二、三場沒買；任務顯示 2/2 任務完成。
- 假清單：以前接好的任務會買；清單沒有這條任務不買。

## Decisions
- 一律買 3 個，不讀次數（使用者）：沒有任務超過 3 次，多花的榮譽很少。
- 看到圖示是灰的才點：再點一次已選的效果可能會取消。
- 不處理榮譽不足（使用者：DAILY 開始時一定夠）。

## Rejected alternatives
- 做成 `done_by_script` 執行器：`run_script_quests` 排在 `play_JJC` 之後，票已用完，進不了場。
- `play_JJC` 自己開任務欄查：多走一遍清單，而 `accept_daily_quests` 剛走過。
- 每次 DAILY 都買：沒有任務時白花榮譽（使用者否決）。
