# rebuild_info/crt/matched_function_sources.md

判斷者：agent
commit：b9c9cb667

## L3-11 8:69c1e3cd7f72

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出程式庫函式、所屬目的檔與有相同目的檔的版本 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原寫「供 build pipeline 決定哪個 .obj 該 EXTDEF 哪個 lib 解析」；建置腳本沒有讀這張表或 lookup，讀 lookup 的只有事後核對模組的 `crt_modules.py` 與分析工具，改寫成實際用途 |
| 建置時不讀，程式庫由連結設定決定 | repo rebuild_info/link/wlink_settings.md；run 搜尋 repo 中讀取 lookup_9.5a.json 的程式，建置腳本不在其中 | 改成連結 | 原來誤稱由這張表決定 |
| 由產生器從 lookup 產生 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；run `python tools/program_analysis/crt_fid_match/gen_matched_sources.py --check`，核對前的文件與產生器一致，exit 0 | 保留 |  |
| 命名規則 | repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 原寫兩類具名清單在那裡，改成一句話加連結 |

## L13-13 1:a0580fca55d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共 204 個函式 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x3C885 cos；ghidra 0x3C898 sin；ghidra 0x4D14C strtod；ghidra 0x4D4B8 log；ghidra 0x4D4DE log2 | 修改 | 原寫 199；漏了 `cos`、`sin`、`strtod`、`log`、`log2`，它們的目的檔與原版逐 byte 相同（略過重定位欄位）。需要同時換上修正後的 lookup；筆數由產生器算出 |

## L15-21 7:0ed5faa0f615

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| lib symbol 是公開名稱，L$ 與 __FpAbort 例外 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x46B41 __FpAbort | 修改 | 原來沒有說明各欄；逐列查 PUBDEF 後補上 |
| body 量到下一個公開名稱，三個例外 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x4694C fcloseall；ghidra 0x4608B；ghidra 0x49D74 __int7_pl3 | 修改 | 原來沒有說明，數字與 Ghidra 的本體大小不同會被誤認為錯誤 |
| verified 的意義 | repo rebuild_info/crt/fid_match.md | 改成連結 | 補上連結，原來沒有說明 |
| source obj 的前 12 位數是 SHA-256 | repo tools/program_analysis/crt_fid_match/build_manifest.py；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼 | 修改 | 原來沒有說明 |
| 來源欄的寫法，MATH387R+S 的意義 | ghidra 0x377A4 __CHP；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼 | 修改 | 原來沒有說明簡寫 |

## L23-228 206:8af866c450f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每列的位址、名稱與 body | ghidra 0x36CD0-0x4DB84；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼，204 列的名稱都等於 Ghidra 的名稱，body 符合欄位說明 | 修改 | 補上五列（cos、sin、strtod、log、log2） |
| 每列的目的檔與原版的程式碼相同 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；data FD2.LE+0x35218-0x4c0cb；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 五列的目的檔選錯：`__GETDS` 記成 9.5b／9.5c 的 `cstart.obj`，`_set_matherr`、`_SetMaxPrec` 記成 MATH3S 的模組，`__sys_init_387_emulator`、`__sys_fini_387_emulator` 記成 MATH387R 的模組；改為整個程式碼段與原版相同、而且在 MATH387S（或 CLIB3S）中的那一份 |
| 每列的程式庫與版本 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 上述五列原來多列了內容不同的版本或程式庫：`__GETDS` 只在 9.5、9.5a，`_SetMaxPrec` 也是，`_set_matherr` 沒有 9.5c；`_cstart_` 列刪去來源檔與同模組函式的附註 |
| verified 欄 | repo rebuild_info/crt/lookup_9.5a.json；repo tools/program_analysis/crt_fid_match/build_final_lookup.py；run 統計 lookup：auto_threshold 102、conflict_resolved 3、manual 37、byte_match 57，加上新增五列 | 保留 |  |

## L232-242 10:97c307051aa3

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個函式也來自程式庫模組，名稱與版本 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x36DE3 __null_int23_exit；ghidra 0x3D26E crt_fpe_default_handler；ghidra 0x4CBCE crt_fpu_state_noop；ghidra 0x4D340 __matherr；ghidra 0x4D8EA matherr；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原寫 Ghidra 用的都是自訂的名稱，其中三個現在是程式庫的原名，改寫成以引用關係辨識；`exit.obj` 整段與 0x36DE3～0x36E0C 相同，其餘以位元組與引用關係確認 |
| crwdata、save8087 的常式是指標的初值 | ghidra 0x5283C, 0x4D3D7, 0x539A0-0x539A7；run 目的檔 seterrno 引用 __FPE_handler、chk8087 引用 __Save8087 與 __Rest8087，定義它們的模組只有 crwdata 與 save8087 | 修改 | 原文沒有提到 |
| 0x4D340 跳到 0x4D8EA，由 _matherr 的指標取用 | ghidra 0x4D340 __matherr；ghidra 0x4CCF9, 0x539A8；run 目的檔 _matherr 引用 __matherr，__mtherr 引用 matherr | 修改 | 原文沒有提到 |
| 本體是 1～7 byte | repo ghidra_snapshot/functions.txt；ghidra 0x36DE3, 0x3D26E, 0x4CBCE, 0x4D340, 0x4D8EA | 修改 | 新增；說明怎麼辨識這五個函式 |

## L244-245 2:59a2eb447739

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有公開名稱的 static 常式不在表中 | repo rebuild_info/crt/symbol_inventory.md；run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼 | 改成連結 | 原來沒有說明 |
| 0x4C630 是 __int7 內部的常式 | ghidra 0x4C630 crt_emu387_int7_trig_worker_4c630；ghidra 0x4C82A, 0x4C837, 0x4C844；run emu387 目的檔的 PUBDEF 只有 __int7 與 __int7_pl3；repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 原來重複正本的內容，縮成一句 |

## L249-276 27:27af91218d25

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依程式庫與版本的函式數 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；run 以修正後的 lookup 重新產生 | 修改 | 五列更正與五列新增後，MATH387S、MATH3S、MATH387R、CLIB3S 的數字隨之改變；說明文字改得好懂 |

## L280-286 7:07019f7ac2bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出多個版本表示目的檔沒有改變 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼 | 修改 | 原寫「≥ 1 個」，只有一個時並不表示跨版本相同 |
| 同一目的檔可在多個程式庫，例如 i64tos.obj | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 修改 | 原以 `dosinite.obj` 為例說 MATH387R 與 MATH387S 位元組相同；兩者程式碼與資料相同，但目的檔差在引用的程式庫名稱，SHA 不同。改用真的相同的例子 |
| 比對範圍不含 CLIB3R | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x3D270 __MemAllocator | 修改 | 原來沒有說明；memalloc、__stos、initrtns、int386xa、init8087、amodf 在 CLIB3R 也有相同的目的檔 |
| 只有 9.5a 才有的目的檔 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x37072 fread；ghidra 0x46E03 mktime；ghidra 0x3D4F2 __ExpandDGROUP；ghidra 0x4D616 __cvt | 修改 | 原以「只出現在 9.5+9.5a」的 `dosinite.obj`、`ftos.obj` 為判定訊號，那只能縮小到兩個版本 |
| 程式碼相同的目的檔要看呼叫者 | run 以自己寫的 OMF 解析程式讀四個版本 LIB386 與 LIB386/DOS 的全部 .LIB、.OBJ，逐列對 SHA-256、PUBDEF 與 FD2.LE 的程式碼；ghidra 0x36D72, 0x3D6F2, 0x4D8EA, 0x375E2 | 修改 | 原來沒有說明 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正典計數以 JSON 為準、重生後必與 199 一致 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py | 刪除 | 同一件事寫了三次，開頭已說明由 lookup 產生 |
| 用 MATH387R 或 MATH387S 的 dosinite.obj 連結都能正確解析 | ext WATCOM 9.5、9.5a、9.5b、9.5c 的 LIB386 | 刪除 | 建置不從這張表選程式庫，而且兩個目的檔並不相同 |
