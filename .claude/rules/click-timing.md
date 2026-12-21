# 點擊時序：兩次點擊之間要等多久（寫任何會點擊的流程前必看）

點太快會被遊戲或 Vysor 吞掉，且不會報錯，只會少做或點歪。

| 情境 | 規則 | 常數 |
|---|---|---|
| 非戰鬥畫面：辨識到畫面出現後才點 | **辨識到之後**再等 1 秒才點（UI 畫出來了但還不收點擊，立刻點會被吃掉）；不是「距上一次點擊 1 秒」 | `vision.MIN_CLICK_GAP`（`wait_ready`／`wait_any` 偵測命中後已含；自己用 `see`／`match` 判斷後要點，要自己加 `inp.wait(vision.MIN_CLICK_GAP)`） |
| 剛回到主畫面 | 約 10 秒內點擊會被忽略；第一下用 `inp.click_until`，沒反應就重點 | `input.RETRY_AFTER`、`RETRY_TRIES` |
| 戰鬥中點女神、點領主 | 各等 0.1 秒再點下一下 | `battle.SKILL_TAP_GAP` |

- 一律用常數，不寫死 `0.5`、`10.0` 這類數字。
- 戰鬥連續點擊不能只靠後面的判讀等待：實測點女神後立刻點方塊，女神 TOUCH 亮 23 秒放不出去，3 次點到的方塊都不是目標（錄影 `screen_20261212_194047`，細節 `notes/archive/011-goddess-lord-tap-gap.md`）。
- 戰鬥中點擊本身無效的時段（Boss 收尾動畫、STAGE CLEAR、換血條）是遊戲機制，見 README §戰鬥：點擊無效的時段。
