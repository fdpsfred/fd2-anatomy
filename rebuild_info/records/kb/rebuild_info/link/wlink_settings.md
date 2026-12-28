# rebuild_info/link/wlink_settings.md

判斷者：agent
commit：cdef6e162

## L3-5 3:a60dd92c090a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2.lnk` 由建置工具產生，工具是 9.5a，在 DOSBox-X 內執行 | repo tools/fd2_build/build_fd2.py；run 讀目前建置的輸出，連結器的標題是 WATCOM Linker Version 9.5a | 修改 | 刪去「避免 `_iobuf` layout 差異」與「可玩、是 ground truth」：前者沒有查到依據，後者與連結設定無關 |
| CRT 與原版同一版，建置操作與結構的正本 | repo rebuild_info/crt/fid_match.md；repo tools/fd2_build/_index.md；repo rebuild_info/link/le_layout.md | 改成連結 | 原來是純文字路徑 |

## L9-9 1:7de2a0f066d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 `.c` 一個目的檔，再與程式庫連結 | repo tools/fd2_build/build_fd2.py；run 讀 wlink map，64 個目的檔加 147 個程式庫模組 | 保留 | |

## L11-25 15:66fc1803b8f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指示檔的內容與次序（第 12～24 行） | repo tools/fd2_build/build_fd2.py；run 讀目前建置的 `fd2.lnk`，逐行相同 | 保留 | |
| 模組名稱取自輸出檔的主檔名 | data FD2.EXE+0x2ae0；run 解析重建版，第一個目的檔是 `lifemain.obj`，模組名稱是 `FD2` | 修改 | 原寫第一個目的檔決定模組名稱；重建版的實測不符 |

## L27-28 2:a61e6b582439

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有指定排列，由連結器決定；少定義的符號使建置失敗 | repo tools/fd2_build/build_fd2.py；repo rebuild_info/equivalence/rules.md | 修改 | 原稱為「神諭」與「權威 worklist」，改成直接說會發生什麼 |

## L30-36 7:776ef8a58207

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `system dos4g` 的內容：格式、stub、兩個搜尋路徑，沒有程式庫與啟動模組 | ext Watcom 9.5a BINB/WLSYSTEM.LNK 的 dos4g 段；run 用腳本讀目的檔，引用 `_cstart_` 的只有 `lifemain.obj`，map 中 `cstart` 來自 CLIB3S | 修改 | 原寫它會連入 cstart.obj；啟動模組其實在 CLIB3S 內 |
| 三個程式庫都要連結，各由誰引用 | run 用腳本列出 `ailv3.lib` 的外部符號（20 個 CRT 符號）與 64 個目的檔的外部符號（6 個引用 `__CHP` 與 `__init_387_emulator`） | 修改 | 刪去「目的檔的預設程式庫紀錄在沒有 libpath 的環境下不會被解析，不明列就全部 undefined」：`system dos4g` 本身就給了 libpath，這個原因不成立；`malloc` 不是 `ailv3.lib` 引用的符號，也刪去 |
| 不需要 GRAPH.LIB | run 讀 wlink map 的 Libraries Used，只有四個程式庫，0 個未解析符號；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 補上原版的情形：辨識出的 204 個函式沒有一個來自 GRAPH |
| `DLLLOAD.C` 模組由 src/ 定義 | src src/ail/dllload.c:1-750；repo rebuild_info/ail/calling_convention.md；run 用腳本核對，`ailv3.lib` 引用的 12 個非 CRT 符號全部定義在 `dllload.obj` | 改成連結 | 清單的正本在 calling_convention.md |

## L37-46 9:1c0b7acd796f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式庫模組依符號成為 undefined 的先後取用 | run 用腳本照這個規則從目的檔與程式庫算出 147 個模組的次序，與 wlink map 完全相同 | 保留 | |
| mixer 變數的鎖定多一個 byte，屬於 `math2err` | ghidra 0x49604-0x4960E AIL_internal_register_mix_globals；ghidra 0x538C0 data_crt_math_function_name_ptr_table；run 讀 wlink map，`ail_mix` 之後第一個 `_DATA` 不是 0 byte 的模組是 `math2err` | 保留 | |
| 少了任一個 `reference` 或次序對調的結果 | run 用同一支腳本改變起始的符號重算：少了 `AIL_startup` 或次序對調時 `math2err` 在 `ail_mix` 之前，少了 `sqrt` 時兩者之間多出 `heapen`、`cnvs2d`、`hook387` 等模組 | 保留 | |
| 不會多連模組；由 `verify_lib.py --exe` 檢查 | run 用同一支腳本比較，有沒有 `reference` 取用的模組集合都相同；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0 | 保留 | |
| 其他 CRT 模組的次序不重現 | repo rebuild_info/ail/inventory.md | 改成連結 | 原來是純文字路徑 |
| 不下 `option stack`，大小與原版相同 | repo rebuild_info/link/le_layout.md；ext Watcom 9.5a SRC/STARTUP/386/CSTART3S.ASM 的 STACK_SIZE equ 1000h；run 讀 wlink map，Stack size 是 0x1000 | 修改 | 原寫 dos4g 預設是 8K，原版必定下了 `option stack=4K`；重建版不下這個選項就是 4 KB |

## L50-54 4:a51a9ff6ec01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個選項不影響 EXE | commit 089994fbc；commit 889fd558f；commit 6b93e6318 | 保留 | |
| 各選項在 map 中的作用與使用者 | repo tools/asm_align/asm_align.py；repo tools/code_compare/code_compare.py；repo tools/fd2_build/wlink_map.py；run 讀 wlink map，有 `s` 標記的符號與 Module Segments 一節 | 修改 | 刪去「供 `_BSS` 的 layout 檢查」，建置中沒有這項檢查 |

## L58-64 7:54fcfb5a245d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標與意義（第 59～63 行） | repo tools/fd2_build/build_fd2.py；ext Watcom 9.5a WPP386.EXE 內的用法說明；run 讀目前建置的 `fd2build.conf`，兩個環境變數的內容相同 | 保留 | |

## L66-69 4:da7a9e4c9c64

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個編譯器、`ail/dllload.c` 的例外與定義的位置 | repo tools/fd2_build/build_fd2.py；repo rebuild_info/original_compiler.md；run 讀目前建置的 `build.bat` | 保留 | |

## L71-83 13:38f2cbed9f5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 記憶體模型與浮點選項 | repo rebuild_info/original_compiler.md | 改成連結 | 原來部分重述正本的內容 |
| 不加 `-o` 類選項時最接近原版 | repo rebuild_info/original_compiler.md；repo tools/compiler_id/compile.py | 修改 | 原寫「全部函式與原版逐指令對照通過」，實際上只有一部分函式的指令完全相同；`-oh`、`-ol+` 的錯誤訊息沒有實測依據，刪去 |
| `-s` 會拿掉探測，stack 下方緊鄰 `_BSS` | ext Watcom 9.5a WPP386.EXE 的用法說明：-s remove stack overflow checks；ghidra 0x36CD7-0x36CE4 __CHK；ghidra 0x546B0 | 保留 | |
| 沒有探測的函式怎麼對齊 | src src/crt/crt.c:21-21；src src/ail/dllload.c:50-50；ghidra 0x36DE3；ghidra 0x3D26E；ghidra 0x4D340；ghidra 0x4D8EA；repo tools/compiler_id/data/no_probe.tsv；run 列出 src/ 中全部的 `#pragma off (check_stack)`，沒有一處是 no_probe.tsv 判為 compiler_tail 的 23 個函式 | 修改 | 原寫沒有探測的函式都這樣對齊；編譯器留下的 23 個片段並沒有 |
| 中斷堆疊上的函式帶探測會被誤判 | ghidra 0x3E77E AIL_internal_timer_isr_master；ghidra 0x36CEA-0x36D11 __STK；repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 機制的說明正本在 playtest_bugs.md |
| WPP386 以名稱呼叫數學函式 | ghidra 0x21A5E；ghidra 0x21E0D；ghidra 0x21E57；repo rebuild_info/equivalence/rules.md；run 用腳本列出目的檔的外部符號，只有 `sqrt`、`sin`、`cos`，沒有 `IF@` 開頭的 | 改成連結 | 刪去 8 個 `IF@*` 的引用統計，正本 rules.md 已說明有影響的部分 |
| `FD2_PORTABLE_C` 的作用與哪些建置定義它 | repo tools/fd2_build/build_fd2.py；repo tools/fd2_play/build_replay.py；repo tools/timing/timing.py；repo tools/src_ghidra_refine/proto_asmalign_build.py；repo tools/compiler_id/compile.py；repo rebuild_info/equivalence/rules.md | 修改 | 補上 replay 的涵蓋率版；原文漏列 |

## L87-94 7:f0cd01e85afb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| LE 格式與 stub 對應 `system dos4g`，與 `386` 分不出來 | data FD2.EXE+0x2512；data FD2.EXE+0x28b8；ext Watcom 9.5a BINB/WLSYSTEM.LNK；ext Watcom 9.5a BIN/WLINK.LNK 的 386 段，與 dos4g 段內容相同；ext Watcom 9.5a SRC/WSTUB.C | 修改 | 原來把 header 的每個欄位各列一次，重複 le_layout.md；補上另一個同樣可能的設定 |
| 模組名稱 `f2` 是輸出檔的主檔名 | data FD2.EXE+0x2ae0；repo rebuild_info/link/le_layout.md；infer 重建版的模組名稱都等於輸出檔的主檔名，原版應該也是 | 修改 | 原寫取自第一個目的檔 |
| 連結了三個 Watcom 程式庫 | repo rebuild_info/crt/lookup_9.5a.json；repo rebuild_info/crt/matched_function_sources.md；run 統計 204 筆的來源程式庫，每一筆都在這三個之中 | 修改 | 原來只以模擬器的函式為證據 |
| 除錯資料的欄位是 0 | data FD2.EXE+0x2950；run 解析 LE header | 保留 | |

## L96-97 2:196379d32270

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| object 3 是組語原始檔的資料區段 | repo rebuild_info/link/le_layout.md；infer 指向 object 3 的 fixup 全部在手寫組語函式內 | 修改 | 原寫原作者在 C 原始碼把區段改名成 `FAR_DATA`；引用者不符 |
| C 程式的編譯單位 | repo rebuild_info/original_compiler.md | 改成連結 | 原寫依章節、戰鬥、介面等主題分成多個目的檔；正本的證據指向一個編譯單位 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| WLSYSTEM.LNK | Watcom 9.5a 工具組的檔案，不在 repo |
| wstub.exe | Watcom 9.5a 工具組的檔案，不在 repo |
| WSTUB.EXE | Watcom 9.5a 工具組的檔案，不在 repo |
| dos4g.exe | stub 會找的另一個執行檔名稱，遊戲沒有附 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `name FD2.LE` 會輸出不含 stub 的檔案 | ext Watcom 9.5a BINB/WLSYSTEM.LNK | 刪除 | stub 由 `system dos4g` 指定，與輸出檔名無關；沒有實測支持原來的說法 |
| 沒有 `system dos32a`／`pmodew`／`causeway` | ext Watcom 9.5a BINB/WLSYSTEM.LNK | 刪除 | 9.5a 的設定中沒有這三個，不必排除 |
| `option dosseg` 沒有意義、`runtime windows` 不適用 | repo tools/fd2_build/build_fd2.py | 刪除 | 建置沒有用到，也沒有證據 |
| 編譯旗標的 binary 證據表 | repo rebuild_info/original_compiler.md | 刪除 | 正本已有；`-zp4`、`-bt=dos4g`、`-d0` 三列只重述旗標的意義，不是證據 |
| AIL3DIG 與 AIL3MDI 是一個或兩個程式庫 | repo rebuild_info/ail/inventory.md | 刪除 | 兩者是驅動程式檔的識別字串，不是程式庫的名稱 |
| 與其他文件的交互（整節） | repo rebuild_info/link/_index.md | 刪除 | 相關文件已在用到的地方連結 |
