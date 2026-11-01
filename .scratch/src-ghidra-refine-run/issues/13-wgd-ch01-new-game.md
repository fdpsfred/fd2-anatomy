# 13: 整局差分：CH01 新遊戲路徑

Status: ready-for-agent
Blocked by: 12

## What to build

從標題 START 走新遊戲路徑到 CH01 戰場的差分案例（[規劃票 22](../../src-ghidra-refine/issues/22-new-game-and-town-menu-differential-prototype.md)）。

前置票：[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)

## Acceptance criteria

- [ ] 排程為 `esc×6`、主選單靜置、`enter`，再接序章的 `enter×K`；抵達點探測工具能依已讀鍵數報告第一個進入戰場的鍵數
- [ ] 檢查點在標題主選單與戰場
- [ ] 新遊戲路徑名單 +0～+4 的堆積殘值寫進例外紀錄，附規劃票 22 的 asm 理由
- [ ] 驗收：重現規劃票 22 的試做結果（兩邊探測都在同一鍵數抵達，各檢查點逐 byte 相同）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
