# tools/ail_extract/_index.md

判斷者：agent
commit：048f8748e

## L3-9 5:8927237a2d97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抽出程式庫、重建、與原版比對、實際播放 | repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/verify_lib.py；repo tools/ail_extract/tau.c | 修改 | 原寫「驗證可播放 FD2 的 MIDI 與 PCM 音效」，沒有提到與原版逐項比對 |
| 不含 `DLLLOAD.C`，連結的程式自己編譯它 | repo rebuild_info/ail/calling_convention.md | 改成連結 | 原來在這裡重述契約 |
| 程式庫的內容、目的檔規約在別處 | repo rebuild_info/ail/inventory.md；repo rebuild_info/ail/omf_emit_rules.md | 改成連結 | 原文多處寫函式、資料與模組的數目，與正本重複 |

## L13-27 13:89169108cfca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不帶參數依序執行，檔案在 `workspace/ail_extract/`，輸出會覆寫；`FD2.LE`、遊戲檔、`src_pool.py`、`tau.c`、`le_fixups.json` 在別處 | repo tools/ail_extract/dump_ghidra_supplements.py；repo tools/ail_extract/dump_ail_set.py；repo tools/ail_extract/pack_libs.py；repo tools/ail_extract/extract_ail_bytes.py；repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/run_test.py | 修改 | 原來是純文字的示意圖，沒有寫怎麼執行，也沒有寫各檔案在哪個資料夾 |
| 先執行 `parse_le_fixup.py` 產生 `le_fixups.json` | repo tools/program_analysis/data_audit/parse_le_fixup.py；repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行 `parse_le_fixup.py`，三個自我檢查通過，內容與現有的檔逐 byte 相同 | 修改 | 補上完整的指令 |
| 步驟 0：輸入，與七個輸出檔 | repo tools/ail_extract/dump_ghidra_supplements.py；run 把輸出改到暫存資料夾執行，寫出七個檔，與現有的檔逐 byte 相同 | 修改 | 原寫 `raw/*.json` 是 7 個；實際是 `raw/` 六個、`audit/` 一個 |
| 步驟 1、2、3 的輸入與輸出 | repo tools/ail_extract/dump_ail_set.py；repo tools/ail_extract/extract_ail_bytes.py；repo tools/ail_extract/enumerate_pcrel32_sites.py；run 把輸出改到暫存資料夾依序執行，結果與現有的檔逐 byte 相同 | 修改 | 原寫步驟 3 讀 `ail_code.bin` 並掃描 byte；它讀的是 Ghidra 匯出的指令清單，另外還寫 `pcrel32_summary.json` |
| 步驟 4 是人工判定，已完成 | run `python tools/ail_extract/list_pending_sites.py`，1395 筆全部有判定 | 保留 | |
| 步驟 5 的輸入與輸出 | repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行 `--mode modules`，六個目的檔與現有的逐 byte 相同 | 修改 | 原來漏了 `rebuild_info/crt/lookup_9.5a.json`，也沒有說明判定檔讀的是 `tools/ail_extract/` 的正本；rel32 的清單讀的是步驟 0 的 `raw/pcrel32_sites_raw.json`，不讀步驟 3 的輸出 |
| 步驟 6 的輸入與輸出 | repo tools/ail_extract/pack_libs.py；run `python tools/ail_extract/pack_libs.py`，結束碼 0，六個目的檔、WLIB 沒有錯誤，產生的 `ailv3.lib` 與 `libs/ailv3/ailv3.lib` 逐 byte 相同 | 修改 | 補上 `ailv3.lst` |
| 步驟 7 的輸入與輸出 | repo tools/ail_extract/gen_ailv3_h.py；run 把輸出改到暫存資料夾執行，結果與 `libs/ailv3/ailv3.h` 逐 byte 相同 | 修改 | 原來在檔案清單中另外寫原型與 `#pragma aux` 的寫法和理由，已刪，見「刪除」 |
| 步驟 8 的輸入與輸出 | repo tools/ail_extract/run_test.py；repo tools/ail_extract/src_pool.py；run `python tools/ail_extract/run_test.py`，結束碼 0，`BUILD_OK`，`trace.log` 以 `[FINAL]` 結尾 | 修改 | 原來漏了 `src/include/`；遊戲檔原寫只有 `FDMUS`、`FDOTHER`，還要驅動程式與音色庫 |

## L29-35 7:db71a8d61044

commit：0b0f442aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不寫 `--mode` 時是 `per-item`；兩種模式都先刪掉既有的目的檔 | repo tools/ail_extract/bin_to_omf.py；run `python tools/ail_extract/bin_to_omf.py --help`，預設是 per-item | 修改 | 新增；原文沒有提醒，漏寫參數會得到不能用的程式庫 |
| 步驟 6、8 在 DOSBox-X 中執行，`WATCOM` 覆寫路徑 | repo tools/ail_extract/pack_libs.py；repo tools/ail_extract/run_test.py | 修改 | 新增；原文沒有寫 |
| 步驟 6 失敗的條件與結束碼 1，不留下前一次的程式庫 | repo tools/ail_extract/pack_libs.py；run `python tools/ail_extract/test_drivers.py`，9 項通過，包括 WLIB 報錯、沒有產生程式庫、`out/` 有前一次的程式庫的情形 | 修改 | 新增；原文沒有寫怎麼判斷失敗 |
| 步驟 8 失敗的條件與結束碼 1 | repo tools/ail_extract/run_test.py；repo tools/ail_extract/build_test.bat；repo tools/ail_extract/tau.c；run `python tools/ail_extract/test_drivers.py`，9 項通過，包括編譯失敗、沒有結果檔、沒有執行到結尾的情形；run `python tools/ail_extract/run_test.py`，結束碼 0，最後印出 OK | 修改 | 原來只寫輸出是 `BUILD_OK` 與 `[FINAL]`，沒有說結束碼 |
| `--smoke` 只打包五個目的檔，寫進同一個 `out/ailv3.lib` | repo tools/ail_extract/pack_libs.py | 修改 | 新增；正式的目的檔是六個 |
| 步驟 8 開視窗，因為 `-silent` 沒有音效卡；`--build-only`、`--timeout` | repo tools/ail_extract/run_test.py；repo rebuild_info/records/kb/rebuild_info/ail/build_quirks.md；run `python tools/ail_extract/run_test.py --help`，時限預設 180 秒 | 修改 | 新增；原文沒有寫旗標 |
| 正式建置讀 `libs/ailv3/`，要自己從 `out/` 複製 | repo tools/fd2_build/build_fd2.py；run 在 `tools/ail_extract/` 的腳本中搜尋，沒有一支寫入 `libs/`；run 以現在的步驟 6、7 產生的兩個檔與 `libs/ailv3/` 的逐 byte 相同 | 修改 | 原來只在標頭檔那一列提到位置，沒有說要自己複製 |
| 複製之後的驗證 | repo rebuild_info/verification.md | 改成連結 | 原來只在 `verify_lib.py` 那一列提到 |

## L39-44 5:a53f714762e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個檔是人工判定，正本在這個資料夾，步驟 5 讀正本 | repo tools/ail_extract/bin_to_omf.py；repo tools/ail_extract/append_verdict.py | 修改 | 補上步驟 5 讀的是正本 |
| 1395 筆的分類與筆數 | repo tools/ail_extract/ail_fixups_synth.jsonl；run 自寫腳本計數，726、301、124、244，與紀錄相同 | 修改 | 數字沒有改，改寫成看得懂的類別說明 |
| 244 筆的細節 | repo tools/ail_extract/ail_fixups_midfn.jsonl；run 自寫腳本比對，兩個檔的這 244 筆指令位址相同 | 保留 | |

## L46-52 6:d521fdb05fa3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支工具讀寫副本，要自己複製 | repo tools/ail_extract/append_verdict.py；repo tools/ail_extract/list_pending_sites.py；repo tools/ail_extract/carryover_synth_verdicts.py | 修改 | 原來只說 `workspace/` 下是工作副本，沒有說步驟 5 不讀它 |
| `list_pending_sites.py` 與旗標 | repo tools/ail_extract/list_pending_sites.py；run `python tools/ail_extract/list_pending_sites.py`，Pending 0 | 修改 | 補上旗標 |
| `append_verdict.py` 一次一筆 | repo tools/ail_extract/append_verdict.py；run `python tools/ail_extract/append_verdict.py --help`，結束碼 0 | 保留 | |
| `carryover_synth_verdicts.py` 沿用判定與失敗的條件 | repo tools/ail_extract/carryover_synth_verdicts.py；run 以目前的清單與判定的副本執行，1395 筆都沿用，內容與原來相同 | 修改 | 補上什麼時候會失敗、更新哪些欄位，以及不處理 `ail_fixups_midfn.jsonl` |

## L58-68 9:39e032eb4534

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `omf_writer.py` 的用途與使用者 | repo tools/ail_extract/omf_writer.py；repo tools/stkdiag/gen_stkdiag.py；repo tools/fd2_diff/make_pro_obj.py；repo tools/wgd/blockcov.py | 修改 | 原寫只有 `bin_to_omf.py` 依賴它 |
| `src_pool.py` 的名單與 `stage()` | repo tools/ail_extract/src_pool.py；repo tools/fd2_build/build_fd2.py；repo tools/snd_kbd_diag/run_sfxdiag.py | 修改 | 原來列出內部的變數與步驟，縮短成用途；符號清單的正本是程式與 `calling_convention.md` |
| `split_to_objs.py` 只供 `per-item` | repo tools/ail_extract/split_to_objs.py；run 把輸出改到暫存資料夾執行，接著 `bin_to_omf.py --mode per-item` 成功 | 修改 | 補上在哪一步執行 |
| `per-item` 每個函式、資料各一個目的檔，有例外 | repo tools/ail_extract/bin_to_omf.py；run 把輸出改到暫存資料夾執行，423 個函式與 272 筆資料各一個，其餘 82 筆併在別的資料裡 | 修改 | 原寫每筆資料都各一個 |
| 修正步驟在 `ghidra_align_nop.md` | repo tools/ail_extract/ghidra_align_nop.md | 改成連結 | 原來步驟寫在這份索引 |
| `per-item` 不保證鎖定範圍；兩種模式的差別 | repo rebuild_info/ail/omf_emit_rules.md | 改成連結 | 原來有一張對照表，內容與正本重複 |

## L72-77 6:e442c1955eb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tau.c` 的內容 | repo tools/ail_extract/tau.c；src src/audio/audio.c:206-206 | 修改 | 原寫情境的編號，縮短成用途 |
| `build_test.bat`、`buildsrc.bat`、`taudio.lnk` | repo tools/ail_extract/build_test.bat；repo tools/ail_extract/run_test.py；repo tools/ail_extract/taudio.lnk | 保留 | |
| 兩個 INI 的 IRQ、DMA 是 −1，表示沒有指定 | repo tools/ail_extract/MDI.INI；repo tools/ail_extract/DIG.INI | 保留 | |
| 實際的值怎麼決定 | repo rebuild_info/ail/public_api_semantics.md | 改成連結 | 原來連到 `build_quirks.md`，完整的說明在這一份 |

## L81-84 4:5ed8b777d988

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `verify_lib.py` 的比對內容、旗標與結束碼 | repo tools/ail_extract/verify_lib.py；run `python tools/ail_extract/verify_lib.py`，結束碼 0，差異 0；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0，80 個呼叫的範圍都相同 | 修改 | 補上旗標與結束碼 |
| `verify_lib.py` 需要的檔案 | repo tools/ail_extract/verify_lib.py | 修改 | 原寫步驟 0～3 的中間檔與 `le_fixups.json`；程式只讀步驟 0、1 的輸出，fixup 直接從 `FD2.LE` 讀 |
| `sound_run.py` 的用途、指令、結束碼與需要的檔案、LLVM | repo tools/ail_extract/sound_run.py；repo tools/wgd/dosrun.py；repo tools/wgd/keyinj.py；run `python tools/ail_extract/sound_run.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，結束碼 0，兩邊的音樂與音效驅動程式都安裝成功，256 個跳躍表項目與其他觀察項目都相同 | 修改 | 補上指令；原來列出的觀察項目是內部細節，寫在程式開頭的說明 |
| 會開視窗，約 8 分鐘 | repo tools/ail_extract/sound_run.py | 修改 | 時間是新增的：每一邊依序執行 90、30、60、60 秒 |

## L88-97 10:cd40e7b5523a

commit：0b0f442aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `test_dump_ail_set.py`：讀步驟 1 的 `ail_inventory.json` | repo tools/ail_extract/test_dump_ail_set.py；run `python tools/ail_extract/test_dump_ail_set.py`，T1～T8 全部 PASS，結束碼 0 | 修改 | 原寫測試的項目與數目，改寫成執行前需要什麼 |
| `test_extract_ail_bytes.py`：讀步驟 2 的三個輸出，與 `FD2.LE` 對照 | repo tools/ail_extract/test_extract_ail_bytes.py；run `python tools/ail_extract/test_extract_ail_bytes.py`，T1～T9 全部 PASS，結束碼 0 | 修改 | 原寫「9 個 byte-identical check」不對，九項中只有三項比對內容；改寫成執行前需要什麼 |
| `test_enumerate_pcrel32_sites.py`：讀步驟 3 的兩個輸出與它的輸入 | repo tools/ail_extract/test_enumerate_pcrel32_sites.py；run `python tools/ail_extract/test_enumerate_pcrel32_sites.py`，T1～T10 全部 PASS，結束碼 0 | 修改 | 原寫測試的項目與數目，改寫成執行前需要什麼 |
| `test_modules.py`：在記憶體中執行 `bin_to_omf.py`，所以需要步驟 5 的輸入 | repo tools/ail_extract/test_modules.py；run `python tools/ail_extract/test_modules.py`，8 項通過 | 修改 | 原寫測試的內容，改寫成執行前需要什麼 |
| `test_omf_writer.py`：自己產生目的檔再讀回，不需要各步驟的檔案 | repo tools/ail_extract/test_omf_writer.py；run `python tools/ail_extract/test_omf_writer.py`，PASS，結束碼 0 | 修改 | 原寫檢查的項目，改寫成執行前需要什麼 |
| `test_verify_lib.py`：需要步驟 5 的輸入與正式建置的兩個檔 | repo tools/ail_extract/test_verify_lib.py；run `python tools/ail_extract/test_verify_lib.py`，24 項通過 | 修改 | 補上執行前需要什麼 |
| `test_drivers.py`：兩支腳本怎麼判定失敗、`carryover_synth_verdicts.py` 失敗時不改原檔，檔案由測試自己寫 | repo tools/ail_extract/test_drivers.py；run `python tools/ail_extract/test_drivers.py`，9 項通過 | 修改 | 新增；這支測試原來不存在 |
| `test_sound_run.py`：不執行 DOSBox-X，不需要各步驟的檔案 | repo tools/ail_extract/test_sound_run.py；run `python tools/ail_extract/test_sound_run.py`，6 項通過 | 修改 | 補上執行前需要什麼 |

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
