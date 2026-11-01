# 04: 涵蓋率檢查

Status: ready-for-agent
Blocked by: 03

## What to build

證明 Ghidra 已涵蓋全部遊戲程式碼，取代對本程式無效的 `find_code_gaps`（[規劃票 02](../../src-ghidra-refine/issues/02-runtime-char-enumeration-prototype.md)）。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [ ] 列出程式碼物件中不屬於任何函式的指令與未定義位元組，以及遊戲函式跳出自身範圍的目標歸屬
- [ ] 以現況跑一次，結果寫成報告；有不屬於任何函式的遊戲程式碼時，逐筆寫成待處理項目並排進實作票 28 之前解決
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
