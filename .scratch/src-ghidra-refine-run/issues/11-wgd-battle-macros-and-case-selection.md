# 11: 整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選

Status: ready-for-agent
Blocked by: 10

## What to build

補齊戰場案例並能依涵蓋名單挑出最短案例集合（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)

## Acceptance criteria

- [ ] 固定種子、不看狀態的戰場隨機選單巨集，每個約 2000 鍵，每個行動後留靜置窗口
- [ ] 涵蓋率版建置，能從快照讀出每次執行進入過的遊戲函式
- [ ] 每個案例都有涵蓋名單；給一組改動函式，腳本挑出能涵蓋全部、總長度最短的案例集合
- [ ] 驗收：重現規劃票 04 的試做結果（第 0 章兩份隨機巨集在兩種 cycles 與涵蓋率版下全部檢查點一致），並產生涵蓋名單
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
