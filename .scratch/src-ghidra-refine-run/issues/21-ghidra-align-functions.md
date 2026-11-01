# 21: Ghidra 對齊比對：函式

Status: ready-for-agent
Blocked by: (none)

## What to build

機械比對 src/ 與 Ghidra 的函式層級對齊（[規劃票 01](../../src-ghidra-refine/issues/01-destination-and-principles.md)「Ghidra 對齊完成標準」、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

## Acceptance criteria

- [ ] 比對每個 `fd2_` 函式：沒有 `param_N`／`undefined` 參數、回傳型別與 src/ 相同、呼叫慣例正確、漏建的 register 參數已補、plate 與 src/ 標頭相同、區域變數不是自動名稱
- [ ] 點名留著卻沒有理由的 CALL_RETURN flow override
- [ ] 以現況跑一次，列出差異當基準
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
