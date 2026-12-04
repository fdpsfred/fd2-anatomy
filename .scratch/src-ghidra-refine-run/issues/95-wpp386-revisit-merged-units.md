# 95: 改用 WPP386（十）：已合併的第 3 階段單位重新驗證

Status: ready-for-agent
Blocked by: 90, 91, 92, 93, 94

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 4 步與 T16。已合併的單位是在 WCC386 下對照原版改寫的，換編譯器後有的離原版變遠。

1. 以 `tools/rewrite_run/problems.py` 記一筆問題（建置編譯器由 WCC386 改為 WPP386），修正的 commit 是第 89 張的 commit。
2. 以 `problems.py affected` 列出已合併的單位，逐一量它在 WPP386 建置下與原版的距離與機器碼是否改變（不沿用 T16 的數字，重量）：機器碼不變的記 `verified`；改變的 `revisit`。
3. 被要求重看的單位依 WPP386 的輸出重看，要改就照 `verification.md` 的完整路徑走。這張票不經 workflow 派工時，在主線依「不經合併佇列的改動」處理；單位多到一個 session 做不完時，在 Comments 記下進度後續做。
4. 靜態 review 紀錄以 `python tools/rollcall/rollcall.py --overlap --transcribed` 點名。

## Acceptance criteria

- [ ] 每個已合併的單位都有 `verified` 或重看後的結果，`python tools/rewrite_run/problems.py check` 結束碼 0
- [ ] 點名末行 `failures 0`
