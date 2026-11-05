# 27: 手寫組語建置巨集改成 FD2_PORTABLE_C

Status: ready-for-agent
Blocked by: 11, 16, 18, 19, 20

## What to build

廢除 `FD2_ASM_PRIMITIVES`、改用「預設組語、加 `FD2_PORTABLE_C` 才選 C 版」（ADR 0001、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md) 第 3 節）。

前置票：[11：整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選](11-wgd-battle-macros-and-case-selection.md)、[16：逐次呼叫計數與計時快照](16-per-call-instruction-count.md)、[18：組語逐條比對：已知限制之一（本體版面與符號）](18-asm-align-limits-layout.md)、[19：組語逐條比對：已知限制之二（控制流）](19-asm-align-limits-flow.md)、[20：手寫組語 C 版的輸入輸出差分](20-portable-c-io-differential.md)

## Acceptance criteria

- [ ] src/、正式建置與 replay 建置改用新巨集，兩支建置腳本同開同關，註解與連結設定文件同步
- [ ] 現有三個 aux 函式因此成為預設編譯；FD2.EXE 內容改變，依「改到 code 或 data」的關卡全部通過（組語逐條比對、既有回歸測試、受影響函式的差分、計數），最後更新 baseline
- [ ] C 版也能建置，並以輸入輸出差分確認與原版行為一致
- [ ] playthrough golden 依關卡表的規則處理（差分通過後才重新凍結，與改動同一個 commit）

依據：[spec](../spec.md)。

## Comments

- 第 16 張交接：`tools/timing/timing.py` 的 `asm` 邊目前呼叫試做的 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 並讀它在 `workspace/src_ghidra_refine/asmalign/build_asm/out/` 的輸出。新巨集讓正式建置預設成為組語版後，要把 `asm` 邊改成正式建置（或以 `rebuild` 邊取代），同步 `tools/timing/_index.md` 與 `test_timing.py`，並以 `tests/timing/` 的四份規格重跑計數關卡。
- 第 17 張交接：三個 aux 函式成為預設編譯後，建置的點名會把它們列為 `UNLISTED`；要在 `tests/asm_align/functions.tsv` 加 `asm` 列（理由寫 src/ 位置），走訪結果若有版面差異，依關卡報告的 `UNRECORDED` 行讀 asm 後寫進 `tests/asm_align/flow_exceptions.tsv`。試做組語版上，`fd2_apply_palette_remap_run` 與 `fd2_save_compute_checksum` 都沒有版面差異。
- 第 20 張交接：C 版的輸入輸出差分是 `tools/func_io/`，驗收規格在 `tests/func_io/`。`tools/timing/timing.py` 新增的 `c` 邊目前呼叫 `proto_asmalign_build.py c`；新巨集進 src/ 後，`c` 邊要改成正式建置加 `-DFD2_PORTABLE_C`（`asm` 邊改成正式建置），同步 `tools/timing/_index.md`、`tools/func_io/_index.md` 與 `test_func_io.py`，再以 `func_io.py run` 跑四份規格。現在的 src/ 建置在 `save_compute_checksum` 31 案都只差在 EBX（`test_func_io.py` 的 `test_current_src_keeps_ebx` 檢查這件事）；`modify [eax ebx ecx edx]` 宣告放進 `protos.h` 後這個差異應消失，屆時把該測試改成要求全部相同。
- 第 25 張交接：`rebuild_info/equivalence/rules.md`「手寫組語函式」一節最後有一段「src/ 目前還沒有依這個規則改寫」的現況描述（三個函式在 `FD2_ASM_PRIMITIVES` 下有 aux 分支、預設編譯可攜 C）。換成新巨集後要改寫這段：這三個函式預設是組語版、加 `FD2_PORTABLE_C` 才是 C 版，其餘手寫組語函式仍待逐函式改寫。關卡表（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）的計數寫的是 `--sides orig,rebuild`、C 版差分寫的是 `--sides orig,c`；`asm`／`c` 兩邊改成正式建置後，確認這兩行指令照樣能跑，不行就同步改關卡表。
