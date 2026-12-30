# Development Log (開發日誌與筆記體系)

> 本文件是開發日誌的入口，同時也是筆記體系的操作手冊。
> **紀律**：更新日誌只寫重點（一到兩句話），詳細的設計決策、Why/What/How 請寫在 `notes/<NNN>-*.md` 中。

---

## 📐 筆記體系運作模式

### 三層分工

| 檔案 | 角色 | 生命週期 |
|---|---|---|
| `notes/DEV_LOG.md` | 開發日誌 + 體系入口（本檔） | append-only |
| `notes/<NNN>-<slug>.md` | 進行中的議題討論 (Why/What/How/Decisions) | 完成後歸檔 |
| `notes/archive/` | 已完成的議題歸檔區 | 永久保存 |

### 狀態標記

每條日誌指向 notes 時用 emoji 標出狀態，一眼識別：
- 🔥 **active** — `notes/NNN-xxx.md`，議題仍在演進，動相關功能前應打開。
- 📦 **archived** — `notes/archive/NNN-xxx.md`，已完成歸檔，僅作歷史參考。

### 協作動線

1. 開新功能 → 先開 `notes/<topic>.md` 寫 Why/What/How。
2. 動手中 → 將決策補回 Decisions 區。
3. 完成 → notes 標 `Status: done` 並搬 `archive/` → 在本檔加一筆一兩句話的重點，帶狀態標記。

---
- 📦 [001 架構重構](notes/archive/001-architecture-refactor.md)：座標改 Vysor 視窗相對、flow 改 Python、`main.py <name>` 統一入口，舊檔已刪。
- 📦 [002 逐步/錄影模式](notes/archive/002-step-debug-mode.md)：新增 `--record` / `--step`，每次點擊前存帶準星截圖，可逐步確認哪一步點歪。
- 📦 好友獎勵流程加上「收到的申請 → 全部接受」（輕量改動，無 note）。
- 📦 [003 點擊 overlay](notes/archive/003-click-overlay.md)：新增 `--show`（點擊前畫圈 + 等待倒數）與 `tools.show`（只標位置不點擊），三種模式可並用。
- 📦 `main.py` 新增 `SHOW` 開關；所有 task 的等待改走 `inp.wait`，show 模式下全面倒數，點擊不再延遲 1 秒（輕量改動，無 note）。
- 📦 [004 play_dungeon 次數上限](notes/archive/004-dungeon-run-limit.md)：`play_dungeon(N)` 必填次數，打滿停在結算畫面；刪除 auto_click、fast_click、ran_shoot。
- 📦 重構後逐一實跑驗證 main.py 所有 task；`fishing_rod` 改為 (789,401) 同時蓋到捲軸與「繼續」；取色與釣魚 QTE 問題記入 BACKLOG（輕量改動，無 note）。
- 📦 [005 釣魚稀有魚 QTE](notes/archive/005-fishing-qte.md)：往左拉不穩、點方塊未實作；已收集樣本，大方向待對齊。
- 📦 primal_flames 隊長誤判：三格隊長靜態截圖偵測皆正確，實跑也判對，誤判不再重現；原因判為判斷時機，未改碼（輕量驗證，無 note）。
- 📦 [006 隊長判不出改拋錯](notes/archive/006-leader-color-fail-fast.md)：`get_leader_color` 全不命中時 raise，不再靜默回傳 orange。
- 📦 [007 方塊顏色取色不穩](notes/archive/007-block-color-detection.md)：chain3 點完方塊改為等方塊列停下再判色，取代固定 0.5±0.3 秒延遲；判錯主因是動畫中判色。
- 📦 [008 方塊順序判讀](notes/archive/008-block-queue-reading.md)：chain3 改用色相讀整排方塊順序，點擊後只等 0.3 秒，圓形特殊方塊用角落判定直接點掉；點擊間隔 0.79 → 0.47 秒，7 場實跑 0 次點掉隊長。
- 📦 [009 女神/領主能量條](notes/archive/009-goddess-lord-gauge.md)：女神、領主改讀能量條色相，領主條紅、女神 TOUCH 才點；舊單點判定（領主每幀都成立）已刪。
- 📦 [010 JJC 等開戰](notes/archive/010-jjc-battle-start.md)：`JJC_battle` 改看暫停鈕等開戰（每 0.1 秒查），取代寫死 6 秒；結束條件改為返回鈕出現且暫停鈕消失；刪除無效的 `is_JJC_start`。
- 📦 [011 女神/領主點擊間隔](notes/archive/011-goddess-lord-tap-gap.md)：女神、領主點擊後各等 0.1 秒，修好 TOUCH 亮著放不出去與隊長方塊被誤消；README 補「連續點擊要留間隔」。
- 📦 [012 任務欄領獎](notes/archive/012-quest-reward.md)：新增 `collect_quest_reward`（排 `DAILY` 最後），每步用 `wait_ready` 等取色點命中且無 loading 轉圈再點，點擊後至少隔 1 秒。
- 🔥 [013 排名任務自動化（總覽）](notes/013-rank-quest-automation.md)：分 4 階段；階段 1、2 完成，下一步階段 3 接取與執行（開 017）。
- 📦 [014 排名任務清單整理](notes/archive/014-rank-list-cleanup.md)：新增 `manage_rank_quests`，放棄無框 → 完成已完成 → 再放棄；已完成看區塊底色、上限看按鈕變灰；`vision` 新增 `wait_any`。
- 📦 [016 tools.trace](notes/archive/016-click-trace.md)：新增 `tools.trace`，手動玩時每次點擊存乾淨圖、準星圖，並記座標與間隔秒數；`inp.mark_frame` 抽出共用。
- 📦 [015 排名任務辨識](notes/archive/015-rank-quest-recognition.md)：新增 `read_quest_detail`，OCR 讀對話框目標文字查 `data/rank_quests.csv` 得到次數，同目標再比標題數字；10 張樣本與實機 3 條全對。
- 🔥 [017 排名任務接取](notes/017-rank-quest-accept.md)：任務表加 `handling`（`done_by_daily`/`done_by_script`/`too_hard_to_script`）並補到 21 列；新增 `scan_rank_quests`、`accept_daily_quests`（DAILY 開頭接順帶任務），實際接取待驗證。
- 📦 [018 女神任務執行器](notes/archive/018-goddess-quest-runner.md)：新增 `run_goddess_quest`，古代訓練場-4 換女神隊、選女神、關 Auto，女神計數達標（+3 緩衝）才放領主；席魯尼絲實機跑通。
- 📦 [019 執行器完成確認](notes/archive/019-quest-done-check.md)：新增 `run_until_done`，執行器跑完回排名清單的已完成組比對目標（只認不領），未完成整條重跑，最多 2 次；席魯尼絲 9/10 實機補滿。
- 📦 [020 三消 `?` 不影響目標就不等](notes/archive/020-unknown-block-target.md)：`???` 視為合體閃光直接點 block0，其餘 `?` 展開為隊長/非隊長，目標一致就點；離線重播 48 張含 `?` 畫面，37 張免等待；實機 31 次 `???` 全是隊長三連，點 block0 皆正確。
- 📦 [021 完成副本／章節執行器](notes/archive/021-clear-stage-quest-runner.md)：新增 `run_stage_quest`、`run_chapter_quest`，接取後按綠色箭頭跳轉、委託戰鬥打完次數，果實滿了先賣 1–4 星；皇宮、天界外圍、章節完成1 實機跑通。
- 📦 [022 規則放置整理](notes/archive/022-rules-layout.md)：點擊間隔規則移到 `.claude/rules/click-timing.md`，CLAUDE.md 只留流程與「規則放哪裡」對照表；修正 CODING_STYLE 的 Tab 與他專案內容，DEV_LOG 不再自動載入。
- 📦 `walk_rank_rows` 不再重讀重疊列：`scroll_list` 改回傳實測位移（拖 124 px 實際只動 113～128 px，起點停頓長短無影響），只點新出現的列；掃描 16 次讀取降為 10 次，兩次實跑序列與舊版一致（輕量改動，無 note）。
- 📦 [023 排名任務辨識修正](notes/archive/023-quest-recognition-fix.md)：`is_quest_done` 改比標題（章節完成1／5 不再互認）；無尾數目標也檢查 OCR 標題無尾數；「章節完成5」讀空的原因是 Tesseract 二值化把標題陰影併進筆畫，標題改先用門檻 140 二值化，30 張樣本尾數全對。
- 📦 [024 等待機制強化](notes/archive/024-wait-hardening.md)：wait 加 `timeout`；即興問答跳視窗暫停；回城固定等 10 秒改成 `click_until` 點到有反應為止（實測回城到開任務欄 2.3～3 秒）；換隊合併、委託次數 OCR 回讀。發現城鎮「開始冒險」開的是冒險入口畫面，與目標箭頭的冒險畫面不同。
- 📦 [025 神奇火爐執行器](notes/archive/025-magic-oven-quest.md)：新增 `bake_magic_oven`、`run_oven_quest`，接取後不按箭頭（目的地未知）改從城鎮進烘焙坊；FREE 用完 raise，不花鑽石。實機烤一次 2/5 → 3/5，全流程待下次任務。
- 📦 [026 戒指轉換執行器](notes/archive/026-ring-option-quest.md)：新增 `convert_ring_option`、`run_ring_quest`，綠色箭頭直接進裝備戒指頁，篩選未裝備 5★ 轉選項 1；轉滿時「轉換初始化」變藍才初始化（3 普勾斯點數），確認前檢查是選項轉換不是品質轉換。實機從戒指頁跑通。
- 📦 [027 生命淨水執行器](notes/archive/027-life-water-quest.md)：新增 `craft_success_fruit`、`run_life_water_quest`，從城鎮進煉金術工房，果實分頁拖到底選成功的果實，合成 ⌈次數÷10⌉ 個；實機接取到確認完成一次跑通。
- 📦 [028 大難的碎片執行器](notes/archive/028-shard-quest.md)：新增 `ascend_weapon`、`run_shard_quest`，從城鎮進裝備鑑定一把陳舊武器，再把未裝備 4★ 超凡武器升到 6★（共 1,500 碎片）；武器／戒指共用點改名 `equip_*`。實機接取到確認完成一次跑通。
- 📦 [029 二消執行器](notes/archive/029-chain2-quest.md)：新增 `chain2_battle`（三消邏輯縮成 2 格，留 1 個隊長方塊）與 `run_chain2_quest`，目標 = 次數 × 2；`change_team` 改等 VS（隊伍鈕換隊後變紫）；任務表「1連鎖」改正為「2連鎖」。實機一場計數 31，任務完成。
- 📦 [030 領取額度用完的鑽石框](notes/archive/030-claim-cap-diamond-dialog.md)：每日完成數用完時「結束」仍是藍的，按下跳「用鑽石完成？」框；`claim_first` 認這個框按取消回傳 cap，不再卡住。實機 `manage_rank_quests` 印 cap 並回主畫面。
- 📦 [031 確認時 unknown 列停下](notes/archive/031-quest-done-unknown-row.md)：`is_quest_done` 在已完成組讀到 unknown 時重讀一次，仍讀不出就 raise，不再當成未完成讓 `run_until_done` 重跑。離線四情境通過；實機回 True／False 正確，raise 分支待遇到。
- 📦 [032 換行標題第二行區域](notes/archive/032-title-line2-region.md)：`quest_title_line2` 上緣切掉 5 的頂槓，y 98 → 94；離線 55 張只有團長嗎5 由 unknown 變認得，實機 `scan_rank_quests` 認得團長嗎5。
- 📦 單行標題不再讀第二行：新增 `quest_title_top`（y 77–82），`read_quest_detail` 只在這條橫帶有字（換行標題，單行標題置中從 y 85 起）時讀 `quest_title_line2`。離線 40 張結果不變；模擬登錄皇宮2 時「完成第2季皇宮」不再誤認成皇宮2。
- 📦 [033 捕魚執行器](notes/archive/033-fishing-quest.md)：新增 `run_fishing_quest`／`fish_from_town`，修正釣魚流程三處點擊被吃掉（觸控沒放開、進場 UI 未就緒、暫停選單被當成 spinner）。實機捕魚4 已完成，最終版 `fish_from_town(2)` 一次跑完。
- 📦 [034 領主技能執行器](notes/archive/034-lord-skill-quest.md)：新增 `run_lord_quest`，委託挑戰「最後的審判」STAGE 03，每場約 2 次領主；實機團長嗎5 已 30/30。過程中發現 `is_loading` 會被委託結果的綠色獎勵誤判，`is_quest_done` 有一次誤判未完成，已記 BACKLOG。
- 📦 [035 is_loading 只認圓環](notes/archive/035-loading-ring-check.md)：綠色像素要落在 spinner 圓環（半徑 17–28）上且圓環外 < 50 顆才算 loading；離線 90 幀 spinner 全 True、委託結果綠色書 False，實機委託 1 場正常回城。
- 📦 [005 稀有魚 QTE 與張力控制](notes/archive/005-fishing-qte.md)：拉魚撐過 QTE 淡入幀；往左拉改 0.25 秒連拖；QTE 後等張力條恢復移動才按新的一下，失敗變暗則連點並在按著時看亮；張力讀數值加上速度預測，綠區約 99%、平均約 600。實機往左拉成功與失敗都能接回；點方塊求解移到 BACKLOG。
- 📦 統一捲線器座標：`ROD_POS` 改讀 `coords.json` 的 `fishing_rod`(789,401)，往左拉終點跟著改 (634,401) 保持 155 px；實機 `fish_from_town 10` 結算 10/10、綠區 99.7%、稀有魚往左拉通過（輕量改動，無 note）。BACKLOG 刪除火山關卡（與其他關卡任務同流程，不另驗）。
- 📦 [036 城鎮首點不在載入中點下](notes/archive/036-click-until-loading.md)：總力戰點「回到城鎮」後沒等主畫面，`click_until` 在轉圈中點擊被吞，又把轉圈當成點擊生效而不重點。修法：總力戰回城等 `is_quest_home`；`click_until` 點前改 `vision.wait_ready()` 等轉圈消失。離線通過，實機待驗（BACKLOG A）。
- 📦 學習技能大成功執行器（輕量，無 note）：新增 `misc.learn_skill`／`run_skill_quest`，從英雄頁篩 ★4＋第 3 卷軸選第一隻，勾「直到大成功」修練；英雄已有技能時多按一次確認；每輪 60 秒沒大成功就停止傳授、按確認回研究所重來。實機任務完成、強制 15 秒重試 4 輪後成功回主畫面。另：`main.py` 加 `parse_arg`，中文參數不用加引號；紅蓮每關重讀隊長、偵測點改看頭像外框。
- 📦 [037 排名任務排程](notes/archive/037-rank-quest-scheduler.md)：`run_script_quests` 每條任務只開關一次任務欄（領每日/週 → 確認上一條 → 領取放棄 → 接下一條並出發），執行器以 csv `runner` 欄對應、`@runner(goto)` 拆單獨跑與排程入口；清單換步驟一律 `scroll_to_top`。實機 3 條（舊城、釣魚、克羅諾絲）各 1 次開欄跑到「沒有可執行的任務」；順修 `accept_daily_quests` 接取後讀錯列、女神之屋拖動後未停就比對。
- 📦 [038 進化英雄支援＋好友英雄等執行器](notes/archive/038-hero-support-quest.md)：登記 18 條排名任務；新增 `run_hero_support_quest`（★4 篩選，試跑到送出前）、`run_friend_hero_quest`（實機完成）、`run_meat_quest`、`run_alchemy_quest`；`disable_auto` 改 `set_auto(on)`。順修接取對話框誤判成可領取、章節清單頂端判讀、陣容有空位時 `prepare_stage` 卡住。daily 實機驗過總力戰回城開面板、`accept_daily_quests` 捲動列接取。
- 📦 [039 選女神點固定格](notes/archive/039-goddess-fixed-slot.md)：選九尾狐隊會換回賽拉，女神之屋順序固定；`select_goddess(slot)` 改點 `goddess_slot_1`～`8`（5–8 先拉到底），刪 8 張名字模板。實機每輪換隊＋選女神＋重開比對第一格，8/8 正確。
- 📦 整理 `runs/`（輕量，無 note）：note 引用的 13 個時間戳資料夾改名 `<note 編號>-<slug>` 並更新 note 路徑；121 張 `unknown_quest-*.png` 收進 `runs/quest_dialogs/`；沒人引用的 12 個資料夾與舊 log 移到 `runs/_to_delete/`（165M，待使用者確認刪除）。DEV_WORKFLOW 收尾加錄影與截圖整理、精煉加文件同步。
- 📦 [040 BACKLOG 離線修正](notes/archive/040-backlog-offline-fixes.md)：overnight 不開遊戲修 4 項並拆檔：結算不再誤點「重新」、目標數字要相同、接取後確認生效、開戰要連續兩次命中；`battle.py` 拆出 `battle_view.py`、`stage.py`（1502 張截圖判讀不變）。實機驗證都留在 BACKLOG。
- 📦 [041 連鎖打法統整](notes/archive/041-chain-battle-unify.md)：chain1/2/3 併成 `chain_battle(window, leader, kind, target)`，計數規則集中在 `CLICK_COUNTS`；1/2/3 連鎖與特殊技能共用 `run_chain_quest`，古代訓練場流程抽 `fight_training_4`；靈魂要塞改讀畫面。女神、特殊、1/2/3 連鎖不接任務實機各一場正常，特殊方塊目視計數一致；靈魂要塞、紅蓮之力留 BACKLOG。
- 📦 [042 排名任務辨識加標題確認](notes/archive/042-quest-title-goal-match.md)：182 張存檔詳情框離線比較只目標／只標題／兩者一致，再逐張拿掉正解列模擬表外任務：只目標錯配 6、只標題 82、兩者一致漏換行標題；採「目標選列＋標題去尾數也要最接近該列（≥0.5）」，150/150 認得、0 錯配。實機 `scan_rank_quests` 10/10。
- 📦 [043 武器改造大成功執行器](notes/archive/043-weapon-mod-quest-runner.md)：新增 `modify_weapon`／`run_weapon_mod_quest`，勾「至大成功為止連續改造」交給遊戲跑，刪掉舊連點函式；不接任務實機一次大成功，接任務計數留 BACKLOG。
- 📦 刪除接取未生效的防禦碼（輕量，無 note）：接取一定生效、任務欄不會滿（會滿的是回報次數，使用者更正），刪掉 `accept_daily_quests` 的只試一次、`start_quest` 的接取未生效 raise 與「接取時已完成」跳過；017 Decisions 同步更正，BACKLOG 刪兩條。
- 📦 [044 bingo 全自動](notes/archive/044-bingo-auto-prize.md)：階段二的手動輸入換成讀橘色線（大獎所在那一行或那一欄的格子會變橘），第 25 格才點大獎，拿完全部獎勵；點完自動按希望獎勵的確認。實機一盤判讀正確、確認鍵單獨驗過，兩者一次跑完的完整流程留在 BACKLOG。
- 📦 [045 連鎖戰鬥結束判定加 1 秒寬限](notes/archive/045-chain-battle-end-grace.md)：`chain_battle` 改成連續 1 秒（`BATTLE_END_GRACE`）都沒看到暫停鍵才結束，原本一幀沒對到就結束。實機紅蓮之力 3（第六天魔王）打到 Boss 倒下才結束；靈魂要塞留在 BACKLOG。
- 📦 神秘果實執行器（輕量，無 note）：新增 `feed_success_fruits`／`run_fruit_quest`，倉庫→成長→第一隻英雄，篩「大成功＋普通」只剩成功的果實，點 N 次後食用。登記 4 個表外 RANK 任務（雪原、阿修羅場、低劣的萬神殿、果實MAX）、戒指副選項接上 `run_ring_quest`。神秘果實1 接任務實機完成，3、5 顆留 BACKLOG。
- 📦 [046 紫金任務留到加倍日才領](notes/archive/046-hold-rare-claims.md)：`complete_all` 先看 `is_rank_event`，非加倍日開對話框看徽章字條，跳過紫金、只領藍與無框；加倍日照舊全領。非加倍日實機紫色萬神殿留著、無框神秘果實1 被領；加倍日分支留 BACKLOG。
- 📦 戒指轉換照任務次數連轉（輕量，無 note）：`convert_ring_option(times)` 在同一轉換框連轉，用滿次數那次只有「確認」也能接；`run_ring_quest` 傳 `count`。`is_ring_convert_dialog` 換到標題列右側米白底（舊點只剩 0.947）。登記完成阿修羅場!2、完成第2季宮廷城門前。實機從戒指分頁轉 3 次（含初始化）正常；`run_script_quests` 跑完戒指2、阿修羅場!2、宮廷城門前。
- 📦 [047 專業支援英雄](notes/archive/047-pro-support-quest.md)：`support_lord_heroes` 加 `evolved` 切篩選、排序一律 ▲ 先送低星，與進化英雄共用流程。專業支援英雄1 實機完成；篩選／排序切換點擊留 BACKLOG。
- 📦 `DAILY` 補上排名任務（輕量，無 note）：`python main.py all` 開頭跑 `manage_rank_quests`、結尾跑 `run_script_quests`。登記賽拉 4 列（缺列時被認成貝拉）、禮尚往來3；煉金術!3 改為 7 個。靈魂要塞 1 秒寬限實機通過。
- 📦 進關卡前的即興問答偵測（輕量，無 note）：古代訓練場點完「戰鬥準備」改等 `is_prepare_vs`；`check_battle_ready` 按「開始」前先偵測；競技場遇問答改暫停等作答，不再結束任務。古代訓練場實機跳出問答、暫停後續跑成功。
- 🔥 [048 看底色略過已完成的排名任務](notes/048-skip-finished-rows.md)：接取略過底色暗的列，回報只開已完成組最下面一條，排程不再逐條確認；清單操作拆到 `rank_list.py`。修正捲動位移差一列會漏任務（改比對徽章欄）。實機神秘果實3 故意餵 2/5 會重跑，深海關卡一次跑完；實際領取待回報次數重置。
- 📦 [049 準備戰鬥任務](notes/archive/049-jjc-buff-quest.md)：準備戰鬥1/2/3 改 `done_by_daily`；DAILY 開頭看到未完成的就讓 `play_JJC` 第一場買 3 個額外效果（1,300 榮譽），沒任務不買。準備戰鬥2 實機完成。過程中發現捲動位移仍會差一列，記入 BACKLOG。
- 📦 [050 捲動位移比對整段重疊區](notes/archive/050-scroll-shift-overlap.md)：`scroll_list` 原本只比對底部兩列，遇到相似列會差一列而漏任務；改由 `find_shift` 比對所有重疊的列。離線 11 組全對（舊法錯 2），實機連走 3 次都是 10 條。
- 📦 [051 賽拉、貝拉名字完全相符才認](notes/archive/051-sera-bella-exact-name.md)：兩者只差一字，缺列時會互認而帶錯女神；改成標題與目標都要讀到該名字，否則 unknown。合成圖缺列時 0 錯認（改前 28/32），既有 174 張截圖判讀不變；真實詳情框留 BACKLOG。
- 📦 [052 使用釣魚金幣任務](notes/archive/052-fishing-coin-quest.md)：「使用釣魚金幣」任務改由執行器到釣魚商店買金幣（22,500 金幣 ×4，花 12,000）；付款前核對份數、品名、花費。調次數的邏輯與委託戰鬥共用 `inp.set_count`。實機購買成功、任務判定完成。
- 📦 [053 執行器自訂重跑上限](notes/archive/053-runner-max-tries.md)：`@runner` 加 `max_tries`（預設 3），`run_until_done` 與 `run_script_quests` 都讀它；釣魚金幣設 1，判定未完成時最多花 12,000（原 36,000）。離線假物件測試通過，未實機。
- 📦 [054 武器分解任務](notes/archive/054-weapon-dismantle-quest.md)：武器分解1～4 改由執行器跑，篩「未裝備＋一般」、低星先分解，每輪選清單前 4 列以內，不用滑動；`max_tries=1`。實機分解 5 把（4＋1）成功，武器分解1 接任務實機完成。
- 📦 [055 刷流浪商人 popo](notes/archive/055-popo-merchant.md)：委託最後的審判到 popo 出現，向他買競技場入場券與鑰匙。實機委託自動終止、鑰匙 5 個與 10 個付款成功；入場券付款與委託提早結束的分支留 BACKLOG。
- 📦 繼承任務執行器（輕量，無 note）：新增 `inherit_hero`／`run_inherit_quest`，倉庫→成長→書本分頁→第一隻英雄，每升 1 級用清單第一本書（古代之書）；書用掉拿不回來，`max_tries=1`。登記正在繼承中。團長1～3（2、3 照 wiki）。團長1 接任務實機完成；團長2、3 與連續繼承留 BACKLOG。錄影 `runs/inherit-hero/`。
- 📦 同目標同編號的任務改用標題分辨（輕量，無 note）：捕魚的「垂釣者!2」與「姜太公!2」原本會變 unknown，`read_quest_detail` 改取標題最像的一列；217 張截圖比對只有姜太公!2 的 7 張改變。任務表補 7 個；伊甸瓦克舊城!2、夢幻神殿下層、被遺棄的別宮關卡、姜太公!2 實機完成。`set_count` 讀錯時重讀 3 次並存截圖。
- 📦 [056 英雄返回任務](notes/archive/056-return-hero-quest.md)：造訪故鄉4 改由執行器送低星一般英雄回王國（橘色卷軸＋★ 升冪），確認框有傳說／契約／進化／隱藏英雄就停；`max_tries=1`。實機送 1 隻 ★1、接任務完成。
- 📦 [057 編制隊伍任務](notes/archive/057-form-team-quest.md)：改由執行器建隊伍 q、放 3 隻、再刪掉；隊名比對到 q 才刪。實機流程跑通（未接任務），刪除後是否仍判定完成留 BACKLOG。
- 📦 [058 英雄支援遇到栽培中](notes/archive/058-support-growing-hero.md)：選到栽培中的英雄時，到果樹園用圖樣找「立即收成」、收成後重選；進化英雄篩選由 ★4 改白卷。實機收成 1 塊並停在支援確認框（未送出）；連續多塊留 BACKLOG。
- 📦 技能修練任務（輕量，無 note）：`learn_skill(times)` 可指定練幾次（不勾直到大成功，按「重新嘗試」補足），篩選與練到大成功共用 ★4＋白卷；新增 `run_skill_train_quest`。用地面顏色判斷傳授動畫會漏抓而卡住，改成只等結果畫面。學習技能2 接任務實機完成。另登記禮尚往來1、完成第2季羅德企業總部。錄影 `runs/skill-train/`。
