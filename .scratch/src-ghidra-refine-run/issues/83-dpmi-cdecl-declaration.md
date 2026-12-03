# 83: `fd2_dpmi_*` 的宣告改成讓 EBX 可改動

Status: resolved
Blocked by: (none)

## What to build

[第 81 張](81-handwritten-asm-recheck.md)判定原版 `0x361CC`～`0x36343` 的 6 個 `fd2_dpmi_*` 函式是關掉堆疊探測編譯的 `cdecl` 函式：其中 5 個改寫 `EBX` 而不保存（Watcom 9.5a 的 `cdecl` 函式不保存 `EBX`，一般的函式會），暫存器間指令都是編譯器的編碼（`rebuild_info/original_compiler.md`「沒有堆疊探測的函式」、`tools/compiler_id/data/no_probe.tsv`）。src/ 的 `util/dpmi.c` 以一般的原型定義它們，所以編出來的函式會保存 `EBX`。

試驗（在 src/ 的副本上替 6 個原型加上 `#pragma aux <函式> modify [eax ebx ecx edx];`）：`fd2_dpmi_lock_region` 與原版的距離從 13 降到 2、`fd2_dpmi_unlock_region` 從 10 降到 0，`fd2_dpmi_lock_size`、`fd2_dpmi_unlock_size` 維持 3，`fd2_dpmi_free_dos_memory` 維持 6；`fd2_dpmi_alloc_dos_memory` 從 30 變成 37（src/ 多了原版沒有的清零呼叫，與宣告無關）。

使用者決定只加宣告、不改名（它們位在音效程式庫的記憶體支援函式之間、推論是隨程式庫提供的支援單元，但執行檔中沒有符號可以核對）：

1. `src/include/util.h` 的 6 個 `fd2_dpmi_*` 原型加上 `#pragma aux <函式> modify [eax ebx ecx edx];`，註解寫明依據（它們是 `cdecl` 函式的編譯結果，不是手寫組語）；`rebuild_info/src_conventions.md` 與 `rebuild_info/equivalence/rules.md` 的宣告規則目前只講手寫組語函式，補上這一類。
2. 逐函式確認加上宣告後與原版的差別，能以不改變行為的寫法消除的（例如 `fd2_dpmi_lock_size` 的 `MOV EBX,[ESP+8]`／`PUSH EBX`、`fd2_dpmi_alloc_dos_memory` 多出的清零）一併處理，處理不了的記下原因。
3. `fd2_ail_set_alloc_fnptr`、`fd2_ail_set_free_fnptr` 沒有用到 `EBX`，原版也沒有任何呼叫者，從機器碼看不出宣告，維持現狀。

## Acceptance criteria

- [x] 6 個 `fd2_dpmi_*` 的原型帶有宣告，`tools/compiler_id/noprobe.py dist` 中它們與原版的距離不比現在大，逐函式的結果記在 Comments
- [x] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新；`tests/asm_align/functions.tsv` 的 `not_asm` 列仍然成立
- [x] 宣告規則的文件已涵蓋這一類函式

依據：[第 81 張](81-handwritten-asm-recheck.md) Comments 的使用者決定。與[第 80 張](80-build-with-wpp386.md)沒有先後限制；後做的一張要以另一張完成後的建置為基準。

## Comments

- 宣告：`src/include/util.h` 的 6 個原型都加了 `#pragma aux <函式> modify [eax ebx ecx edx];`，前面註明它們是 `cdecl` 函式的編譯結果、不是手寫組語。
- 寫法：`fd2_dpmi_alloc_dos_memory`、`fd2_dpmi_free_dos_memory` 拿掉原版沒有的 `memset`（原版只寫輸入暫存器區塊的 eax＋ebx／eax＋edx，其餘是堆疊殘值；這是行為修正，與第 36 張對 lock／unlock 的修正相同）；配置函式改成原版的 `ok` 旗標結構，區域變數的宣告順序是 `ok` 在前（順序相反時兩個暫存器區塊在堆疊上的位置對調）。
- 加上宣告與寫法之後，以 WCC386 9.5a、建置的 `-3s` 編譯，距離是 18／0／2／0／3／3（配置、釋放、鎖定範圍、解鎖範圍、鎖定、解鎖；改動前 30／6／13／10／3／3）。剩下的三處（鎖定與解鎖的 `MOV EBX,[ESP+8]`／`PUSH EBX`、鎖定範圍的 `SETE AL`／`AND EAX,0xFF`、配置以 `EDX` 當暫存）以各種 C 寫法、4 個 Watcom 版本、22 組最佳化選項都編不出來。
- 發現：對這個檔加 `-4s`（或 `-5s`，輸出相同）時，WCC386 9.5a／9.5b／9.5c 編出的 6 個函式與原版逐 byte 相同（只有連結器填入的 `CALL` 位移不同）；9.5 的配置函式差 4 條；WPP386 的配置函式在試過的兩種宣告順序下都差 16 條。所以原版的這個單元是 C 編譯器加 486 的指令選法編譯的，與遊戲函式不同。完整的表在 `rebuild_info/original_compiler.md`「沒有堆疊探測的函式」。
- 使用者的決定：建置對 `util/dpmi.c` 單獨加 `-4s`；這些函式要用正確的名稱。
  - `-4s`：`tools/fd2_build/build_fd2.py` 新增個別檔案的旗標表 `FILE_CF`，正式建置、replay 建置（`build_replay.py`）、`tools/compiler_id/`（`compile.py`、`asmdecl.py`）都經 `file_cf()` 套用；單元測試建置由產生器 `tests/genbuild.py` 把旗標寫進 `tests/build.bat`，`build_test.py` 再核對一次；測試 `tools/fd2_build/test_build_fd2.py`（7 項通過）。
  - 名稱：這一段 18 個函式是音效程式庫的 `DLLLOAD.C` 模組，6 個函式的原廠名稱是 `MEM_alloc_DOS`、`MEM_free_DOS`、`VMM_lock_range`、`VMM_unlock_range`、`VMM_lock`、`VMM_unlock`（出處與對照表在 `rebuild_info/original_compiler.md`）。改名牽動整個模組與 `ailv3.lib` 的重新產生，開成[第 84 張](84-dllload-module-vendor-names.md)。
- 逐函式的結果（`noprobe.py dist CAS`，改動前 → 改動後）：`fd2_dpmi_alloc_dos_memory` 30 → 0、`fd2_dpmi_free_dos_memory` 6 → 0、`fd2_dpmi_lock_region` 13 → 0、`fd2_dpmi_unlock_region` 10 → 0、`fd2_dpmi_lock_size` 3 → 0、`fd2_dpmi_unlock_size` 3 → 0。`fd2_ail_set_alloc_fnptr`（0）、`fd2_ail_set_free_fnptr`（2）維持現狀；後者的 2 條是 src/ 還帶著原版沒有的堆疊探測（`util/misc.c` 的 `#pragma on (check_stack)` 在它之前），這兩個函式在 `-3s` 與 `-4s` 下的輸出相同，已記在第 84 張。
- 驗證（直接在主線 checkout，`base` 是 `100d7817`，行為修正走完整路徑）：
  - 建置與組語逐條比對通過；機器碼比對：只有這 6 個函式不同，資料與 LE 標頭沒有不同。`tests/asm_align/functions.tsv` 的 6 列 `not_asm` 仍然成立（以 C 寫成、整檔關掉堆疊探測）。
  - 靜態 review：6 個函式的 `records/review/` 都依新的 src/ 寫好（4 份新增、2 份更新），點名 `failures 0`。
  - 整局差分（`--fixed` 加跑兩個被修正的函式）：12 個案例、36 個檢查點全部一致。改變的區塊中 3 個沒有被任何案例執行，只有靜態 review：`fd2_dpmi_alloc_dos_memory` 的配置失敗分支（已列進 `static_only.tsv`）、`fd2_dpmi_lock_region` 與 `fd2_dpmi_unlock_region` 各一個區塊（原本就在名單上）。
  - golden 5 個場景都通過（含傷害公式 oracle）；單元測試依範圍判定不必跑，但這次改了測試建置本身，所以整套跑了一次（`build_test.py`：`gate_pass` 為 true、30 項通過、0 失敗，`util\dpmi.c` 以 `-4s` 編譯零警告）；6 個函式都不是計算類、時序敏感或手寫組語函式，沒有第 2 層與時序的關卡。
  - `tools/compiler_id/test_compiler_id.py -k Unit` 31 項通過。baseline 已更新。Ghidra 沒有改動：`fd2_dpmi_lock_region`、`fd2_dpmi_unlock_region` 的標頭沒有改，其餘 4 個的 plate 在改動前就還沒對齊（第 3 階段尚未處理），由第 84 張改名時一併處理。
  - `phase1_followups.tsv` 的第 570、575 筆（兩個函式的 `memset`）已由本票解決，改掛到本票。
- 給第 80 張：`util/dpmi.c` 是 C 編譯器的輸出，建置改用 WPP386 時這個檔要留在 WCC386（WPP386 加 `-4s` 的配置函式差 16 條）。
