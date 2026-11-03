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

## Comments

- 第 11 張交接：案例表 `tests/wgd/cases.tsv`（案例名、存檔、排程）與 `tools/wgd/cases.py`（執行、涵蓋名單、挑選最短案例集合）已建好；這張的案例要加進案例表，`cases.py run --cov` 才會替它們寫涵蓋名單、`select` 才會考慮它們。靜置窗口 500 tick 才拍得到兩張快照，戰敗後的標題主選單上 runtime_char 區塊依例外紀錄不比對（`rebuild_info/verification.md`）。
- 第 12 張交接：城鎮地點選單與編成畫面上的事件已觸發旗標區塊已寫成例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md`（條件 `RUNCHAR_ALLOC=0` 或 `0xA00`），城鎮選單巨集的地點選單檢查點直接適用；這張只剩標題檢查點的部分。城鎮存檔欄位的查法見 `tools/wgd/town.py`（`town_slot`）。
- 第 13 張交接：開機後第一次的標題主選單上，事件已觸發旗標與名單兩塊已寫成例外紀錄 `rebuild_info/records/exceptions/boot-title-heap-residue.md`（條件 `RUNCHAR_ALLOC=0xA0`、回合 0、選單隊伍人數 0）。城鎮選單巨集從城鎮存檔出發時，標題上的檢查點若在讀檔之前就適用這份紀錄；戰敗後的標題保留舊回合數，不適用。例外表現在也能只排除區塊中每筆的一段 byte，或以 `CASE=案例名` 限定案例（`rebuild_info/records/_index.md`）。
