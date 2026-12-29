# 110: 集中修正待修的程式事項

Status: ready-for-agent
Blocked by: 48

## What to build

[`program_fixes.md`](../program_fixes.md) 的清單已固定，這張票一次修完，長測試只跑一次（使用者決定，2026-12-28）：

1. 刪除 `src/crt/crt.c` 中四個沒有用處的 `crt_equivalent_*` 函式（會改變 `FD2.EXE`）。
2. `tools/wgd/snapshot.py` 與 `tools/fd2_diff/extract_state.py`：地圖指標是 1 時不再把低位記憶體當成地圖讀（不改變 `FD2.EXE`，但原版結果的快取要重新收集）。

## Acceptance criteria

- [ ] 四個函式與它們的宣告已刪除；連結後的 `FD2.EXE` 仍有對應的四個程式庫模組，各只有一份，沒有未解析的符號
- [ ] Ghidra 的四個函式改用程式庫的原名，快照重新匯出；`git grep crt_equivalent_` 找到的使用處都已處理，留下的只有歷史紀錄
- [ ] 地圖指標是 0 或 1 時兩支工具都讀成空的，有測試涵蓋；其他值的讀法不變
- [ ] 所有修改完成、靜態檢查與單元測試通過後才開始長測試，長測試只跑一次；依 `rebuild_info/verification.md` 過完適用的全部關卡，包括 `signedness.py`、AIL 鎖定範圍的比對與完整案例集的整局差分
- [ ] 更新 baseline，記下新舊雜湊
- [ ] 核對紀錄來源欄中第 48 張改名前的章節事件函式名已改成現名
- [ ] `program_fixes.md` 的每一則都已修正並註明結果

依據：[spec](../spec.md)。

## Comments
