# 09: 資料證據清單與資料點名

Status: ready-for-agent
Blocked by: 03

## What to build

為第 2 階段的資料標籤與資料定義處置準備證據與點名（[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md) 第 3、4 節）。沒有試做腳本，要新寫。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [ ] 資料證據清單：每個資料項目被哪些指令存取、從第幾 byte 開始、讀寫幾 byte、範圍內有哪些標籤
- [ ] 資料點名：每個遊戲資料標籤都落在三種歸宿之一；資料定義沒有缺陷（存取不超出所在項目、不跨標籤、沒有陣列中段標籤），例外要有附 asm 理由的紀錄
- [ ] 與第 1 階段紀錄的重疊規則：兩者指向同一對象才通過；原本的封閉事實不再成立時報缺紀錄
- [ ] 以現況跑一次，列出全部缺陷當第 2 階段的基準
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
