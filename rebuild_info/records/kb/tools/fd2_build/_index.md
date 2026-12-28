# tools/fd2_build/_index.md

判斷者：agent
commit：2bd9a0c0d

## L3-3 1:40b0bee0ed24

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯與連結不使用 tests/，只有關卡讀 tests/asm_align/ | repo tools/fd2_build/build_fd2.py:180-200,203-240,424-427；run 以目前的 src/ 重新產生 `build.bat`、`fd2.lnk`、`fd2build.conf` 的內容，與正式建置留下的三份相同，掛載的只有 src/、Watcom、建置資料夾與 libs/ | 保留 | |
| 單元測試是另一套建置 | repo tools/code_emit/_index.md | 改成連結 | 原文在多處重複說明「與 test 建置分開、不碰 tests/OUT」 |
| 三種建置的分工 | repo rebuild_info/build_test/workflow.md | 改成連結 | 比單元測試少一個標頭路徑的說明，正本在那裡 |

## L5-14 10:21b70f0658be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與資料夾相同 | run 列出資料夾的檔案，除 `_index.md` 外正好是表中 8 個 | 修改 | 新增 `usage.md`；原來各列寫了實作細節，使用者要知道的移到那裡 |
| build_fd2.py 的用途，編譯器與旗標定義在這裡 | repo tools/fd2_build/build_fd2.py:91-153,342-428 | 修改 | 只留用途；選項、結束碼與參數移到 `usage.md` |
| wlink_map.py 的用途 | repo tools/fd2_build/wlink_map.py；repo tools/ail_extract/verify_lib.py:38；repo tools/asm_align/asm_align.py:93；repo tools/code_compare/code_compare.py:128 | 修改 | 原來列出使用它的工具而漏了 `tools/ail_extract/`，改成不列名單 |
| analyze_undefined.py 的用途 | repo tools/fd2_build/analyze_undefined.py:47-80 | 修改 | 原寫會與 `workspace/data_emit/` 的工作清單對帳，程式沒有這個動作 |
| crt_modules.py 的用途 | repo tools/fd2_build/crt_modules.py:28-57 | 保留 | |
| 三支測試各測什麼 | repo tools/fd2_build/test_build_fd2.py:65-319；repo tools/fd2_build/test_wlink_map.py:90-248；repo tools/fd2_build/test_crt_modules.py:38-67 | 修改 | 原來逐項列出測試內容；`test_build_fd2.py` 補上建置輸出的判讀與 `analyze_undefined.py` |

## L18-26 9:2b37594998ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正式建置的指令與輸出位置 | run `python tools/fd2_build/build_fd2.py`，結束碼 0，`FD2.EXE` 354631 bytes，與 baseline 逐 byte 相同 | 保留 | |
| analyze_undefined.py 的指令 | run 對目前的正式建置執行它的 `main()`（輸出改寫到暫存檔），0 個未定義的符號 | 保留 | |
| crt_modules.py 的指令，沒有輸出就是都有 | run `python tools/fd2_build/crt_modules.py`，結束碼 0、沒有輸出，給一份較舊建置的 map 時列出 7 個模組 | 修改 | 原來沒有寫指令 |
| 建置另一棵來源樹的指令 | run `python tools/dosbox_slots/test_dosbox_slots.py` 的 `Launchers.test_build_fd2`，以 `--src src --libs libs --out <暫存資料夾> --no-gate` 執行 `build_fd2.py`，結束碼 0 並產生 `FD2.EXE`（整支測試另有 1 項失敗，原因是當時有別的 DOSBox-X 在跑，與這個指令無關）；run 比對 `tools/shared_cache/` 以同樣四個選項從 commit `5784a7dbf` 的匯出樹建置的 `FD2.EXE`，sha256 與正式建置相同 | 保留 | |
| 三支測試的指令 | run `python tools/fd2_build/test_build_fd2.py`，18 項通過；run `python tools/fd2_build/test_wlink_map.py`，16 項通過；run `python tools/fd2_build/test_crt_modules.py`，4 項通過，都沒有略過的項目 | 保留 | |

## L28-28 1:03a7db5c2b74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正式建置需要 DOSBox-X、Watcom 與開著 FD2.LE 的 Ghidra | repo tools/fd2_build/build_fd2.py:53,388-389,424-427；repo tools/asm_align/asm_align.py:12-16,286 | 修改 | 原來沒有寫 Ghidra；組語關卡從它讀原版的函式 |
| 三支測試不需要 DOSBox-X，兩支有項目讀正式建置的 map、沒有建置時略過 | repo tools/fd2_build/test_build_fd2.py:1-5；repo tools/fd2_build/test_wlink_map.py:170-174,239-244；repo tools/fd2_build/test_crt_modules.py:48-51 | 修改 | 原寫 `test_crt_modules.py` 要先建置；其實沒有建置時是略過那些項目 |

## L30-30 1:fe3a8d7fbce0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結指示檔與編譯旗標 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來的「連結設定」一節重複正本，而且有錯：寫 `system dos4g` 時 `.obj` 的預設程式庫沒有搜尋路徑而找不到，其實 `WLSYSTEM.LNK` 有設定；寫 `ailv3.lib` 引用 `malloc`，其實沒有直接引用 |
| 改動 src/ 後的關卡 | repo rebuild_info/verification.md | 改成連結 | 原來沒有提到；關卡的正本在那裡 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `system dos4g` 不會自動帶入 CLIB3S，因為 obj 的程式庫記錄沒有路徑 | ext Watcom 9.5a BINB/WLSYSTEM.LNK 的 `system begin dos4g`，有 `libpath`；repo rebuild_info/link/wlink_settings.md | 刪除 | 理由不成立，正本已有正確說明 |
| `ailv3.lib` 的外部符號由 `src/ail/dllload.c` 定義，獨立的程式也要自己編譯它 | repo rebuild_info/ail/calling_convention.md；repo tools/ail_extract/_index.md | 刪除 | 重複；正本在這兩份文件 |
| 每個 obj 的命名規則 | repo rebuild_info/src_map.md | 刪除 | 重複；`usage.md` 有連結 |
