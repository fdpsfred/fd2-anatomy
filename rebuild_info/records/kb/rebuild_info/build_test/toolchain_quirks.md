# rebuild_info/build_test/toolchain_quirks.md

判斷者：agent
commit：e1be140f2

## L3-4 2:6770aa1608a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔的範圍 | repo rebuild_info/build_test/toolchain_quirks.md | 修改 | 原寫「重建任何 FD2 object」並夾雜英文；改成列出三種建置 |
| AIL 專屬的陷阱在另一份文件 | repo rebuild_info/ail/build_quirks.md | 改成連結 | 原是反引號路徑與內容列舉 |

## L6-8 3:e0ee55ef27ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以正式建置的工具在 DOSBox-X 2026.08.02（-silent）內實測 | repo tools/compiler_id/quirks.py:1-26；repo tools/compiler_id/compile.py:86-123；ext 安裝的 DOSBox-X changelog.txt 開頭的版本 2026.08.02 | 修改 | 原寫「每一條」都實測；DOSBox-X 內部的原因是讀原始碼得到的，AIL 名稱的規定與測試建置也不在這支程式內，改成「除了另外註明的以外」 |
| 量測程式與固定預期值的測試 | repo tools/compiler_id/test_compiler_id.py:1402-1480；run 讀 `python tools/compiler_id/quirks.py` 最近一次執行留下的輸出檔，把 test_toolchain_traps 的斷言套在上面，全部通過（沒有重跑 DOSBox-X） | 保留 | |

## L12-15 4:10a7a188af6a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 接受區塊中間與 for 內的宣告，沒有警告或錯誤 | repo tools/compiler_id/micro/mixdecl.c；repo tools/compiler_id/test_compiler_id.py:1407-1411；run 讀 quirks.py 的輸出，mixdecl.c 經 WPP386「no warnings, no errors」並有目的檔 | 修改 | 原寫「沒有訊息」；編譯器照常印出摘要，改成沒有警告或錯誤 |
| WCC386 從 E1077 開始報一連串錯誤、不產生目的檔 | run 讀 quirks.py 的輸出，mixdecl.c 經 WCC386 有 9 個錯誤，第一個是 E1077，沒有目的檔 | 保留 | |
| 正式建置交給 WCC386 的只有 ail/dllload.c | repo tools/fd2_build/build_fd2.py:95-113；run 讀正式建置的 build.bat，WCC386 只有一行 | 保留 | |
| 小型測試的位置 | repo tools/compiler_id/micro/mixdecl.c | 修改 | 原寫 `micro/mixdecl.c`，不是完整路徑 |
| src/ 的寫法規定 | repo rebuild_info/src_conventions.md | 改成連結 | 原是反引號路徑 |

## L19-26 7:83b182ba54df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正式建置的設定沒有開長檔名支援 | repo tools/fd2_build/build_fd2.py:241-272；ext DOSBox-X 的 dosbox-x.reference.full.conf，lfn 預設 auto，回報的 DOS 版本至少 7.0 才開 | 修改 | 原寫「建置用的設定」；AIL 程式庫打包的 conf 寫了 lfn=true |
| 超過 8 個字元的名稱不能照原樣使用 | repo tools/compiler_id/test_compiler_id.py:1412-1427 | 修改 | 原寫「一律被 DOS 截成前 8 個字元」；WLIB 用長名稱打不開已截短的檔，與「一律」不符，結果以表列為準 |
| 長名稱的原始檔打不開 | run 讀 quirks.py 的輸出，WPP386「Error! E059: unable to open 'longsourcename.c'」、WCC386「Unable to open 'longsourcename.c'」，都沒有目的檔 | 保留 | |
| -fo= 的長名稱只留前 8 個字元 | run 讀 quirks.py 的輸出，寫出的檔是 longobje.obj | 保留 | |
| WLINK 以長名稱連結成功 | run 讀 quirks.py 的輸出，指令檔與命令列兩種都產生 EXE、沒有警告 | 保留 | |
| WLIB 以長名稱打不開，程式庫是空的 | run 讀 quirks.py 的輸出，兩種都是「Error! Could not open file」，程式庫 0 個模組，短名稱的對照組有 1 個 | 保留 | |

## L28-30 3:f21746c849cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| src/ 的 .c／.h 與目的檔主幹不超過 8 個字元 | repo tools/fd2_build/build_fd2.py:178-200；run 掃描 src/ 全部 .c 與 .h，沒有主幹超過 8 個字元的 | 修改 | 原寫「每個目的檔」；AIL 逐函式的目的檔名稱很長，限定為正式建置 |
| AIL 打包先複製成 A0001.OBJ | repo tools/ail_extract/pack_libs.py:43-73 | 修改 | 原寫複製 `objs/*.obj`；程式只取 `ail_*.obj` |
| 模組名稱取自 THEADR | repo tools/compiler_id/test_compiler_id.py:1427；repo tools/ail_extract/omf_writer.py:257-258；run 讀 pack_libs.py 留下的 ailv3.lst，模組名是 ail_api、ail_dig 等，不是 A0001 | 保留 | |

## L34-34 1:9085f6ff357c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多行 if/else 的每一行都執行 | repo tools/compiler_id/quirks.py:78-79；run 讀 quirks.py 的輸出，ifyes、ifno、ifafter 三個檔都寫出 | 保留 | |

## L36-42 6:194e1700a4ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 尾端最多 126 個字元，包含開頭的空格 | repo tools/compiler_id/quirks.py:44-54,115-117；repo tools/compiler_id/test_compiler_id.py:1435-1450 | 修改 | 補上開頭的空格也計入 |
| 編譯器第 127 個字元以後消失，照殘缺的命令列執行 | run 讀 quirks.py 的輸出，WPP386 尾端 122 到 126 個字元時最後的旗標有效，127 到 131 個時 E080，旗標展開成 175 個字元時沒有寫出 -fo= 指定的目的檔 | 修改 | 註明是以 WPP386 實測；「不報錯地消失」改成沒有「太長」的訊息，因為殘缺的旗標本身會引起編譯錯誤 |
| DOS/4G 程式的路徑加尾端超過 125 個字元不啟動 | run 讀 quirks.py 的輸出，路徑 13 個字元，尾端 112 個時正常、113 個起印出 Stub exec failed、Z:\BIN\dos4gw.exe、Argument list too big；ext Watcom 9.5a 的 SRC/WSTUB.C，stub 把路徑與尾端當成兩個參數交給 DOS4GW；ext DOSBox-X 原始碼標籤 dosbox-x-v2026.08.02 的 src/shell/shell_cmds.cpp DOS_Shell::DoCommand，執行前去掉行尾的空格 | 修改 | 原寫超過 126 個；那是把轉向符號之前的空格也算進尾端，這個空格不會傳給程式。訊息分三行，原來以「…」帶過中間的路徑 |
| 內部命令不受限制，實測 295 個字元 | repo tools/compiler_id/test_compiler_id.py:1432-1434；run 讀 quirks.py 的輸出，`set LEN=` 加 287 個字元全部保留 | 保留 | |

## L44-46 3:54e1634cc8b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標由同名的環境變數承載 | repo tools/fd2_build/build_fd2.py:82-113,130-143 | 修改 | 補上呼叫行還有個別檔案的選項（ail/dllload.c 的 -4s） |
| 195 個字元的旗標全部生效 | run 讀 quirks.py 的輸出，WPP386 變數長 195，flagchk.c 編譯成功 | 保留 | |
| compile.py 檢查每一行長度，其他工具沒有 | repo tools/compiler_id/compile.py:95-97；run 在 tools/ 與 tests/ 的 Python 程式搜尋行長檢查，只有 compile.py 一處 | 修改 | 原寫「產生批次檔的工具另外檢查」，讀起來像每支工具都有；補上實際的上限 120，而且是展開前的長度 |

## L48-49 2:217b8487ab76

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| rename 不覆蓋已存在的檔，批次檔繼續執行 | repo tools/compiler_id/quirks.py:105-107；run 讀 quirks.py 的輸出，來源檔還在，目的檔仍是 second，後面各行都有輸出 | 保留 | |
| 先刪掉舊檔再改名 | run 在 tools/ 與 tests/ 搜尋批次檔的 rename，只有 quirks.py 的實測用到 | 修改 | 原寫「build script 每次 rename 前」都這樣做；現在沒有任何建置腳本使用 rename，改成使用時的建議 |

## L53-54 2:ee092bf460c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| redirector 開啟時 WLINK 報 Error(2010) 並中止，不產出 EXE | repo tools/compiler_id/test_compiler_id.py:1474-1477；run 讀 quirks.py 的輸出，「Error(2010): I/O error processing stdaux」，沒有 EXE | 保留 | |
| 預設值是 true | ext DOSBox-X 的 dosbox-x.reference.full.conf，network redirector = true | 保留 | |
| WLIB 與 WPP386 正常 | repo tools/compiler_id/test_compiler_id.py:1478-1480；run 讀 quirks.py 的輸出，程式庫有 1 個模組、目的檔寫出 | 保留 | |

## L56-59 4:93d9c1667d90

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 關檔時以 NetworkHandleList 判斷，初值為 0 而誤判第 0 項 | ext DOSBox-X 原始碼標籤 dosbox-x-v2026.08.02 的 src/dos/dos_files.cpp DOS_CloseFile、src/dos/dos_network2.h Network_IsActiveResource、src/dos/dos.cpp NetworkHandleList | 保留 | |
| handle 3（AUX）指到第 0 項 | ext 同一標籤的 src/dos/dos.cpp DOS_OpenDefaultHandles，註解與程式都把 AUX 放在第 0 項 | 保留 | |
| Network_CloseFile 對第 0 項直接回報失敗，錯誤碼 0 | ext 同一標籤的 src/dos/dos_network2.h Network_CloseFile，handle 不大於 0 時設錯誤碼 0 並傳回 false | 修改 | 原寫「轉去呼叫宿主端的 close() 而失敗」；第 0 項在呼叫 close() 之前就返回了 |
| WLINK 啟動時關閉 stdaux，失敗就中止 | infer 錯誤訊息指名 stdaux，關掉 redirector 就正常，沒有反組譯 WLINK | 修改 | 原來寫成事實，改成註明是推論 |

## L61-68 6:573c5bb18158

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| conf 加上 network redirector=false | repo tools/fd2_build/build_fd2.py:252-256；run 讀 quirks.py 的輸出，這個設定下 WLINK 產生 EXE | 保留 | |
| 跑 Watcom 工具的 conf 都已寫入 | repo tests/dosbox.conf:7-8；repo tools/fd2_play/build_replay.py:146；repo tools/compiler_id/compile.py:107；repo tools/ail_extract/pack_libs.py:89；repo tools/ail_extract/run_test.py:158；repo tools/snd_kbd_diag/run_sfxdiag.py:64；repo tools/t108_86box/build.py:29；repo tools/src_ghidra_refine/proto_asmalign_probe.py:492；repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py:615 | 修改 | 原來列出七個檔，漏了三個；改成說明搜尋方法，清單不會過時 |

## L72-73 2:c4312fcbe166

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOS4GW.EXE 在 PATH 或目前目錄就能執行，都沒有時的訊息 | repo tools/compiler_id/quirks.py:123-130；run 讀 quirks.py 的輸出，只在目前目錄與只在 PATH 時都印出 fd2_m_hello ran，都沒有時印出 Stub exec failed 等三行；ext Watcom 9.5a 的 SRC/WSTUB.C，依 DOS4GPATH、PATH 的次序找 | 修改 | 訊息分三行，原寫成一行；補上 DOS4GPATH |

## L75-78 4:0308ee1399f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOSBox-X 在 Z:\BIN 有自己的 DOS4GW.EXE | run 讀 quirks.py 的輸出，353,668 byte，Watcom 的 BIN\DOS4GW.EXE 是 244,716 byte | 修改 | 補上兩份不是同一個檔 |
| PATH 的 Z:\ 被展開，排在 D:\BIN 之前，找到的是 DOSBox-X 的那一份 | run 讀 quirks.py 的輸出，PATH=Z:\;Z:\SYSTEM;Z:\BIN;…;D:\BIN;D:\BINB，錯誤訊息印出 Z:\BIN\dos4gw.exe；repo tools/fd2_build/build_fd2.py:266 | 修改 | 補上次序來自建置的 conf，以及「目前目錄沒有時」的條件 |
| 跑遊戲的工具複製遊戲的 DOS4GW.EXE | repo tools/fd2_play/run_play.py:51-67；repo tools/wgd/dosrun.py:34-46 | 修改 | 補上 dosrun.py |

## L82-84 3:04cf7e7ae588

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重複定義只有 Warning(1027)，照樣產出執行檔，採用先連結的 | repo tools/compiler_id/test_compiler_id.py:1469-1473；run 讀 quirks.py 的輸出，警告指出被忽略的是第二個目的檔 dup2.obj，DUP.EXE 有產生 | 修改 | 補上採用哪一個定義 |
| 正式建置把警告當成失敗 | repo tools/fd2_build/build_fd2.py:417-421 | 保留 | |

## L86-87 2:e5ce78768a9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試建置的替身會引起這個警告，不算進警告數 | repo tools/code_emit/build_test.py:356-358；run `python tools/code_emit/build_test.py`，gate_pass、warning_count 0，連結輸出有 70 個 Warning(1027)，被忽略的全部在 testglob.obj | 修改 | 原寫「emit pipeline merge 期間 stub 與 real 並存」；那個流程已不存在，現在會出現的是 testglob.c 的替身 |
| src/ 的定義生效 | repo tests/test.lnk:67-69 | 修改 | 原寫「real 勝出」，補上原因是連結次序 |

## L89-91 3:8739d26ce8f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目的檔以 Ghidra 名稱產生公開符號，跨模組以名稱連結 | repo tools/ail_extract/bin_to_omf.py:829-918 | 修改 | 原寫同名時「連結就會出現這個警告」，沒有對程式庫實測過；改寫成必須不同名的原因 |
| 0x53604 與 0x54354 的名稱，都由同一個函式使用 | ghidra 0x53604 data_ail_driver_timer_isr_reentry_guard；ghidra 0x54354 data_ail_driver_timer_isr_saved_eflags；ghidra 0x3F217, 0x3F22F AIL_internal_driver_timer_isr | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOSBox-X 2026.05.02 版沒有這個問題 | commit a6df59239 | 刪除 | 原在 redirector 一節；沒有留下當時的測試紀錄，本機也沒有這一版可以重測，現在的工具用不到 |
| 用名稱開啟的 AUX、COM1、NUL、PRN、CON 都能正常關閉 | commit a6df59239 | 刪除 | 原在同一句；沒有留下測試紀錄，也不影響對策 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| WSTUB.C | Watcom 9.5a 附的 stub 原始碼（SRC 資料夾），在 repo 之外 |
