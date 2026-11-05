# 18: 組語逐條比對：已知限制之一（本體版面與符號）

Status: ready-for-agent
Blocked by: 17

## What to build

從根本修好規劃票 21 第 5 節列的三項限制（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)

## Acceptance criteria

- [ ] 本體不連續的函式能正確比對
- [ ] 入口不是最低位址的函式能正確比對
- [ ] map 沒有的 static 符號能正確對應
- [ ] 每項各附測試案例
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments
- 第 17 張交接：正式工具是 `tools/asm_align/asm_align.py`。原版本體不是從入口開始時，`orig_body()` 回傳「not supported」字串，該函式判為失敗（不再整支結束）；map 沒有的 static 符號目前由 `Symbols.name()` 以「鄰近符號＋位移」表示。新測試加在 `test_asm_align.py`，可沿用它的試做建置與注入工具（`file_offset`、`fixup_record_fields`、`InjectedErrors.run_case`）；修好後更新 `tools/asm_align/_index.md`「已知限制」。
