# 110: 集中修正待修的程式事項

Status: resolved
Blocked by: 48

## What to build

[`program_fixes.md`](../program_fixes.md) 的清單已固定，這張票一次修完，長測試只跑一次（使用者決定，2026-12-28）：

1. 刪除 `src/crt/crt.c` 中四個沒有用處的 `crt_equivalent_*` 函式（會改變 `FD2.EXE`）。
2. `tools/wgd/snapshot.py` 與 `tools/fd2_diff/extract_state.py`：地圖指標是 1 時不再把低位記憶體當成地圖讀（不改變 `FD2.EXE`，但原版結果的快取要重新收集）。

## Acceptance criteria

- [x] 四個函式與它們的宣告已刪除；連結後的 `FD2.EXE` 仍有對應的四個程式庫模組，各只有一份，沒有未解析的符號
- [x] Ghidra 的四個函式改用程式庫的原名，快照重新匯出；`git grep crt_equivalent_` 找到的使用處都已處理，留下的只有歷史紀錄
- [x] 地圖指標是 0 或 1 時兩支工具都讀成空的，有測試涵蓋；其他值的讀法不變
- [x] 所有修改完成、靜態檢查與單元測試通過後才開始長測試，長測試只跑一次；依 `rebuild_info/verification.md` 過完適用的全部關卡，包括 `signedness.py`、AIL 鎖定範圍的比對與完整案例集的整局差分
- [x] 更新 baseline，記下新舊雜湊
- [x] 核對紀錄來源欄中第 48 張改名前的章節事件函式名已改成現名
- [x] `program_fixes.md` 的每一則都已修正並註明結果

依據：[spec](../spec.md)。

## Comments

- 結論：兩項都已修正。`FD2.EXE` 由 `7b5f8ae9b4d2f41f…` 變成 `625c5fac8ea49610…`，差別只有刪去的四個函式與其後的位址；baseline 已更新。
- 整局差分：正式版 143 個案例全部一致。3533 個檢查點中 3530 個穩定、兩邊都相同；其餘 3 個（`ch01_macro_1` 的 1757、1809 與 `ch05_macro_2` 的 1539）在原版與重建版都不穩定，依規則不判定。涵蓋率版以 `select --changes` 挑案例，受影響的只有已刪除的四個函式，沒有案例要跑。
- 原版快取重新收集後與舊快取比對：143 個案例中穩定檢查點的狀態全部相同，其他差別只在取樣（快照的編號、時刻與張數）。唯一不同的狀態是不穩定的 `ch05_macro_2` 1539，它在三份舊快取之間也各不相同。
- 審查時發現 `tests/play/replay.c` 的 `dump_mem` 也把指標 1 當成地圖讀，一併修正；它只在 replay 建置中，golden 5 個場景全部通過。
- `rebuild_info/records/requests/` 的三份申請紀錄保留舊名，它們是改名經過的歷史。
