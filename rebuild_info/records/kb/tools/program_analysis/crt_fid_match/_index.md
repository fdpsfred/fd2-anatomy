# tools/program_analysis/crt_fid_match/_index.md

判斷者：agent
commit：3d0dad371

## L1-5 3:dac237e1eb55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾的用途與結論所在的文件 | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidQuery.java；repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；repo rebuild_info/crt/fid_match.md | 修改 | 原寫「分兩段：建資料庫、產出可信的對照表」；資料夾還負責產生來源表，而且產出的不是正式的對照表 |
| 腳本不能重新產生現在的 `lookup_9.5a.json` | repo tools/program_analysis/crt_fid_match/build_final_lookup.py；run 以現有的 9.5a 查詢結果重跑 build_crt_lookup.py 與 build_final_lookup.py，得到 127 筆，都在正式檔中，正式檔有 204 筆，多 77 筆，重跑的輸出只有 name、current_name、score、body_size、source_obj、verified、aliases 七欄 | 修改 | 原寫 build_final_lookup.py 產出最終對照表，每筆的 verified 可以是 byte_match；腳本從來不寫 byte_match，也不寫 source_libs、source_summary、notes |

## L7-21 10:1b67c56c1028

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重新產生、`--check`、`--stdout`，說明文字也在產生器裡 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；run `gen_matched_sources.py --check`，印出一致，exit 0，`--stdout` 印出全文。不一致時 exit 1 是看程式碼 | 修改 | 原寫「表格內容全由 JSON 產生」；說明文字寫在腳本的 HEAD、UNLISTED_TEXT、NOTES，要改文字就改腳本 |
| 沒有列入的函式取自資料檔，與快照或對照資料檔不符時 exit 1、不寫檔 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；repo tools/program_analysis/crt_fid_match/data/unlisted_functions.json；repo tools/program_analysis/crt_fid_match/test_crt_fid_match.py；run `python tools/program_analysis/crt_fid_match/test_crt_fid_match.py`，名稱不符與已列入的情形都通過 | 修改 | 新增；這些函式原來寫死在腳本中，沒有核對 |

## L23-55 27:de6841020c44

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 準備目的檔的四支腳本 | repo tools/program_analysis/crt_fid_match/omf_lib_extract.py；repo tools/program_analysis/crt_fid_match/build_manifest.py；repo tools/program_analysis/crt_fid_match/build_dedup_dir.py；repo tools/program_analysis/crt_fid_match/omf_patch_segdef.py；run 切開四個版本的 92 個程式庫，8304 個模組都與先前用 wlib 拆出的逐 byte 相同 | 修改 | 原來把 omf_patch_segdef.py 列在 build_manifest.py 之前，照那個順序，檔名的雜湊值會與對照表不同；原寫 omf_lib_extract.py 是 wlib 的包裝，現在由 Python 直接切開 |
| 五支 Ghidra 腳本的參數與用途 | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidImportBatch.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidAnalyzeAll.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidPopulate.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidQuery.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidWipeFolder.java | 修改 | 原來沒有寫參數；補上 |
| `FD2.LE` 的語言是 `x86:LE:32:watcom` | run Ghidra MCP `get_current_program_info`，language 是 x86:LE:32:watcom | 保留 | |
| 整理查詢結果的腳本與資料檔 | repo tools/program_analysis/crt_fid_match/compare_results.py；repo tools/program_analysis/crt_fid_match/build_crt_lookup.py；repo tools/program_analysis/crt_fid_match/build_final_lookup.py；repo tools/program_analysis/crt_fid_match/find_crt_to_nongame_calls.py；repo tools/program_analysis/crt_fid_match/data/observations_all.json | 修改 | 原來沒有列 data/ 中的檔案；補上，步驟移到後面的章節 |
| `data/unlisted_functions.json` 的內容與用途 | repo tools/program_analysis/crt_fid_match/data/unlisted_functions.json；repo tools/program_analysis/crt_fid_match/gen_matched_sources.py | 修改 | 新增的資料檔 |
| `test_crt_fid_match.py` 的用途與需要的東西 | repo tools/program_analysis/crt_fid_match/test_crt_fid_match.py；run `python tools/program_analysis/crt_fid_match/test_crt_fid_match.py`，11 項通過，不需要 Ghidra | 修改 | 新增的測試 |

## L57-85 23:a0e47aaeaa52

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 拆程式庫的指令，不執行 Watcom 的程式 | repo tools/program_analysis/crt_fid_match/omf_lib_extract.py；run 對 9.5a 的 CLIB3S.LIB 執行，切出 371 個模組，exit 0 | 修改 | 原寫用 wlib 拆開；腳本改成自己讀程式庫 |
| 版本資料夾只能是四個名稱 | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidPopulate.java | 修改 | 原來沒有寫；FidPopulate.java 只替這四個版本建立清單，其他名稱會取到 null 而中止 |
| 後三個指令與順序，檔名中的雜湊值與 `source_obj` 相同 | repo tools/program_analysis/crt_fid_match/build_manifest.py；repo tools/program_analysis/crt_fid_match/build_dedup_dir.py；repo tools/program_analysis/crt_fid_match/omf_patch_segdef.py；run test_crt_fid_match.py 以真實程式庫依序執行三支腳本（`--in-place`），通過，204 筆的 source_obj 都是 manifest 的 key 加 .obj | 修改 | 原來沒有指令，也沒有說明順序的影響 |
| 匯入用 `dedup` 中的 manifest，它的 `src` 指向 `<key>.obj` | repo tools/program_analysis/crt_fid_match/build_dedup_dir.py；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidImportBatch.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidPopulate.java；repo tools/program_analysis/crt_fid_match/test_crt_fid_match.py | 修改 | 原來沒有寫用哪一份；FidPopulate.java 以 `<key>.obj` 找程式，build_manifest.py 的 src 是 `<模組>.obj` |
| `--in-place` 與 `--out-dir` 的差別，`--out-dir` 會寫出全部的 `.obj` | repo tools/program_analysis/crt_fid_match/omf_patch_segdef.py | 修改 | 原來沒有寫 |
| 沒有收入 `CLIB3R` | repo rebuild_info/crt/lookup_9.5a.json；run source_libs 中只出現 CLIB3S、MATH387R、MATH387S、MATH3R、MATH3S、EMU387 | 修改 | 原來沒有說明來源不含 CLIB3R |

## L87-93 5:3f3a71fb2194

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四支腳本的順序、manifest、語言、輸出資料夾與分數下限 0 | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidAnalyzeAll.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidPopulate.java；repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidQuery.java；run 現有的 9.5a 查詢結果，檔頭的 threshold 是 0.0；run 在 Ghidra 中以另開的專案資料夾依序執行四支腳本，試了四個版本的 CLIB3S 7 個模組與 MATH387S 3 個模組（去除重複後共 13 個 .obj，其中 3 個經 omf_patch_segdef.py 改過），全部匯入與分析成功，四個版本都沒有缺檔。9.5a 的資料庫放進 23 個函式，對 FD2.LE 查到 26 筆，其中 23 筆的名稱與 Ghidra 相同（IF@DCOS、IF@DSIN、IF@DTAN 是 IF@COS、IF@SIN、IF@TAN 在同一位址的另一個公開名稱），其餘 3 筆是 log、log2、log10 對到相似的 sin、cos、tan，分數 8.3，因為試跑沒有放入 log387 | 修改 | 原寫透過 Ghidra MCP 對 9.5a 的資料庫查詢；腳本會查詢資料夾中的每一份 .fidb |
| `FidWipeFolder.java` 給 `/` 會刪到 `FD2.LE` | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidWipeFolder.java；run Ghidra MCP `list_project_files`，FD2.LE 在專案的根資料夾；run 對試跑的資料夾執行，其中的 10 個檔全部刪除，其他資料夾的檔案不變 | 修改 | 原來沒有警告；腳本把 `/` 當成根資料夾並刪除其中所有檔案 |
| `FidImportBatch.java` 會略過已經有的檔案 | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidImportBatch.java；ext Ghidra 12.1.2 的 Loaded.save（沿用匯入檔的檔名）；run 在 Ghidra 中先匯入編號 0～3 的 4 個，再執行 0～9，匯入 6 個、略過 4 個，第三次執行匯入 0 個、略過 10 個 | 修改 | 原來沒有寫；腳本現在以 `<key>.obj` 判斷是否已存在 |
| `FidQuery.java` 會移除使用者加入的 `.fidb` | repo tools/program_analysis/crt_fid_match/ghidra_scripts/FidQuery.java；ext Ghidra 12.1.2 的 FidFileManager.getUserAddedFiles 與 removeUserFile | 修改 | 原來沒有寫；結束時只恢復啟用狀態，不會加回清單 |

## L95-121 20:b75f4fe91d58

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令與輸出位置 | repo tools/program_analysis/crt_fid_match/compare_results.py；repo tools/program_analysis/crt_fid_match/build_crt_lookup.py；repo tools/program_analysis/crt_fid_match/build_final_lookup.py；run 三支都執行（輸出指到暫存資料夾），全部 exit 0，預設輸出位置是看程式碼 | 修改 | 原來沒有 compare_results.py 的指令，也沒有寫輸出位置 |
| 四份清單的內容，界線 30 | repo tools/program_analysis/crt_fid_match/build_crt_lookup.py；run 131 筆分成 105 筆與 26 筆，另選出 10 筆與 3 筆 | 修改 | 原來只列出名稱，而且寫成 auto_candidates / sample / conflict / manual 四個互斥的分類；sample 與 conflict 是從 auto_candidates 挑出來的 |
| 觀察紀錄的寫法 | repo tools/program_analysis/crt_fid_match/data/observations_all.json | 修改 | 原來沒有列 callers；現有的紀錄大多有這一欄，相同的小函式要靠它分辨 |
| `REJECT` 的作用、理由的去處、只對低分的項目有效 | repo tools/program_analysis/crt_fid_match/build_final_lookup.py；run 重跑時 4 筆被排除，理由都在 verify_rejected_debug.md 的內容中 | 修改 | 原寫可以覆寫 PASS 的結果，理由寫在 notes；程式只在低分的清單檢查 REJECT，被排除的項目不在對照表中，也就沒有 notes |
| 沒有觀察紀錄的低分項目也會收錄 | repo tools/program_analysis/crt_fid_match/build_final_lookup.py | 修改 | 原寫腳本依觀察紀錄決定收錄與否；程式找不到紀錄時照樣收錄成 manual |

## L123-133 7:bc2ba2e70f10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令、輸入與輸出 | repo tools/program_analysis/crt_fid_match/find_crt_to_nongame_calls.py；run 在暫存資料夾以正式的對照表執行，exit 0 | 修改 | 原來沒有指令，也沒有寫輸入要自己準備 |
| `limit` 預設 1000，超過就截斷 | run Ghidra 的 `get_full_call_graph`，不給 `limit` 時得到 1000 筆呼叫，`limit=1000000` 時 4318 筆；run 以截斷的輸出執行 `find_crt_to_nongame_calls.py`，列出 0 個呼叫者，用完整的輸出是 25 個 | 修改 | 新增；照原來的說明用預設值，結果會是沒有任何項目，看起來像沒有問題 |
| 沒有 `__CMain` 對 `main` 的呼叫時拒絕 | commit ed9ee8223；run test_crt_fid_match.py，6 項 OK | 修改 | 新增；工具原本照常印出 0 個呼叫者 |
| 輸入照原樣存檔，有沒有位址都可以 | repo tools/program_analysis/crt_fid_match/find_crt_to_nongame_calls.py；repo tools/program_analysis/crt_fid_match/test_crt_fid_match.py；run 直接用 Ghidra 現在的 get_full_call_graph，列出 25 個呼叫者、32 筆呼叫 | 修改 | 原來沒有寫輸入的格式 |
| `ail` 與 `game` 要查明，`main` 列在 `hook_user_main` | repo tools/program_analysis/crt_fid_match/find_crt_to_nongame_calls.py；run 以 Ghidra 現在的呼叫關係執行，hook_user_main 只有 main，沒有 ail 與 game | 修改 | 原來只寫用來找出漏掉與認錯的項目；補上怎麼看結果 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐列表與彙總表取用哪些欄位、怎麼計數 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py | 刪除 | 內部做法，程式的註解已經寫明；欄位的意思寫在產生的文件裡 |
| `verified` 的四個值 | repo rebuild_info/crt/fid_match.md | 刪除 | 正本在 fid_match.md，開頭一段已連過去 |
| `data/observations_phase*.json`（分次寫下的舊觀察紀錄） | run 逐份逐筆比較，phaseB 的 13 筆有 12 筆、phaseD 的 18 筆與 phaseD2 的 8 筆都與 observations_all.json 相同，phaseB 的 0x47328 是被 phaseD2 補充過的舊說明；repo tools/program_analysis/crt_fid_match/data/observations_all.json | 刪除 | 三個檔都已刪：沒有腳本讀取，內容已在 observations_all.json |
