# 88: 改用 WPP386（三）：三個工具接受程式碼段開頭的資料（`dllload.c` 改 flat 的前置）

Status: ready-for-agent
Blocked by: (none)

## What to build

使用者決定 `ail/dllload.c` 與原廠相同、以 flat 模型編譯（[第 80 張](80-build-with-wpp386.md) Comments「規劃」「要請使用者決定的事」第 3 點）。這會讓 `cword` 的兩份 4 byte 初值位於程式碼段、模組第一個函式之前。改法與試做結果在[第 85 張](85-mf-scope-and-adoption-cost.md) Comments (A) 的第 2～4 點：

1. `tools/wgd/blockcov.py` 的 `check_unreached`：遊戲函式視窗內沒有被任何走訪到達的 fixup 目標，在「指向它的每個 fixup 都是某條被走訪指令（`LEA` 除外）的記憶體運算元位移」時判定為資料；引用者所在的函式要一起走訪。以立即數或資料中的指標引用的目標仍然拒絕。
2. `tools/code_compare/`：函式的範圍不延伸到下一個模組開頭的資料。
3. `tools/compiler_id/`：`omf.functions`／`cid.object_functions` 接受 `_TEXT` 第一個符號之前的資料；`test_dllload_module_is_the_original_s` 的期望值跟著改。

這張票不改建置旗標（旗標在第 89 張改）。

## Acceptance criteria

- [ ] 三個工具各有測試涵蓋新規則，包含仍然要拒絕的情形
- [ ] 在暫存區把 `dllload.c` 改成 flat 建置：`blockcov.py build` 通過、機器碼比對不再把那 8 byte 算成前一個函式的指令、`cid.object_functions` 讀得過 `DLLLOAD.OBJ`
- [ ] 現行建置下三個工具的結果不變；`_index.md` 同步
