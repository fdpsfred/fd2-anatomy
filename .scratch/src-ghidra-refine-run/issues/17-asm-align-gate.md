# 17: 組語逐條比對：正式化與建置整合

Status: resolved
Blocked by: (none)

## What to build

把手寫組語逐條比對做成每次建置都跑的關卡（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md) 第 5 節、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。

## Acceptance criteria

- [x] 以 capstone、依 bytes 判定，沿控制流比對實際執行的指令序列
- [x] 版面差異（合併的 `JMP`、走不到的 bytes）必須與判斷者附 asm 理由的例外紀錄完全吻合，過期紀錄也算失敗
- [x] 正式例外紀錄建立在規劃票 09 指定的位置，以試做的兩份紀錄為起點
- [x] 接進正式建置與 replay 建置，每次建置都跑
- [x] 試做工具既有的測試案例（例外紀錄案例與注入錯誤）在正式版照樣全部如預期；需要的組語版建置以試做的建置腳本從目前的 src/ 重新產生
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments
- 完成：正式版是 `tools/asm_align/asm_align.py`（試做 `proto_asmalign_insncmp_cs.py` 的 `flow` 模式，bytes 規則與走訪逐項相同），測試 `test_asm_align.py` 28 項全過。`build_fd2.build()` 與 `build_replay.build()` 連結成功後呼叫 `asm_align.build_gate()`，關卡失敗即建置失敗；兩支建置一律輸出 map（實測不影響 EXE：FD2.EXE 仍等於 baseline，FD2RP.EXE 加不加 map 逐 byte 相同）。從 `build_fd2.build()` 建置目前 src/ 的 `tools/emu`、`tools/timing`、`tools/wgd/cases.py` 也因此每次跑關卡。
- 判斷者紀錄放在 `tests/asm_align/`：除了規劃票 09 指定的 `flow_exceptions.tsv`，另加函式名單 `functions.tsv`（`asm`／`not_asm`，理由必填）與點名：重建版每個入口不是堆疊探測的遊戲函式都必須在名單上。只看「重建版沒有探測」不足以決定要比對哪些函式：正式建置中 `src/util/dpmi.c` 的 6 個 `fd2_dpmi_*` 刻意整檔關掉探測（原版同樣沒有），逐條比對必然不同；另有 9 個 C 函式的開頭被編譯器合併成 `PUSH imm; JMP <另一函式>+5`，點名會跟著 `JMP` 走到 `CALL __CHK`。
- 正式例外紀錄只有表頭，沒有直接放入試做的兩份紀錄：目前 src/ 沒有預設編譯的組語版（`FD2_ASM_PRIMITIVES` 未定義），那些紀錄放進去會立刻變成過期、讓正式建置失敗。兩份紀錄搬到 `tools/asm_align/testdata/` 當測試資料，在試做組語版建置上照樣驗收，格式由 `tests/asm_align/_index.md` 定義。
- 不跑關卡的建置只有兩種，都以 `gate=False` 明確關掉並寫明理由：涵蓋率版（`tools/wgd/covbuild.py`、`build_replay.py --cov`；實測 `-ep` 讓組語版入口也多一個 `CALL __PRO`，16 個函式全部不同）與 `proto_asmalign_build.py` 建置的 src 複本（其中的組語版不在正式名單上）。
- 順帶修正：試做把 map 的 segment 0（絕對符號 `_fltused_`、`__DOSseg__`）以 Python 負索引放到資料物件上，正式版略過這些符號。
