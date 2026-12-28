# tools/program_analysis/data_audit/_index.md

判斷者：agent
commit：f06f98d7b

## L3-8 5:aa2d0bc07390

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾的用途是解析 LE 的檔頭、物件表與 fixup 表，可以雙向查指標 | repo tools/program_analysis/data_audit/parse_le_fixup.py | 修改 | 原寫這裡是「全 data item 結構性 audit 工作流」。那是已經做完的一次性審視，不再執行；資料夾中仍有人使用的只有這支解析程式 |
| 檔案清單：parse_le_fixup.py 供 import，直接執行時寫 JSON；test_parse_le_fixup.py 測試直接執行的情形 | repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/asm_align/asm_align.py:91；repo tools/emu/layout.py:27；run `test_parse_le_fixup.py`，2 項通過 | 修改 | 原來列出九支腳本。其餘八支只服務審視流程，判斷應刪除，理由見「刪除」 |

## L12-19 7:c856e450adeb

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 執行指令 | run `python tools/program_analysis/data_audit/parse_le_fixup.py`，exit 0，7944 筆紀錄，三項自我檢查全部 PASS | 修改 | 原來沒有寫出完整指令 |
| 輸入是遊戲檔資料夾的 FD2.LE，可用 FD2_GAME_DIR 改指，找不到時報錯結束，不需要 Ghidra | repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/shared_cache/shared_cache.py:104-108；run `test_parse_le_fixup.py` 的 `test_missing_game_file_is_an_error`；run 以 FD2_GAME_DIR 指到空資料夾執行，印出找不到的路徑，exit 1 | 修改 | 原來只寫解析 FD2.LE，沒有說檔案從哪裡來 |
| 輸出固定在 workspace/data_audit/le_fixups.json，沒有命令列參數，含兩個方向的索引 | repo tools/program_analysis/data_audit/parse_le_fixup.py；run `test_parse_le_fixup.py` 的 `test_writes_both_indexes_of_the_game_file`：兩個方向的索引互相對得上 | 保留 | |
| 寫完後自我檢查，通過 exit 0，不符 exit 1 | repo tools/program_analysis/data_audit/parse_le_fixup.py；data FD2.LE+0x22F-0xE378；ghidra 0x47638 data_ail_dig_mixer_format_finaliser_dispatch_table_a；ghidra 0x47838 data_ail_dig_mixer_run_dispatch_table_b；ghidra 0x53896 data_crt_tzname_ptr_array | 修改 | 原來列出三項檢查的名稱，屬於內部步驟，移到程式的 docstring。另寫小腳本從 FD2.LE 的資料頁讀出兩張 128 格的表，不為零的格數是 60 與 72，位置與 fixup 的來源完全相同 |
| tools/ail_extract 的 bin_to_omf.py 讀這個 JSON，要先執行 | repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/_index.md:15 | 修改 | 原來沒有寫誰使用這個輸出 |

## L23-29 6:55a2efdece29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個供 import 的函式與用途 | repo tools/program_analysis/data_audit/parse_le_fixup.py:90-132,143-287；repo tools/src_ghidra_refine/proto_le_flatten.py:28-49 | 修改 | 原來沒有說明可以 import，但實際的使用者大多是這樣用。檔頭的欄位也包括頁對照表與資料頁的位置，攤平映像的腳本要用 |
| 四個資料夾直接呼叫這些函式 | repo tools/ail_extract/extract_ail_bytes.py:41,67-68；repo tools/asm_align/asm_align.py:126-145；repo tools/emu/layout.py:69-73；repo tools/src_ghidra_refine/proto_le_flatten.py:28-49 | 修改 | 新增；原來沒有寫使用者 |
| 也用來解析重建版 FD2.EXE | repo tools/emu/layout.py:86-91；repo tools/asm_align/asm_align.py:223 | 修改 | 新增；layout.py 的 locate 對傳入的任一版 EXE 解析 fixup |
| emu 與 state_snap 把這支程式列入快取指紋，不含註解與 docstring | repo tools/emu/battlesnap.py:218-226；repo tools/state_snap/state_snap.py:312-318；repo tools/wgd/origcache.py:77-107 | 修改 | 新增；改動這支程式的人要知道原版快照會因此重拍 |

## L33-35 3:c902b35e5715

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 支援 32 位元位移的內部參考；來源清單與其他種類的參考拋 NotImplementedError | repo tools/program_analysis/data_audit/parse_le_fixup.py:191-203；data FD2.LE+0x22F-0xE378 | 修改 | 補上經由進入點表的參考：程式對種類不是 0 的一律拋例外，不只指向外部的 |
| 其他來源種類只計入 skipped_records；附加值略過而不加到目標 | repo tools/program_analysis/data_audit/parse_le_fixup.py:224-239；data FD2.LE+0x22F-0xE378 | 修改 | 原寫附加值也會拋 NotImplementedError；程式只跳過它的 byte，不報錯。FD2.LE 的 7944 筆紀錄都沒有附加值，種類全是 7，所以結果不受影響 |
| 跨頁界的 fixup 有兩筆紀錄，來源位址在反向清單中出現兩次 | run `python tools/program_analysis/data_audit/parse_le_fixup.py`，7944 筆紀錄對應 7940 個來源位址，0x10FFF、0x38FFD、0x3AFFD、0x48FFE 各出現兩次；data FD2.LE+0x22F-0xE378 | 修改 | 新增；使用反向索引計數的人會多算 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整套審視流程：12 組切分、分桶、起手流程、逐筆六步、每組收尾的交接檔 | commit d76dec05b；repo tools/program_analysis/data_audit/build_worklist.py:1-465 | 刪除 | 一次性的審視已經完成。現在列出資料項目、存取與標籤的是 tools/data_evidence/，它直接讀執行中的 Ghidra，不必由人把清單抄進 workspace/ |
| dump_data_inventory.py 驗證清單 | repo tools/program_analysis/data_audit/dump_data_inventory.py:1-101 | 刪除 | 只檢查人工抄出的清單的結構，沒有其他程式使用；建議刪檔 |
| build_worklist.py 分組、分桶並保留舊判斷 | repo tools/program_analysis/data_audit/build_worklist.py:63-71,185-215；ghidra 0x602AD data_fd2_battle_item_effect_table | 刪除 | 建議刪檔。它寫死的道具表起點是 0x602AC，實際是 0x602AD；用來判斷子系統的 12 個 program_info 檔名有 8 個已不存在 |
| record_verdict.py 與 progress.py 記錄判斷與進度 | repo tools/program_analysis/data_audit/record_verdict.py:1-173；repo tools/program_analysis/data_audit/progress.py:1-201 | 刪除 | 只讀寫 build_worklist.py 的工作清單，隨流程一起失去用途；建議刪檔 |
| sync_check.py 找舊名稱的引用 | repo tools/program_analysis/data_audit/sync_check.py:1-132；repo tools/kb_rollcall/refs.py | 刪除 | 只是固定資料夾的文字搜尋，而且沒有搜尋 src/ 與 tests/；直接用 Grep 更完整，文件中的失效名稱由 kb_rollcall 檢查。建議刪檔 |
| build_data_xrefs.py 與 build_xref_graph.py 產生引用圖 | repo tools/program_analysis/data_audit/build_data_xrefs.py:1-180；repo tools/program_analysis/data_audit/build_xref_graph.py:1-198；repo tools/data_evidence/data_evidence.py | 刪除 | 輸入要由人逐批抄寫 MCP 的回應，又假設 workspace/ 有另一個流程留下的函式清單；唯一的使用者是 build_worklist.py，存取清單改由 data_evidence.py 產生。建議刪檔 |
| build_data_inventory.py 產生資料主索引 | repo tools/program_analysis/data_audit/build_data_inventory.py:1-258；repo ghidra_snapshot/data.txt | 刪除 | 依賴同一份工作清單。全部資料項目的位址、大小、型別與名稱已在 ghidra_snapshot/data.txt。建議刪檔 |
| 命名規範 data_<class>_<purpose> 與範例 | repo CLAUDE.md；repo rebuild_info/src_conventions.md | 刪除 | 命名規則以 CLAUDE.md 與 src_conventions.md 為準，這裡的範例有的名稱已不存在 |
| data 的 plate 改寫成 PRE_COMMENT | ghidra 0x47638 data_ail_dig_mixer_format_finaliser_dispatch_table_a；repo ghidra_snapshot/comments.txt | 刪除 | 與現況不符，資料的說明現在存成 PLATE 註解 |
