# 83: `fd2_dpmi_*` 的宣告改成讓 EBX 可改動

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 81 張](81-handwritten-asm-recheck.md)判定原版 `0x361CC`～`0x36343` 的 6 個 `fd2_dpmi_*` 函式是關掉堆疊探測編譯的 `cdecl` 函式：其中 5 個改寫 `EBX` 而不保存（Watcom 9.5a 的 `cdecl` 函式不保存 `EBX`，一般的函式會），暫存器間指令都是編譯器的編碼（`rebuild_info/original_compiler.md`「沒有堆疊探測的函式」、`tools/compiler_id/data/no_probe.tsv`）。src/ 的 `util/dpmi.c` 以一般的原型定義它們，所以編出來的函式會保存 `EBX`。

試驗（在 src/ 的副本上替 6 個原型加上 `#pragma aux <函式> modify [eax ebx ecx edx];`）：`fd2_dpmi_lock_region` 與原版的距離從 13 降到 2、`fd2_dpmi_unlock_region` 從 10 降到 0，`fd2_dpmi_lock_size`、`fd2_dpmi_unlock_size` 維持 3，`fd2_dpmi_free_dos_memory` 維持 6；`fd2_dpmi_alloc_dos_memory` 從 30 變成 37（src/ 多了原版沒有的清零呼叫，與宣告無關）。

使用者決定只加宣告、不改名（它們位在音效程式庫的記憶體支援函式之間、推論是隨程式庫提供的支援單元，但執行檔中沒有符號可以核對）：

1. `src/include/util.h` 的 6 個 `fd2_dpmi_*` 原型加上 `#pragma aux <函式> modify [eax ebx ecx edx];`，註解寫明依據（它們是 `cdecl` 函式的編譯結果，不是手寫組語）；`rebuild_info/src_conventions.md` 與 `rebuild_info/equivalence/rules.md` 的宣告規則目前只講手寫組語函式，補上這一類。
2. 逐函式確認加上宣告後與原版的差別，能以不改變行為的寫法消除的（例如 `fd2_dpmi_lock_size` 的 `MOV EBX,[ESP+8]`／`PUSH EBX`、`fd2_dpmi_alloc_dos_memory` 多出的清零）一併處理，處理不了的記下原因。
3. `fd2_ail_set_alloc_fnptr`、`fd2_ail_set_free_fnptr` 沒有用到 `EBX`，原版也沒有任何呼叫者，從機器碼看不出宣告，維持現狀。

## Acceptance criteria

- [ ] 6 個 `fd2_dpmi_*` 的原型帶有宣告，`tools/compiler_id/noprobe.py dist` 中它們與原版的距離不比現在大，逐函式的結果記在 Comments
- [ ] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新；`tests/asm_align/functions.tsv` 的 `not_asm` 列仍然成立
- [ ] 宣告規則的文件已涵蓋這一類函式

依據：[第 81 張](81-handwritten-asm-recheck.md) Comments 的使用者決定。與[第 80 張](80-build-with-wpp386.md)沒有先後限制；後做的一張要以另一張完成後的建置為基準。
