# 109: 兩個讀取 EFLAGS 的函式移進 AIL 程式庫

Status: ready-for-agent
Blocked by: 106

## What to build

`crt_equivalent_get_eflags_thunk`（0x37F86，5 byte 的 `JMP`）與它跳到的 `crt_equivalent_get_eflags`（0x3ED58，`PUSHFD; POP EAX; CLI; RET`）在原版夾在 AIL 函式之間，分別落在 `AIL_internal_init_globals_once` 與 `AIL_internal_register_state_globals` 鎖定的範圍內；呼叫者是 AIL 的中斷處理。重建版由 `src/crt/crt.c` 定義（第 84 張），連結在遊戲的程式碼中，不在任何鎖定範圍內。這是[第 107 張](107-ail-data-in-code-segment.md)之後只剩的函式鎖定差異。

使用者決定（2026-12-28）：移進 `ailv3.lib`，取代第 84 張對這兩個函式的決定。

## Acceptance criteria

- [ ] 先確認這兩個函式屬於哪個原廠模組（AIL 的組語、編譯器產生，或 CRT）與依據；判斷不出來就照實寫。名稱與歸類不符時，Ghidra、`src/` 的引用、`rebuild_info/crt/`、`rebuild_info/ail/` 一起改
- [ ] 兩個函式由 `tools/ail_extract` 的流程從原版抽出、照原版順序放在程式庫中，`src/crt/crt.c` 不再定義它們；`src_pool.py` 與獨立測試程式配合更新。遊戲沒有其他呼叫者，或列出並處理
- [ ] `verify_lib.py` 對新程式庫與連結後的 `FD2.EXE` 都是 0 差異，兩個函式的 byte、順序與參照也在比對範圍內
- [ ] `VMM_lock_range`／`VMM_lock` 的全部呼叫重新對照，鎖定的函式與原版一致；`rebuild_info/ail/inventory.md` 的那一則差異已刪除
- [ ] `run_test.py` 與 `sound_run.py` 通過，中斷中執行到移入的函式
- [ ] 依 `rebuild_info/verification.md` 過完適用的全部關卡，包括完整案例集的整局差分；更新 baseline，記下新舊雜湊；例外紀錄逐則重查
- [ ] 提到「由 src/ 定義」的文件、紀錄與工具說明都已更新

依據：[spec](../spec.md)。

## Comments
