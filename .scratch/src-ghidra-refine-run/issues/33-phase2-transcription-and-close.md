# 33: 中性寫法轉錄與第 2 階段收尾

Status: ready-for-agent
Blocked by: 32

## What to build

把第 1 階段紀錄的中性寫法轉錄成正式名稱，並確認第 2 階段完成條件全部滿足（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節）。

前置票：[32：資料物件設計、審核與 Ghidra 型別（workflow）](32-phase2-data-object-design.md)

## Acceptance criteria

- [ ] 轉錄腳本只轉錄判斷者已做的決定，不做判斷；轉錄後點名（含 `target` 識別字檢查）零錯誤
- [ ] 第 2 階段六項完成條件全部滿足：每個資料物件都已設計並審核；header 已拆分、斷言能編譯；轉錄完成、點名零錯誤；Ghidra 型別已建立並套用、沒有 error bookmark、已存檔並匯出快照；英文檢查（header 與資料）零待處理；資料點名零缺漏
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
