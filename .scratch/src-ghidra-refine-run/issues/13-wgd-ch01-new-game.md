# 13: 整局差分：CH01 新遊戲路徑

Status: resolved
Blocked by: 12

## What to build

從標題 START 走新遊戲路徑到 CH01 戰場的差分案例（[規劃票 22](../../src-ghidra-refine/issues/22-new-game-and-town-menu-differential-prototype.md)）。

前置票：[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)

## Acceptance criteria

- [x] 排程為 `esc×6`、主選單靜置、`enter`，再接序章的 `enter×K`；抵達點探測工具能依已讀鍵數報告第一個進入戰場的鍵數
- [x] 檢查點在標題主選單與戰場
- [x] 新遊戲路徑名單 +0～+4 的堆積殘值寫進例外紀錄，附規劃票 22 的 asm 理由
- [x] 驗收：重現規劃票 22 的試做結果（兩邊探測都在同一鍵數抵達，各檢查點逐 byte 相同）
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 11 張交接：案例表 `tests/wgd/cases.tsv`（案例名、存檔、排程）與 `tools/wgd/cases.py`（執行、涵蓋名單、挑選最短案例集合）已建好；這張的案例要加進案例表，`cases.py run --cov` 才會替它們寫涵蓋名單、`select` 才會考慮它們。靜置窗口 500 tick 才拍得到兩張快照，戰敗後的標題主選單上 runtime_char 區塊依例外紀錄不比對（`rebuild_info/verification.md`）。
- 第 12 張交接：城鎮到戰場的排程與探測在 `tools/wgd/town.py`（`probe` 報告抵達點的已讀鍵數與 K，判斷條件同 replay harness 的 `at_battlefield`，只看前段之後的快照，因為標題畫面上 play-active 也是 1），可沿用它的抵達點判斷。

## Answer

工具是 `tools/wgd/newgame.py`（`probe`、`write`）與 `test_newgame.py`，排程在 `tests/wgd/ch01_new_game.sched`，案例 `ch01_new_game` 已加進 `tests/wgd/cases.tsv`。說明見 `tools/wgd/schedules.md`「CH01 新遊戲案例」與 `tests/wgd/_index.md`「CH01 新遊戲」。

- 排程：`+60 esc*6 +500 enter +18 enter*117 +500 g`。檢查點是標題主選單（已讀 6 鍵）、抵達戰場（124 鍵）與戰場靜置後（125 鍵）；試做的靜置是 300 tick，這裡沿用整局差分的 500 tick。案例帶 `tests/saves/battle/ch01.sav`，新遊戲路徑不讀它。
- 探測：原版與重建版都在已讀 124 鍵時抵達，前段 7 鍵，K = 117，與試做相同。
- 驗收：原版、重建版、涵蓋率版的三個檢查點都判定且一致，戰場上的種子 0xF13D 與試做相同；涵蓋名單 115 個函式，全部已在其他案例的名單裡（CH01 戰場案例戰敗後的 Enter 會選 START 走過序章）。
- 例外紀錄：名單每筆的 +0～+4 寫成 `rebuild_info/records/exceptions/new-game-roster-position-bytes.md`。CH01 戰場上沒有能和從戰場存檔出發區分的遊戲狀態，所以條件是案例名稱。另外，開機後第一次的標題主選單上，名單與事件已觸發旗標整塊都是殘值（實測名單第 0 筆的 +5、+6 也不同），寫成 `boot-title-heap-residue.md`，條件是 `RUNCHAR_ALLOC=0xA0`、回合 0、選單隊伍人數 0。
- 為了寫第一份紀錄，例外表擴充了兩種寫法：區塊中每筆固定位置的一段 byte（`ROSTER[0x50:0x00-0x04]`），以及 `CASE=案例名` 條件。格式寫在 `rebuild_info/records/_index.md`，`wgd.load_exceptions` 回傳的每列多一欄位元組範圍。

