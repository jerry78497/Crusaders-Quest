# 035 `is_loading` 只認圓環：中央綠色圖示不再被當成 spinner

Status: done（2026-12-20）

## Changelog
### `is_loading` 改成綠色像素要落在 spinner 圓環上、圓環外幾乎沒有，委託結果的綠色獎勵不再卡住 `wait_ready`
- Fixed: `vision.is_loading` 加 `LOADING_RING`（半徑 17–28）與 `LOADING_MAX_OFF_RING`（50）；原本只數 `LOADING_BOX` 綠色像素總數。
- Added: 誤判樣本 `data/screens/delegate_result_green.png`（委託結果的綠色書）。

## Why
`is_loading` 只數中央方框綠色像素 > 200。中央有綠色物件時 `wait_ready`／`wait_any` 永遠不就緒：委託結果的綠色書（卡住 `delegate_battle`）、釣魚暫停選單「設定」鈕（033）。

## What
- 實測（打開任務欄 3 次抓到 90 幀 + `loading.png` + `quest_claiming1/2`）：spinner 綠色像素全部在 `LOADING_BOX` 中心半徑 17–28 的圓環內，圓環上 ≥ 503 顆，圓環外 0 顆。
- 綠色書：圓環外上百顆 → False。

## 驗證
- 離線：90 幀 spinner 全 True；`loading`、`quest_claiming1/2` True；`delegate_result_green` 與其他 `data/screens` 全 False。
- 實機：1 肉關卡委託 1 場，從結果畫面正常回城。釣魚暫停選單沒有截圖，未實機（見 BACKLOG）。
