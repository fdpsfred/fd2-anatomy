# 87: 改用 WPP386（二）：建置工具支援個別檔案的編譯器，map 讀法接受 static 符號的 C++ 寫法

Status: resolved
Blocked by: 86

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 3 項與第 5 項第 2 步的前兩點。這張票做完時表的內容仍然全部是 WCC386，`FD2.EXE` 不變。

1. `tools/fd2_build/build_fd2.py`：新增「個別檔案用哪一支編譯器」的表與 `file_cc()`，與 `FILE_CF`／`file_cf()` 並列；兩支編譯器的旗標分別經 `WCC386`、`WPP386` 兩個環境變數傳入，兩組旗標可以不同（之後遊戲檔不帶 `-ms`）。
2. 跟著用它的工具：`tools/fd2_play/build_replay.py`、`tests/genbuild.py`（重產 `tests/build.bat`、`tests/dosbox.conf`）、`tools/code_emit/build_test.py` 的檢查、`tools/compiler_id/compile.py`。`rg -i wcc386 tools tests` 列出的其餘工具逐一判定是否仍在使用、要不要跟著改，結果寫在本票 Comments。
3. 讀 wlink map 的讀法（`asm_align`、`code_compare`、`wgd`、`emu`、`timing`、`func_io`、`shared_cache` 等，先盤點是否共用同一份讀法）接受 static 符號的 C++ 寫法（例如 `0002:0000769cs char unsigned near * near g_ani_cursor`、`…s char unsigned const near cutscene_event_script_data[]`），取出識別字。
4. 新增建置後檢查：map 中 C++ 寫法的符號只能是 static 符號；公開符號出現 C++ 寫法就是建置失敗（漏了 header 宣告）。

## Acceptance criteria

- [x] `hash_check.py` 通過（`FD2.EXE` 不變），`tests/build.bat` 重產後單元測試建置通過
- [x] 把表暫時改成「遊戲檔 WPP386、不帶 `-ms`」在暫存區建置：正式建置、replay 建置、單元測試建置都以 0 警告完成，組語逐條比對關卡通過（不 commit 這個設定）
- [x] map 讀法與新檢查各有測試（含真實的 WPP386 map 行）；各工具自己的測試通過
- [x] `_index.md` 與知識庫同步

## Comments

- 完成。各項的結果：
  - **個別檔案的編譯器**（`tools/fd2_build/build_fd2.py`）：`CC_CF`（兩支編譯器各自的旗標，經同名的環境變數 `WCC386`、`WPP386` 傳入）、`DEFAULT_CC`、`FILE_CC` 與 `file_cc()`，另有共用的 `cc_cf()`、`cc_env_lines()`、`compile_line()`。現在 `DEFAULT_CC` 是 WCC386、`FILE_CC` 只列 `ail/dllload.c`（WCC386）、兩組旗標相同。不在 src/ 底下的檔（單元測試、replay 的 harness）用 `DEFAULT_CC`。
  - **跟著用它的工具**：`tools/fd2_play/build_replay.py`（旗標改成正式建置的 `CC_CF` 加 `REPLAY_CF`，`build()` 多了 `extra_cf`）、`tests/genbuild.py`（`build.bat` 每一行用該檔的編譯器；`dosbox.conf` 每支編譯器一行 `set <編譯器>=@PRODUCTION_CF@ …` 也由它產生）、`tools/code_emit/build_test.py`（每一行的標記換成該編譯器的旗標；`build_bat_problems()` 檢查每一行的編譯器與個別旗標）、`tools/compiler_id/compile.py`（環境變數照 `CC_CF`；新增 `compile.py build`，tag `BAS`，每個檔用建置給它的編譯器）、`wppcheck.py`（不編譯的檔取自 `FILE_CC`、旗標取自 WPP386 那一組）、`dllload.py`（預設編譯器取 `file_cc()`）、`tools/ail_extract/src_pool.py` 的 `stage()`（獨立測試程式編譯 `dllload.c`、`crt.c` 的命令列）、`tools/src_ghidra_refine/proto_asmalign_build.py`（`asm_align`、`timing`、`func_io` 的測試還在呼叫它；原本直接改寫模組變數 `CF`，改成傳 `extra_cf`）。
  - **`rg -i wcc386 tools tests` 的其餘項目**（逐一看過，都不必跟著改）：
    - `tools/compiler_id/` 的 `cid.py`、`asmdecl.py`、`datalay.py`、`micro.py`、`memmodel.py`、`signatures.py`、`strings_scan.py`、`survey.py`、`data/*.tsv` 與測試：比較兩支編譯器的實驗，編譯器本身是實驗的變數，不該跟著表走。
    - `tools/ail_extract/build_test.bat`、`run_test.py`、`test_audio.c` 與 `tools/snd_kbd_diag/run_sfxdiag.py`：獨立的 C 測試程式（`tau.c`、`sfxdiag.c`）以自己的旗標編譯，不是建置的一部分；它們一起編譯的 `dllload.c`、`crt.c` 已經由 `src_pool.stage()` 跟著表走。
    - `tools/header_split/assert_probe.py`、`tools/src_ghidra_refine/` 的 `proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_asmalign_auxsyntax_probe.py`、`proto_watcom_probe.py`、`proto_build_cov.py`：探測 WCC386 行為的一次性試做腳本，日常流程不呼叫（`tools/dosbox_slots/exempt.tsv` 已列）。
    - `tools/fd2_build/analyze_undefined.py`、`tools/fd2_diff/make_pro_obj.py`、`tools/ail_extract/bin_to_omf.py`、`tests/play/replay.c`、`tools/asm_align/testdata/flow_exceptions_merge.tsv`、`tools/src_refine/data/baseline_hash.txt`、`tools/dosbox_slots/` 的 `_index.md` 與 `exempt.tsv`、各 `_index.md`：只在註解或說明文字中提到 wcc386，沒有呼叫；把 WCC386 寫成「建置的編譯器」的文字由第 96 張在換編譯器之後一起改。
  - **map 讀法**：盤點結果是各工具各有一份讀法，沒有共用。新增共用的 `tools/fd2_build/wlink_map.py`（放在這裡是因為建置自己要用，而 `tools/shared_cache/` 重建 commit 時匯出的是這個資料夾），C++ 寫法取出識別字，讀不懂的位址行是錯誤。會讀 static 的五處改用它：`tools/asm_align/asm_align.py`、`tools/code_compare/code_compare.py`（`tools/wgd/blockcov.py`、`tools/fd2_play/golden_cov.py`、`tools/code_emit/unit_scope.py`、`tools/rewrite_run/merge_queue.py` 經它讀 map）、`tools/func_io/func_io.py`、`tools/data_design/apply.py`、`tools/header_split/hsplit.py`。只讀公開符號的 `tools/emu/symbols.py`（`timing`、`func_io`、`emu` 經它）與 `tools/wgd/snapshot.py` 沒有改：它們的樣式不認 `s` 旗標，static 行不論哪一種寫法都略過，而公開符號依新的建置檢查一定是 C 的寫法。`tools/shared_cache/` 只複製 map，不讀。`tools/src_ghidra_refine/` 中讀 map 的試做腳本（`proto_asmalign_insncmp_cs.py`、`proto_cov_map.py`、`proto_wgd_sym.py` 等）已由正式工具取代，沒有改。
  - **建置後檢查**：正式建置與 replay 建置在連結後檢查 map（`build_fd2.report_cxx_public()`），公開符號是 C++ 寫法就是建置失敗。
- 做的過程中發現並當場修掉的問題：
  - replay 建置以 WPP386 編譯時，新的檢查報出 `fd2_play_capture`、`fd2_play_heartbeat` 是 C++ 名稱：`tests/play/playharn.h` 的宣告沒有包在 `extern "C"` 內。已加上 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END`。
  - replay 的涵蓋率版以 WPP386 連結失敗（`fd2cov_bitmap` 未定義）：`tests/play/replay.c` 自己寫的 `extern` 宣告在 `extern "C"` 之外，引用的是 C++ 名稱，而 `tools/fd2_diff/make_pro_obj.py` 產生的目的檔定義的是 C 名稱。已把那一行宣告包起來。
  - 連結器的警告寫成 `Warning(編號): …`，而兩支建置腳本只把含 `Warning!`（編譯器的寫法）的行算成警告，所以連結器的警告不會讓建置失敗。`build_fd2.parse_warnings()` 改成兩種都算，`build_replay.py` 改用它。單元測試建置（`build_test.py`）維持只算編譯器的警告：`tests/testglob.c` 刻意以替身取代 src/ 的定義，連結器會報 80 筆 `Warning(1027) … redefinition … ignored`。
  - `tools/func_io/test_func_io.py` 有兩個測試在這張票之前就不通過（受測的重建版與 baseline 逐 byte 相同）：第 81 張讓原型以 `modify` 列出 `EBX` 的函式在 C 版不再保存它，比對規則只在 `c` 邊略過這些暫存器，而正式建置中沒有組語版的函式（例如 `fd2_tile_blit_24x24_passthrough`）在 `rebuild` 邊也是由 C 編譯的。規則補成「由 C 編譯的函式都不比」：`c` 邊的每個函式，加上 `rebuild` 邊中不在 `tests/asm_align/functions.tsv` `asm` 列的函式（`func_io.c_compiled_skip()`，附測試）。
  - `tools/code_compare/test_code_compare.py` 有兩個測試在這張票之前就不通過（都是測試的寫法沒跟上先前的改動，受測的是 HEAD 的建置）：
    - `test_same_static_name_in_two_modules`：第 84 張新增 `ail/dllload.c` 之後，測試挑到的兩個模組（`ail/dllload.c`、`anim/anicine.c`）在連結中相鄰，兩個同名 static 在資料段緊接著；一筆引用的名稱包含「所指的符號」與「下一個符號」，所以第一個讀取函式的引用名稱裡也出現另一個 static。測試改成只看 fixup 所指的符號。
    - `test_coverage_game_functions_only_fill`：第 86 張把 `crt_equivalent_matherr_default_return_zero` 搬到 thunk 之前以後，thunk 的 `jmp` 後面那三個走不到的 byte（`xor eax,eax; ret`，C 本體的 `return 0`，`src/crt/crt.c` 的註解已說明）不再與 `return_zero` 的本體重疊，成為 `crt/crt.c` 模組中一段沒有被走到的 byte。測試改成明確接受這一段（位置、內容與前面是 `jmp` 都核對）。要讓這三個 byte 消失得改 `FD2.EXE`，不在本票範圍；已記在[第 89 張](89-wpp386-switch-compiler.md) Comments，換編譯器時一併處理。
  - `tools/shared_cache/test_shared_cache.py` 的 `test_3_whole_game_differential_case` 在這張票之前就不通過：測試用全新的暫存快取，主工作目錄那一次一定是產生原版結果（`produced`）、worktree 那一次取自快取（`cached`），測試卻要求兩筆摘要完全相同。改成明確核對這兩個值，其餘欄位相同。
- 連帶的小改變：replay 建置的旗標改由正式建置的旗標加 `REPLAY_CF` 組成，`-DFD2_REPLAY -i=G:` 因此排到 `-i=F:ilv3` 之後（include 搜尋順序中 `tests/play` 在 `libs/ailv3` 之後；兩個資料夾沒有同名的 header）。
- 驗收的實跑結果：
  - 現行設定（全部 WCC386）：正式建置 0 警告、0 個 C++ 名稱的公開符號、組語逐條比對 7 個函式 PASS，`hash_check.py` 通過（`FD2.EXE` 不變）。`tests/build.bat` 重產後內容不變，`tests/dosbox.conf` 多一行 `set WPP386=…`；`build_test.py`：`gate_pass` true、30 個測試通過、0 警告。`build_replay.py`：0 警告、0 未定義、關卡 PASS。
  - 暫存區的試建置（`workspace/wpp386_87/repo/`，把表改成 `DEFAULT_CC = WPP386`、WPP386 的旗標不帶 `-ms`，`ail/dllload.c` 維持 WCC386 加 `-4s`；這個設定沒有 commit）：正式建置 `FD2.EXE` 340453 byte、0 警告、0 未定義、0 個 C++ 名稱的公開符號、關卡 7 個 PASS；replay 建置 0 警告、關卡 PASS，涵蓋率版 0 警告、0 未定義；單元測試建置 `gate_pass` true、30 個測試通過、0 警告。map 中 C++ 寫法的符號只有 static：正式建置 2 個（`g_ani_cursor`、`cutscene_event_script_data`），replay 建置另有 harness 的 static 變數與函式。
  - 各工具的測試：`test_wlink_map.py` 11 個、`test_build_fd2.py` 16 個、`test_asm_align.py` 54 個、`test_code_compare.py` 23 個、`test_func_io.py` 23 個、`test_compiler_id.py` 49 個、`test_timing.py` 26 個、`test_golden_cov.py` 19 個、`test_unit_scope.py` 6 個、`test_emu.py` 18 個、`test_blockcov.py` 25 個、`test_data_design.py` 的 `ApplyMaps` 6 個全部通過；`test_shared_cache.py` 要求工作目錄沒有未 commit 的修改，在 commit 之後跑，45 個全部通過（其中匯出這個 commit 重建的結果與直接建置相同）。
- 沒有留下待辦項目；交給第 89 張的兩件事已寫在它的 Comments。
