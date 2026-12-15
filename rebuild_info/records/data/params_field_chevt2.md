# params_field_chevt2
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 15 筆候選全部是傳給 `fd2_cinematic_chapter_portrait_dump_with_white_flash`（0x35822）第 3 個參數的 `PUSH imm8`。callee 進入後 0x3582C／0x35830 推入前兩個參數給 `fd2_pan_cursor_and_window`（0x135DD），0x35839 `ADD ESP,0x8` 清掉後 ESP 回到入口，0x3583C `MOVZX EAX,byte ptr [ESP+0xc]` 讀的就是第 3 個參數的低 byte，0x35841 `PUSH EAX`、0x35842 `CALL 0x10B4E` 原樣交給 `fd2_load_chapter_portraits_and_dump_tmp`。函式內沒有其他地方讀這個參數。所以第 3 個參數就是那個函式的「出場群組」：已審核通過的 `param_fd2_load_chapter_portraits_and_dump_tmp` 以 0x10BE4-0x10BEA 確認 callee 只建立出場紀錄 +0x15（`char_spawn_record.spawn_group`）等於該值的角色。

逐筆核對的呼叫處（`get_xrefs_to` 0x35822 共 16 處；每處都是「群組、tile y、tile x」的順序依次推入，最先推入的是第 3 個參數）：

- `fd2_chapter_28_init`：0x33D8F `PUSH 0x6`→0x33D95 CALL；0x33D9D `PUSH 0x7`→0x33DA3 CALL。
- `fd2_chapter_29_init`：0x33E10 `PUSH 0x8`→0x33E16 CALL。
- `fd2_chapter_event_handler_3f__ch27_portrait_cutscene`：0x358D1 `PUSH 0x1`→0x358D7 CALL；0x358DF `PUSH 0x2` 推完三個值後 0x358E5 `JMP 0x35318`，進與 `fd2_chapter_event_handler_34__ch23_portrait_cutscene` 共用的尾段 0x35318 `CALL 0x35822`（尾段只有 CALL／`ADD ESP,0xc`／RET，不是獨立函式，src/ 沒有定義），參數位置不變。
- `fd2_chapter_event_handler_40__ch27_mech_defeat_seq`：0x35927 `PUSH 0x3`、0x35935 `PUSH 0x4`、0x35943 `PUSH 0x5`，分別在 0x3592D、0x3593B、0x35949 CALL。
- `fd2_chapter_event_handler_42__ch28_dialog_only`：0x359F9 `PUSH 0x1`→0x359FF CALL。
- `fd2_chapter_event_handler_44__ch28_dialog_with_state`：0x35A79 `PUSH 0x2`→0x35A7F CALL。
- `fd2_chapter_event_handler_46__ch28_dialog_with_state`：0x35B44 `PUSH 0x3`→0x35B4A CALL；0x35B52 `PUSH 0x4`→0x35B58 CALL；0x35B60 `PUSH 0x5` 推完三個值後 0x35B66 `JMP 0x359FF`，借用 handler 42 的 CALL 0x35822 與 0x35A04 `ADD ESP,0xc`。
- `fd2_chapter_event_handler_48__ch29_portrait_cutscene`：0x35BFC `PUSH 0x2`→0x35C02 CALL；0x35C0A `PUSH 0x3`→0x35C10 CALL。

groups.tsv 各組成員的第 1 階段說明都是「出場群組值 N」，只有「寫成字面」與「寫成字面值」的字面差異，全部同義，沒有需要另外處理的成員。

**決定：全部保留字面值，不新增 enum 或常數。** 理由與已審核通過的 `param_fd2_load_chapter_portraits_and_dump_tmp` 相同，本設計沿用：

- 群組值是 FDFIELD.DAT 各章出場資料中 +0x15 byte 的編號，意義依章而定（第 27 章的群組 3 與第 28 章的群組 3 是不同的角色），沒有跨章共通的具名集合；呼叫處的函式名稱已寫明章節與事件。
- 另外兩處呼叫推入的是算出來的值，不是封閉的符號集合：`fd2_chapter_event_handler_34__ch23_portrait_cutscene`（0x352FD）與經 0x35310 `MOVZX EAX,AL`／0x35313 `PUSH EAX` 進 0x35318 的那次呼叫，都以回合數 [0x53BEF] 減 0xE 再乘 2（第二次再加 1）算出群組值（0x352EC-0x352F8、0x35305-0x35313）；`fd2_chapter_event_handler_4a__ch29_dyn_turn_event`（0x35C4A）也不是立即數。這幾處不是本單位的候選。

兩個函式在 src/ 的這個參數都叫 `spawn_group`、型別 `uint32`：`fd2_cinematic_chapter_portrait_dump_with_white_flash` 的第 3 個參數只取低 byte 轉推（0x3583C `MOVZX EAX,byte ptr [ESP+0xc]`，src/ 寫成 `(uint8)spawn_group`），`fd2_load_chapter_portraits_and_dump_tmp` 以 0x10B5B `MOV EDI,dword ptr [ESP+0x10]` 讀進 EDI，與 0x10BE4 讀出的出場紀錄 +0x15 做相等比較（0x10BE8 `CMP EAX,EDI`、0x10BEA `JNZ`）。

## 型別、長度、邊界與依據

- 參數寬度：呼叫端一律 `PUSH imm8`（符號擴展成 dword），callee 0x3583C 只取低 byte 零擴展後轉推；`fd2_load_chapter_portraits_and_dump_tmp` 端只做相等比較（0x10BE8 `CMP EAX,EDI`／`JNZ`），號性無從由 asm 區分，維持 src/ 現有的 `uint32`。
- 邊界：沒有範圍檢查；本單位的字面值是 1～8。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中沒有指名本單位名稱、本單位候選 key 或呼叫位址的項目；`param_fd2_load_chapter_portraits_and_dump_tmp` 交給第 36 張的事項提到 src/field/chevt2.c 271-278 行本函式標頭的 `target_race_id`、`portrait_set_id` 說法（0x35842 轉傳參數），經核對 0x3583C-0x35842 同意，仍由第 36 張處理，本設計不重複套用。

## 重大翻案

- `fd2_cinematic_chapter_portrait_dump_with_white_flash` 的第 3 個參數不是頭像組編號，而是「出場群組」（src/ 叫 `spawn_group`）：callee 只把它的低 byte 交給 `fd2_load_chapter_portraits_and_dump_tmp`，用來挑出出場紀錄 +0x15 等於這個數字的角色（0x3583C-0x35842、0x10BE4-0x10BEA）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`src/field/chevt2.c` 的 `fd2_cinematic_chapter_portrait_dump_with_white_flash`（0x35822）的第 3 個參數是出場群組（spawn group），src/ 的參數名是 `spawn_group`，函式標頭也以出場群組說明；依據 0x3583C-0x35842、0x10BE4-0x10BEA。

## 套用

本設計不改 src/：15 筆候選維持 src/ 現在的字面值（`src/field/chinit.c` 1655、1656、1713 行與 `src/field/chevt2.c` 761、762、805-807、893、956、1033-1035、1108、1109 行的第 3 個引數），不新增 header 宣告。參數改名與註解改寫見「## 交出的事項」，由第 36 張處理。FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x2 | 3 | 2 | 0003583c-00035842, 00010be4-00010bea, 000358e5, 00035318 | 出場群組 2，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x3 | 3 | 3 | 0003583c-00035842, 00010be4-00010bea | 出場群組 3，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x1 | 2 | 1 | 0003583c-00035842, 00010be4-00010bea | 出場群組 1，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x4 | 2 | 4 | 0003583c-00035842, 00010be4-00010bea | 出場群組 4，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x5 | 2 | 5 | 0003583c-00035842, 00010be4-00010bea, 00035b66 | 出場群組 5，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x6 | 1 | 6 | 0003583c-00035842, 00010be4-00010bea | 出場群組 6，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x7 | 1 | 7 | 0003583c-00035842, 00010be4-00010bea | 出場群組 7，保留字面 |
| param:fd2_cinematic_chapter_portrait_dump_with_white_flash#2 | 0x8 | 1 | 8 | 0003583c-00035842, 00010be4-00010bea | 出場群組 8，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00033d8f:0 | 6 | 出場群組 6，保留字面 |
| I:00033d9d:0 | 7 | 出場群組 7，保留字面 |
| I:00033e10:0 | 8 | 出場群組 8，保留字面 |
| I:000358d1:0 | 1 | 出場群組 1，保留字面 |
| I:000358df:0 | 2 | 出場群組 2，保留字面 |
| I:00035927:0 | 3 | 出場群組 3，保留字面 |
| I:00035935:0 | 4 | 出場群組 4，保留字面 |
| I:00035943:0 | 5 | 出場群組 5，保留字面 |
| I:000359f9:0 | 1 | 出場群組 1，保留字面 |
| I:00035a79:0 | 2 | 出場群組 2，保留字面 |
| I:00035b44:0 | 3 | 出場群組 3，保留字面 |
| I:00035b52:0 | 4 | 出場群組 4，保留字面 |
| I:00035b60:0 | 5 | 出場群組 5，保留字面 |
| I:00035bfc:0 | 2 | 出場群組 2，保留字面 |
| I:00035c0a:0 | 3 | 出場群組 3，保留字面 |
