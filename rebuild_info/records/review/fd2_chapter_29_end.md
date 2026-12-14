# fd2_chapter_29_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002548c-00025496 | src/field/chend2.c:875-877 | 行為相同 | `PUSH 0x2c`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；0x25496 `PUSH EBX` 保存 EBX（0x25755 還原），不配置框架。本體沒有指令讀入口 ESP 以上的參數槽或傳入的暫存器，與 `void (void)` 相符。區域變數 `brightness`（`int`）配置在 EBX，只在結尾兩個迴圈使用 |
| 00025497-000254bb | src/field/chend2.c:879-880 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0xA，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000254be-000254c5 | src/field/chend2.c:881 | 行為相同 | 推入起始角色索引 0x14，呼叫 0x35BBA fd2_kill_runtime_chars_from_index_to_end（cdecl 一個參數，`int32`），`ADD ESP,4` 清除 |
| 000254c8-000254d8 | src/field/chend2.c:882-883 | 行為相同 | 32 位元讀取 [0x53A45] `data_fd2_battle_runtime_char_array_ptr` 到 EBX，加 0x640（0x14 × `runtime_char` 大小 0x50）指向第 0x14 個元素；`MOV byte [EBX+7],0x7E` 寫 `form_id`、`MOV byte [EBX+8],0x7E` 寫 `char_id`，值都是 `UNIT_SKY_FIEND`。src/ 以 `[0x14]` 索引兩次寫入同一元素的兩個 `uint8` 欄位，寫入順序與寬度相同；指標在兩次寫入之間不會改變，編譯器只讀一次 |
| 000254dc-00025500 | src/field/chend2.c:884-885 | 行為相同 | 同第 2 段的九個參數，頁編號 0xB；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00025503-0002550a | src/field/chend2.c:886 | 行為相同 | 推入出場群組 9，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0002550d-00025516 | src/field/chend2.c:887 | 行為相同 | 先推入目標 Y＝8、後推入目標 X＝9，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數），`ADD ESP,8` 清除。src/ 的引數順序 (9, 8) 相同 |
| 00025519-00025522 | src/field/chend2.c:888 | 行為相同 | 先推入 Y＝0xA、後推入 X＝0xF，呼叫 0x12CEA fd2_pan_cursor_to_tile_animated（cdecl 兩個參數），`ADD ESP,8` 清除。src/ 的引數 (0xF, 10) 相同 |
| 00025525-0002553a | src/field/chend2.c:889 | 行為相同 | 由右至左推入 0xA、0xF、0xA、0xF（第 5～2 個參數），再以 32 位元讀取 [0x53BEB] `data_fd2_battle_runtime_char_count`（`int32`）到 EBX、`DEC EBX` 後推入當第 1 個參數；呼叫 0x22253 fd2_animate_warp_teleport_char（cdecl 五個參數），`ADD ESP,0x14` 清除。src/ 的 `data_fd2_battle_runtime_char_count - 1` 是 32 位元減 1，傳給 `uint32` 參數時位元相同；其餘四個引數順序與值相同 |
| 0002553d-00025561 | src/field/chend2.c:890-891 | 行為相同 | 同第 2 段的九個參數，頁編號 0xC；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00025564-000255a3 | src/field/chend2.c:893-898 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE`。接著依序：推入 0x14 呼叫 0x24B4D fd2_animate_screen_shake、推入 0x258（600）呼叫 0x375B2 delay、推入 0x14 呼叫 fd2_animate_screen_shake、推入 0x258 呼叫 delay、推入 0x14 呼叫 fd2_animate_screen_shake；每次都是一個 cdecl 參數，`ADD ESP,4` 清除。src/ 寫成十進位 20、600，值相同 |
| 000255a6-000255ca | src/field/chend2.c:899-900 | 行為相同 | 同第 2 段的九個參數，頁編號 0xD；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000255cd-0002560c | src/field/chend2.c:902-907 | 行為相同 | `MOV dword [0x51A83],0` 寫 `CURSOR_OVERLAY_NONE`；依序抖動 0x14、delay 0xC8（200）、抖動 0x14、delay 0xC8、抖動 0x14，每次一個 cdecl 參數，`ADD ESP,4` 清除。src/ 的值與順序相同 |
| 0002560f-00025633 | src/field/chend2.c:908-909 | 行為相同 | 同第 2 段的九個參數，頁編號 0xE；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00025636-000256b5 | src/field/chend2.c:911-923 | 行為相同 | `MOV dword [0x51A83],0` 寫 `CURSOR_OVERLAY_NONE`；依序抖動 0x14、delay 0xC8、抖動 0x14、delay 0x64（100）、抖動 0x28（40）、delay 0xC8，每次一個 cdecl 參數、`ADD ESP,4` 清除；再三次「呼叫 0x35E5A fd2_animate_palette_flash_pulse_white（沒有參數，不使用回傳值）、推入 0x12C（300）呼叫 delay、`ADD ESP,4`」。src/ 的值與順序相同 |
| 000256b8-000256dc | src/field/chend2.c:924-925 | 行為相同 | 同第 2 段的九個參數，頁編號 0xF；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000256df-00025701 | src/field/chend2.c:927-930 | 行為相同 | `XOR EBX,EBX` 後跳到 0x256FE 判斷：`CMP EBX,0x40`／`JL`（有號）在小於 0x40 時進入本體。本體由右至左推入 EBX（亮度增量）、0xFF `VGA_DAC_LAST_INDEX`、0，呼叫 0x11DF2 fd2_set_vga_palette_range_with_add（cdecl 三個參數），`ADD ESP,0xC`；推入 4 呼叫 delay、`ADD ESP,4`；`INC EBX`。共執行 0x40 次（EBX＝0～0x3F），不會 0 次。src/ 的 `brightness` 是 `int`，`brightness < VGA_DAC_LEVEL_COUNT` 是有號比較，與 `JL` 相同；`(uint32)brightness` 原值傳入 |
| 00025703-00025721 | src/field/chend2.c:931-932 | 行為相同 | 由右至左推入 0xFA00 `SCREEN_SIZE`、填入值 0、0xA0000 `SCREEN_BASE`，呼叫 0x375C0 memset（cdecl 三個參數），`ADD ESP,0xC`，回傳值不使用；推入 0x320（800）呼叫 delay、`ADD ESP,4` |
| 00025724-00025748 | src/field/chend2.c:933-936 | 行為相同 | `MOV EBX,0x3E` 後跳到 0x25746 判斷：`TEST EBX,EBX`／`JGE`（有號）在不小於 0 時進入本體。本體同上一個迴圈（推入 EBX、0xFF、0，呼叫 fd2_set_vga_palette_range_with_add，`ADD ESP,0xC`；delay(4)），`DEC EBX`。共執行 0x3F 次（EBX＝0x3E～0）。src/ 的初值 `VGA_DAC_COMPONENT_MAX - 1`＝0x3E，`brightness >= 0` 對 `int` 是有號比較，重建版同樣編成 `TEST EBX,EBX`／`JGE` |
| 0002574a-00025756 | src/field/chend2.c:938-940 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template（沒有參數，不使用回傳值）；`INC dword [0x53C03]` 對 `data_fd2_chapter_current_chapter_id`（`int32`）做 32 位元加 1；`POP EBX` 還原、`RET` 返回，不清除參數 |
