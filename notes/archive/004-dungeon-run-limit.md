# 004 play_dungeon 加上次數上限

Status: done

## Changelog

play_dungeon 改為必填次數 N，打滿第 N 場停在結算畫面。

- Changed: `battle.play_dungeon(times)` 跑 N 場，最後一場不按重新戰鬥；不給 N 會報錯。
- Changed: `main.py` 的 RUN 範例改為 `lambda: battle.play_dungeon(5)`。
- Removed: `battle.fast_click`、`battle.ran_shoot` 及其 TASKS 項目（未使用）。
- Removed: `misc.auto_click` 及其 TASKS 項目（幾乎沒在用）。

## Why

`play_dungeon` 目前會無限重打，直到偵測不到下一關或重打按鈕。使用者想指定只打 N 場。

## What

- `battle.play_dungeon` 新增次數參數，打滿 N 場後停止。
- 呼叫方式沿用 `main.py` 既有的參數機制：`python main.py play_dungeon 5`；`RUN` 清單用 `lambda: battle.play_dungeon(5)`。
- 只改 `tasks/battle.py:play_dungeon`；`restart_battle`、`chain3_battle` 不動。

## 大方向（待對齊）

- 目標：`play_dungeon(N)` 打完第 N 場就停。
- 範圍內：次數參數、打滿後的收尾動作。
- 範圍外：chain3 取色問題（見 BACKLOG）、其他 battle task 的次數上限。
- 取捨（2026-12-12 已決定）：
  1. 打滿後停在結算畫面，不點返回。
  2. N 為必填，不給就報錯（不保留無限重打）。

## 完成條件

- `python main.py play_dungeon 2` 實跑：打完 2 場後依決定的收尾動作停止，不進第 3 場。
- 不給 N 的行為符合取捨 2 的決定。
