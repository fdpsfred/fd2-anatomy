# param_fd2_load_chapter_portraits_and_dump_tmp
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_load_chapter_portraits_and_dump_tmp`（0x10B4E）唯一的參數是「出場群組」：0x10B5B `MOV EDI,[ESP+0x10]` 取出參數，迴圈（0x10BCC-0x10BF6，次數是 [0x53BE3] 出場紀錄筆數）以 0x10BD4 `IMUL EAX,EBX,0x1A`、0x10BDF `ADD EAX,0x83` 算出 `data_fd2_tile_event_data_table_ptr->spawn_records[i]`，0x10BE4 `MOVZX EAX,byte ptr [EAX+0x15]` 讀 `char_spawn_record.spawn_group`，0x10BE8 `CMP EAX,EDI`／0x10BEA `JNZ` 只在相等時 0x10BEE 呼叫 `fd2_init_runtime_char_for_battle` 建立那個角色。函式內沒有其他比較或依值分支，參數沒有哨兵值。

本單位的 48 筆候選全部是 `CALL 0x10B4E` 前的 `PUSH imm8`（`get_xrefs_to` 0x10B4E 列出 58 處呼叫；其餘 10 處推入的是暫存器或記憶體：0x10B3C 推入字面 0（`fd2_load_chapter_battle_data`，第 1 階段歸為 plain_value、不是必要候選）、0x32A02 轉傳 `fd2_animate_party_addition_with_appear_effect` 的參數、0x35842 轉傳 `fd2_cinematic_chapter_portrait_dump_with_white_flash` 的參數、0x349FF／0x3536D／0x354ED 推入 [0x53BEF] 回合數、0x34B71 推入 [0x53AD5]+0x10 的 byte、0x3512B／0x35202 推入算出來的值、0x3601C 推入比較過的 EAX）。groups.tsv 每一組成員的第 1 階段說明都是「出場群組值 N」，冒號後的補充只是呼叫處的章節與事件情境，彼此同義；抽讀 0x3456F、0x350D6、0x3526B、0x357E4、0x25503、0x34395（basis 較短或說明較特別的成員）都是緊接 `CALL 0x10B4E` 的 `PUSH`，沒有需要另外處理的成員。

**決定：全部保留字面值，不新增 enum 或常數。** 理由：

- 群組值是 FDFIELD.DAT 各章出場資料裡 +0x15 byte 的編號，意義依章而定：第 1 章的群組 3 與第 17 章的群組 3 是不同的一批角色。值本身只有「第 N 批出場的角色」這個意思，取名就得逐章解碼出場資料、對照劇情說出每一批是誰；呼叫處所在的函式名稱（`fd2_chapter_NN_init`／`_end`、`fd2_chapter_event_handler_*`）已經寫明是哪一章哪個事件，`SPAWN_GROUP_CH02_REINFORCEMENT` 這類名稱只是把位置與數字再寫一次。
- 有 5 處呼叫直接推入回合數 [0x53BEF]（0x349F9、0x35367、0x354E7）或算出來的值（0x35126-0x3512A、0x351FD-0x35201）當群組值，可見群組值在出場資料中也被當成「第幾回合出場」這種數字使用，不是一組封閉的符號值。
- 0 是章節開始時 `fd2_load_chapter_battle_data`（0x10B3C）建立的群組；其餘值 1～9 由章節腳本在劇情中途載入。這個說明寫進參數的註解即可。

參數在 src/ 現在叫 `target_race_id`，與 0x10BE4-0x10BEA 的用途不符；改名已由 `object2_00053a4d` 交給第 36 張（逐函式改寫，連同局部變數 `char_race`），本設計不重複套用，見「## 後續事項」。

## 型別、長度、邊界與依據

- 參數寬度：呼叫端一律 `PUSH imm8`（符號擴展成 dword），callee 0x10B5B 以 dword 讀進 EDI，0x10BE8 與 `MOVZX` 零擴展後的 byte 做 dword 比較，沒有有號或無號的條件跳躍（只有 `JNZ`），號性無從由 asm 區分，維持 src/ 現有的 `uint32`。
- 邊界：沒有範圍檢查；值超出某章資料中出現的群組時只是一個角色都不建立。程式碼推入的字面值是 0～7 與 9（0x25503 `PUSH 0x9`，`fd2_chapter_29_end`）。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中指名本函式參數的有兩項：

- `consts_race_id`「交出的事項」（交給 params_rsrc_rsrc 或擁有該參數的單位）：問參數 `target_race_id` 是否真的是種族編號。結論：不是。0x10BE4 讀的是出場紀錄 +0x15 的 `spawn_group`，0x10BE8 與參數比較；種族編號不在出場紀錄中。`fd2_animate_party_addition_with_appear_effect` 的參數（0x329FE `PUSH dword ptr [ESP+0x24]` 原樣轉傳到 0x32A02）因此也是出場群組，src/anim/aniui.c 標頭「joining recruit / party-slot id」「race-match filter」兩種說法都不對；該函式參數的立即數屬於 `params_anim_aniui`，註解改寫交第 36 張（見「## 交出的事項」）。
- `object2_00053a4d`「交出的事項」給第 36 張：把參數 `target_race_id` 與局部變數 `char_race` 改成出場群組（0x10BE4-0x10BEA）。經核對 asm 同意，仍由第 36 張處理，本設計不另行套用，以免兩邊重複改名。

## 重大翻案

- src/ 多處把傳給 `fd2_load_chapter_portraits_and_dump_tmp` 的數字叫「portrait set（頭像組）」或「race（種族）」，其實是「出場群組」：函式只建立出場紀錄 +0x15 等於這個數字的角色，跟頭像組或種族無關（0x10BE4-0x10BEA）。

## 交出的事項

- 給第 36 張（逐函式改寫）：呼叫端把群組值說成 portrait set 或 race 的註解要改成出場群組（spawn group），依據 0x10BE4-0x10BEA：`src/field/chevt1.c` 1163 行（`fd2_load_chapter_portraits_and_dump_tmp(turn_counter);      // reload portrait set`）與 2120 行（`reload portrait set 1`），`src/field/chevt2.c` 271-278 行（`as its target_race_id`、`portrait_set_id`，函式在 0x35842 轉傳參數），`src/field/chend2.c` 539 行（`with race 2`），`src/anim/aniui.c` `fd2_animate_party_addition_with_appear_effect` 標頭（593、607、653 行的 race-match 說法，參數 0x329FE 原樣轉傳到 0x32A02）與 `src/rsrc/rsrc.c` 本函式標頭 424-425 行（`race byte at +0x98`、`if race == target_race_id`）；其餘呼叫處函式名稱裡的 `portrait_set_1`（`fd2_show_chapter_dialog_with_portrait_set_1`，0x34BEC）也是同樣的誤稱，函式改名由第 36 張決定。

## 套用

本設計不改 src/：48 筆候選維持 src/ 現在的字面值（`src/field/chinit.c`、`chend1.c`、`chend2.c`、`chevt1.c`、`chevt2.c` 的 `fd2_load_chapter_portraits_and_dump_tmp(N)` 呼叫），不新增 header 宣告。參數改名與註解改寫見「## 後續事項」與「## 交出的事項」，由第 36 張處理。FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x1 | 22 | 1 | 00010b5b, 00010be4-00010bea | 出場群組 1，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x2 | 11 | 2 | 00010b5b, 00010be4-00010bea | 出場群組 2，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x3 | 8 | 3 | 00010b5b, 00010be4-00010bea | 出場群組 3，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x4 | 3 | 4 | 00010b5b, 00010be4-00010bea | 出場群組 4，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x5 | 1 | 5 | 00010b5b, 00010be4-00010bea | 出場群組 5，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x6 | 1 | 6 | 00010b5b, 00010be4-00010bea, 00034395 | 出場群組 6，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x7 | 1 | 7 | 00010b5b, 00010be4-00010bea | 出場群組 7，保留字面 |
| param:fd2_load_chapter_portraits_and_dump_tmp#0 | 0x9 | 1 | 9 | 00010b5b, 00010be4-00010bea, 00025503 | 出場群組 9，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022fdc:0 | 4 | 出場群組 4，保留字面 |
| I:000232aa:0 | 3 | 出場群組 3，保留字面 |
| I:000235e0:0 | 4 | 出場群組 4，保留字面 |
| I:00023919:0 | 1 | 出場群組 1，保留字面 |
| I:00023bdc:0 | 3 | 出場群組 3，保留字面 |
| I:00023c53:0 | 3 | 出場群組 3，保留字面 |
| I:0002400b:0 | 1 | 出場群組 1，保留字面 |
| I:00024e2f:0 | 2 | 出場群組 2，保留字面 |
| I:00025503:0 | 9 | 出場群組 9，保留字面 |
| I:00032553:0 | 1 | 出場群組 1，保留字面 |
| I:0003260e:0 | 3 | 出場群組 3，保留字面 |
| I:0003269a:0 | 5 | 出場群組 5，保留字面 |
| I:00032dda:0 | 1 | 出場群組 1，保留字面 |
| I:00032e4e:0 | 2 | 出場群組 2，保留字面 |
| I:00032eef:0 | 1 | 出場群組 1，保留字面 |
| I:00033008:0 | 1 | 出場群組 1，保留字面 |
| I:000330a2:0 | 1 | 出場群組 1，保留字面 |
| I:000331b0:0 | 1 | 出場群組 1，保留字面 |
| I:000333b3:0 | 1 | 出場群組 1，保留字面 |
| I:00033417:0 | 1 | 出場群組 1，保留字面 |
| I:000335cb:0 | 1 | 出場群組 1，保留字面 |
| I:0003381e:0 | 1 | 出場群組 1，保留字面 |
| I:000338fa:0 | 1 | 出場群組 1，保留字面 |
| I:000341f0:0 | 3 | 出場群組 3，保留字面 |
| I:0003425a:0 | 7 | 出場群組 7，保留字面 |
| I:00034395:0 | 6 | 出場群組 6，保留字面 |
| I:0003444a:0 | 3 | 出場群組 3，保留字面 |
| I:000344da:0 | 2 | 出場群組 2，保留字面 |
| I:0003456f:0 | 2 | 出場群組 2，保留字面 |
| I:00034649:0 | 2 | 出場群組 2，保留字面 |
| I:000346a0:0 | 3 | 出場群組 3，保留字面 |
| I:00034835:0 | 1 | 出場群組 1，保留字面 |
| I:00034890:0 | 2 | 出場群組 2，保留字面 |
| I:00034943:0 | 2 | 出場群組 2，保留字面 |
| I:00034b17:0 | 1 | 出場群組 1，保留字面 |
| I:00034bec:0 | 1 | 出場群組 1，保留字面 |
| I:00034c93:0 | 2 | 出場群組 2，保留字面 |
| I:00034d10:0 | 3 | 出場群組 3，保留字面 |
| I:00034d43:0 | 4 | 出場群組 4，保留字面 |
| I:00034d8f:0 | 2 | 出場群組 2，保留字面 |
| I:00034f4c:0 | 1 | 出場群組 1，保留字面 |
| I:00034fd5:0 | 2 | 出場群組 2，保留字面 |
| I:00035069:0 | 1 | 出場群組 1，保留字面 |
| I:000350d6:0 | 1 | 出場群組 1，保留字面 |
| I:0003526b:0 | 2 | 出場群組 2，保留字面 |
| I:0003549d:0 | 1 | 出場群組 1，保留字面 |
| I:000357e4:0 | 1 | 出場群組 1，保留字面 |
| I:00035dcc:0 | 1 | 出場群組 1，保留字面 |
