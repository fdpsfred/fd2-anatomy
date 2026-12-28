# tools/src_ghidra_refine/ -- 仍被引用的試做腳本

這裡的 `proto_*` 是試做腳本，只留下還被測試、其他工具或文件引用的。正式的組語比對用 [`tools/asm_align/`](../asm_align/_index.md)，涵蓋率統計用表中「正式工具」欄列的工具。

| 誰在引用 | 腳本 | 正式工具 |
|---|---|---|
| `tools/asm_align/`、`tools/timing/`、`tools/func_io/` 的測試用它建置要測的重建版 | `proto_asmalign_build.py` | — |
| [ADR 0001](../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md) 列為 `#pragma aux` 限制的量測腳本；`rebuild_info/build_test/workflow.md` 以 `compile_cases()` 為例 | `proto_asmalign_probe.py`、`proto_asmalign_tailmerge_probe.py`、`proto_asmalign_auxsyntax_probe.py`（用到 `proto_le_flatten.py`） | — |
| `tools/fd2_play/test_golden_cov.py` 拿它的結果來比 | `proto_cov_map.py` | `tools/fd2_play/golden_cov.py` |

各腳本的旗標、案例與輸出檔寫在檔案開頭的說明。下表的輸出路徑都在 `workspace/src_ghidra_refine/` 之下。

| 檔案 | 用途 |
|---|---|
| `proto_asmalign_build.py` | 把 src/ 複製一份再建置，src/ 不動。`asm` 是組語版，並把 `fd2_ani_decoder_chunk_pixels_decode_rle` 的組語版移到獨立的原始檔，避開編譯器的尾段合併；加 `--merge-rle` 就不移，保留合併。`c` 是可攜 C 版（`-DFD2_PORTABLE_C`）。不跑組語逐條比對關卡。輸出在 `asmalign/build_<變體>/out/`，`<變體>` 是 `asm`、`asm_merge`、`c`；加 `--replay-flags`（改用 replay 建置的旗標）時再接 `_replay`。輸出資料夾一次只給一個行程使用：要讀輸出的程式從建置前到讀完為止都以 `hold()` 占用它，其他行程會等待 |
| `test_proto_asmalign_build.py` | 測試輸出資料夾的占用與等待；不建置，不需要 DOSBox-X 與 Ghidra |
| `proto_asmalign_probe.py` | 編譯器實測：`memset`／`memcpy` 的展開、整個本體寫成 `#pragma aux` 的結果、aux 內引用全域的寫法、單一 aux 區段的 byte 上限。輸出在 `asmalign/` |
| `proto_asmalign_tailmerge_probe.py` | 編譯器實測：同一原始檔的兩個 aux 函式結尾相同時，編譯器在什麼條件下把後一個的結尾換成跳進前一個的 `JMP`。`compile_cases()` 是在 DOSBox-X 內編譯並反組譯一批案例的共用函式。輸出在 `asmalign/tailmerge/` |
| `proto_asmalign_auxsyntax_probe.py` | 編譯器實測：aux 區段裡註解能放在哪裡、區段帶有全域 fixup 時的長度上限。輸出在 `asmalign/auxsyntax/` |
| `proto_le_flatten.py` | 把 LE 執行檔攤平成載入後的映像（套用全部內部 fixup），並列出各物件的基底與大小。輸出位置由參數指定 |
| `proto_cov_map.py` | 把涵蓋率版 replay 的 `COV.BIN` 對回進入過的遊戲函式，可以合併多次執行。只印在畫面上，用的是目前 `workspace/fd2_play/exe/out/` 的 map |
