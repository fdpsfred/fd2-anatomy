# 19: 組語逐條比對：已知限制之二（控制流）

Status: ready-for-agent
Blocked by: 17

## What to build

從根本修好規劃票 21 第 5 節列的其餘限制（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)

## Acceptance criteria

- [ ] 不會返回的 `CALL` 與 `INT3`／`HLT`／遠跳躍能正確結束路徑
- [ ] 原版那一邊的尾段合併能正確比對
- [ ] 跳回入口不再要求兩邊同名
- [ ] 每項各附測試案例
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments
- 第 17 張交接：正式工具是 `tools/asm_align/asm_align.py`，控制流在 `successors()` 與 `walk()`；尾段合併兩邊對稱的邏輯已在 `walk()`，原版那一邊沒有實例。新測試加在 `test_asm_align.py`；修好後更新 `tools/asm_align/_index.md`「已知限制」。
