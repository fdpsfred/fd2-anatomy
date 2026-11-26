# params_anim_aniui
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 4 筆候選都是 `fd2_animate_party_addition_with_appear_effect`（0x32999）唯一參數的字面值。`get_xrefs_to` 0x32999 列出的 4 處呼叫全部是 `PUSH imm8` 後緊接 `CALL 0x32999`、`ADD ESP,4`：0x32899 `PUSH 0x1`／0x3289B（`fd2_chapter_01_init`）、0x328B9 `PUSH 0x2`／0x328BB（同函式）、0x342CC `PUSH 0x4`／0x342CE（`fd2_chapter_event_handler_01__ch1_dialog_with_state`）、0x34334 `PUSH 0x5`／0x34336（`fd2_chapter_event_handler_02__ch1_dialog_with_state`）。

callee 只在一處用到這個參數：入口推了 4 個暫存器、`SUB ESP,0x10`，所以 0x329FE `PUSH dword ptr [ESP+0x24]` 推的就是第 1 個參數，0x32A02 原樣交給 `fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E），函式內沒有其他讀取、比較或分支用到它。0x329F8 先把當時的角色數 [0x53BEB] 存進 EDI，之後的動畫迴圈只處理 EDI 之後新增的角色，與參數的值無關。因此這個參數的意義完全等於 `fd2_load_chapter_portraits_and_dump_tmp` 的參數：出場群組（該函式 0x10BE4 讀出場紀錄 +0x15 的 `spawn_group`、0x10BE8 與參數比較，見已審核通過的 `param_fd2_load_chapter_portraits_and_dump_tmp`）。

**決定：4 筆全部保留字面值，不新增 enum 或常數。** 理由沿用已審核通過的 `param_fd2_load_chapter_portraits_and_dump_tmp`：出場群組是各章出場資料中 +0x15 byte 的編號，意義依章而定，不是封閉的符號集合；呼叫處的函式名稱已寫明章節與事件，具名只會重寫一次位置與數字。同一個值在兩個函式的呼叫處用同一種寫法（字面值）。

參數在 src/ 現在叫 `target_race_id`，標頭說它是 race 或 party slot，都與 asm 不符；改名與註解改寫交給第 36 張（與 `fd2_load_chapter_portraits_and_dump_tmp` 的同名參數一起處理），見「## 交出的事項」。

## 型別、長度、邊界與依據

- 參數寬度：呼叫端一律 `PUSH imm8`（符號擴展成 dword），callee 0x329FE 以 dword 原樣轉推，沒有自己的比較，號性無從由 asm 區分，維持 src/ 現有的 `uint32`。
- 邊界：callee 沒有範圍檢查；推入的字面值是 1、2、4、5。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中指名本單位或本函式參數的只有一項：

- `param_fd2_load_chapter_portraits_and_dump_tmp`「## 後續事項」（0x329FE、0x32A02）：指出本函式參數原樣轉傳，因此也是出場群組，立即數屬於本單位，註解改寫交第 36 張。經核對 0x32999-0x32A07 的 asm 同意（參數只在 0x329FE 被讀），本單位據此保留字面值；註解改寫與參數改名仍交第 36 張，見「## 交出的事項」。

## 重大翻案

- src/ 說傳給 `fd2_animate_party_addition_with_appear_effect` 的 1、2、4、5 是「party slot（隊伍欄位）」或「race（種族）」，其實是「出場群組」：函式只把這個數字原樣交給 `fd2_load_chapter_portraits_and_dump_tmp`，由它建立出場紀錄 +0x15 等於這個數字的角色（0x329FE-0x32A02、0x10BE4-0x10BEA）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`fd2_animate_party_addition_with_appear_effect` 的參數 `target_race_id` 改成出場群組（spawn group）的名稱，src/include/anim.h 第 373 行的宣告、src/anim/aniui.c 第 658 行的定義與 Ghidra 的參數名一起改；aniui.c 標頭第 591-594、607-608、647、652-655 行的 race／party-slot 說法與第 679 行的引數名改成出場群組。呼叫端 src/field/chevt1.c 第 189-190 行（`party` / `slot 4 joins`）與第 219-220 行（`party` / `slot 5 joins`）的「party slot」說法也改成出場群組。依據 0x329FE-0x32A02 與 0x10BE4-0x10BEA。`param_fd2_load_chapter_portraits_and_dump_tmp` 已交給第 36 張的 aniui.c 標頭部分與此重疊，由第 36 張一併處理。

## 套用

本設計不改 src/：4 筆候選維持 src/ 現在的字面值（src/field/chinit.c 第 153、156 行的 `fd2_animate_party_addition_with_appear_effect(1)`／`(2)`，src/field/chevt1.c 第 206、241 行的 `(4)`／`(5)`），不新增 header 宣告。參數改名與註解改寫見「## 交出的事項」，由第 36 張處理。FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_animate_party_addition_with_appear_effect#0 | 0x1 | 1 | 1 | 00032899, 000329fe-00032a02, 00010be4-00010bea | 出場群組 1，保留字面 |
| param:fd2_animate_party_addition_with_appear_effect#0 | 0x2 | 1 | 2 | 000328b9, 000329fe-00032a02, 00010be4-00010bea | 出場群組 2，保留字面 |
| param:fd2_animate_party_addition_with_appear_effect#0 | 0x4 | 1 | 4 | 000342cc, 000329fe-00032a02, 00010be4-00010bea | 出場群組 4，保留字面 |
| param:fd2_animate_party_addition_with_appear_effect#0 | 0x5 | 1 | 5 | 00034334, 000329fe-00032a02, 00010be4-00010bea | 出場群組 5，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00032899:0 | 1 | 出場群組 1，保留字面 |
| I:000328b9:0 | 2 | 出場群組 2，保留字面 |
| I:000342cc:0 | 4 | 出場群組 4，保留字面 |
| I:00034334:0 | 5 | 出場群組 5，保留字面 |
