# 14: 整局差分：城鎮選單巨集與陣亡衍生存檔

Status: resolved
Blocked by: 12

## What to build

讓城鎮服務、復活與轉職的函式被差分走到（[規劃票 22](../../src-ghidra-refine/issues/22-new-game-and-town-menu-differential-prototype.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)

## Acceptance criteria

- [x] 城鎮選單巨集產生器：23 個劇情章各 1 個種子，18 種「地點 × 服務」組合各走一次，每個服務內 30 個隨機鍵、非 Enter 的鍵最多連續 2 個，最後 `Esc×8` 退回；劇情章、存檔欄位與熱鍵在執行時從 FD2.LE 與存檔讀出
- [x] 陣亡衍生存檔產生器：執行時產生 CH07 用的存檔（第 1 欄的第 3、8 位陣亡），不另存
- [x] 城鎮與標題檢查點上的事件已觸發旗標區塊寫進例外紀錄，附規劃票 22 的 asm 理由
- [x] 驗收：重現規劃票 22 的試做結果（城鎮選單巨集各檢查點兩邊逐 byte 相同；CH07 的衍生存檔實際完成復活與轉職）
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 11 張交接：案例表 `tests/wgd/cases.tsv`（案例名、存檔、排程）與 `tools/wgd/cases.py`（執行、涵蓋名單、挑選最短案例集合）已建好；這張的案例要加進案例表，`cases.py run --cov` 才會替它們寫涵蓋名單、`select` 才會考慮它們。靜置窗口 500 tick 才拍得到兩張快照，戰敗後的標題主選單上 runtime_char 區塊依例外紀錄不比對（`rebuild_info/verification.md`）。
- 第 12 張交接：城鎮地點選單與編成畫面上的事件已觸發旗標區塊已寫成例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md`（條件 `RUNCHAR_ALLOC=0` 或 `0xA00`），城鎮選單巨集的地點選單檢查點直接適用；這張只剩標題檢查點的部分。城鎮存檔欄位的查法見 `tools/wgd/town.py`（`town_slot`）。
- 第 13 張交接：開機後第一次的標題主選單上，事件已觸發旗標與名單兩塊已寫成例外紀錄 `rebuild_info/records/exceptions/boot-title-heap-residue.md`（條件 `RUNCHAR_ALLOC=0xA0`、回合 0、選單隊伍人數 0）。城鎮選單巨集從城鎮存檔出發時，標題上的檢查點若在讀檔之前就適用這份紀錄；戰敗後的標題保留舊回合數，不適用。例外表現在也能只排除區塊中每筆的一段 byte，或以 `CASE=案例名` 限定案例（`rebuild_info/records/_index.md`）。

## Answer

工具是 `tools/wgd/townmenu.py`（`list`、`write`）、`tools/wgd/deadsave.py` 與 `test_townmenu.py`；排程在 `tests/wgd/town_menu/chNN.sched`，23 個案例 `chNN_town_menu` 已加進 `tests/wgd/cases.tsv`。說明見 `tools/wgd/schedules.md`「城鎮選單巨集案例」與 `tests/wgd/_index.md`「城鎮選單巨集」。

- 巨集：沿用試做的文法與種子用法，同一種子產生的鍵序列和試做逐鍵相同；地點選單上的靜置改用整局差分統一的 500 tick。每份 793～808 鍵、18 個動作、20 個檢查點。產生器另外拒絕熱鍵掃描碼等於 Esc 或 Enter 的章（熱鍵的判斷排在 Enter 之前，模型會失準），23 章都不是。
- 陣亡衍生存檔：CH07 的城鎮欄位是 `ch06-09.sav` 第 1 欄（規劃票 22 寫的 `ch05-08.sav` 是筆誤，那個檔案不存在）。案例表的存檔欄寫 `tests/saves/town/ch06-09.sav#dead=1:3,8`，`cases.py` 在執行前把衍生存檔寫到 `workspace/wgd/<案例>/derived.sav`。
- 驗收：23 個案例在原版、重建版、涵蓋率版之間每個檢查點都判定且一致，920 個比對過的檢查點上只有事件已觸發旗標區塊不同。CH07 的兩位陣亡者被復活、三位轉職，金錢從 15425 變成 11376，與試做相同。涵蓋名單已寫進 `tests/wgd/coverage/`，聯集 137 個函式，其中 41 個是目前有名單的其他案例沒走到的。
- 例外紀錄：地點選單上的事件已觸發旗標區塊已由 `town-consumed-flags.md`（`RUNCHAR_ALLOC=0`）涵蓋，這張補上城鎮服務的 asm 理由：引用 0x53AD5 的 61 處所屬函式中，23 個案例進入的 137 個函式裡只有 `main`。排程在讀檔之前沒有檢查點，所以不需要標題的紀錄；開機後第一次標題主選單的情況已由第 13 張的 `boot-title-heap-residue.md` 處理。
