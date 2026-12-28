# tools/program_analysis/crt_callee_match/

把 FD2.LE 中的函式與 Watcom 程式庫的目的檔（`.obj`）逐 byte 比對，用來辨識 Ghidra Function ID 沒有找到的執行期程式庫（CRT）函式，尤其是已辨識的 CRT 函式所呼叫的小函式。比對時略過連結程式才會填入的 fixup 欄位。

這些腳本只列出候選與比對結果，不會寫入 [`lookup_9.5a.json`](../../../rebuild_info/crt/fid_match.md#對照資料檔-lookup_95ajson)。辨識出的函式由判斷者自己加進去，`verified` 記為 `byte_match`。

| 檔案 | 用途 |
| --- | --- |
| `extract_obj_funcs.py` | 列出資料夾中每個 `.obj` 的公開函式：名稱、在區段中的位移與大小 |
| `extract_obj_bytes.py` | 取出指定 `.obj` 中每個公開函式的內容與 fixup 位置 |
| `match_callees.py` | 依大小與呼叫者所屬的 `.obj`，列出每個待辨識函式的候選 |
| `verify_pairs.py` | 逐 byte 比對指定的 FD2.LE 函式與程式庫函式 |
| `test_extract_obj.py` | 兩支 `extract_obj_*.py` 與 [`../crt_fid_match/`](../crt_fid_match/_index.md) 的 `omf_patch_segdef.py` 的測試，讀 Watcom 9.5a 的程式庫 |

目的檔的格式，以及函式大小的算法與限制，見 [`omf_386.md`](../../../rebuild_info/link/omf_386.md)。

## 使用步驟

先用 `../crt_fid_match/omf_lib_extract.py` 把程式庫拆成 `.obj`，放在 `workspace/crt_fid_match/extracted/<版本>/<程式庫>/`。

```bash
# 1. 把 .obj 集中到一個資料夾，檔名是 <SHA-256 前 12 位數>_<模組>.obj
python tools/program_analysis/crt_fid_match/build_manifest.py \
    --extracted workspace/crt_fid_match/extracted \
    --out workspace/crt_callee_match/manifest.json
python tools/program_analysis/crt_fid_match/build_dedup_dir.py \
    --manifest workspace/crt_callee_match/manifest.json \
    --out workspace/crt_callee_match/pool

# 2. 列出全部函式的大小，寫到 workspace/crt_callee_match/obj_funcs.json
python tools/program_analysis/crt_callee_match/extract_obj_funcs.py \
    --in-dir workspace/crt_callee_match/pool

# 3. 列出候選，寫到 workspace/crt_callee_match/candidates.md
python tools/program_analysis/crt_callee_match/match_callees.py \
    --callees callees.json \
    --obj-funcs workspace/crt_callee_match/obj_funcs.json \
    --lookup rebuild_info/crt/lookup_9.5a.json

# 4. 取出候選所在 .obj 的內容，寫到 workspace/crt_callee_match/lib_bytes.json
python tools/program_analysis/crt_callee_match/extract_obj_bytes.py \
    --in-dir workspace/crt_callee_match/pool \
    --objs 046c7fbb59e1_errno.obj

# 5. 逐 byte 比對，結果印在畫面上
python tools/program_analysis/crt_callee_match/verify_pairs.py \
    --pairs pairs.json \
    --lib-bytes workspace/crt_callee_match/lib_bytes.json \
    --fd2-bytes fd2_bytes.json
```

- 第 2～4 步可以用 `--out` 改變輸出位置。`--objs` 可以給好幾個檔名，`--lib-bytes` 可以重複使用以合併好幾份輸出。
- `callees.json`、`pairs.json` 與 `fd2_bytes.json` 要自己準備，格式見下一節。
- `candidates.md` 把候選分成三層：A 是呼叫者所屬 `.obj` 中的函式；B 是其他 `.obj` 中大小相同的函式；C 是大小接近的函式，只有 A 沒有候選而且 B 不到 5 個時才列出。每一層最多列出 15、20、10 個，層名後面的數字才是 B 與 C 的總數。
- `verify_pairs.py` 的 `Match` 欄是 `PASS`（fixup 以外的內容全部相同）、`FAIL(n)`（有 n 個 byte 不同，下面列出前 5 個）、`SIZE` 或 `HEX`（長度不符，沒有比對）、`??`（找不到函式或輸入）。不論結果如何都以 exit 0 結束，所以要看這一欄。

## 自己準備的輸入

位址當作鍵值時是 8 位數的小寫十六進位，沒有 `0x`。

`callees.json` 是待辨識的函式。`callers` 的 `addr` 用來在 `lookup_9.5a.json` 中查出呼叫者所屬的 `.obj`，沒有已辨識的呼叫者時可以是空的：

```json
[
  {"addr": "0003d7f6", "size": 6,
   "callers": [{"addr": "00036e0d", "name": "__open_flags"}]}
]
```

`pairs.json` 是要比對的配對。`kind` 與 `notes` 可以省略，只會原樣印出：

```json
[
  {"label": "0003d7f6", "kind": "C", "fd2_start": "0x3d7f6", "fd2_len": 6,
   "lib_obj": "046c7fbb59e1_errno.obj", "lib_func": "__get_errno_ptr",
   "notes": "errno ptr getter"}
]
```

`fd2_bytes.json` 是 Ghidra 中這些位址的內容，可以用 Ghidra MCP 的 `read_memory` 取得：

```json
{"0003d7f6": {"len": 6, "hex": "b8a4410500c3"}}
```

## 注意事項

- **不要使用 `omf_patch_segdef.py` 改過的 `.obj`**。改過的模組不再被認作 Easy OMF-386，4 byte 的 fixup 會被當成 2 byte，相同的函式也會出現 `FAIL`。例如 `stk` 模組的 `__STK @ 0x36CEA`，用原來的 `.obj` 比對是 `PASS`，用改過的是 `FAIL(2)`。
- 出現 `FAIL` 而不同的 byte 集中在 fixup 位置的後兩個 byte 時，先檢查是不是用了改過的 `.obj`。
- `--objs` 要寫完整的檔名。只寫模組名稱（例如 `cstart.obj`）時會取第一個符合的檔案，而同名的模組可能有好幾個版本。找不到的檔名只印出 `NOT FOUND`，不會中止。
- 只有公開名稱（PUBDEF）會列出，模組內部的名稱不會。程式碼區段第一個公開名稱之前的內容，`extract_obj_bytes.py` 以 `__static_pre_<第一個公開名稱>` 列出，可以寫在 `lib_func`；`extract_obj_funcs.py` 不列，所以 `candidates.md` 不會出現。
