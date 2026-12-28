# tools/ail_extract/

從 `FD2.LE` 抽出 Miles 音效程式庫 AIL，重建成 `ailv3.lib` 與 `ailv3.h`，並與原版比對、實際播放遊戲的音樂與音效。

程式庫不含它隨附的支援模組 `DLLLOAD.C`，對它的引用是外部符號。連結程式庫的程式要自己編譯 `src/ail/dllload.c`，
見 [`calling_convention.md`](../../rebuild_info/ail/calling_convention.md#由-src-定義的符號)「由 src/ 定義的符號」。

程式庫的內容與模組見 [`inventory.md`](../../rebuild_info/ail/inventory.md)，產生目的檔的規約見
[`omf_emit_rules.md`](../../rebuild_info/ail/omf_emit_rules.md)。

## 重建的步驟

依序執行。除了註明的以外都不帶參數，寫法是 `python tools/ail_extract/<腳本>`。沒有寫資料夾的輸入與輸出都在 `workspace/ail_extract/` 下，每次執行都覆寫。

開始之前先執行一次 `python tools/program_analysis/data_audit/parse_le_fixup.py`，產生步驟 5 要讀的 `workspace/data_audit/le_fixups.json`。

| 步驟 | 腳本 | 輸入 | 輸出 |
|---|---|---|---|
| 0 | `dump_ghidra_supplements.py` | 開著 FD2.LE 的 Ghidra（127.0.0.1:8089）、`src_pool.py` | `raw/` 下六個檔：`ail_fn_metadata.json`、`ail_data_items.json`、`ail_data_owners.json`、`crt_data_symbols.json`、`src_data_symbols.json`、`pcrel32_sites_raw.json`；`audit/ghidra_pool_snapshot.json` |
| 1 | `dump_ail_set.py` | `raw/ail_fn_metadata.json`、`raw/ail_data_items.json` | `ail_inventory.json` |
| 2 | `extract_ail_bytes.py` | `ail_inventory.json`、`FD2.LE` | `ail_code.bin`、`ail_data.bin`、`ail_layout.json` |
| 3 | `enumerate_pcrel32_sites.py` | `ail_inventory.json`、`raw/pcrel32_sites_raw.json` | `pcrel32_worklist.jsonl`、`pcrel32_summary.json` |
| 4 | 人工判定，已完成；清單改變時見「人工判定的檔案」 | `pcrel32_worklist.jsonl` | `ail_fixups_synth.jsonl`、`ail_fixups_midfn.jsonl` |
| 5 | `bin_to_omf.py --mode modules` | 步驟 0～3 的輸出、`tools/ail_extract/` 的兩個判定檔、`le_fixups.json`、`rebuild_info/crt/lookup_9.5a.json`、`FD2.LE` | `objs/` 下六個目的檔 |
| 6 | `pack_libs.py` | `objs/ail_*.obj` | `out/ailv3.lib`、`out/ailv3.lst` |
| 7 | `gen_ailv3_h.py` | `ail_inventory.json` | `out/ailv3.h` |
| 8 | `run_test.py` | `out/ailv3.lib`、`out/ailv3.h`、`tau.c`、`src/ail/dllload.c`、`src/include/`、遊戲檔 | 測試程式與執行紀錄，在 `run_stage/` |

- 步驟 5 一定要寫 `--mode modules`：不寫時是備用的 `per-item`。兩種模式都會先刪掉 `objs/` 中既有的目的檔。
- 步驟 6 與 8 在 DOSBox-X 中執行 Watcom 9.5a，路徑可用環境變數 `WATCOM` 覆寫。兩支腳本失敗時結束碼都是 1：步驟 6 是 WLIB 報錯或沒有產生程式庫，
  這時 `out/` 不會留下前一次的程式庫；步驟 8 是 `build_result.txt` 不是 `BUILD_OK`，或 `trace.log` 不以 `[FINAL]` 結尾。
- 步驟 6 的 `--smoke` 只打包前五個目的檔，但一樣寫進 `out/ailv3.lib`，得到的程式庫不完整。
- 步驟 8 會開 DOSBox-X 視窗，因為 `-silent` 沒有音效卡。只編譯與連結用 `--build-only`；`--timeout` 是 DOSBox-X 的時限（秒，預設 180）。
- 正式建置用的是 `libs/ailv3/` 的 `ailv3.lib` 與 `ailv3.h`，要自己從 `out/` 複製過去，再依
  [`verification.md`](../../rebuild_info/verification.md#改到-ail-程式庫或連結的排列)「改到 AIL 程式庫或連結的排列」驗證。

## 人工判定的檔案

`ail_fixups_synth.jsonl` 與 `ail_fixups_midfn.jsonl` 是逐筆人工判定的結果，不能自動重建，正本在這個資料夾，步驟 5 讀的就是正本。

| 檔案 | 內容 |
|---|---|
| `ail_fixups_synth.jsonl` | 跳出所在函式的 rel32 呼叫與跳躍，共 1395 筆：到程式庫其他函式的進入點 726 筆（`AIL_to_AIL`）、到 CRT 301 筆（`AIL_to_CRT`）、到 `src/` 定義的函式 124 筆（`AIL_to_src`）、到其他函式中間 244 筆（`unknown`） |
| `ail_fixups_midfn.jsonl` | 上述 244 筆的細節：目標在哪個函式、位移、標籤名稱 |

下面三支工具讀寫的是 `workspace/ail_extract/` 下的同名副本：先把正本複製過去，改完再複製回來。

| 檔案 | 用途 |
|---|---|
| `list_pending_sites.py` | 列出 `pcrel32_worklist.jsonl` 中還沒有判定的項目。`--next [N]` 只列前 N 筆（預設 1），`--snapshot` 另存 `pcrel32_pending.jsonl` |
| `append_verdict.py` | 加入一筆判定，一次一筆；參數見 `--help` |
| `carryover_synth_verdicts.py` | 重新執行步驟 0～3 之後，沿用原有的判定，只更新所在函式的名稱與位址。項目或目標有增減、變動，或各類的筆數與腳本中記的不同時失敗 |

## 檔案清單

### 重建

各步驟的腳本見上表，其餘是：

| 檔案 | 用途 |
|---|---|
| `omf_writer.py` | 寫出 OMF 目的檔的模組，`bin_to_omf.py` 與 `tools/stkdiag/` 使用 |
| `src_pool.py` | 由 `src/` 定義、程式庫不收的符號名單。`stage()` 供連結程式庫的獨立程式使用：把 `dllload.c` 與標頭複製到工作目錄，並傳回與正式建置相同編譯器、選項的編譯命令 |
| `split_to_objs.py` | 只供 `per-item` 模式：在步驟 2 之後執行，產生 `ail_obj_grouping.json` |

`per-item` 模式每個函式、每筆資料各產生一個目的檔（位於別的資料裡面的標籤與併入前一筆的資料除外），不保證鎖定記憶體的範圍與原版相同，正式的程式庫不能用。
兩種模式的差別見 [`omf_emit_rules.md`](../../rebuild_info/ail/omf_emit_rules.md)。

### 測試程式（步驟 8）

| 檔案 | 用途 |
|---|---|
| `tau.c` | 測試程式：以遊戲的方式播放音樂與音效，另外呼叫一些遊戲沒有用到的公開函式 |
| `build_test.bat` | 在 DOSBox-X 中編譯、連結 `tau.c`；`dllload.c` 由 `run_test.py` 產生的 `buildsrc.bat` 編譯 |
| `taudio.lnk` | 連結指示檔 |
| `MDI.INI`、`DIG.INI` | 測試程式的驅動程式設定。IRQ 與 DMA 是 −1，也就是沒有指定；實際的值怎麼決定見 [`public_api_semantics.md`](../../rebuild_info/ail/public_api_semantics.md#硬體設定的來源)「硬體設定的來源」 |

### 與原版對照

| 檔案 | 用途 |
|---|---|
| `verify_lib.py` | 逐一比對程式庫的函式、資料與引用和原版是否相同。不帶參數時比對 `libs/ailv3/ailv3.lib`，`--lib` 指定別的檔；`--exe` 與 `--map` 比對連結後的執行檔，並加上鎖定的記憶體範圍。結束碼 0 是沒有差異。需要步驟 0、1 的輸出與 `ghidra_snapshot/data.txt`（改過 Ghidra 要先重新匯出） |
| `sound_run.py` | 開著音效卡執行原版與重建版，對照音效驅動程式的安裝與計時器中斷中的行為。指令是 `python tools/ail_extract/sound_run.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0 是兩邊都正常而且相同。會開 DOSBox-X 視窗，約 8 分鐘；需要的檔案與 `verify_lib.py` 相同，輸出在 `sound_run/` |

### 單元測試

| 檔案 | 測試的對象 | 需要 |
|---|---|---|
| `test_dump_ail_set.py` | 步驟 1 的輸出 | 步驟 1 |
| `test_extract_ail_bytes.py` | 步驟 2 的輸出 | 步驟 2 |
| `test_enumerate_pcrel32_sites.py` | 步驟 3 的輸出 | 步驟 3 |
| `test_modules.py` | `bin_to_omf.py` | 步驟 5 的輸入 |
| `test_omf_writer.py` | `omf_writer.py` | 無 |
| `test_verify_lib.py` | `verify_lib.py` | 步驟 5 的輸入、正式建置的 `FD2.EXE` 與 `fd2.map` |
| `test_drivers.py` | `run_test.py` 與 `pack_libs.py` 怎麼判定失敗 | 無 |
| `test_sound_run.py` | `sound_run.py` 中不需要 DOSBox-X 的部分 | 無 |

## Ghidra alignment-NOP 邊界修正 SOP

程式庫有兩段程式碼的函式都對齊到 16 byte，函式之間有填充指令（範圍見
[`inventory.md`](../../rebuild_info/ail/inventory.md#函式之間的對齊填充)「函式之間的對齊填充」）。Ghidra 若把填充併進後面的函式，那個函式的進入點就會落在填充的起點，
而不是對齊的位址。修正的步驟：

1. 以 `read_memory` 讀出實際的 byte，對照 [`pool_classification.md`](../../rebuild_info/equivalence/pool_classification.md)「Compiler alignment NOP」的編碼表，
   確定那一段是填充。不能只看 Ghidra 顯示的指令：同一個指令有好幾種編碼，只有表中的才是這種填充。
2. 以 `delete_function` 刪除從填充起點開始的函式，再以 `create_function` 在對齊的位址建立函式，沿用原來的名稱，並把 plate 移過去。
3. 在填充的起點另外建立函式 `binary_artifact_align_nop_<位址>`，plate 寫明是對齊填充與它的長度。
