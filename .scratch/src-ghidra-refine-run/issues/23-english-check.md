# 23: 英文檢查腳本

Status: ready-for-agent
Blocked by: (none)

## What to build

讓英文規定有可執行的關卡（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4、8 節）。

## Acceptance criteria

- [ ] 列出 src/ 與 Ghidra（註解、plate、標籤等）中每一段中文
- [ ] 比對專有名詞對照表的中文名欄：對得上的放行，對不上的列為待處理
- [ ] 以現況跑一次，列出待處理清單
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
