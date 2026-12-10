# 97: 改用 WPP386（十二）：編譯器特性逐條重測，第 3 階段的提示改寫

Status: resolved
Blocked by: 95

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 6 項的 `toolchain_quirks.md` 與第 7 項。

1. `rebuild_info/build_test/toolchain_quirks.md`（以及 `equivalence/watcom_abi.md`「型別版面與常數的 codegen」等以 WCC386 實測寫下的編譯器行為）逐條以 WPP386 在 DOSBox-X 內重測：仍成立的留下，不成立的改寫或刪掉；重測用的小型測試收進 `tools/compiler_id/micro/` 或既有的對應工具。
2. `rebuild_info/original_compiler.md`「兩個編譯器的差別」改寫成改寫者用的寫法對照表（原版的指令對應哪一種寫法），WCC386 那一欄只在說明 `dllload.c` 時保留。
3. `tools/rewrite_run/` 的提示（`rewrite.wf.js` 與工作包）中提到 WCC386 或要容忍兩個編譯器差別的句子，改成指向這張表與 `src_conventions.md` 的 enum 規定；`test_rewrite_wf.py` 同步。
4. [第 35 張](35-phase3-pilot-one-function.md)記下續跑的起點：從頭重做它的試跑。

## Acceptance criteria

- [x] `toolchain_quirks.md` 的每一條都有 WPP386 的重測結果為依據
- [x] 第 3 階段的提示不再以 WCC386 為前提，相關測試通過
- [x] 第 35 張已註明續跑的起點；本票與第 96 張完成後第 80 張設為 resolved

## Comments

- 第 89 張帶過來：`tools/src_ghidra_refine/` 的三支試做腳本（`proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_watcom_probe.py`）以 `set WCC386=` 加 `build_fd2.CF` 編譯小型測試。`CF` 現在沒有 `-ms`，而且遊戲檔的編譯器是 WPP386，這三支若還要用，結果要以 WPP386 重做；重測編譯器特性時一併決定留或刪。

- 第 95 張帶過來：`rebuild_info/original_compiler.md` 新增「原版的指令對應的寫法」一節（重看已合併單位時實測的六種寫法）。改寫第 3 階段的提示時，把改寫者指向這一節。

- 第 96 張帶過來：
  - `rebuild_info/equivalence/rules.md` 中三條以 WCC386 寫下的編譯器行為已在第 96 張以 WPP386 重測並改寫，不必重做：`sqrt`／`sin`／`cos` 的 intrinsic 呼叫（只有 WCC386 會編成 `IF@D*`，小型測試 `micro/mathi.c`、`mathn.c`）、未初始化全域的擺放順序（兩個編譯器都定義在 `_BSS`、沒有 communal 變數，WPP386 依定義的先後，小型測試 `micro/bss.c`、`bssdecl.c`）、字串常數的份數。`verification.md`「eqcheck」的機制說明與 `build_test/playtest_bugs.md` B、F、G 類的根因句也已同步。
  - `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」沒有動，其中最後一點「`const` 全域不會被摺成立即數、放在 CONST2」與 `src_conventions.md`「唯讀資料的 `const` 與擺放」的 WPP386 實測相反，重測時要改寫。
  - `tools/header_split/assert_probe.py` 把編譯器寫死成 `WCC386.EXE`（`_index.md` 也寫 wcc386）；`ASSERT_OFFSET`／`ASSERT_SIZE` 的實測要以 WPP386 重做，與三支 `proto_*_probe.py` 一併決定。`tools/src_ghidra_refine/_index.md` 中 `proto_build_cov.py` 那一列的「`wcc386 -ep`」與 `tools/fd2_build/build_fd2.py` 的 docstring「BSS/COMDEF layout inspection」也還是舊說法（後者改動會讓以建置 script 為輸入的共用快取失效，留到有其他理由改這支 script 時一起改）。
  - `tools/compiler_id/` 整份 src/ 比較兩個編譯器時改用 small 模型的 tag（`compile.py --compilers KQ`，`KAS`、`QAS`…）：WCC386 的 flat 目的檔把資料放在 `_TEXT` 開頭並以位址引用，`omf.functions` 不接受。改寫「兩個編譯器的差別」時引用的數字以這組建置為準。

- 完成的內容與重測結果：
  - `toolchain_quirks.md` 每一條都以正式建置的工具在 DOSBox-X 內重測並改寫，量法是 `tools/compiler_id/quirks.py`，由 `Dosbox` 測試 `test_toolchain_traps` 固定。與原本寫的不同之處：區塊中間的宣告只有 WCC386 拒絕（遊戲檔的 WPP386 接受）；長檔名的原始檔兩個編譯器都打不開、WLINK 因名稱被截成 8 個字元而打得開、WLIB 命令列與 command file 都打不開；命令列的上限是「程式拿到的尾端 126 個字元」而不是整行約 176 個字元，內部命令的行不受限；network redirector 只讓 WLINK 失敗，WLIB 正常；DOSBox-X 自己在 `Z:\BIN` 帶一份 `DOS4GW.EXE`，排在 Watcom 的之前。
  - `watcom_abi.md`「型別版面與常數的 codegen」逐條重測並改寫（小型測試 `micro/layout.c`、`anon.c`、`anonst.c`，測試 `test_type_layout`）。WPP386 與原本寫的不同之處：enum 的號性（值放得進有號型別就用有號，0–127 是有號 1 byte）；沒有 `-ei`；匿名 struct 編不過（E308，已寫進 `src_conventions.md`）；`const` 純量會折成立即數；陣列大小為負的錯誤是 E035（`micro/dimok.c`、`dimneg.c`；`src/include/` 實際的斷言由 `assert_probe.py` 實測）。
  - ADR 0001 的內嵌組譯器限制（區段長度上限、註解寫法、尾段合併、`modify`、`memset`／`memcpy` 展開）以 WPP386 重測：三支量測腳本改用正式建置的編譯器、反組譯改在 DOSBox-X 內執行，1489 個註解與長度案例、159 個尾段合併案例逐案與 WCC386 的舊結果比對。結論都相同，只有錯誤代碼不同（超過上限是 E447）與 flat 模型下 `memset`／`memcpy` 的展開不再存取 ES；尾段合併只有兩個實驗性的 `aborts` 重設案例（`abortr1`、`abortr2`）不同，ADR 與 src/ 都沒有用到那種寫法。
  - 重測中找到並釐清的一條規則：`#pragma aux` 程式碼字串以名稱呼叫的函式，要在那一行 `#pragma aux` 之前定義（WPP386 在那一行就組譯字串，否則 E229）；使用這段字串的函式仍可排在被呼叫的函式之前，所以原版「呼叫排在自己後面的常式」的順序寫得出來。`src_conventions.md` 原本只寫「引用的函式要先定義」，已改寫並補進 ADR 0001；小型測試 `micro/auxlate.c`、`auxearly.c`，測試 `test_aux_burst_that_calls_a_later_function`。
  - 試做腳本的去留：`proto_watcom_probe.py` 與 `proto_watcom_cases/` 刪除（由上述小型測試取代）；`proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_asmalign_auxsyntax_probe.py` 留下並改用 WPP386（第 63 張的手寫組語單位還會用到）；`tools/header_split/assert_probe.py` 改用正式建置的編譯器、目的檔改由主機端的 `omf.py`／`cid.py` 讀，不再在主機執行 WDISASM。
  - `original_compiler.md`「兩個編譯器的差別」改寫成「原版的指令對應的寫法」的對照表，WCC386 只留在 `ail/dllload.c` 那一張表；改寫者的提示（`rewrite.wf.js`）指向這張表與 `src_conventions.md` 的 enum 規定，`test_rewrite_wf.py` 同步；對照表中其他測試沒有固定的列由 `test_phrasings_of_the_rewriters_table` 固定。提示原本沒有提到 WCC386 的句子，所以是新增一段而不是改寫。
  - `tools/fd2_build/build_fd2.py` 的三處舊說法（命令列「約 176 個字元」、WLIB 也會被 redirector 擋下、map 的「BSS/COMDEF layout inspection」）一併改正，`hash_check.py` 通過（`FD2.EXE` 不變）；以建置 script 為輸入的主線建置快取因此失效，下次使用時重建。`build_replay.py`、`pack_libs.py`、`run_test.py`、`run_sfxdiag.py` 中同樣的註解也已改正，`rebuild_info/build_test/workflow.md` 教人在主機執行 `BINNT\WDISASM.EXE` 的一節改寫成主機端讀目的檔與 DOSBox-X 內反組譯兩種做法。
  - `toolchain_quirks.md` 中沒有重測的只有一句（DOSBox-X 2026.05.02 版沒有 redirector 的問題、以名稱開啟的裝置能正常關閉）：本機只有 2026.08.02，文件已註明它沒有以目前的工具重測。
