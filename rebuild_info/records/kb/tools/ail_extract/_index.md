# tools/ail_extract/_index.md

判斷者：agent
commit：048f8748e

## L3-9 5:8927237a2d97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抽出程式庫、重建、與原版比對、實際播放 | repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/verify_lib.py；repo tools/ail_extract/tau.c | 修改 | 原寫「驗證可播放 FD2 的 MIDI 與 PCM 音效」，沒有提到與原版逐項比對 |
| 不含 `DLLLOAD.C`，連結的程式自己編譯它 | repo rebuild_info/ail/calling_convention.md | 改成連結 | 原來在這裡重述契約 |
| 程式庫的內容、目的檔規約在別處 | repo rebuild_info/ail/inventory.md；repo rebuild_info/ail/omf_emit_rules.md | 改成連結 | 原文多處寫函式、資料與模組的數目，與正本重複 |

## L13-27 13:cf4e1b6c3abc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不帶參數依序執行，輸出在 `workspace/ail_extract/`，會覆寫 | repo tools/ail_extract/dump_ghidra_supplements.py；repo tools/ail_extract/dump_ail_set.py；repo tools/ail_extract/pack_libs.py | 修改 | 原來是純文字的示意圖，沒有寫怎麼執行 |
| 先執行 `parse_le_fixup.py` 產生 `le_fixups.json` | repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行 `parse_le_fixup.py`，三個自我檢查通過，內容與現有的檔逐 byte 相同 | 修改 | 補上完整的指令 |
| 步驟 0：輸入，與七個輸出檔 | repo tools/ail_extract/dump_ghidra_supplements.py；run 把輸出改到暫存資料夾執行，寫出七個檔，與現有的檔逐 byte 相同 | 修改 | 原寫 `raw/*.json` 是 7 個；實際是 `raw/` 六個、`audit/` 一個 |
| 步驟 1、2、3 的輸入與輸出 | repo tools/ail_extract/dump_ail_set.py；repo tools/ail_extract/extract_ail_bytes.py；repo tools/ail_extract/enumerate_pcrel32_sites.py；run 把輸出改到暫存資料夾依序執行，結果與現有的檔逐 byte 相同 | 修改 | 原寫步驟 3 讀 `ail_code.bin` 並掃描 byte；它讀的是 Ghidra 匯出的指令清單，另外還寫 `pcrel32_summary.json` |
| 步驟 4 是人工判定，已完成 | run `python tools/ail_extract/list_pending_sites.py`，1395 筆全部有判定 | 保留 | |
| 步驟 5 的輸入與輸出 | repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行 `--mode modules`，六個目的檔與現有的逐 byte 相同 | 修改 | 原來漏了 `rebuild_info/crt/lookup_9.5a.json`，也沒有說明判定檔讀的是 `tools/ail_extract/` 的正本 |
| 步驟 6 的輸入與輸出 | repo tools/ail_extract/pack_libs.py | 修改 | 補上 `ailv3.lst` |
| 步驟 7 的輸入與輸出 | repo tools/ail_extract/gen_ailv3_h.py；run 把輸出改到暫存資料夾執行，結果與 `libs/ailv3/ailv3.h` 逐 byte 相同 | 修改 | 原來在檔案清單中另外寫原型與 `#pragma aux` 的寫法和理由，已刪，見「刪除」 |
| 步驟 8 的輸入與輸出 | repo tools/ail_extract/run_test.py；repo tools/ail_extract/src_pool.py | 修改 | 原來漏了 `src/include/`；遊戲檔原寫只有 `FDMUS`、`FDOTHER`，還要驅動程式與音色庫 |

## L29-35 7:8f48f3b16738

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不寫 `--mode` 時是 `per-item`；兩種模式都先刪掉既有的目的檔 | repo tools/ail_extract/bin_to_omf.py；run `python tools/ail_extract/bin_to_omf.py --help`，預設是 per-item | 修改 | 新增；原文沒有提醒，漏寫參數會得到不能用的程式庫 |
| 步驟 6、8 的結束碼與判斷方式；`WATCOM` 覆寫路徑 | repo tools/ail_extract/pack_libs.py；repo tools/ail_extract/run_test.py；repo tools/ail_extract/build_test.bat；repo tools/ail_extract/tau.c | 修改 | 原來只寫輸出是 `BUILD_OK` 與 `[FINAL]`，沒有說失敗時結束碼也是 0 |
| `--smoke` 只打包五個目的檔，寫進同一個 `out/ailv3.lib` | repo tools/ail_extract/pack_libs.py | 修改 | 新增；正式的目的檔是六個 |
| 步驟 8 開視窗；`--build-only`、`--timeout` | repo tools/ail_extract/run_test.py；run `python tools/ail_extract/run_test.py --help`，時限預設 180 秒 | 修改 | 新增；原文沒有寫旗標 |
| 正式建置讀 `libs/ailv3/`，要自己從 `out/` 複製 | repo tools/fd2_build/build_fd2.py；run 比對 `out/` 與 `libs/ailv3/` 的兩個檔，逐 byte 相同，這個資料夾的腳本都不寫 `libs/` | 修改 | 原來只在標頭檔那一列提到位置，沒有說要自己複製 |
| 複製之後的驗證 | repo rebuild_info/verification.md | 改成連結 | 原來只在 `verify_lib.py` 那一列提到 |

## L39-44 5:a53f714762e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個檔是人工判定，正本在這個資料夾，步驟 5 讀正本 | repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/append_verdict.py | 修改 | 補上步驟 5 讀的是正本 |
| 1395 筆的分類與筆數 | repo tools/ail_extract/ail_fixups_synth.jsonl；run 自寫腳本計數，726、301、124、244，與紀錄相同 | 修改 | 數字沒有改，改寫成看得懂的類別說明 |
| 244 筆的細節 | repo tools/ail_extract/ail_fixups_midfn.jsonl；run 自寫腳本比對，兩個檔的這 244 筆指令位址相同 | 保留 | |

## L46-52 6:3cbc5fc5440c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支工具讀寫副本，要自己複製 | repo tools/ail_extract/append_verdict.py；repo tools/ail_extract/list_pending_sites.py；repo tools/ail_extract/carryover_synth_verdicts.py | 修改 | 原來只說 `workspace/` 下是工作副本，沒有說步驟 5 不讀它 |
| `list_pending_sites.py` 與旗標 | repo tools/ail_extract/list_pending_sites.py；run `python tools/ail_extract/list_pending_sites.py`，Pending 0 | 修改 | 補上旗標 |
| `append_verdict.py` 一次一筆 | repo tools/ail_extract/append_verdict.py；run `python tools/ail_extract/append_verdict.py --help`，結束碼 0 | 保留 | |
| `carryover_synth_verdicts.py` 沿用判定與失敗的條件 | repo tools/ail_extract/carryover_synth_verdicts.py | 修改 | 補上什麼時候會失敗 |

## L58-67 8:2984e0633ff4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `omf_writer.py` 的用途與使用者 | repo tools/ail_extract/omf_writer.py；repo tools/stkdiag/gen_stkdiag.py | 修改 | 補上 `tools/stkdiag/` 也使用 |
| `src_pool.py` 的名單與 `stage()` | repo tools/ail_extract/src_pool.py；repo tools/fd2_build/build_fd2.py；repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 原來列出內部的變數與步驟，縮短成用途；符號清單的正本是程式與 `calling_convention.md` |
| `split_to_objs.py` 只供 `per-item` | repo tools/ail_extract/split_to_objs.py；run 把輸出改到暫存資料夾執行，接著 `bin_to_omf.py --mode per-item` 成功 | 修改 | 補上在哪一步執行 |
| `per-item` 每個函式、資料各一個目的檔，有例外 | repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行，423 個函式與 272 筆資料各一個，其餘 82 筆併在別的資料裡 | 修改 | 原寫每筆資料都各一個 |
| `per-item` 不保證鎖定範圍；兩種模式的差別 | repo rebuild_info/ail/omf_emit_rules.md | 改成連結 | 原來有一張對照表，內容與正本重複 |

## L71-76 6:e442c1955eb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tau.c` 的內容 | repo tools/ail_extract/tau.c；src src/audio/audio.c:206-206 | 修改 | 原寫情境的編號，縮短成用途 |
| `build_test.bat`、`buildsrc.bat`、`taudio.lnk` | repo tools/ail_extract/build_test.bat；repo tools/ail_extract/run_test.py；repo tools/ail_extract/taudio.lnk | 保留 | |
| 兩個 INI 的 IRQ、DMA 是 −1，表示沒有指定 | repo tools/ail_extract/MDI.INI；repo tools/ail_extract/DIG.INI | 保留 | |
| 實際的值怎麼決定 | repo rebuild_info/ail/public_api_semantics.md | 改成連結 | 原來連到 `build_quirks.md`，完整的說明在這一份 |

## L80-83 4:6c3afc1be73e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `verify_lib.py` 的比對內容、旗標與結束碼 | repo tools/ail_extract/verify_lib.py；run `python tools/ail_extract/verify_lib.py`，結束碼 0，差異 0；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0，80 個呼叫的範圍都相同 | 修改 | 補上旗標與結束碼 |
| `verify_lib.py` 需要的檔案 | repo tools/ail_extract/verify_lib.py | 修改 | 原寫步驟 0～3 的中間檔與 `le_fixups.json`；程式只讀步驟 0、1 的輸出，fixup 直接從 `FD2.LE` 讀 |
| `sound_run.py` 的用途、指令、結束碼與需要的檔案 | repo tools/ail_extract/sound_run.py；commit 57c44b3fd | 修改 | 補上指令；原來列出的觀察項目是內部細節，寫在程式開頭的說明 |
| 會開視窗，約 8 分鐘 | repo tools/ail_extract/sound_run.py | 修改 | 時間是新增的：每一邊依序執行 90、30、60、60 秒 |

## L87-95 9:e84035029715

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每支測試的對象與需要的東西 | repo tools/ail_extract/test_dump_ail_set.py；repo tools/ail_extract/test_extract_ail_bytes.py；repo tools/ail_extract/test_enumerate_pcrel32_sites.py；repo tools/ail_extract/test_modules.py；repo tools/ail_extract/test_omf_writer.py；repo tools/ail_extract/test_verify_lib.py；repo tools/ail_extract/test_sound_run.py | 修改 | 原寫測試的項目與數目，其中 `test_extract_ail_bytes.py`「9 個 byte-identical check」不對，九項中只有三項比對內容；改寫成執行前需要什麼 |

## L99-106 7:7a64e68955f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩段程式碼的函式對齊到 16 byte，中間有填充 | repo rebuild_info/ail/inventory.md | 改成連結 | 原寫 Watcom 只對齊常執行的函式（多為中斷與驅動程式的進入點）；實際上這兩段的每個函式都對齊 |
| 填充可能被併進後面的函式 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3；run 讀 0x3FEB3 起 13 bytes，是 `8D 80 00 00 00 00 8D 92 00 00 00 00 90`，緊接著 0x3FEC0 的函式 | 修改 | 原來沒有寫成假設的情形；目前 Ghidra 中的填充都已分開 |
| 要以實際的 byte 對照編碼表 | repo rebuild_info/equivalence/pool_classification.md | 改成連結 | 移到第一步，因為要先確定是填充才能刪函式 |
| 修正的步驟與名稱 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3；run 查 `ghidra_snapshot/`，94 個填充函式都是這種名稱 | 修改 | 原寫新函式一律命名成 `AIL_internal_<原名>`；應沿用原來的名稱，公開函式沒有這個前綴 |
| plate 寫明對齊填充與長度 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3 | 修改 | 原寫要寫 NOP 的編碼與對齊目的；現有的 plate 寫的是長度與不會執行 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `test_audio.c`：舊的測試程式 | commit 83bc91b2b | 刪除 | 檔案已刪：沒有腳本編譯它，由 `tau.c` 取代 |
| `verify_baseline.py`：原版的 baseline 比對 | commit 83bc91b2b | 刪除 | 檔案已刪：它用的錄音指令不存在，永遠回報沒有錄到；原版開音效的對照由 `sound_run.py` 做 |
| `gen_ailv3_h.py` 的產物怎麼寫、為什麼、放在哪裡 | repo rebuild_info/ail/calling_convention.md | 刪除 | 與正本重複 |
| `SIGNATURE_OVERRIDE` 修正 Ghidra 把 handle 誤標成 int | repo tools/ail_extract/gen_ailv3_h.py | 刪除 | 已過時：它現在是把緩衝區參數從 `void *` 改寫成 `unsigned int` |
| 模式對照表的程式庫大小、目的檔數、fixup 與堆疊空隙的處理 | repo rebuild_info/ail/omf_emit_rules.md | 刪除 | 內部細節，與正本重複；`per-item` 的程式庫「較大」沒有實際量過 |
| 工作資料夾的結構表 | repo tools/ail_extract/dump_ghidra_supplements.py | 刪除 | 各步驟的輸出已寫在步驟表，重複 |
| `handoff.md` 狀態紀錄 | repo tools/ail_extract/_index.md | 刪除 | 不是任何腳本的輸出，內容是過時的工作紀錄 |
