# 25: 驗證關卡表與等價規則改寫

Status: resolved
Blocked by: 11, 13, 14, 16, 18, 19, 20

## What to build

把正式工具寫進驗證規則，讓之後每次改動都照正式關卡走（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 7 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

前置票：[11：整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選](11-wgd-battle-macros-and-case-selection.md)、[13：整局差分：CH01 新遊戲路徑](13-wgd-ch01-new-game.md)、[14：整局差分：城鎮選單巨集與陣亡衍生存檔](14-wgd-town-menu-macro.md)、[16：逐次呼叫計數與計時快照](16-per-call-instruction-count.md)、[18：組語逐條比對：已知限制之一（本體版面與符號）](18-asm-align-limits-layout.md)、[19：組語逐條比對：已知限制之二（控制流）](19-asm-align-limits-flow.md)、[20：手寫組語 C 版的輸入輸出差分](20-portable-c-io-differential.md)

## Acceptance criteria

- [x] 驗證文件的「改動 src/ 後的驗證關卡」改寫成三級（只改註解／只改名稱／改到 code 或 data），每級列出要跑的工具與指令
- [x] 等價規則中「時序敏感熱迴圈以 wdis 比對指令數」改成逐次呼叫計數方法；「手寫組語函數」一節依 ADR 0001 改寫
- [x] 關卡表寫明：重建版自己的 playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [x] 文件中的每個指令都實際跑過
- [x] 相關 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments
- 第 14 張交接：城鎮選單巨集（`tools/wgd/townmenu.py`）與陣亡衍生存檔（`tools/wgd/deadsave.py`）已完成，案例表的存檔欄現在也可以寫 `存檔#dead=欄位:隊員,…`（`tools/wgd/schedules.md`「城鎮選單巨集案例」）。
- 第 16 張交接：逐次呼叫計數與計時快照的正式工具是 `tools/timing/`（快照狀態檢查、計數方法、REP 計數語意、畫格迴圈證據都在 `tools/timing/_index.md`），等價規則改寫時以它為準。
- 第 17 張交接：組語逐條比對關卡已內建在建置中（`python tools/fd2_build/build_fd2.py`、`python tools/fd2_play/build_replay.py`），單獨執行是 `python tools/asm_align/asm_align.py --exe EXE --map MAP`；判斷者紀錄與格式見 `tests/asm_align/_index.md`。`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」已加一段說明，改寫成三級時以 `tools/asm_align/_index.md` 為準。
- 第 20 張交接：手寫組語 C 版的輸入輸出差分是 `tools/func_io/`（案例產生、記錄的欄位、比對規則與輸入檢查都在 `tools/func_io/_index.md`），改寫「手寫組語函數」一節與關卡表時以它為準。
- 第 25 張完成：`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」改寫成三級，第三級依序是組語逐條比對、靜態 review 對照紀錄與點名、既有回歸測試（golden 只在差分通過後重新凍結、與修正同一個 commit）、第 2／3 層、時序計數與 C 版差分、更新 baseline，另附「發現差異時」的處理；`rebuild_info/equivalence/rules.md`「時序敏感函式」改成逐次呼叫計數，「手寫組語函式」一節依 ADR 0001 改寫並寫明 src/ 現況；`playtest_bugs.md` 的引用、`tests/timing/`、`tests/func_io/` 與 `rebuild_info/_index.md` 同步。時序敏感一般 C 函式的計數規格放 `tests/timing/`。
  - 文件中的指令都實跑過（2026-11-06）：建置、`hash_check.py` PASS、`eqcheck.py` PASS[STRICT]、`asm_align.py` PASS、`rollcall.py` failures 0、`build_test.py` 29 passed、`build_replay.py`、`run_all.py` 5/5、`compare.py --scenario boot --bless` 與 `eqcheck.py --gen`（FD2.EXE 與 golden 都沒變，git 無差異）、`cases.py select fd2_calc_magic_damage fd2_save_compute_checksum --run`（選出 ch01_macro_2，40/42 一致、2 個只在一邊穩定）、`emu.py snap` 與 `emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md`（`records/emulation/` 還沒有規格，以同格式的驗收規格代跑；48384 次、0 不一致）、`timing.py snap`、`timing.py loops fd2_blit_scaled_chapter_pose`、`func_io.py snap/run save_compute_checksum --sides orig,c`（31/31 相同）。`timing.py count tests/timing/save_compute_checksum.md --sides orig,rebuild` 回報 30 筆不一致、結束碼 1：目前 src/ 的手寫組語函式仍是可攜 C，這是預期結果，由第 27、36 張改寫後才會通過。
  - 只在里程碑跑的 `cases.py run --all`／`--all --cov`（約 9 小時）文件只當指引引用，沒有在這張重跑；由第 34 張執行。
  - code review 後補：ADR 0001 對 C 版驗證方式的用詞改成「真實輸入的函式輸入輸出差分」，與規劃票 09 第 5 節和 `tools/func_io/` 一致。
  - 交接寫進第 27、36 張。
