# tools/program_analysis/crt_fid_match/

用 Ghidra 的 Function ID 辨識 `FD2.LE` 中的 Watcom 執行期程式庫（CRT）函式，並產生程式庫函式的來源表。辨識的結論、對照資料檔 `lookup_9.5a.json` 的格式與 `verified` 各值的意思見 [`fid_match.md`](../../../rebuild_info/crt/fid_match.md)。

**這裡的腳本不能重新產生現在的 `lookup_9.5a.json`。** `build_final_lookup.py` 只輸出 Function ID 找到的函式，沒有 `byte_match` 的項目，也沒有 `source_libs`、`source_summary` 與 `notes` 欄。正式檔的這些內容是判斷者另外補上的，所以重跑的輸出只能拿來對照，不能直接覆蓋正式檔。逐 byte 比對的工具在 [`../crt_callee_match/`](../crt_callee_match/_index.md)。

## 更新來源表

`lookup_9.5a.json` 改過之後，重新產生 [`matched_function_sources.md`](../../../rebuild_info/crt/matched_function_sources.md)。那份文件不要手改，說明文字也寫在產生器裡。

```bash
# 重新產生
python tools/program_analysis/crt_fid_match/gen_matched_sources.py

# 只檢查現有的文件是否與重新產生的相同，不寫檔；不同時 exit 1
python tools/program_analysis/crt_fid_match/gen_matched_sources.py --check
```

`--stdout` 把內容印在畫面上，不寫檔。

「沒有列入的程式庫函式」一節取自 `data/unlisted_functions.json`。其中的位址與名稱和 `ghidra_snapshot/functions.txt` 不符，或函式已經列在 `lookup_9.5a.json` 時，三種用法都列出不符的項目並 exit 1，不寫檔。

## 檔案

準備目的檔（`.obj`）：

| 檔案 | 用途 |
| --- | --- |
| `omf_lib_extract.py` | 把一個程式庫（`.LIB`）切成一個個 `.obj`，內容與原來的模組逐 byte 相同 |
| `build_manifest.py` | 依內容去除重複的 `.obj`，列出每一個出現在哪些版本與程式庫 |
| `build_dedup_dir.py` | 把去除重複後的 `.obj` 複製到同一個資料夾，檔名是 `<SHA-256 前 12 位數>_<模組>.obj`；同時寫一份給 Ghidra 匯入用的 `manifest.json` |
| `omf_patch_segdef.py` | 把 Easy OMF-386 的模組改成 Ghidra 讀得懂的標準 32-bit 記錄，格式見 [`omf_386.md`](../../../rebuild_info/link/omf_386.md) |

`ghidra_scripts/` 是在 Ghidra 中執行的腳本：

| 檔案 | 腳本參數 | 用途 |
| --- | --- | --- |
| `FidImportBatch.java` | manifest、專案資料夾、起始編號、結束編號（不含） | 匯入 `.obj`，語言設成與 `FD2.LE` 相同的 `x86:LE:32:watcom` |
| `FidAnalyzeAll.java` | 專案資料夾，可再加起始與結束編號 | 對匯入的程式執行自動分析 |
| `FidPopulate.java` | manifest、專案資料夾、輸出資料夾、語言 | 每個版本建立一份 `watcom_<版本>.fidb` |
| `FidQuery.java` | `.fidb` 所在資料夾、輸出資料夾、分數下限 | 用每一份 `.fidb` 查詢目前開啟的程式，寫出 `matches_<版本>.json` |
| `FidWipeFolder.java` | 專案資料夾 | 刪除該資料夾中的所有檔案 |

整理查詢結果：

| 檔案 | 用途 |
| --- | --- |
| `compare_results.py` | 比較四個版本的查詢結果，寫出 `report.md` |
| `build_crt_lookup.py` | 依分數把 9.5a 的查詢結果分成幾份待確認的清單 |
| `build_final_lookup.py` | 合併清單與判斷者的觀察紀錄，寫出對照表 |
| `find_crt_to_nongame_calls.py` | 列出已辨識的 CRT 函式所呼叫、但不在對照表中的函式，用來找出漏掉或認錯的項目 |
| `data/observations_all.json` | 判斷者讀組語後寫下的觀察紀錄，`build_final_lookup.py` 的輸入 |
| `gen_matched_sources.py` | 產生來源表，見上一節 |
| `data/unlisted_functions.json` | 沒有列入來源表的程式庫函式，`gen_matched_sources.py` 的輸入 |
| `test_crt_fid_match.py` | 準備目的檔的腳本、`find_crt_to_nongame_calls.py` 與 `gen_matched_sources.py` 的測試，讀 Watcom 9.5a 的程式庫，不需要 Ghidra |

## 重新辨識的步驟

中間產物都在 `workspace/crt_fid_match/`，不進版控，需要時從第 1 步重做。

### 1. 準備目的檔

用 `omf_lib_extract.py` 拆開每個版本的每個程式庫，放在 `workspace/crt_fid_match/extracted/<版本>/<程式庫>/`。版本的資料夾名稱只能是 `9.5`、`9.5a`、`9.5b`、`9.5c`。它只讀程式庫檔，不執行 Watcom 的程式。

```bash
# 每個程式庫執行一次
python tools/program_analysis/crt_fid_match/omf_lib_extract.py \
    --lib "$WATCOM/LIB386/DOS/CLIB3S.LIB" \
    --out workspace/crt_fid_match/extracted/9.5a/CLIB3S

# 全部拆完之後
python tools/program_analysis/crt_fid_match/build_manifest.py \
    --extracted workspace/crt_fid_match/extracted \
    --out workspace/crt_fid_match/manifest.json
python tools/program_analysis/crt_fid_match/build_dedup_dir.py \
    --manifest workspace/crt_fid_match/manifest.json \
    --out workspace/crt_fid_match/dedup
python tools/program_analysis/crt_fid_match/omf_patch_segdef.py \
    --in-dir workspace/crt_fid_match/dedup --in-place
```

- 依這個順序執行，檔名中的 SHA-256 才是原來目的檔的，與 `lookup_9.5a.json` 的 `source_obj` 相同。
- 下一步匯入時用 `workspace/crt_fid_match/dedup/manifest.json`，它的 `src` 指向 `dedup` 中的檔案。`build_manifest.py` 寫的那一份指向 `extracted` 中的原檔，匯入後的檔名會讓 `FidPopulate.java` 找不到。
- 要保留原來的 `.obj` 時，把 `--in-place` 換成 `--out-dir <資料夾>`，全部的 `.obj` 會寫到那裡，不必改的照樣複製。匯入用的 `manifest.json` 仍指向 `dedup`。
- 建立對照資料時沒有收入 `CLIB3R`，所以 `source_libs` 不會列出它，即使它有相同的目的檔。

### 2. 建立 Function ID 資料庫並查詢

在 Ghidra 中依序執行 `FidImportBatch.java`、`FidAnalyzeAll.java`、`FidPopulate.java`，最後開著 `FD2.LE` 執行 `FidQuery.java`。`FidImportBatch.java` 與 `FidPopulate.java` 的 manifest 都是 `workspace/crt_fid_match/dedup/manifest.json`。`FidPopulate.java` 的語言是 `x86:LE:32:watcom`；`FidQuery.java` 的輸出資料夾是 `workspace/crt_fid_match/results`，分數下限用 0，才會留下全部候選。

- 匯入的專案資料夾要另外開一個（例如 `/watcom_libs`）。`FidWipeFolder.java` 會刪掉指定資料夾中的所有檔案，給 `/` 就會刪到 `FD2.LE`。
- `FidImportBatch.java` 會略過資料夾中已經有的檔案，中斷後可以用同一段編號再執行一次。`.obj` 的內容換過時，先用 `FidWipeFolder.java` 清空。
- `FidQuery.java` 會先移除 Ghidra 中使用者自己加入的 `.fidb`，結束後不會加回來。

### 3. 分類、確認與合併

```bash
# 比較四個版本，寫到 workspace/crt_fid_match/results/report.md
python tools/program_analysis/crt_fid_match/compare_results.py

# 分成待確認的清單，寫到 workspace/crt_fid_match/
python tools/program_analysis/crt_fid_match/build_crt_lookup.py

# 合併，寫到 workspace/crt_fid_match/lookup_9.5a.json 與 verify_rejected_debug.md
python tools/program_analysis/crt_fid_match/build_final_lookup.py
```

`build_crt_lookup.py` 寫出四份清單，分數的界線是 30（`--threshold` 可改）：

| 清單 | 內容 |
| --- | --- |
| `auto_candidates.json` | 分數到達界線的全部項目 |
| `sample_queue.json` | 從 `auto_candidates.json` 依分數平均挑出的幾筆，用來確認界線是否可靠 |
| `conflict_queue.json` | `auto_candidates.json` 中程式庫名稱與 Ghidra 當時的名稱意義不同的項目，位址寫在腳本的 `CONFLICT_ADDRS` |
| `manual_queue.json` | 分數低於界線的項目 |

合併之前，判斷者要逐一讀過 `conflict_queue.json` 與 `manual_queue.json` 每一筆的組語、呼叫者與呼叫的函式，把觀察寫進 `data/observations_all.json`。鍵值是 8 位數的小寫十六進位位址，欄位有 `asm`、`callees`、`callers`、`key_instructions` 與 `notes`。

- 判定不是該函式時，加上 `"manual_verdict": "REJECT"` 與 `manual_reason`。這一筆就不會進入對照表，理由寫在 `verify_rejected_debug.md`。
- `REJECT` 只對 `manual_queue.json` 的項目有效，分數到達界線的項目一律收錄。
- `manual_queue.json` 中沒有觀察紀錄的項目也會收錄成 `manual`，腳本不會提醒。

### 4. 檢查 CRT 函式呼叫了誰

```bash
python tools/program_analysis/crt_fid_match/find_crt_to_nongame_calls.py
```

它從 repo 根目錄讀正式的 `lookup_9.5a.json`，以及自己準備的 `workspace/crt_fid_match/call_graph_adjacency_post_crt_rename.txt`，結果寫到 `workspace/crt_fid_match/crt_external_callees.json`。

輸入是 Ghidra MCP 的 `get_full_call_graph`（`format=adjacency`）的輸出，照原樣存檔。`limit` 要給得夠大（例如 1000000）：預設只輸出 1000 筆呼叫，超過就截斷而沒有提示，檢查結果會漏掉項目；檔案中沒有 `__CMain` 對 `main` 的呼叫時，程式當成截斷而拒絕。每行是一個呼叫者與它呼叫的函式，名稱後面有沒有 `@位址` 都可以。

輸出中 `ail` 與 `game` 兩類要查明。`__CMain` 呼叫 `main` 是正常的，列在 `hook_user_main`。
