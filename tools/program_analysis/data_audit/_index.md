# tools/program_analysis/data_audit/

解析 LE 執行檔的檔頭、物件表與 fixup 表。fixup 表記錄程式中每一個要由載入程式填入位址的位置，因此可以查出某個位址存的是哪個目標的指標，以及哪些位置指向某個目標。

| 檔案 | 用途 |
| --- | --- |
| `parse_le_fixup.py` | 其他工具以 import 使用的解析函式；直接執行時把 FD2.LE 的 fixup 索引寫成 JSON |
| `test_parse_le_fixup.py` | 測試直接執行的情形，以真實的 FD2.LE 執行；不需要 Ghidra |
| `sync_check.py` | 列出 `program_info/`、`rebuild_info/`、`resource_info/`、`assets/`、`tools/` 與根目錄文件中提到某個舊名稱的每一行；不搜尋 `src/`、`tests/`、`chapters/`。用法 `python tools/program_analysis/data_audit/sync_check.py <舊名> [新名]` |

## 執行

```
python tools/program_analysis/data_audit/parse_le_fixup.py
```

- 輸入是遊戲檔資料夾的 `FD2.LE`（環境變數 `FD2_GAME_DIR` 可以改指別的資料夾），找不到時報錯結束；不需要 Ghidra。
- 輸出固定寫到 `workspace/data_audit/le_fixups.json`，沒有命令列參數。內容包括由來源位址查目標、由目標位址查來源兩個方向的索引，欄位見程式開頭的說明。
- 寫完檔案後執行內建的自我檢查，全部通過時 exit 0，有任何一項不符時 exit 1。
- `tools/ail_extract/` 的 `bin_to_omf.py` 會讀這個 JSON，要先執行一次，見它的 [`_index.md`](../../ail_extract/_index.md)。

## 以 import 使用

| 函式 | 用途 |
| --- | --- |
| `parse_le_header(blob)` | 取出檔頭中的頁數、頁大小，以及物件表、頁對照表、fixup 表與資料頁的位置 |
| `parse_object_table(blob, hdr)` | 列出每個物件的基底位址、大小、旗標與頁範圍 |
| `parse_fixup_records(blob, hdr, objects)` | 走訪全部 fixup 紀錄，回傳與 JSON 相同的索引 |

`tools/ail_extract/`、`tools/asm_align/`、`tools/emu/` 與 `tools/src_ghidra_refine/` 直接呼叫這些函式，其中也有用來解析重建版 `FD2.EXE` 的。`tools/emu/` 與 `tools/state_snap/` 把這支程式的內容列入快取的指紋，改動程式碼（不含註解與 docstring）之後，原版的快照會重新拍攝。

## 限制

- 只支援 FD2.LE 用到的紀錄種類：32 位元位移、直接指向程式內部位址的參考。遇到來源清單，或其他種類的參考（指向外部的、經由進入點表的）時拋出 `NotImplementedError`。
- 其他種類的來源只計入 `stats` 的 `skipped_records`，不會進入索引，也不會報錯。附加值會略過，不加到目標位址。用在別的執行檔時，要先確認它沒有這兩種紀錄。
- 跨越頁界的 fixup 在前後兩頁各有一筆紀錄，所以它的來源位址會在由目標查來源的清單中出現兩次。
