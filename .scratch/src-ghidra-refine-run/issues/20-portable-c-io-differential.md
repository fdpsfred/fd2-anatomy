# 20: 手寫組語 C 版的輸入輸出差分

Status: ready-for-agent
Blocked by: 15

## What to build

驗證手寫組語函式的可攜 C 版與原版行為一致（[規劃票 20](../../src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)）。

前置票：[15：函式級模擬差分](15-function-emulation-differential.md)

## Acceptance criteria

- [ ] 由原版一格畫格的逐次呼叫紀錄與真實存檔產生案例，來源資料從原版快照複製、目的地清零
- [ ] 每案從快照重新開始，記錄狀態、EAX、callee-saved 暫存器、ESP 變化、輸出區塊雜湊與指定全域
- [ ] 逐案比較兩邊並列出每個不同的欄位，指令數只印不比
- [ ] 驗收：重現規劃票 20 的試做結果（C 版以真實輸入差分與原版一致）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
