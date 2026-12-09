# 97: 改用 WPP386（十二）：編譯器特性逐條重測，第 3 階段的提示改寫

Status: ready-for-agent
Blocked by: 95

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 6 項的 `toolchain_quirks.md` 與第 7 項。

1. `rebuild_info/build_test/toolchain_quirks.md`（以及 `equivalence/watcom_abi.md`「型別版面與常數的 codegen」等以 WCC386 實測寫下的編譯器行為）逐條以 WPP386 在 DOSBox-X 內重測：仍成立的留下，不成立的改寫或刪掉；重測用的小型測試收進 `tools/compiler_id/micro/` 或既有的對應工具。
2. `rebuild_info/original_compiler.md`「兩個編譯器的差別」改寫成改寫者用的寫法對照表（原版的指令對應哪一種寫法），WCC386 那一欄只在說明 `dllload.c` 時保留。
3. `tools/rewrite_run/` 的提示（`rewrite.wf.js` 與工作包）中提到 WCC386 或要容忍兩個編譯器差別的句子，改成指向這張表與 `src_conventions.md` 的 enum 規定；`test_rewrite_wf.py` 同步。
4. [第 35 張](35-phase3-pilot-one-function.md)記下續跑的起點：從頭重做它的試跑。

## Acceptance criteria

- [ ] `toolchain_quirks.md` 的每一條都有 WPP386 的重測結果為依據
- [ ] 第 3 階段的提示不再以 WCC386 為前提，相關測試通過
- [ ] 第 35 張已註明續跑的起點；本票與第 96 張完成後第 80 張設為 resolved

## Comments

- 第 89 張帶過來：`tools/src_ghidra_refine/` 的三支試做腳本（`proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_watcom_probe.py`）以 `set WCC386=` 加 `build_fd2.CF` 編譯小型測試。`CF` 現在沒有 `-ms`，而且遊戲檔的編譯器是 WPP386，這三支若還要用，結果要以 WPP386 重做；重測編譯器特性時一併決定留或刪。

- 第 95 張帶過來：`rebuild_info/original_compiler.md` 新增「原版的指令對應的寫法」一節（重看已合併單位時實測的六種寫法）。改寫第 3 階段的提示時，把改寫者指向這一節。
