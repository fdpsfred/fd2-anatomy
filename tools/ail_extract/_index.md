# tools/ail_extract/

從 FD2.LE 抽出 Miles AIL audio library 重建為 `ailv3.lib` + `ailv3.h`，並驗證可播放 FD2 的 MIDI 與 PCM 音效。

程式庫不含它隨附的支援模組 `DLLLOAD.C`：它由 FD2 的 src/ 以 C 定義（`src/ail/dllload.c`），名單在 `src_pool.py`，
程式庫對它的引用是外部符號。連結程式庫的程式（FD2 本身、這裡的測試程式）自己編譯這個 C 檔。契約見 `rebuild_info/ail/calling_convention.md`「由 src/ 定義的符號」。

## Production pipeline（module mode）

```
Step  Script                         Input                          Output
────  ─────────────────────────────  ─────────────────────────────  ──────────────────────────────
 0    dump_ghidra_supplements.py     Ghidra MCP (FD2.LE open)       raw/ail_fn_metadata.json
      (snippets 1, 4-9)              src_pool.py                    raw/ail_data_items.json
                                                                    raw/crt_data_symbols.json
                                                                    raw/src_data_symbols.json
                                                                    raw/ail_data_owners.json
                                                                    raw/pcrel32_sites_raw.json
                                                                    audit/ghidra_pool_snapshot.json

 1    dump_ail_set.py                raw/ail_fn_metadata.json       ail_inventory.json
                                     raw/ail_data_items.json

 2    extract_ail_bytes.py           ail_inventory.json             ail_code.bin
                                     FD2.LE (binary)                ail_data.bin
                                                                    ail_layout.json

 3    enumerate_pcrel32_sites.py     ail_code.bin                   pcrel32_worklist.jsonl
                                     raw/pcrel32_sites_raw.json
                                     ail_inventory.json

 4    (manual, already done)         pcrel32_worklist.jsonl         ail_fixups_synth.jsonl  ★
                                                                    ail_fixups_midfn.jsonl  ★

 5    bin_to_omf.py --mode modules   ail_inventory.json             objs/ail_<module>.obj
                                     ail_layout.json                （6 個）
                                     FD2.LE (binary)
                                     ail_code/data.bin
                                     ail_fixups_synth.jsonl
                                     ail_fixups_midfn.jsonl
                                     raw/pcrel32_sites_raw.json
                                     src_pool.py
                                     raw/crt_data_symbols.json
                                     raw/src_data_symbols.json
                                     audit/ghidra_pool_snapshot.json
                                     le_fixups.json

 6    pack_libs.py                   objs/ail_*.obj                 out/ailv3.lib

 7    gen_ailv3_h.py                 ail_inventory.json             out/ailv3.h

 8    run_test.py                    out/ailv3.lib + out/ailv3.h    BUILD_OK + [FINAL]
                                     tau.c + build_test.bat
                                     src/ail/dllload.c
                                     game assets (FDMUS/FDOTHER)
```

`le_fixups.json`（`workspace/data_audit/`）由 `tools/program_analysis/data_audit/parse_le_fixup.py` 產生，stage 5 之前先執行一次。

★ = 手動 audit 產物（1395 rel32 verdicts + 244 mid-fn details），不可自動重建。
    正本存於 `tools/ail_extract/`，workspace/ 下為工作副本。

## 檔案清單

### Pipeline scripts

| 檔案 | 用途 |
|---|---|
| `dump_ail_set.py` | Stage 1: raw dumps → `ail_inventory.json` |
| `extract_ail_bytes.py` | Stage 2: inventory → `ail_code.bin` + `ail_data.bin` + `ail_layout.json` |
| `enumerate_pcrel32_sites.py` | Stage 3: E8/E9/0F8x byte scan → `pcrel32_worklist.jsonl` |
| `bin_to_omf.py` | Stage 5: **核心** — OMF .obj emit（module / per-item 雙模式）；module mode 依原版的模組切成目的檔，規約見 `rebuild_info/ail/omf_emit_rules.md`「R-7」 |
| `omf_writer.py` | OMF 32-bit record encoder（bin_to_omf 依賴） |
| `src_pool.py` | 「來源池」：程式庫引用、而由 FD2 的 src/ 定義的符號名單（`DLLLOAD.C` 模組的 17 個公開函式、兩個配置函式指標 `MEM_alloc`／`MEM_free`）與定義它們的 C 檔（`ail/dllload.c`）。`bin_to_omf.py` 依它把引用 emit 成 EXTDEF；`stage()` 把 C 檔與 `src/include/` 複製到獨立測試的工作目錄，並回傳以正式建置給每個檔的編譯器（`build_fd2.file_cc()`）與旗標（該編譯器的 `CC_CF` 加 `FILE_CF` 的個別旗標）編譯它們的命令列 |
| `pack_libs.py` | Stage 6: DOSBox-X + wlib 9.5a → 把 `objs/ail_*.obj` 打包成 `ailv3.lib` |
| `gen_ailv3_h.py` | Stage 7: inventory → `ailv3.h`（handle typedef + `#pragma aux ... "*" modify [eax ebx ecx edx]`；原型不寫 `__cdecl`，原因見 `rebuild_info/src_conventions.md`「C++ 編譯器接受的寫法」）。產物同時是 FD2 遊戲建置輸入：置於 `libs/ailv3/ailv3.h`（建置時 DOSBox 掛成 `F:`、compile `-i=F:\ailv3`），由 `src/include/audio.h` `#include`（缺少 clobber 的 `#pragma aux` 時 SFX 會靜音，見 `rebuild_info/ail/calling_convention.md`）。`SIGNATURE_OVERRIDE` 修正 Ghidra 把 `AIL_set_sample_address` handle 誤標 int |
| `dump_ghidra_supplements.py` | Stage 0: 7 個 Ghidra inline Java snippet，產生 raw/ + audit/ 下所有 supplement 檔案。直接執行（`python tools/ail_extract/dump_ghidra_supplements.py`）：經 Ghidra MCP 的 HTTP 介面逐一跑每個 snippet 並確認檔案寫出，不修改程式。data item 取 `data_ail_*` 與 `ail_*` 標籤；`raw/src_data_symbols.json` 是來源池資料符號的位址，名稱在 Ghidra 找不到或不唯一時失敗 |

### Verdict 管理工具（Stage 4 手動分類用）

| 檔案 | 用途 |
|---|---|
| `append_verdict.py` | 逐筆寫入 synth verdict |
| `list_pending_sites.py` | 列出尚未分類的 worklist sites |
| `carryover_synth_verdicts.py` | re-dump 後沿用既有 verdicts |

### 手動 audit 產物（不可自動重建）

| 檔案 | 內容 |
|---|---|
| `ail_fixups_synth.jsonl` | 1395 筆 rel32 cross-fn verdict：`AIL_to_AIL` 726、`AIL_to_CRT` 301、`unknown`（mid-fn）244、`AIL_to_src` 124（指向來源池的函式） |
| `ail_fixups_midfn.jsonl` | 244 筆 mid-fn alt-entry detail（target fn + offset + label name） |

### Test pipeline

| 檔案 | 用途 |
|---|---|
| `run_test.py` | Host 端 driver：staging（含 `src_pool.stage()` 取來的 `dllload.c` 與 header）+ DOSBox-X conf 生成 + 執行 + log 收集 |
| `tau.c` | DOS test client（S0 baseline + S2-S6 scenario），Watcom 9.5a C89 |
| `build_test.bat` | DOSBox-X 內 wcc386 + wlink build script；來源池的 C 檔由 `run_test.py` 寫出的 `buildsrc.bat` 編譯 |
| `taudio.lnk` | wlink directive（dos4g + `dllload.obj` + ailv3.lib + CLIB3S / MATH387S / EMU387） |
| `MDI.INI` / `DIG.INI` | Miles driver INI config（IRQ=-1 → BLASTER env autodetect） |

### 與原版對照

| 檔案 | 用途 |
|---|---|
| `verify_lib.py` | 逐一比對 `ailv3.lib`、或連結後的 `FD2.EXE` 裡的程式庫與 FD2.LE，包括鎖定的記憶體範圍。改動程式庫或連結排列時的關卡（`rebuild_info/verification.md`）。需要 stage 0～3 的中間檔、`le_fixups.json` 與 `ghidra_snapshot/data.txt`（改過 Ghidra 要先重新匯出） |
| `sound_run.py` | 開音效卡在 DOSBox-X 執行原版與重建版，對照驅動程式初始化、mixer 的 dispatch table、傳給 `VMM_lock_range` 的位址，以及計時器中斷中執行到的 mixer 函式與 `AIL_disable_interrupts`。會開 DOSBox-X 視窗：`-silent` 沒有音效卡 |

### Legacy / fallback

| 檔案 | 用途 |
|---|---|
| `test_audio.c` | 舊 test client（pre-tau.c），沒有腳本編譯它；`ailv3.h` 只適用堆疊傳遞（`-3s`）的 client，要編譯它得用 `-3s` |
| `split_to_objs.py` | per-item mode 的 fn/data grouping |
| `verify_baseline.py` | FD2 原 binary baseline 比對 |

### Unit tests

| 檔案 | 對應 |
|---|---|
| `test_dump_ail_set.py` | dump_ail_set 8 個 sanity check |
| `test_extract_ail_bytes.py` | extract_ail_bytes 9 個 byte-identical check |
| `test_enumerate_pcrel32_sites.py` | enumerate 分布 invariant check |
| `test_omf_writer.py` | OMF record sequence / checksum / PUBDEF check |
| `test_modules.py` | bin_to_omf 的 module mode：模組與區段的切分、排列 |
| `test_verify_lib.py` | verify_lib |
| `test_sound_run.py` | sound_run 不需要 DOSBox-X 的部分 |

## Module mode vs per-item mode

| | Module（production） | Per-item（fallback） |
|---|---|---|
| 指令 | `--mode modules` | `--mode per-item` |
| AIL .obj | 6（依原版的模組；423 個函式、354 筆 data item） | 每個函式、每筆 data item 各一個 |
| ailv3.lib | 211456 byte | 較大（每個 `.obj` 各帶一份表頭與符號） |
| Intra-AIL fixup | 同一個目的檔內 literal disp32，跨目的檔 EXTDEF + FIXUPP | EXTDEF + FIXUPP |
| ISR stack gap | Ghidra data item 自然保留 | MERGE_GROUPS |
| Vendor adjacency | 自動（原版的次序與距離） | MERGE_GROUPS |
| 函式與資料的次序、距離與填充（`VMM_lock_range` 的範圍靠它） | 與原版相同 | 不保證 |

## Ghidra alignment-NOP 邊界修正 SOP

Watcom 9.5a 把 hot fn（多為 ISR / driver entry）對齊到 16-byte 邊界時，前一個
fn 尾與該 entry 之間的 alignment NOP padding 可能被 Ghidra 自動分析誤併進 AIL
fn body，使 entry 假性落在 padding 起點。修正步驟：

1. `delete_function(padding_entry_addr)` 移除誤包的 fn
2. `create_function(real_aligned_entry_addr, name=AIL_internal_<original_name>)`
   在真實對齊 entry 建 fn
3. 對 alignment block 各 `create_function(nop_addr, name=binary_artifact_align_nop_<addr>)`，
   歸 `binary_artifact` pool
4. plate 轉移到新 entry；alignment block 各 plate 寫下 NOP encoding 與對齊目的

判定某段 byte 是否為 alignment NOP，須以 `read_memory` 的實際 byte 對照 NOP
encoding 表（見 `rebuild_info/equivalence/pool_classification.md`），不可從
Ghidra mnemonic 推——同 mnemonic 可能對應多種 encoding，只有特定 encoding 才是
Watcom alignment NOP。

## Workspace 結構

Pipeline 中間產物寫入 `workspace/ail_extract/`：

| 路徑 | 內容 | 可重建？ |
|---|---|---|
| `raw/*.json` | Ghidra dump（7 個 supplement） | ✓ dump_ghidra_supplements.py |
| `ail_inventory.json` | 423 個函式（110 個公開、313 個 `AIL_internal_`）+ 354 筆 data item（284 筆有檔案內容、70 筆 BSS）inventory | ✓ dump_ail_set.py |
| `ail_code.bin` / `ail_data.bin` / `ail_layout.json` | Binary extraction | ✓ extract_ail_bytes.py |
| `pcrel32_worklist.jsonl` | 1395 個跨函式的 rel32 site（全部 1617 個，其中 222 個在函式內） | ✓ enumerate_pcrel32_sites.py |
| `objs/` / `build/` / `out/` / `run_stage/` | Pipeline 各 stage 產出 | ✓ bin_to_omf + pack_libs + run_test |
| `sound_run/` | sound_run.py 的執行目錄 | ✓ sound_run.py |
| `handoff.md` | 狀態紀錄 | — |
