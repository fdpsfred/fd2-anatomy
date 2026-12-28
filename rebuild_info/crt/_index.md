# rebuild_info/crt/

原版 `FD2.LE` 中的 Watcom 執行期程式庫（CRT）：版本、每個函式來自哪個程式庫模組、在 Ghidra 中怎麼命名。

| 檔案 | 內容 |
| --- | --- |
| [`fid_match.md`](fid_match.md) | 原版連結的是哪一版 Watcom 程式庫、用到哪幾個程式庫檔、判斷的依據，以及 `lookup_9.5a.json` 的欄位說明 |
| [`symbol_inventory.md`](symbol_inventory.md) | CRT 函式的命名約定、`crt_equivalent_*` 各是什麼、啟動與結束的常式表、模組內的 static 常式、由編譯結果帶進來的模組（387 模擬器、命令列參數）、三角函數共用的計算常式、同一功能的多個進入點 |
| [`matched_function_sources.md`](matched_function_sources.md) | 以位址查 CRT 函式來自哪個目的檔，以及哪些程式庫與版本有相同的目的檔。由 `lookup_9.5a.json` 產生，不要手改 |
| `lookup_9.5a.json` | 位址與 CRT 函式名稱的對照資料，可以用位址或名稱查詢，供程式讀取；名稱與 Ghidra 的函式名稱相同 |

改過 `lookup_9.5a.json` 之後要重新產生 `matched_function_sources.md`，指令見
[`tools/program_analysis/crt_fid_match/_index.md`](../../tools/program_analysis/crt_fid_match/_index.md)「更新來源表」。

## 相關文件

- 重建版連結哪些程式庫：[`wlink_settings.md`](../link/wlink_settings.md)
- 辨識 CRT 函式的腳本與步驟：[`tools/program_analysis/crt_fid_match/_index.md`](../../tools/program_analysis/crt_fid_match/_index.md)
- 逐 byte 比對程式庫模組的工具：[`tools/program_analysis/crt_callee_match/_index.md`](../../tools/program_analysis/crt_callee_match/_index.md)
- 列出原版用到、重建版卻沒有連結的 CRT 模組：[`tools/fd2_build/usage.md`](../../tools/fd2_build/usage.md)「比對程式庫模組：crt_modules.py」
