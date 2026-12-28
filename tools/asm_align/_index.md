# asm_align — 組語逐條比對關卡

手寫組語函式的建置關卡：src/ 中的組語版函式，沿控制流執行的指令序列必須與原版逐條相同；編譯器造成的版面差異必須與判斷者附 asm 理由的例外紀錄完全吻合。`tools/fd2_build/build_fd2.py` 與 `tools/fd2_play/build_replay.py` 連結成功後執行它，關卡不通過就是建置失敗。

哪些函式是組語版、哪些版面差異可以接受，都是判斷者寫在 `tests/asm_align/` 的紀錄（格式見 [`tests/asm_align/_index.md`](../../tests/asm_align/_index.md)），工具只比對與點名。為什麼手寫組語函式要這樣寫，見 [ADR 0001](../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md)。

| 檔案 | 內容 |
| --- | --- |
| `asm_align.py` | 關卡本體與命令列。`build_gate()` 供兩支建置腳本呼叫；`asm_functions()` 列出名單中的 `asm` 列。`Image`（LE 檔載入後的映像）與 `rebuild_side()`（EXE 加 map）也供其他工具使用 |
| `rules.md` | 比對的規則：兩邊的函式範圍與符號怎麼取得、一對指令怎樣算相同、走訪與版面差異、點名 |
| `OrigBodies.java` | 在開著的 Ghidra 裡讀出原版函式本體的每個位址區段，由 `asm_align.py` 執行，唯讀 |
| `test_asm_align.py` | 測試 |
| `testdata/flow_exceptions_asm.tsv` | 測試用的例外紀錄，對應 `proto_asmalign_build.py asm` 的建置 |
| `testdata/flow_exceptions_merge.tsv` | 測試用的例外紀錄，對應 `proto_asmalign_build.py asm --merge-rle` 的建置 |
| `testdata/noreturn_crt.tsv` | 測試用的不會返回名單 |

## 用法

```
python tools/asm_align/asm_align.py --exe EXE --map MAP [--functions F] [--records R] [--noreturn N]
                                    [--tag T] [--ghidra URL] [--program P]
```

- `--functions`、`--records`、`--noreturn` 預設是 `tests/asm_align/` 的 `functions.tsv`、`flow_exceptions.tsv`、`noreturn.tsv`。`--ghidra` 預設 `http://127.0.0.1:8089`，`--program` 是 Ghidra 中原版程式的名稱，預設 `FD2.LE`。
- 報告印在畫面上，同時寫到 `workspace/asm_align/<tag>/gate.txt`；`--tag` 預設 `gate`。建置腳本的 tag 是建置資料夾在 `workspace/` 下的路徑以 `_` 連接：正式建置是 `fd2_build_exe`，replay 建置是 `fd2_play_exe`。
- 結束碼：0 是通過，1 是不通過，2 是輸入無法判定（指定的檔案不存在、紀錄檔不合格式、EXE 不是 LE 檔、map 讀不懂、Ghidra 連不上）。無法判定時不寫報告，原有的 `gate.txt` 是上一次的結果。

## 兩邊

- **原版**是 `fd2_game_files/FD2.LE`；函式名稱、入口、本體與標籤名執行時從開著 `FD2.LE` 的 Ghidra 讀。名單上沒有要走訪的 `asm` 函式時不需要 Ghidra。
- **重建版**是 EXE、它的 wlink map，與 map 旁邊 `obj/` 資料夾中的 `.obj`。連結時要有 `option map` 與 `option statics`，兩支建置腳本都已加上。

兩邊的函式範圍與符號怎麼決定見 [`rules.md`](rules.md#兩邊的資料)。

## 不跑關卡的建置

兩支建置腳本的 `build()` 有 `gate` 參數：`True`（預設）用 `tests/asm_align/` 的三份紀錄；`(函式名單, 例外紀錄)` 或 `(函式名單, 例外紀錄, 不會返回名單)` 用指定的檔，沒給的不會返回名單用預設的；`False` 不跑。`build_fd2.py` 的命令列以 `--no-gate` 關掉。只有下列建置可以關掉：

| 建置 | 為什麼可以不跑 |
| --- | --- |
| 涵蓋率版（`build_replay.py --cov`，一律不跑） | 以 `-DFD2_PORTABLE_C` 編譯可攜 C 版，而且 `-ep` 讓函式入口多一個 `CALL __PRO` |
| 可攜 C 版（`tools/timing/`、`tools/func_io/` 的 `c` 邊） | 以 `-DFD2_PORTABLE_C` 編譯，名單上的函式不是組語版 |
| 區塊涵蓋率版（`tools/wgd/blockcov.py`） | 程式碼在執行中會被改寫；它的 `_TEXT` 改由建置時與同一份 src/ 不插樁的建置比對 |
| `tools/src_ghidra_refine/proto_asmalign_build.py` 建置的 src 複本 | `asm` 版把 `fd2_ani_decoder_chunk_pixels_decode_rle` 搬到獨立的原始檔，版面差異對不上判斷者的紀錄；`c` 版編譯的是可攜 C 版。`test_asm_align.py` 以自己的名單與紀錄對這些建置跑關卡 |
| 從 commit 重建的建置（`tools/shared_cache/` 的主線建置） | 那個 commit 進主線時已經通過 |
| 只供工具或測試取用的建置（`tools/asm_align/`、`tools/code_compare/`、`tools/dosbox_slots/`、`tools/key_timing/` 的測試） | 產物不當成重建版驗收 |

## 關卡失敗時

報告逐筆列出位置，行首是 `ROLLCALL`（點名）、`SEQUENCE`（序列不同）、`UNRECORDED`（沒有記錄的版面差異）或 `STALE`（過期的例外紀錄）；每個函式最多列 8 筆 `SEQUENCE`，其餘只寫筆數。函式那一行寫 `FAIL not a function in Ghidra` 或 `FAIL not a single function …` 時，是 Ghidra 沒有這個名稱的函式，或有好幾個同名。判斷者（讀過該處 asm 的使用者或 agent）決定怎麼處理：

- **序列不同**：src/ 的錯，改 src/。序列不同無法用紀錄放行。
- **沒有記錄的版面差異**：讀 asm 確認執行序列與行為都相同後，在 `tests/asm_align/flow_exceptions.tsv` 新增一列並寫明 asm 理由。agent 可以自行新增，紀錄隨 commit 留存供使用者審查。
- **過期的例外紀錄**：這次建置已經沒有那個差異。確認差異消失的原因後刪掉那一列；位置只是移動時，依新的 `UNRECORDED` 重新核對改寫。
- **點名**：
  - `UNLISTED`：沒有堆疊探測、也不在名單上的遊戲函式。新的組語版加 `asm` 列；不是組語版、但重建版刻意不帶探測的函式加 `not_asm` 列並寫明理由。
  - `COMPILED-C`：列為 `asm` 的函式入口有堆疊探測，代表編譯的是 C 版。
  - `STALE`：列為 `not_asm` 的函式現在有堆疊探測，那一列已過期。
  - `MISSING`：名單上的函式不在 map 裡。
  - `NORETURN-MISSING`：不會返回名單上的函式不在 map 裡，或有函式要走訪時不在原版裡。

## 測試

```
python tools/asm_align/test_asm_align.py
```

需要 DOSBox-X、Watcom 與開著 FD2.LE 的 Ghidra。每次都從目前的 src/ 重新建置，並先清空 `workspace/asm_align/test/`；試做建置寫在 `workspace/src_ghidra_refine/asmalign/`，與 `tools/timing/test_timing.py`、`tools/func_io/test_func_io.py` 共用，一次只有一支使用：開始時若別支或另一份正在跑，會印出 `waiting` 並等到它結束。測試涵蓋的情形寫在檔案開頭的說明與各測試的 docstring。
