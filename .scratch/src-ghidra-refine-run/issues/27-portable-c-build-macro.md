# 27: 手寫組語建置巨集改成 FD2_PORTABLE_C

Status: resolved
Blocked by: 11, 16, 18, 19, 20

## What to build

廢除 `FD2_ASM_PRIMITIVES`、改用「預設組語、加 `FD2_PORTABLE_C` 才選 C 版」（ADR 0001、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md) 第 3 節）。

前置票：[11：整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選](11-wgd-battle-macros-and-case-selection.md)、[16：逐次呼叫計數與計時快照](16-per-call-instruction-count.md)、[18：組語逐條比對：已知限制之一（本體版面與符號）](18-asm-align-limits-layout.md)、[19：組語逐條比對：已知限制之二（控制流）](19-asm-align-limits-flow.md)、[20：手寫組語 C 版的輸入輸出差分](20-portable-c-io-differential.md)

## Acceptance criteria

- [x] src/、正式建置與 replay 建置改用新巨集，兩支建置腳本同開同關，註解與連結設定文件同步
- [x] 現有三個 aux 函式因此成為預設編譯；FD2.EXE 內容改變，依「改到 code 或 data」的關卡全部通過（組語逐條比對、既有回歸測試、受影響函式的差分、計數），最後更新 baseline
- [x] C 版也能建置，並以輸入輸出差分確認與原版行為一致
- [x] playthrough golden 依關卡表的規則處理（差分通過後才重新凍結，與改動同一個 commit）

依據：[spec](../spec.md)。

## Comments

- 第 16 張交接：`tools/timing/timing.py` 的 `asm` 邊目前呼叫試做的 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 並讀它在 `workspace/src_ghidra_refine/asmalign/build_asm/out/` 的輸出。新巨集讓正式建置預設成為組語版後，要把 `asm` 邊改成正式建置（或以 `rebuild` 邊取代），同步 `tools/timing/_index.md` 與 `test_timing.py`，並以 `tests/timing/` 的四份規格重跑計數關卡。
- 第 17 張交接：三個 aux 函式成為預設編譯後，建置的點名會把它們列為 `UNLISTED`；要在 `tests/asm_align/functions.tsv` 加 `asm` 列（理由寫 src/ 位置），走訪結果若有版面差異，依關卡報告的 `UNRECORDED` 行讀 asm 後寫進 `tests/asm_align/flow_exceptions.tsv`。試做組語版上，`fd2_apply_palette_remap_run` 與 `fd2_save_compute_checksum` 都沒有版面差異。
- 第 20 張交接：C 版的輸入輸出差分是 `tools/func_io/`，驗收規格在 `tests/func_io/`。`tools/timing/timing.py` 新增的 `c` 邊目前呼叫 `proto_asmalign_build.py c`；新巨集進 src/ 後，`c` 邊要改成正式建置加 `-DFD2_PORTABLE_C`（`asm` 邊改成正式建置），同步 `tools/timing/_index.md`、`tools/func_io/_index.md` 與 `test_func_io.py`，再以 `func_io.py run` 跑四份規格。現在的 src/ 建置在 `save_compute_checksum` 31 案都只差在 EBX（`test_func_io.py` 的 `test_current_src_keeps_ebx` 檢查這件事）；`modify [eax ebx ecx edx]` 宣告放進 `protos.h` 後這個差異應消失，屆時把該測試改成要求全部相同。
- 第 25 張交接：`rebuild_info/equivalence/rules.md`「手寫組語函式」一節最後有一段「src/ 目前還沒有依這個規則改寫」的現況描述（三個函式在 `FD2_ASM_PRIMITIVES` 下有 aux 分支、預設編譯可攜 C）。換成新巨集後要改寫這段：這三個函式預設是組語版、加 `FD2_PORTABLE_C` 才是 C 版，其餘手寫組語函式仍待逐函式改寫。關卡表（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）的計數寫的是 `--sides orig,rebuild`、C 版差分寫的是 `--sides orig,c`；`asm`／`c` 兩邊改成正式建置後，確認這兩行指令照樣能跑，不行就同步改關卡表。
- 第 27 張完成：`FD2_ASM_PRIMITIVES` 刪除。`fd2_apply_palette_remap_run`（`src/gfx/palette.c`）、`fd2_save_compute_checksum` 與 `fd2_save_crypt_buffer`（`src/save/save.c`）改成 `#ifdef FD2_PORTABLE_C`（可攜 C）／`#else`（整個本體的 `#pragma aux`，以 `#pragma off (check_stack)` 包住）兩份實作、共用一份標頭；組語本體依原版 asm（0x4DB9C、0x4DBB9、0x4DBD8）逐條轉寫，加解密是新寫的（試做沒有這個函式）。`protos.h` 加上 `#pragma aux fd2_save_compute_checksum modify [eax ebx ecx edx]`。兩支建置腳本的註解、`rebuild_info/link/wlink_settings.md`、`rebuild_info/equivalence/rules.md`「手寫組語函式」最後一段、`rebuild_info/verification.md`（不跑關卡的建置加上 C 版建置）同步；Ghidra 三個 plate 的「Rebuild:」一句改寫，加解密 plate 的寫入順序（先對明文算校驗、再加密）一併更正，快照已重新匯出。
  - `tests/asm_align/functions.tsv` 加三列 `asm`；三個函式走訪都沒有版面差異，`flow_exceptions.tsv` 不需要紀錄。
  - `tools/timing/` 的邊改成 `orig`、`rebuild`（正式建置）、`c`（同一份 src/ 加 `-DFD2_PORTABLE_C`，`build_fd2.build(..., gate=False)`）、`名稱=EXE,MAP`；原本的 `asm` 邊刪除，需要其餘試做函式組語版的測試自己建置 `proto_asmalign_build.py asm` 並以 `asm=EXE,MAP` 傳入。`proto_asmalign_build.py` 不再包裝 src/ 已有組語版的函式、不再改 `protos.h`，新增 `asm_funcs()`；`test_asm_align.py`、`test_timing.py`、`test_func_io.py` 與 `proto_asmalign_insncmp_cs.py` 依此調整（`test_current_src_keeps_ebx` 改成要求重建版全部相同）。
  - 加解密沒有規格，新增 `tests/timing/save_crypt_buffer.md` 與 `tests/func_io/save_crypt_buffer.md`：真實存檔是磁碟上的加密形式，每案對同一緩衝區連續呼叫兩次（讀檔的解密，再加密解出的明文，與存檔流程相同）。
  - 關卡（改到 code）：正式建置與 replay 建置的組語逐條比對 PASS；`rollcall.py` failures 0；`build_test.py` 29 passed 0 failed；`run_all.py` 5/5 PASS，golden 不變、不必重新凍結；受影響函式是三個函式本體加上程式碼因 EBX 改寫集合而改變的三個存檔校驗呼叫端（`fd2_title_attract_and_main_menu`、`fd2_field_menu_status_save_load_quit_dispatch`、`fd2_save_current_state_to_slot`，見下面 baseline 一項），`cases.py select <這六個函式> --run` 選出 ch01_macro_2、ch04_town_menu、ch28_town，判定的檢查點 42/42、19/20（1 個只在一邊穩定、不判定）、3/3 全部一致，沒有未被進入的函式；三個呼叫端不是手寫組語函式，時序與 C 版差分不適用；`timing.py snap` 60 張快照通過，`timing.py count --sides orig,rebuild` 存檔校驗 30、加解密 60、換色 300 個指紋全部相等；`func_io.py snap --sides orig,c --chapters 2` 後 `func_io.py run --sides orig,c` 三份規格 31／31／10 案全部相同（存檔校驗的 EBX 也相同）。三個函式還沒有函式層級判斷與靜態 review 紀錄（`records/` 中目前沒有任何函式的這兩種紀錄），所以第 2 項的 review 紀錄與第 4 項的第 2 層（只對判斷為計算類函式者）這次沒有對象；函式層級判斷在第 28 張寫，依判斷補做的 review 與第 2 層由第 36 張逐函式處理。
  - `proto_asmalign_probe.py` 的 `pal_asm`／`save_asm` 改成以預設旗標編譯（即組語版），另加 `-DFD2_PORTABLE_C` 的 `pal_c`／`save_c`，四個案例實跑可編譯；判斷者名單 `asm` 列的讀法收成 `asm_align.asm_functions()`，試做建置的輸出位置與邊字串收成 `proto_asmalign_build.out_dir()`／`side_text()`（code review 的修正）。
  - 工具測試：`test_asm_align.py` 53 項、`test_timing.py` 22 項、`test_func_io.py` 20 項全部通過。
  - baseline：與前一版建置比對 map 與 capstone 反組譯，改變的程式碼只有三個函式本體與三個存檔校驗呼叫端的暫存器配置，其餘函式只是位址移動；`baseline_hash.txt` 與 `baseline_eq.json` 已更新。
