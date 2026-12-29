# rebuild_info/crt/fid_match.md

判斷者：agent
commit：428cceaf3

## L3-14 10:51dc933d3c1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍與標題 | repo rebuild_info/crt/fid_match.md | 修改 | 原標題是「FD2.LE × Watcom CRT 識別」，改寫成看得懂的說明 |
| CRT 是 9.5a | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，121 個模組只有 9.5a 全部相同；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 保留 |  |
| 用到 CLIB3S、MATH387S、EMU387 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，GRAPH 沒有任何模組相符；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原來把 GRAPH.LIB 也列為連結的程式庫；它的模組沒有一個出現在原版中，辨識出的函式也沒有來自它的 |
| DOS extender 是 DOS/4GW | repo rebuild_info/link/le_layout.md | 改成連結 | 原以字串 RATIONAL DOS/4G 當證據；那個字串來自 CRT 的 hook387 模組，不能證明用哪個 extender。執行檔格式與 stub 的說明在正本 |
| 編譯器、連結設定、來源表、命名、辨識腳本 | repo rebuild_info/original_compiler.md；repo rebuild_info/link/wlink_settings.md；repo rebuild_info/crt/matched_function_sources.md；repo rebuild_info/crt/symbol_inventory.md；repo tools/program_analysis/crt_fid_match/_index.md | 改成連結 | 原來散在三處，集中成連結 |

## L18-34 14:63d08b4232b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 121 個模組在四個版本的比對結果 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋：9.5 有 103 個相同、9.5a 有 121 個、9.5b 有 109 個、9.5c 有 102 個；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原來以 Function ID 的命中數比較四個版本（9.5a 最多、其他是子集），改用逐 byte 比對的結果，依據較直接 |
| 四個模組只有 9.5a 與原版相同 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，其餘三版的 fread、mktime、grownear、cvt 都不同；ghidra 0x37072 fread；ghidra 0x46E03 mktime；ghidra 0x3D4F2 __ExpandDGROUP；ghidra 0x4D616 __cvt；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原寫三個，漏了 cvt；又說「三筆組合」才能收斂，其實任何一個都能單獨排除其他版本 |

## L38-52 13:339bafc371df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| R 與 S 的意義 | ghidra 0x3CBD6 memcpy；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 保留 |  |
| CLIB3S、CLIB3R、MATH387S、MATH387R 的內容與是否用到 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，用到的模組 CLIB3S 100 個、MATH387S 19 個；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原寫 MATH387 的內容是「x87 + softfp」，它是使用 x87 指令的版本；補上模組數 |
| MATH3R、MATH3S | run 解析 9.5a 的程式庫，MATH3R 與 MATH3S 各有 66 個模組、136 個公開名稱、13～14 KB 程式碼；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386；repo rebuild_info/original_compiler.md | 修改 | 原寫「純 forward stub（≤2 KB），實際指向 CLIB3R/S、空殼」；檔案約 40 KB，是完整的數學函式，-fpc 編譯時要求它 |
| EMU387 與 NOEMU387 | run 解析 9.5a 的程式庫，EMU387 的模組是 386inite 與 emu387，NOEMU387 只有 386inite，內容是兩個 RET；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 保留 |  |
| GRAPH 沒有用到 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，GRAPH 沒有任何模組相符；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原來標成有用到 |
| PLIB、PLBX、CPLX 與編譯器的關係 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，這些程式庫沒有任何模組相符；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386；repo rebuild_info/original_compiler.md | 改成連結 | 原列有意義不明的「pcomp」，刪去；編譯器的判定留在正本 |
| 三個 AutoCAD 啟動目的檔 | ext WATCOM 9.5a 的 BINB/WLSYSTEM.LNK（ads、eadi、fadi）與三個 .OBJ；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，沒有相符 | 保留 |  |

## L53-57 5:d790799e4e08

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 memcpy 判斷是 S 版，16 個模組兩邊相同 | ghidra 0x3CBD6-0x3CBFF memcpy；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，CLIB3S 的 memcpy 42 byte 相同、CLIB3R 的 37 byte 不同，另直接比較 CLIB3S 與 CLIB3R 同名模組的程式碼與重定位位置，用到的 100 個模組有 16 個相同；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原寫編譯選項相當於「-ec=cdecl 或 -mf」；決定以堆疊傳參數的是 -3s 這類選項，-mf 只是記憶體模型。刪去並補上模組數 |
| sqrt387、trig387、log387 只有 MATH387 有 | run 列出 9.5a 的 MATH3S 與 MATH387S 的模組名稱；ghidra 0x3C6FC sqrt；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原來沒有說明怎麼區分 MATH387 與 MATH3 |
| GRAPH 的模組都不在 FD2.LE（太短的不比對） | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，GRAPH 沒有任何模組相符，另以 24 byte 的片段搜尋解析不了的 font8x8 目的檔，也沒有 | 修改 | 原列為連結的程式庫 |
| RATIONAL DOS/4G 屬於 hook387 | ghidra 0x51760；run 搜尋 9.5a 全部目的檔的資料，含這個字串的只有 CLIB3R 與 CLIB3S 的 hook387；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原來把它當成使用 DOS/4G 的證據 |

## L61-83 21:3c4f7f77ab7b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收錄 204 個函式 | run 統計 lookup_9.5a.json 的 by_address；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原寫 199；後來補上 cos、sin、strtod、log、log2 |
| 各欄的意義與 memcpy 的例子 | repo rebuild_info/crt/lookup_9.5a.json；repo tools/program_analysis/crt_fid_match/build_final_lookup.py；repo tools/program_analysis/crt_fid_match/build_manifest.py；ghidra 0x3CBD6 memcpy；ghidra 0x46B41 __FpAbort；run 9.5a 的 noefgfmt 目的檔沒有 __FpAbort 這個公開名稱；run 逐筆檢查 name 與 current_name 全部相同 | 修改 | 原來沒有 source_summary，也沒有說明 score 為 0 與 source_obj 開頭數字的意義 |
| by_name 收錄名稱與 aliases | run 逐筆比對 by_name 與 name、aliases；repo rebuild_info/crt/lookup_9.5a.json | 保留 |  |
| 少數幾筆的額外欄位 | run 統計各筆的欄位，四筆有這些欄位，在 repo 搜尋欄位名稱，沒有程式讀取；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原來沒有說明 |

## L85-97 10:126d352ce8b7

commit：0ebf56284

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種 verified 的條件與數量 | run 統計 lookup：102、3、37、62，auto_threshold 最低 30.69、manual 最高 28.68；repo tools/program_analysis/crt_fid_match/build_crt_lookup.py；repo tools/program_analysis/crt_fid_match/build_final_lookup.py；repo rebuild_info/crt/lookup_9.5a.json | 修改 | byte_match 原寫 57；文字改寫成看得懂的說明 |
| 204 個函式的程式碼都與目的檔相同 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋，204 筆逐筆放回原位比對，沒有不同；data FD2.LE+0x35218-0x4c0cb | 修改 | 原來只說 byte_match 這一類是逐 byte 相同，實際上全部相同 |
| 重定位欄位的目標也相符，認錯模組會被看出來 | run 以自己寫的 OMF 與 LE 解析程式，從 `lookup_9.5a.json` 的位址擺放 121 個模組，沿 FIXUPP 走到引用到的區段：1319 個重定位欄位沒有不符，193 個外部名稱各只有一個位址，與定義它的模組的位置一致，擺放到的 158 個區段內容與目的檔相同；run 反向對照：把 `__FpAbort` 改當成 `nomem` 模組時，0x516CC 的字串不符而報錯；data FD2.LE+0x34f-0xe378；ext WATCOM 9.5a 的 LIB386 | 修改 | 新增；原來只比對了重定位欄位以外的程式碼 |

## L99-103 4:52064f529233

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| __nmemneed 與 0x4D8EA 的程式碼相同，看呼叫者分辨 | ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero；ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x36D72；ghidra 0x3D6F2 __nmemneed；run 9.5a 的 nmemneed 與 matherr 目的檔程式碼都是 55 89 E5 31 C0 5D C3 | 修改 | 原寫 0x4D8EA 的呼叫者是「_matherr → matherr_default_thunk」；直接跳到它的只有 0x4D340 |
| __FpAbort 與 nomem 相同，看字串分辨 | ghidra 0x46B41 __FpAbort；ghidra 0x516CC；run 9.5a 的 nomem 與 noefgfmt 目的檔程式碼相同，字串不同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個目的檔無法匯入 Ghidra（fpeinth、font8x8） | repo tools/program_analysis/crt_fid_match/omf_patch_segdef.py；run 以 24 byte 的片段在 FD2.LE 搜尋這幾個目的檔，沒有相符 | 刪除 | 這是建立比對資料庫時的工具限制，不影響結論：這些模組沒有連結進原版 |
| dosinite、ftos 只出現在 9.5 與 9.5a，可用來收斂版本 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，各模組的程式碼略過重定位欄位後在 FD2.LE 中搜尋；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 刪除 | 說法正確，但只能縮小到兩個版本；已有四個單獨就能確定 9.5a 的模組 |
| DOS/4G 沒有獨立的 client static lib，dos4gw.exe 於執行時載入 | repo rebuild_info/link/le_layout.md | 刪除 | 與執行檔包裝的正本重複 |
| 稽核結論與 AIL mixer callback 的命名已寫回 Ghidra | repo rebuild_info/crt/fid_match.md | 刪除 | 工作過程的紀錄，與本文件的主題無關 |
| 命名規範一節 | repo rebuild_info/crt/symbol_inventory.md | 刪除 | 開頭已有連結 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| CLIB3R.LIB | Watcom 9.5a 附的程式庫檔名，在 repo 之外 |
| MATH387R.LIB | Watcom 9.5a 附的程式庫檔名，在 repo 之外 |
| MATH3R.LIB | Watcom 9.5a 附的程式庫檔名，在 repo 之外 |
| MATH3S.LIB | Watcom 9.5a 附的程式庫檔名，在 repo 之外 |
| NOEMU387.LIB | Watcom 9.5a 附的程式庫檔名，在 repo 之外 |
