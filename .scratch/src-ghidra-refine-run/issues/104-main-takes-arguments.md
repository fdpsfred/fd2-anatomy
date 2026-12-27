# 104: `main` 的宣告改成帶命令列參數

Status: resolved
Blocked by: 43

## What to build

原版連結了 `__Init_Argv`（0x46114）。main 有參數時 Watcom 才會引用 `_argc` 而把它帶進來，所以原版的 main 有參數（個數與型別無法證明）；`src/life/main.c` 現在宣告 `void main(void)`，重建版沒有連結它，開機後的堆積排列因此與原版不同。依據見 `rebuild_info/records/runtime/P1-132.md` 與[第 47 張](47-kb-rebuild-tools-tests.md) Comments 的「第 42 張交接」。

使用者決定（2026-12-26）：改成 `void main(int argc, char **argv)`。

## Acceptance criteria

- [x] `src/life/main.c` 的宣告已改，重建版連入 `__Init_Argv`；宣告旁的註解寫明參數個數與型別是推論及其依據
- [x] 程式碼位址會整體後移：依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」過完適用的全部關卡，包括完整案例集的整局差分；通過後更新 baseline，並記下新舊雜湊
- [x] 以堆積或堆疊殘值、記憶體排列解釋的每一則例外紀錄（`rebuild_info/records/exceptions/`）逐則重查：仍成立的保留並更新數值，不再成立的刪除，對應的比對設定一併更新
- [x] 走出地圖的案例（同一份存檔與按鍵）在預設環境下與原版停在同一格，或說明為什麼不同
- [x] 由「沒有讀參數」推出 `void main(void)` 的說明都已更正：`src/life/main.c` 標頭、`rebuild_info/records/functions/main.md`、`rebuild_info/records/review/main.md`、`tools/src_refine/data/src_info.json`、`rebuild_info/crt/symbol_inventory.md`、`rebuild_info/link/le_layout.md`；Ghidra 的簽章與 `ghidra_snapshot/` 同步
- [x] 原版有而重建版沒有連結的其他 CRT 模組逐一列出，每一個都有成因（浮點模擬器屬於第 105 張）

依據：[spec](../spec.md)。

## Comments

- 結論：重建版多連入 `argcargv` 與 `initargv` 兩個模組，遊戲函式的機器碼都沒有變；不同的只有新增的 `__Init_Argv`、`_argc`、`_argv`、一筆 XI 紀錄，以及 `__FiniRtns` 的兩個 YI 表位址，其餘是位址後移。
- 雜湊：舊 `6c8eb172e9214fb51d22aac640686f2a2e1b370174472d41d58a76e5d9e5c873`，新 `80d1d2b5389b5b7ff7c0722fefed7af20941b3b2efd4a7a481df99c93ae5a0d4`。
- 走出地圖的案例在三種環境變數下都與原版停在同一格，例外紀錄 `off-map-walk-heap-residue.md` 不再成立而刪除，終點由什麼決定改記在 `rebuild_info/records/runtime/P1-132.md`。其餘五則例外仍成立；四則整局差分的例外中，兩邊剩下的不同都是位址（堆積空閒串列與堆積內的指標）。
- 後續票：原版有而重建版沒有連結的模組只剩 387 模擬器帶進來的五個（第 105 張），清單與成因在 `rebuild_info/crt/symbol_inventory.md`，由 `tools/fd2_build/crt_modules.py` 列出。第 105 張若把模擬器連入，要同時更新那張表，否則 `test_crt_modules.py` 不通過。
- 後續票：0x46B41 的查表歸屬更正為 `noefgfmt.obj` 的 `__FpAbort`。
