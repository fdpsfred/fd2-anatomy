# 24: 專有名詞錯誤寫法的出現位置腳本

Status: ready-for-agent
Blocked by: (none)

## What to build

為判斷者逐處修正專有名詞準備證據（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

## Acceptance criteria

- [ ] 以專有名詞對照表「src／知識庫既有寫法」欄為起點，列出每種錯誤寫法在 src/、Ghidra、知識庫的每一處
- [ ] 輸出只當證據，標明 src/ 與 Ghidra 的交第 3 階段、知識庫的交第 4 階段
- [ ] 以現況跑一次，列出全部出現位置
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
