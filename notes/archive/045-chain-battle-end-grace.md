# 045 chain_battle 連續 1 秒沒看到暫停鍵才判定戰鬥結束

Status: done

### 連鎖戰鬥結束判定加 1 秒寬限：一幀沒對到暫停鍵不再提早結束

- **Fixed**：`battle.chain_battle` 記錄最後一次看到 `is_battle_start`／`is_battle_warning` 的時間；沒看到時不點方塊，每 0.1 秒重讀。連續超過 `BATTLE_END_GRACE`（1.0 秒）才結束。

## Why

紅蓮之力 3（Boss 第六天魔王，火焰特效）Boss 剩 301K/380K 時，`chain_battle` 一幀沒對到 `is_battle_start`／`is_battle_warning` 就印「連鎖戰鬥結束」。之後不點方塊、不放領主，戰鬥逾時失敗。

## What

- 改 `tasks/battle.py:chain_battle`，常數 `BATTLE_END_GRACE` 放在 `battle.py` 頂端常數區，附一行 why。
- 範圍外：`auto_battle`、`wait_until_battle_start` 的門檻。

## 完成條件與驗證結果（2026-12-25）

1. 紅蓮之力：使用者重置後，從第 3 關（第六天魔王）準備畫面開始跑 `battle.play_primal_flames`。戰鬥打到 Boss 倒下，「連鎖戰鬥結束」只出現一次，之後正常結算並回城。使用者確認這樣算驗過；第 1、2 關這次沒跑。
2. 靈魂要塞：今天的次數已用完，沒有跑，留在 BACKLOG C 區。
