# 026 「轉換戒指選項」執行器：箭頭進裝備戒指頁，轉第一個未裝備 5★ 戒指的選項 1

Status: done（2026-12-20）

## Changelog
### 新增戒指轉換執行器：箭頭進裝備戒指頁，轉未裝備 5★ 戒指的選項 1，轉滿先初始化
- Added: `misc.convert_ring_option()`、`rank_quest.run_ring_quest(goal)`、`main.py` 任務 `run_ring_quest`、`convert_ring_option`。
- Added: 戒指頁、篩選、轉換方式、確認框的 points 與 coords。

> 總覽見 [013](../013-rank-quest-automation.md)，執行器慣例見 [021](021-clear-stage-quest-runner.md)。

## Why
排名任務「變更戒指副選項1」（轉換戒指選項 ×1）是 `done_by_script`，還沒有執行器。

## What
- `misc.convert_ring_option()`：戒指頁 → 篩選「未裝備」＋★5 → 第一個戒指 → 轉換 → 選項 1 → 選項轉換（2,000 藍幣）→ 關閉 → 回城。
- `rank_quest.run_ring_quest(goal)`：`accept_quest(goal)` 按綠色箭頭（直接進裝備的戒指頁）後呼叫上面。
- 拿 5★ 是使用者指定：用不到的戒指，拿來解任務剛好。

## 完成條件
- 離線：新 point 在錄影 `runs/trace-20261220-155230` 與初始化截圖只在該畫面命中。
- 實機：`convert_ring_option` 從戒指頁跑完回城。
- `run_ring_quest` 全流程與初始化分支：使用者判定流程簡單，不另排實測。

## 已知事實
- 錄影 `runs/trace-20261220-155230`；綠色箭頭直接進「裝備」的戒指頁。城鎮的「裝備」鈕預設開武器頁。
- 篩選開關點一下切一次，每次進來都會重置（使用者確認）。
- 篩選選單開著時點清單：有時只關選單，有時連戒指一起展開 → 用 `click_until`。
- 戒指轉換次數 5★ 上限 3、6★ 上限 5；用滿後「轉換」變灰，「轉換初始化」才變藍（未滿時是灰的）。初始化花 3 普勾斯點數，結果畫面按確認回轉換框。
- 篩選後「第一個」戒指每次不一定同一個（排序依據不明）；使用者確認不影響任務。
- 「選擇轉換方式」預設選「選項轉換」；「品質轉換」改花 5 個紅色道具，所以確認前先檢查。

## 執行步驟
| 步驟 | 做什麼 | 改動檔案 | 難度 | 驗證方式 | 輸出 |
|---|---|---|---|---|---|
| 1 ✅ | 加 points／coords、`convert_ring_option`、`run_ring_quest`、`main.py` TASKS | `data/*.json`、`tasks/misc.py`、`tasks/rank_quest.py`、`main.py` | M | 離線 probe；實機 `convert_ring_option` | 新功能 |

## 驗證紀錄
- 離線：每個新 point 只在預期畫面命中；`is_ring_mode_dialog`／`is_ring_mode_option_sel` 只在選擇轉換方式命中。
- 實機：初始化流程逐步手點（同一組座標）：初始化 → 確認框 → 動畫 → 結果確認 → 回轉換框 0/5。
- 實機：`convert_ring_option` 從戒指頁跑完回城（戒指未滿，沒走初始化分支）。
