# 05: 框架位移

Status: ready-for-agent
Blocked by: 03

## What to build

為每個堆疊運算元算出獨立的框架位移，不依賴 Ghidra 不完整的 stack reference（[規劃票 16](../../src-ghidra-refine/issues/16-universe-stack-keys-and-frame-offsets.md)）。

前置票：[03：全集列舉](03-universe-enumeration.md)

## Acceptance criteria

- [ ] 從每個遊戲函式入口沿控制流推算 ESP，`CALL` 後依 callee 的 `RET n` 調整，間接呼叫的清除量依 fixup 目標取得
- [ ] 與 Ghidra 的框架位移逐筆比對，每筆不一致或缺值都以指令事實寫出成因，沒有成因就失敗
- [ ] 帶著框架被進入的片段，列出從每個進入者看的位移；離開函式範圍的邊與 flow override 都列出
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
