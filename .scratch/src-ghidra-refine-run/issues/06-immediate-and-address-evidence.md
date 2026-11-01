# 06: 立即數與位址來源證據

Status: ready-for-agent
Blocked by: 03

## What to build

為立即數與記憶體存取產生判斷者要讀的證據（[規劃票 12](../../src-ghidra-refine/issues/12-immediate-classification-prototype.md)、[規劃票 02](../../src-ghidra-refine/issues/02-runtime-char-enumeration-prototype.md)）。腳本只產生證據，不做歸類。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [ ] 立即數：LE fixup 蓋住的列為位址，其他封閉事實類別依指令編碼標出，其餘找出使用點與主體
- [ ] 位址來源：直接位址存取的標籤與範圍內的其他符號、經暫存器的位址來源形式，都只當證據
- [ ] 分組與值域資料只用來排閱讀順序，輸出中標明是粗估或證據，不出現任何歸類欄位
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
