# 104: `main` 的宣告改成帶命令列參數

Status: ready-for-agent
Blocked by: 43

## What to build

原版連結了 `__Init_Argv`（0x46114）。main 有參數時 Watcom 才會引用 `_argc` 而把它帶進來，所以原版的 main 有參數（個數與型別無法證明）；`src/life/main.c` 現在宣告 `void main(void)`，重建版沒有連結它，開機後的堆積排列因此與原版不同。依據見 `rebuild_info/records/exceptions/off-map-walk-heap-residue.md` 與[第 47 張](47-kb-rebuild-tools-tests.md) Comments 的「第 42 張交接」。

使用者決定（2026-12-26）：改成 `void main(int argc, char **argv)`。

## Acceptance criteria

- [ ] `src/life/main.c` 的宣告已改，重建版連入 `__Init_Argv`；宣告旁的註解寫明參數個數與型別是推論及其依據
- [ ] 程式碼位址會整體後移：依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」過完適用的全部關卡，包括完整案例集的整局差分；通過後更新 baseline，並記下新舊雜湊
- [ ] 以堆積或堆疊殘值、記憶體排列解釋的每一則例外紀錄（`rebuild_info/records/exceptions/`）逐則重查：仍成立的保留並更新數值，不再成立的刪除，對應的比對設定一併更新
- [ ] 走出地圖的案例（同一份存檔與按鍵）在預設環境下與原版停在同一格，或說明為什麼不同
- [ ] 由「沒有讀參數」推出 `void main(void)` 的說明都已更正：`src/life/main.c` 標頭、`rebuild_info/records/functions/main.md`、`rebuild_info/records/review/main.md`、`tools/src_refine/data/src_info.json`、`rebuild_info/crt/symbol_inventory.md`、`rebuild_info/link/le_layout.md`；Ghidra 的簽章與 `ghidra_snapshot/` 同步
- [ ] 原版有而重建版沒有連結的其他 CRT 模組逐一列出，每一個都有成因（浮點模擬器屬於第 105 張）

依據：[spec](../spec.md)。

## Comments
