# fd2_chapter_23_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000336a0-000336aa | src/field/chinit.c:1083-1085 | 行為相同 | `PUSH 0x2c`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX` 保存 callee-save 暫存器，由 fd2_chapter_15_init 的共用尾段 0x3359E `POP EBX` 還原。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；EBX 是迴圈索引 `i` |
| 000336ab-000336ab | src/field/chinit.c:1087 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 000336b0-000336c1 | src/field/chinit.c:1088-1090 | 行為相同 | `XOR EBX,EBX` 設 0 後跳到條件；`CMP EBX,0x10` 有號 `JL` 繼續，`i` 是 `int`，有號比較相同；每輪推入 EBX 呼叫 0x32975 fd2_mark_char_as_dead（cdecl 一個參數，`uint32` 參數接收 0～0xF 原值），`ADD ESP,4` 清除，`INC EBX`。共 16 次，0 次的情況不存在（起點 0 < 0x10） |
| 000336c3-000336cc | src/field/chinit.c:1091 | 行為相同 | 先推入 Y＝0x20、後推入 X＝0xE，呼叫 0x135DD fd2_pan_cursor_and_window，`ADD ESP,8` 清除。src/ 的引數順序 (0xe, 0x20) 相同 |
| 000336cf-000336ea | src/field/chinit.c:1092-1094 | 行為相同 | 由右至左推入 8（每畫格半徑增量）、10（第一個畫格的半徑）、[0x53ABD] `data_fd2_battle_cursor_screen_y` 的 32 位元值加 5、[0x53AB9] `data_fd2_battle_cursor_screen_x` 的 32 位元值加 6；呼叫 0x24618 fd2_cast_screen_wide_spell_with_fade（cdecl 四個參數），`ADD ESP,0x10` 清除。兩個全域在每次呼叫前讀取，`ADD` 是 32 位元加法，`int32` 加 `int` 再轉 `uint32` 參數的位元相同 |
| 000336ed-00033718 | src/field/chinit.c:1095-1100 | 行為相同 | `XOR EBX,EBX`；`CMP EBX,0x10` 有號 `JGE` 結束，`i` 是 `int`；元素位址 = [0x53A45] `data_fd2_battle_runtime_char_array_ptr` + i×0x50（`SHL 2`、`LEA`、`SHL 4` 的乘法分解，指標每輪重讀）；`CMP word [EAX+0x40],0` 比 `hp_current`（16 位元，與 0 比相等不涉號性），為 0 時直接 `INC` 下一輪；不為 0 時 byte 寫 0 到 +0x05 `flags`、byte 寫 2 `FACING_UP` 到 +0x03 `facing`。寫入順序 flags 先、facing 後，與 src/ 相同 |
| 0003371a-00033721 | src/field/chinit.c:1101 | 行為相同 | 推入 0，呼叫 0x11CAC fd2_composite_battle_frame（cdecl 一個參數，`skip_palette_cycle`＝0），`ADD ESP,4` 清除 |
| 00033724-00033732 | src/field/chinit.c:1102 | 行為相同 | 由右至左推入亮度增量 0、最後索引 0xFF `VGA_DAC_LAST_INDEX`、起始索引 0；呼叫 0x11DF2 fd2_set_vga_palette_range_with_add（cdecl 三個參數），`ADD ESP,0xc` 清除 |
| 00033735-0003373f | src/field/chinit.c:1103 | 行為相同 | 推入 0x1F4（500 毫秒），呼叫 0x375B2 delay，`ADD ESP,4` 清除 |
| 00033742-00033766 | src/field/chinit.c:1104-1105 | 行為相同 | 由右至左推入 1（眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00033769-00033772 | src/field/chinit.c:1106 | 行為相同 | 先推入 Y＝0x1D、後推入 X＝0xE，呼叫 fd2_pan_cursor_and_window，`ADD ESP,8` 清除 |
| 00033775-0003377c | src/field/chinit.c:1107 | 行為相同 | 推入事件編號 0x44，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除 |
| 0003377f-000337a3 | src/field/chinit.c:1108-1109 | 行為相同 | 同 0x33742 段的九個參數，頁編號 1 |
| 000337a6-000337ad | src/field/chinit.c:1110 | 行為相同 | fd2_cutscene_event_trigger(0x45) |
| 000337b0-000337d4 | src/field/chinit.c:1111-1112 | 行為相同 | 同 0x33742 段的九個參數，頁編號 2 |
| 000337d7-000337de | src/field/chinit.c:1113 | 行為相同 | fd2_cutscene_event_trigger(0x46) |
| 000337e1-00033805 | src/field/chinit.c:1114-1115 | 行為相同 | 同 0x33742 段的九個參數，頁編號 3 |
| 00033808-00033808 | src/field/chinit.c:1116 | 行為相同 | 以 32 位元把 0 寫入 [0x51A83] `data_fd2_battle_cursor_overlay_mode`；src/ 寫 `CURSOR_OVERLAY_NONE`（值 0） |
| 00033812-0003381b | src/field/chinit.c:1117 | 行為相同 | 先推入 Y＝0xD、後推入 X＝0xE，呼叫 fd2_pan_cursor_and_window，`ADD ESP,8` 清除 |
| 0003381e-00033825 | src/field/chinit.c:1118 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033828-00033832 | src/field/chinit.c:1119 | 行為相同 | delay(0xC8)，200 毫秒 |
| 00033835-00033846 | src/field/chinit.c:1120 | 行為相同 | 由右至左推入亮度增量 0xFF、最後索引 0xFF `VGA_DAC_LAST_INDEX`、起始索引 0，呼叫 fd2_set_vga_palette_range_with_add，`ADD ESP,0xc` 清除 |
| 00033849-00033850 | src/field/chinit.c:1121 | 行為相同 | delay(0x64)，100 毫秒 |
| 00033853-0003385a | src/field/chinit.c:1122 | 行為相同 | fd2_composite_battle_frame(0) |
| 0003385d-0003386b | src/field/chinit.c:1123 | 行為相同 | fd2_set_vga_palette_range_with_add(0, `VGA_DAC_LAST_INDEX`, 0) |
| 0003386e-00033878 | src/field/chinit.c:1124 | 行為相同 | delay(0x1F4)，500 毫秒 |
| 0003387b-0003388c | src/field/chinit.c:1125-1126 | 行為相同 | 每次重讀 [0x53A45] 指標，byte 寫 2 `FACING_UP` 到 +0x503（角色槽 0x10 × 0x50 + 0x03 `facing`）與 +0x553（角色槽 0x11 × 0x50 + 0x03）；src/ 以常數索引 `[0x10]`、`[0x11]` 的 `facing` 寫入，位移相同 |
| 00033893-000338b7 | src/field/chinit.c:1127-1128 | 行為相同 | 同 0x33742 段的九個參數，頁編號 4 |
| 000338ba-000338ba | src/field/chinit.c:1129 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數 |
| 000338bf-000338bf | src/field/chinit.c:1130-1131 | 行為相同 | `JMP 0x33594`：此時 ESP 是入口值 −4（只剩入口推入的 EBX），跳進 fd2_chapter_15_init 的共用尾段：推入 0 呼叫 0x12D7B fd2_pan_cursor_to_char、`ADD ESP,4`、`POP EBX` 還原本函式入口保存的 EBX、`RET` 返回本函式的呼叫者。src/ 寫成 `fd2_pan_cursor_to_char(0)` 後返回，效果相同；重建版的機器碼與改寫前的建置相同 |
