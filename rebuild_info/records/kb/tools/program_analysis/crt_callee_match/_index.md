# tools/program_analysis/crt_callee_match/_index.md

判斷者：agent
commit：7658b2e1a

## L1-5 3:64f52e5f7fe2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 把 FD2.LE 的函式與程式庫的 `.obj` 逐 byte 比對，辨識 Function ID 沒有找到的 CRT 函式 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原寫補抓 small helper、anonymous static、split fragment 與 merger false positive；改成白話，只說用途 |
| 略過連結程式才填入的 fixup 欄位 | repo tools/program_analysis/crt_callee_match/verify_pairs.py | 保留 | |
| 腳本只列出候選與結果，不寫入 lookup；由判斷者加入，記為 byte_match | repo tools/program_analysis/crt_callee_match/match_callees.py；repo tools/program_analysis/crt_callee_match/verify_pairs.py；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原寫「逐個驗證後寫回 lookup_9.5a.json」，看起來像由腳本寫回；四支腳本都沒有寫這個檔，也沒有其他腳本會產生 byte_match |

## L7-15 8:e69137145f25

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| extract_obj_funcs.py 列出資料夾中每個 `.obj` 的公開函式名稱、位移與大小 | repo tools/program_analysis/crt_callee_match/extract_obj_funcs.py；run 對 1548 個 `.obj` 執行，列出 6903 個函式，失敗 0 | 修改 | 原寫只對 dedup 資料夾；輸入是 `--in-dir` 指定的任何資料夾 |
| extract_obj_bytes.py 取出指定 `.obj` 的函式內容與 fixup 位置 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py | 保留 | |
| match_callees.py 依大小與呼叫者所屬的 `.obj` 列出候選 | repo tools/program_analysis/crt_callee_match/match_callees.py | 保留 | |
| verify_pairs.py 逐 byte 比對指定的配對 | repo tools/program_analysis/crt_callee_match/verify_pairs.py | 保留 | |
| test_extract_obj.py 測試兩支 extract_obj 腳本與 omf_patch_segdef.py，讀 Watcom 9.5a 的程式庫 | repo tools/program_analysis/crt_callee_match/test_extract_obj.py | 保留 | |
| 目的檔的格式與函式大小的算法見 omf_386.md | repo rebuild_info/link/omf_386.md | 改成連結 | 原有「OMF parser quirks」一節，重複說明 FIXUPP 開頭兩個 byte 的位元排列，並稱為 Watcom 的怪異之處；那是標準的 OMF 格式，正本已有 |

## L17-50 28:0b2265027c3a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| omf_lib_extract.py 把程式庫拆成 `.obj`，放在 extracted/版本/程式庫 | repo tools/program_analysis/crt_fid_match/omf_lib_extract.py；repo tools/program_analysis/crt_fid_match/build_manifest.py | 修改 | 新增；原文的輸入只寫 `<dedup_pool_dir>`，沒有說怎麼產生 |
| 第 1 步把 `.obj` 集中到 pool，檔名是 SHA-256 前 12 位數加模組名稱 | repo tools/program_analysis/crt_fid_match/build_manifest.py；repo tools/program_analysis/crt_fid_match/build_dedup_dir.py；run 兩個指令（輸出指到暫存資料夾），都是 exit 0，產生 1548 個檔 | 修改 | 新增；原來使用的 dedup 資料夾中，Easy OMF-386 的模組已被 omf_patch_segdef.py 改過，比對會錯 |
| 第 2 步列出全部函式的大小與輸出位置 | repo tools/program_analysis/crt_callee_match/extract_obj_funcs.py；run `extract_obj_funcs.py --in-dir <pool> --out <暫存>`，exit 0，6903 個函式 | 保留 | |
| 第 3 步列出候選與輸出位置 | repo tools/program_analysis/crt_callee_match/match_callees.py；run `match_callees.py` 以本文件的 callees.json 執行，exit 0，`__get_errno_ptr` 在 B 層 | 修改 | 原把取出內容放在找候選之前，但要先有候選才知道取哪些 `.obj` |
| 第 4 步取出候選所在 `.obj` 的內容與輸出位置 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；run `extract_obj_bytes.py --in-dir <pool> --objs 046c7fbb59e1_errno.obj 71a26af32e1b_stk.obj 59aa526358b1_memcpy.obj`，exit 0 | 保留 | |
| 第 5 步逐 byte 比對，結果印在畫面上 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；run `verify_pairs.py`，`__get_errno_ptr`、`__STK`、`memcpy` 與 stk 開頭的 7 byte 都是 PASS | 保留 | |

## L52-55 4:4fd60e0c4cbe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2～4 步可用 `--out`；`--objs` 可給好幾個，`--lib-bytes` 可重複 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；repo tools/program_analysis/crt_callee_match/verify_pairs.py；run 以兩個 `--lib-bytes` 執行，exit 0 | 修改 | 新增；原文沒有寫輸出參數與合併 |
| 三份輸入要自己準備 | repo tools/program_analysis/crt_callee_match/match_callees.py；repo tools/program_analysis/crt_callee_match/verify_pairs.py | 保留 | |
| 三層候選的條件、各層最多列出的數量，B 與 C 有總數 | repo tools/program_analysis/crt_callee_match/match_callees.py；run 以大小 42 與 3000 的輸入執行，前者列出 B 20 個、沒有 C，後者 B 0 個、C 有 7 個 | 修改 | 原來只寫「三層 tier 報告」，沒有說明意思 |
| Match 欄的各種結果，不論結果都 exit 0 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；run 含不符與找不到的配對，分別印出 FAIL、SIZE、??，exit 0 | 修改 | 原來只寫 PASS/FAIL |

## L57-84 21:c293b6a7c980

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位址當鍵值時是 8 位數小寫十六進位 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 新增；寫法不同就查不到 |
| callees.json 的格式與用途，範例是 0x3D7F6 的 6 byte、呼叫者 `__open_flags` | repo tools/program_analysis/crt_callee_match/match_callees.py；ghidra 0x3D7F6 __get_errno_ptr；ghidra 0x36E0D __open_flags | 修改 | 範例的 `...` 不是合法的 JSON，刪掉 |
| pairs.json 的格式，kind 與 notes 只會印出、可以省略 | repo tools/program_analysis/crt_callee_match/verify_pairs.py；ghidra 0x3D7F6 __get_errno_ptr；run 有省略 kind 與 notes 的配對，正常執行 | 修改 | 新增可以省略的說明；範例不變 |
| fd2_bytes.json 的格式，範例的 6 byte 是 b8a4410500c3 | ghidra 0x3D7F6-0x3D7FB；repo tools/program_analysis/crt_callee_match/verify_pairs.py | 保留 | |

## L86-90 4:2adeff152f7c

commit：3d0dad371

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--objs` 只寫模組名稱時取第一個符合的；找不到只印 NOT FOUND | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；run `--objs cstart.obj` 取到 73721e07b4f4_cstart.obj，不是原版使用的 ec67ee7a9d15_cstart.obj，不存在的檔名印出 NOT FOUND，exit 0 | 修改 | 新增 |
| 只列公開名稱；第一個公開名稱之前的內容以 `__static_pre_` 列出，另一支不列 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；repo tools/program_analysis/crt_callee_match/extract_obj_funcs.py；run `__static_pre___CHK` 對 0x36CD0 的 7 byte 是 PASS | 修改 | 新增；原文沒有寫限制 |
| 不取 LIDATA 的內容，只有 `emu387` 開頭的資料表受影響 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；run 以自寫腳本檢查 9.5a 的 CLIB3S、EMU387、MATH387R、MATH387S、MATH3R、MATH3S，程式碼區段有 LIDATA 的只有 emu387，`__static_pre___int7_pl3` 在那些位置取出的是 0，與展開 LIDATA 得到的內容不同 | 修改 | 新增；原文沒有寫這項限制 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不同的 byte 集中在 fixup 區域時，可能是 Easy OMF-386 的 fixup 寬度判斷錯誤 | repo tools/program_analysis/crt_callee_match/extract_obj_bytes.py；repo tools/program_analysis/crt_callee_match/test_extract_obj.py；run 改過的 stk 模組，`__STK` 與開頭的 7 byte 原來是 FAIL(2) 與 FAIL(1)，現在都是 PASS | 刪除 | 腳本改以 COMENT 的 80386 判斷 fixup 寬度，omf_patch_segdef.py 改過的 `.obj` 也讀得對，不必再避開 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| callees.json | 使用者自己準備的輸入檔，檔名只是範例 |
| pairs.json | 使用者自己準備的輸入檔，檔名只是範例 |
| fd2_bytes.json | 使用者自己準備的輸入檔，檔名只是範例 |
