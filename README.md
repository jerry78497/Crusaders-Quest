# Crusaders Quest 自動化腳本

透過 Vysor 投放手機畫面，用截圖判斷畫面、模擬點擊來跑日常、地城與釣魚。

---

## 使用方式

### 環境

- Windows，Python 3，套件：`opencv-python`、`numpy`、`mss`、`keyboard`、`pywin32`、`pytesseract`（無 requirements 檔）。
- OCR 需安裝 Tesseract（含 `chi_tra` 語言檔）到 `C:/Program Files/Tesseract-OCR`，路徑在 `core/vision.py` 的 `TESSERACT_PATH`。
- 手機用 Vysor 投放，視窗標題要含 `config.py` 的 `WINDOW_KEYWORD`（預設 `XQ`）。啟動時會把視窗調回 960×529，調不動就報錯。
- 執行時 Vysor 必須可見、不能被其他視窗遮住（截圖用螢幕擷取）。

### 執行任務

**方式 A（日常用）**：編輯 `main.py` 的 `RUN` 清單，取消註解要跑的項目（要帶參數就寫 `lambda`），直接按 Run 或 `python main.py`。清單內的項目依序執行。

```python
RUN = [
    # daily.collect_friends_reward,
    lambda: battle.play_dungeon(4),   # 一般地城連打 4 場，停在最後一場的結算畫面
]
```

**方式 B**：命令列指定單一任務。

```
python main.py --list                 列出所有任務
python main.py <任務> [參數...]        例：python main.py fishing 50
python main.py all                    依序跑所有每日流程
```

- 參數用 Python literal 解析，所以數字、字串、`True` 都能直接寫。
- 按 `esc` 隨時立刻結束。
- 起始畫面：`play_dungeon` 要先停在戰鬥準備畫面；每日流程（含 `play_primal_flames`）從主畫面開始，自己會點進關卡。

### 除錯旗標

| 旗標 | 效果 |
|---|---|
| `--record` | 每次點擊前存一張標出點擊位置的截圖到 `runs/` |
| `--step` | 同 `--record`，每次點擊前停下：Enter = 送出、`s` = 略過這次點擊、`q` = 結束 |
| `--show` | 點擊前在 Vysor 上畫圈，等待時顯示倒數，不延遲點擊 |

旗標可並用，例：`python main.py play_dungeon 2 --record --show`。`main.py` 的 `SHOW = True` 等同永遠加 `--show`。

### 開發工具

```
python -m tools.snap <名稱>                  存目前畫面到 data/screens/<名稱>.png
python -m tools.probe [<截圖名>] [--hit]     列出各取色點是否命中（不給截圖名 = 即時畫面）
python -m tools.probe <截圖名> --xy 120,45   查某座標的 RGB
python -m tools.show <點名|x,y> ...          在 Vysor 上標出位置，不點擊
python -m tools.trace                       手動玩時每次點擊存截圖（乾淨 + 準星）與座標/間隔到 runs/trace-*/，Ctrl+C 結束
```

---

## 遊戲機制

> 本節只寫遊戲本身的規則與畫面事實。判定做法與實驗數據見各 note。

### 戰鬥：方塊列

- **進場方向**：方塊從左邊進場、往右滑。最右邊是 block0，先進先出。
- **顏色 = 英雄位**：方塊外框色為橘、綠、藍，對應隊伍三個英雄位。
- **連鎖**：相鄰同色方塊會連成一條，最多 3 連鎖。點連鎖中任一塊，整條一起發動。
- **消失與補位**（時間從點擊起算，錄影每 0.1 秒一幀）：
  1. 被點的方塊變成白色光球，原地爆散。爆散持續較久，光暈會染到鄰格。
  2. 約 0.1～0.2 秒：爆散還沒結束，左邊的方塊開始往右補位。
  3. 約 0.4～0.5 秒：補位的方塊停下。
  4. 若補位後形成連鎖，相鄰同色方塊之間再閃一次白光。
  - 爆散光完全消失的時間沒有量過。
- **特殊方塊**（所有關卡都有，無法選關避開）：
  - 圓形特殊方塊：角色技能產生，外框是旋轉的虛線。**不跟一般方塊連鎖**，直接點掉即可。
  - 關卡方塊：外框色依關卡而定（測試時遇到的紫框「16:中」只是其中一種）。少數關卡的方塊會在原格位冒出、疊加，大部分關卡不會。
- **Auto 按鈕**：有 Auto 按鈕的關卡，整排方塊右移約 27 px。

細節：[007](notes/archive/007-block-color-detection.md)、[008](notes/archive/008-block-queue-reading.md)。

### 戰鬥：隊長位與出牌策略

- **隊長位**：戰鬥準備畫面可看出隊長是橘、綠、藍哪一位。
- **連鎖數與技能**：角色依技能適合三消、二消或單消。大部分隊長位要三消才能觸發技能。
- **三消（chain3）**：留住隊長色方塊等湊滿 3 連鎖，其他顏色先點掉。前 3 格都是隊長色時，點 block0 發動。
- **單消（chain1）**：每次只點 block0，不挑顏色。
- **二消（chain2）**：同三消但只看前 2 格：留 1 個隊長色方塊，前 2 格都是隊長色時點 block0 發動。點掉的其他顏色也常順帶成二消。
- **三種打法同一套**：差別只在看前幾格（1/2/3），程式是 `battle.chain_battle(window, ...)`。特殊技能任務照三消打，但前 3 格有圓形特殊方塊就先點。

細節：[006](notes/archive/006-leader-color-fail-fast.md)、[008](notes/archive/008-block-queue-reading.md)。

### 戰鬥：女神與領主

| 項目 | 領主 | 女神 |
|---|---|---|
| 位置 | 方塊列左上，約 x 553～658、y 377～400 | 右側，約 x 737～863、y 370～398 |
| 充能 | 黃色由左往右累積 | 消方塊充能，藍色累積 |
| 滿條 | 變紅色 | 顯示 `TOUCH!!` |
| 點擊後 | 條歸零 | 條歸零 |
| 次數 | 條旁 `xN` = 剩餘次數，最多 `x4`。`x1` 時點下去，整個領主 UI 消失 | 無限 |
| 出現 | 只有部分關卡有 | 每場都有 |
| 能點的時機 | 滿條（紅） | **只有顯示 `TOUCH!!` 時**點下去才算用一次；沒有 TOUCH 是能量不夠或 CD 中 |

- 女神 CD：能量回得快的隊伍（九尾狐補師隊），CD 中女神條已是滿的藍色但沒有 TOUCH。只看藍色會把 CD 當成可點，點下去沒效果，計數也會高估（2026-12-21 席魯尼絲4 實測）。

- 女神之屋：目前同行的女神排第一格，其餘照固定順序。選九尾狐隊會換回賽拉，所以 `run_goddess_quest` 裡順序固定：上半 賽拉、菲蕾絲蒂娜、亞努特、阿勒芙蕾，拉到底 貝拉、迪歐奈、克羅諾絲、席魯尼絲（左上、右上、左下、右下）。任務目標對格號見 `rank_quest.GODDESS_SLOTS`。

細節：[009](notes/archive/009-goddess-lord-gauge.md)。

### 戰鬥：點擊無效的時段

以下時段點擊沒有作用，不算判定錯誤（點擊間隔規則見 `.claude/rules/click-timing.md`）：

- Boss HP 歸零後的收尾動畫，約 10 秒。
- STAGE CLEAR 畫面。
- Boss 換血條動畫。

### 遊戲模式

| 模式 | 程式名稱 | 戰鬥方式 | 重點 |
|---|---|---|---|
| 靈魂要塞 | `play_soul_fortress` | 單消 | 打完自動進下一區 |
| 紅蓮之力 | `play_primal_flames` | 三消 | 每日有次數上限 |
| 一般地城 | `play_dungeon N` | 三消 | 結算畫面按「重新戰鬥」連打 |
| 競技場（JJC） | `play_JJC` | 單消 + 女神 | 消耗競技場票，沒票就停。額外效果 3 種（增加方塊 500、加速方塊 500、SP 恢復 300 榮譽），只在下一場有效；清單有未完成的準備戰鬥任務時，第一場全買 |
| 總力戰 | `play_MaximumAttack` | 不戰鬥 | 反覆點「使用軍隊」到完成 |
| 每日領獎 | `collect_friends_reward`、`collect_shop_reward`、`orchard_harvest` | — | 好友獎勵、商店獎勵、果樹園收成 |

### 釣魚

- **普通魚**：拋竿 → 出現驚嘆號 → 拉竿。
- **稀有魚**：很少出現，有兩種 QTE：
  1. **往左拉**：右下出現閃爍的向左箭頭。程式每次快速拖 0.25 秒，箭頭還在就再拖。
  2. **點方塊**：上排是目標組，加上約 6 秒的倒數條。下排 8 格方塊，框色跟魚色綁定（藍魚藍框、紅魚橘框、橘魚綠框）。相鄰同色方塊一起消，最多 3 消，左邊的方塊往右補位。程式還不會解，只等它逾時。
- **QTE 之後**：張力條先凍結約 1.5 秒，凍結期間的觸控不算數，要等它動了再按。成功時張力從原位置接著走；失敗（含點錯、不點）時整條變暗，要連點才會恢復，按著不放會讓魚逃走。
- **張力**：TENSION 條藍區 < 綠區 < 紅區。程式讀亮到哪，維持在綠區中段。手機通知橫幅會蓋住張力條，釣魚時手機要開勿擾。

細節：[005](notes/archive/005-fishing-qte.md)。

### 畫面

- 主畫面背景會隨活動、季節換主題，按鈕與 UI 位置不變。取色點不可選在背景上。
- 非戰鬥畫面的 UI 畫出來後，要過一下才收點擊：辨識到就立刻點，點擊會被吃掉（本專案多次發生）。辨識到後要等 1 秒再點，規則見 `.claude/rules/click-timing.md`。

---

## 架構地圖

三層：`main.py` 選任務 → `tasks/` 寫流程 → `core/` 提供「看」與「點」。座標與取色點全放 `data/`。

```
main.py        入口：python main.py <任務> [參數]；esc 隨時中斷
config.py      Vysor 視窗標題關鍵字、參考尺寸 960×529
core/          與遊戲無關的底層
  window.py      找 Vysor 視窗、調回固定尺寸
  vision.py      截圖、取色比對、模板比對、OCR 讀字、等畫面就緒（wait_ready/wait_any，含 loading 判斷；遇即興問答跳視窗暫停）
  input.py       背景點擊、拖曳、等待、點到有反應為止（click_until）；--record / --step / --show 模式也在這裡
  overlay.py     畫在 Vysor 上的標記圈與倒數（--show 用）
tasks/         遊戲流程
  battle.py      戰鬥流程：開戰/結算等待、連鎖打法 chain_battle（1/2/3 格視窗＋任務計數）、女神/領主、Auto、各戰鬥模式
  battle_view.py 戰鬥畫面判讀（純函式）：方塊列顏色、領主量表、女神 TOUCH
  stage.py       選關與準備畫面：前往關卡、換隊、選女神、準備（含果實滿賣出）、委託戰鬥
  popo_merchant.py 流浪商人 popo：委託到他出現（farm_popo），向他買競技場入場券與鑰匙（buy_from_popo）
  daily.py       每日流程：領獎、果樹園、各模式的進場步驟
  fishing.py     釣魚、用釣魚金幣在釣魚商店買金幣
  inventory.py   倉庫整理：持有上限時賣果實
  misc.py        其他小任務（bingo、復活戒指、武器改造、神奇火爐、戒指轉換、合成成功的果實、武器超凡化、武器分解、領主英雄支援、英雄返回王國、編制隊伍）
  rank_list.py   排名任務清單：排序、捲動、走訪、OCR 讀任務對話框查表、完成已完成任務（非加倍日留紫金）、放棄無框任務
  rank_quest.py  排名任務執行：接取任務、各任務執行器、排程
data/          座標與取色資料（座標皆為 Vysor client area 相對座標）
  coords.json    點擊位置
  points.json    取色判斷點：位置、目標 RGB、門檻
  regions.json   模板比對的搜尋範圍、OCR 裁切範圍
  rank_quests.csv 排名任務表：標題、目標文字、次數（繁中，未知任務錄製後補）
  img/           模板圖
  screens/       離線驗證用的存檔截圖
tools/         開發工具：snap（存截圖）、probe（列出命中的點）、show（標位置不點擊）、trace（錄手動點擊）
notes/         開發筆記，入口是 DEV_LOG.md
runs/          錄影與實跑輸出（git 忽略）；整理規則見 `notes/DEV_WORKFLOW.md` §錄影與截圖整理
  quest_dialogs/ 讀不出的任務對話框截圖（unknown_quest-*），標題 OCR 閾值的離線回歸樣本
```

資料流：`tasks/` 呼叫 `vision.see(點名)` 判斷畫面，再用 `inp.click(座標名)` 點擊。新增畫面判斷的做法是「`tools.snap` 存截圖 → 標點寫進 `data/points.json` → `tools.probe` 離線驗證」。
