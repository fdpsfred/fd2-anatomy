# 44: 刪減與未用：素材產生工具

Status: ready-for-agent
Blocked by: 43

## What to build

刪減與未用條目的素材全部從原版遊戲檔產生（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節）。

前置票：[43：刪減與未用：條目調查與驗證（workflow）](43-cut-content-entries.md)

## Acceptance criteria

- [ ] 圖存 PNG、音樂轉標準 MIDI、取樣音效存 WAV、文字全文照錄
- [ ] 素材進版控，重新產生逐 byte 相同
- [ ] 素材與條目引用雙向一致
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
