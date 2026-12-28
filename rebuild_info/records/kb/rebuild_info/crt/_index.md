# rebuild_info/crt/_index.md

判斷者：agent
commit：440efce3d

## L3-3 1:3d6d5383004b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾說明原版 CRT 的版本、函式的來源模組與命名 | repo rebuild_info/crt/fid_match.md；repo rebuild_info/crt/matched_function_sources.md；repo rebuild_info/crt/symbol_inventory.md | 修改 | 原寫「符號 inventory 與 rebuild EXTDEF 對照」；資料夾中沒有重建版 EXTDEF 的對照，三份文件說的都是原版的程式庫函式 |

## L5-10 6:590410dde00e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾中的檔案只有這四份 | run `ls rebuild_info/crt`，除 `_index.md` 外是 `fid_match.md`、`lookup_9.5a.json`、`matched_function_sources.md`、`symbol_inventory.md` | 保留 | |
| `fid_match.md` 的內容 | repo rebuild_info/crt/fid_match.md | 修改 | 原來直接寫「CLIB3S+EMU387+GRAPH+MATH387S / DOS/4G」；原版沒有用到 `GRAPH.LIB`，extender 是 DOS/4GW。結論由該文件提供，這裡只寫它回答什麼。原來列的「命名規範」不在該文件，在 `symbol_inventory.md` |
| `symbol_inventory.md` 的內容 | repo rebuild_info/crt/symbol_inventory.md；ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x4D340 crt_equivalent_matherr_default_thunk | 修改 | 原寫「必須在 `src/` 以 C 重寫的 `crt_equivalent_*`」與「static-link duplicates」；那四個函式本來就在程式庫模組中，不必重寫，後者其實是同一功能的多個進入點。補上模組內的 static 常式一節 |
| `matched_function_sources.md` 以位址查來源目的檔與有相同目的檔的版本，由對照資料產生 | repo tools/program_analysis/crt_fid_match/gen_matched_sources.py；run `python tools/program_analysis/crt_fid_match/gen_matched_sources.py --check`，與重新產生的內容一致，exit 0 | 修改 | 原寫「供 build pipeline 決定哪個 .obj 該 EXTDEF 哪個 lib 解析」；建置不讀這張表，程式庫由連結設定決定 |
| `lookup_9.5a.json` 可以用位址或名稱查詢，供程式讀取 | repo rebuild_info/crt/lookup_9.5a.json；repo tools/fd2_build/crt_modules.py；run 讀出 JSON，每筆的名稱與別名都能在 `by_name` 查回同一個位址 | 修改 | 原來把 `source_libs` 欄的內容與收錄數的算法也寫在這裡，欄位說明的正本是 `fid_match.md` |
| 名稱與 Ghidra 的函式名稱相同 | run 以 Ghidra 即時列出的全部函式逐筆比對 `by_address`，204 筆的名稱全部相同 | 保留 | |

## L12-13 2:8526389da1cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改過對照資料後要重新產生來源表，指令在工具的文件 | repo tools/program_analysis/crt_fid_match/_index.md；repo tools/program_analysis/crt_fid_match/gen_matched_sources.py | 保留 | |

## L17-20 4:f132671ea594

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版連結哪些程式庫 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來開頭寫「rebuild toolchain 用 9.5a，與原 binary 同版」，連結設定由正本提供 |
| 辨識的腳本與步驟 | repo tools/program_analysis/crt_fid_match/_index.md | 保留 | |
| 逐 byte 比對的工具 | repo tools/program_analysis/crt_callee_match/_index.md；repo tools/program_analysis/crt_callee_match/verify_pairs.py | 修改 | 原來沒有列出；一部分函式是靠它的比對辨識出來的 |
| 列出重建版沒有連結的 CRT 模組 | repo tools/fd2_build/usage.md；repo tools/fd2_build/crt_modules.py；run `python tools/fd2_build/crt_modules.py`，沒有列出任何模組，exit 0 | 修改 | 原來沒有列出；這才是用對照資料檢查重建版連結結果的工具 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收錄的 CRT function 數即 `by_address` 的條目數，現值見 `fid_match.md` | repo rebuild_info/crt/fid_match.md | 刪除 | 數量與格式都在 `fid_match.md`，索引不必再說明怎麼數 |
| FidQuery raw 輸出 `matches_9.5a.json` 是中間產物，不入 git，重生方法見工具文件 | repo tools/program_analysis/crt_fid_match/_index.md | 刪除 | 工具的文件已說明中間產物的位置與重做的步驟，這個檔案也不在本資料夾 |
