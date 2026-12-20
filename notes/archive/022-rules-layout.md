# 022 規則放置整理：領域規則拆到 .claude/rules，CLAUDE.md 只留流程與索引

Status: done（2026-12-20）

## Changelog
### 規則依類型分流，CLAUDE.md 加「規則放哪裡」對照表
- Added: `.claude/rules/click-timing.md`（三種點擊間隔，自動載入）；CLAUDE.md §規則放哪裡。
- Changed: CLAUDE.md 不再放遊戲操作規則；DEV_LOG 不再自動載入；README 的點擊間隔段改為指向規則檔。
- Fixed: CODING_STYLE 的「此專案使用 Tab」（實際 4 空格）與 PMU 專案的分層表、常數位置；README 009 連結；COLLAB_EFFICIENCY 的全域檔路徑。
- Removed: memory `feedback-reply-in-chinese`（與全域 COMMUNICATION_STYLE 重複）。

## Why
- 點擊間隔規則放 CLAUDE.md 位置怪，但搬到 README 又不會自動載入，會被漏看。
- CLAUDE.md 一次 `@` 載入 5 份、約 1100 行，真正的專案規則被擠在最後。
- `notes/CODING_STYLE.md` 是另一個專案（PMU 分析工具）的複本，含錯誤的專案事實。

## Decisions
- 判斷準則：違反會讓流程靜默壞掉（少做、點歪）→ 自動載入；只是查資料 → README／notes。
- 領域規則用 `.claude/rules/`（無 `paths`，每次載入），不用 `paths` 條件載入：規則檔只有十行，條件載入反而可能漏。
- DEV_LOG 只增不減、只在收尾讀，移出自動載入。

## Rejected alternatives
- 規則留在 README 並靠 CLAUDE.md 指標：指標會被略過，且 README 不自動載入。
- 重寫整份 CODING_STYLE：範例取自另一專案但原則通用，只加免責說明並修掉錯誤事實。
