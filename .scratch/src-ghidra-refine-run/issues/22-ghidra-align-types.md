# 22: Ghidra 對齊比對：型別與全域

Status: ready-for-agent
Blocked by: (none)

## What to build

機械比對 src/ 的 struct、enum、常數、全域與 Ghidra（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 3、5 節）。

## Acceptance criteria

- [ ] src/ 用到的每個 struct／enum 在 Ghidra 有同名同欄位型別；「大小 N 的 enum X」對應「N byte 整數加 enum X 註解」
- [ ] 能處理現在的四個 header，也能處理拆分後的子系統 header 與 Ghidra 子系統 category
- [ ] 以現況跑一次，列出差異當基準
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 21 張交接：函式層級的比對在 `tools/ghidra_align/`，型別與全域的比對加在同一個資料夾、同一份報告。可沿用的部分：`AlignFacts.java` 的型別描述（typedef 留成 `td:<名>=`、`uchar`／`schar` 歸為整數、enum 帶名稱與大小）、`ghidra_align.py` 的 src/ typedef 展開與 `/* enum X */` 對應規則（`type_matches`）；這些規則與測試寫在 `tools/ghidra_align/_index.md`。
