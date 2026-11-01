# 14: 整局差分：城鎮選單巨集與陣亡衍生存檔

Status: ready-for-agent
Blocked by: 12

## What to build

讓城鎮服務、復活與轉職的函式被差分走到（[規劃票 22](../../src-ghidra-refine/issues/22-new-game-and-town-menu-differential-prototype.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)

## Acceptance criteria

- [ ] 城鎮選單巨集產生器：23 個劇情章各 1 個種子，18 種「地點 × 服務」組合各走一次，每個服務內 30 個隨機鍵、非 Enter 的鍵最多連續 2 個，最後 `Esc×8` 退回；劇情章、存檔欄位與熱鍵在執行時從 FD2.LE 與存檔讀出
- [ ] 陣亡衍生存檔產生器：執行時產生 CH07 用的存檔（第 1 欄的第 3、8 位陣亡），不另存
- [ ] 城鎮與標題檢查點上的事件已觸發旗標區塊寫進例外紀錄，附規劃票 22 的 asm 理由
- [ ] 驗收：重現規劃票 22 的試做結果（城鎮選單巨集各檢查點兩邊逐 byte 相同；CH07 的衍生存檔實際完成復活與轉職）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
