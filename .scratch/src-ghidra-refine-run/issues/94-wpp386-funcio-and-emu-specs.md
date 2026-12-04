# 94: 改用 WPP386（九）：輸入輸出差分與函式級模擬差分的規格全部重跑

Status: ready-for-agent
Blocked by: 89

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步。

1. `tests/func_io/` 的每一份規格：加 `-DFD2_PORTABLE_C` 的 C 版建置也改以 WPP386 編譯，`func_io.py snap --sides orig,c` 後 `run`。
2. `rebuild_info/records/emulation/` 的每一份規格：`emu.py snap` 重拍重建版快照後 `run`。

不一致時依「發現差異時」處理；續做方式同第 93 張。

## Acceptance criteria

- [ ] 每一份 `func_io` 規格與每一份模擬差分規格結束碼 0
- [ ] 過程中的修正都過了自己的關卡，baseline 隨之更新
