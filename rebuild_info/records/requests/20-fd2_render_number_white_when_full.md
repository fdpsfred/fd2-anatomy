# 20：fd2_render_number_red_when_full 改名 fd2_render_number_white_when_full

## 提議寫法

- 函式 `fd2_render_number_red_when_full`（0x1875D）改成 `fd2_render_number_white_when_full`，原型不變：`void fd2_render_number_white_when_full(uint32 dst_off, uint32 pitch, uint32 current, uint32 max, uint32 digits);`（宣告在 src/include/gfx.h，定義在 src/gfx/rndstat.c）。備選名稱：`fd2_render_current_value_vs_max`（名稱不帶顏色）。
- 區域變數 `color` 改名（如 `digit_set`）、函式標頭與呼叫端註解（rndstat.c 第 159 行）屬於改寫範圍，由改寫者處理。

## 理由與 asm 位址（提出者）

- 0x18767 `MOV EAX,0x2a`；0x1876C-0x18774 用 `CMP [ESP+0xC],[ESP+0x10]`／`JNZ` 比較第 3 個參數（目前值）和第 4 個參數（上限值）；兩者相等時，0x18776 `MOV EAX,0x1f`。0x1877F `PUSH EAX` 把 EAX 推成 `fd2_render_decimal_number_to_buffer`（0x1878C 呼叫 0x187D6）的第 4 個參數，也就是數字精靈組的基底索引（callee 在 0x18862-0x18879 把它加上數字後當精靈索引）。
- 設計紀錄 data/consts_ui_sprite_index.md 已把 0x1F 命名為 `UI_SPRITE_DIGITS_WHITE`（白色數字組 0x1F～0x28，「???」是 0x29），0x2A 命名為 `UI_SPRITE_DIGITS_GREEN`。src/ 寫的是 `(current == max) ? UI_SPRITE_DIGITS_WHITE : UI_SPRITE_DIGITS_GREEN`，所以目前值等於上限值時畫白色，不是紅色；現名中的 red 在 asm 與精靈表中都沒有依據。
- 新名稱只把 red 換成 white。white 與 enum 中以顏色命名的 `_WHITE`／`_GREEN`／`_YELLOW` 一致。新名在 src/、tests/、rebuild_info/、tools/ 中都還沒有出現過。
- 呼叫者 3 個、共 7 處：`fd2_render_full_char_stat_panel`（0x1804B、0x18063、0x1807E、0x18096）、`fd2_render_mini_char_status_panel`（0x18D3A、0x18D53）、`fd2_render_terrain_info_hud_panel`（0x1AEA4），都是 HP／MP 目前值對上限值的顯示。

## 相關的 key

- 函式 fd2_render_number_red_when_full @ 0x1875D；I:00018767:1（`UI_SPRITE_DIGITS_GREEN`）、I:00018776:1（`UI_SPRITE_DIGITS_WHITE`）。這些 key 的歸類不變，這次只改函式名。
- 提到這個函式名的地方：src/gfx/rndstat.c、src/include/gfx.h；tests/testglob.c、tests/play/functions/combat_attack.txt、tests/timing/status_screens.md、tests/wgd/blocks/；呼叫者的 classify/、functions/、review/ 紀錄與 data/ 的說明文字；tools/ 的資料檔與 ghidra_snapshot/。

## 提出者

單位 fd2_render_number_red_when_full 的改寫者（第 36 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x1875D-0x18794 的全部指令、被呼叫的 0x187D6-0x1888F 的全部指令，以及 Ghidra 列出的 7 個呼叫點，並以 FDOTHER.DAT 解碼確認三組數字的顏色。

函式本體：

- `__CHK(0x18)` 序言（0x1875D-0x18762）之後 ESP 回到進入時的位置，[ESP+4]～[ESP+0x14] 依序是 5 個堆疊參數。0x18767 EAX = 0x2A；0x1876C 取第 3 個參數、0x18770 與第 4 個參數比較，0x18774 `JNZ` 不相等時保留 0x2A，相等時 0x18776 改成 0x1F。
- 0x1877B-0x18788 依序推入：第 5 個參數、EAX、再三次 `PUSH [ESP+0x14]`（因每次推入堆疊位移 4，分別取到第 3、第 2、第 1 個參數），所以 0x1878C 呼叫 0x187D6 的引數是（第 1 參數, 第 2 參數, 目前值, 基底, 位數）。0x18791 `ADD ESP,0x14`、0x18794 不帶運算元的 `RET`，沒有回傳值。
- 0x187D6 中，保存 4 個暫存器並 `SUB ESP,0x1C` 後，[ESP+0x3C] 是它的第 4 個參數：0x18862 `ADD EAX,[ESP+0x3C]`、0x18866 `SUB EAX,0x30` 把 ASCII 數字轉成「基底 + 數字」，0x18879 推給 0x16886 當精靈索引；溢位時 0x1880F-0x18813 用「基底 + 10」。第 4 個參數確實是數字精靈組的基底。

顏色：

- 以 `tools/decoders/` 解出 FDOTHER.DAT[5]（UI 精靈表）中 0x1F、0x20、0x2A、0x2B、0x77 的像素，用 FDOTHER.DAT[0] 基本色盤上色：除了共同的深藍外框 0x4B，0x1F 組的字身是 0xA9（211,227,251）與 0xAD（166,195,239），近白；0x2A 組是 0x10（138,186,158）與 0x12（101,150,121），綠色；0x77 組是 0x91（255,223,0），黃色。沒有任何一組是紅色，與 data/consts_ui_sprite_index.md 的結論相同。

結論：

- 目前值等於上限值時畫白色數字（0x1F 組），否則畫綠色數字（0x2A 組）。現名的「red」與 asm、精靈表都不符；採用 `fd2_render_number_white_when_full`，與 `UI_SPRITE_DIGITS_WHITE` 的命名一致，也保留了「滿值時換色」這個函式真正的分支條件。備選名 `fd2_render_current_value_vs_max` 沒說出換色這件事，不採用。
- 原型的型別不變（5 個堆疊參數、沒有回傳值、`__cdecl`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄（這個函式的 classify/ 與 functions/ 檔名一併改；呼叫者的 classify/、functions/、review/ 與 data/ 的說明文字）、區塊涵蓋名單、tools 資料、改名紀錄，以及 Ghidra 的函式名（0x1875D）。
- 函式自己的標頭註解、區域變數 `color` 的名稱、呼叫端註解與 Ghidra plate 由單位 fd2_render_number_red_when_full（單位名稱不跟著改）在改寫與 Ghidra 對齊時處理。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py`（byte-identical）與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete`、`transcribe.py --complete` 都是 failures 0，`renames.py` exit 0；Ghidra 沒有 error bookmark，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。src/ 早已以 `UI_SPRITE_DIGITS_WHITE`／`UI_SPRITE_DIGITS_GREEN` 表示兩個分支，這次只是讓函式名跟上，行為的理解沒有改變；已改寫的呼叫者不必重看。
