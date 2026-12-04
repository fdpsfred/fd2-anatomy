# 93: 改用 WPP386（八）：時序規格全部重跑

Status: ready-for-agent
Blocked by: 89

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步。`tests/timing/` 的每一份規格以 `tools/timing/timing.py` 重拍快照並計數（`--sides orig,rebuild`），用到補拍快照的規格先以 `tools/state_snap/` 通過狀態檢查。

風險在時序敏感的一般 C 函式：關卡是「同一指紋的指令數與字串重複次數等於原版」，換編譯器後指令數可能改變。不符的函式依原版 asm 改寫到相符（改寫照 `verification.md`「不經合併佇列的改動」過關），不放寬關卡、不改規格去遷就。手寫組語函式的組語版是內嵌組語，預期不變。

context 不夠用時：把已通過的規格與還沒處理的函式記在本票 Comments 後停下，下一個 session 續做同一張票。

## Acceptance criteria

- [ ] `tests/timing/` 的每一份規格 `timing.py count` 結束碼 0
- [ ] 為了相符而改寫的函式各自過了完整路徑的關卡，baseline 隨之更新
