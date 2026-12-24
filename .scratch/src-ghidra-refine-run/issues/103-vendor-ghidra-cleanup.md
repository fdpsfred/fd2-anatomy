# 103: Ghidra 中函式庫部分的整理

Status: ready-for-agent
Blocked by: 76

## What to build

只改 Ghidra 與對應的紀錄，不影響 src/ 與 `FD2.EXE`：

1. [vendor_ghidra_findings.md](../vendor_ghidra_findings.md) 的 93 筆：AIL、Watcom CRT、EMU387 的誤導標籤、被切碎或標成單一指標的表、被反組譯成指令的跳躍表與常數、併在一起的兩個函式、錯誤的簽章。逐筆依 asm 修正。
2. 函式庫函式的 plate 仍有流程字樣（`emit_action`、`link_vendor_lib`、`Pool:` 等，約 490 行，以 `ghidra_snapshot/comments.txt` 統計）。依 asm 與程式庫文件改寫成只說明函式的內容；`english_check.py` 完整範圍剩下的 3 則（0x37D24、0x38113、0x3F959）也在其中。
3. `ghidra_align.py` 的 7 筆 `global-type`：七張函式指標表在 Ghidra 是沒有型別的指標，src/ 是有原型的函式指標。

## Acceptance criteria

- [ ] 清單每一筆都有決定：已修正，或保留並寫明理由
- [ ] 函式 plate 沒有流程字樣；`python tools/english_check/english_check.py` 完整範圍結束碼 0
- [ ] `ghidra_align.py` 沒有 `global-type`
- [ ] 沒有 error bookmark，快照與改動同一個 commit；改到標籤或函式邊界時，`rebuild_info/records/` 對應的列與點名同步
- [ ] 處理完後刪除清單檔
