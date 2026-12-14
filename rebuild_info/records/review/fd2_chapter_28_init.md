# fd2_chapter_28_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033c9d-00033ca7 | src/field/chinit.c:1365-1367 | 行為相同 | `PUSH 0x2c`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX` 保存 callee-save 暫存器，由 fd2_chapter_15_init 的共用尾段 0x3359E `POP EBX` 還原。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；EBX 是迴圈索引 `i` |
| 00033ca8-00033ca8 | src/field/chinit.c:1369 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033cad-00033cbe | src/field/chinit.c:1370-1372 | 行為相同 | `XOR EBX,EBX` 設 0 後跳到條件；`CMP EBX,0x14` 有號 `JL` 繼續，`i` 是 `int`，有號比較相同；每輪推入 EBX 呼叫 0x32975 fd2_mark_char_as_dead（cdecl 一個參數，`uint32` 參數接收 0～0x13 原值），`ADD ESP,4` 清除，`INC EBX`。共 20 次 |
| 00033cc0-00033cc9 | src/field/chinit.c:1373 | 行為相同 | 先推入 Y＝0xF、後推入 X＝0x1D，呼叫 0x135DD fd2_pan_cursor_and_window，`ADD ESP,8` 清除。src/ 的引數順序 (0x1d, 0xf) 相同 |
| 00033ccc-00033ce7 | src/field/chinit.c:1374-1376 | 行為相同 | 由右至左推入 8、10、[0x53ABD] `data_fd2_battle_cursor_screen_y` 的 32 位元值加 5、[0x53AB9] `data_fd2_battle_cursor_screen_x` 的 32 位元值加 6；呼叫 0x24618 fd2_cast_screen_wide_spell_with_fade（cdecl 四個參數），`ADD ESP,0x10` 清除。32 位元加法，`int32` 加 `int` 再轉 `uint32` 參數的位元相同 |
| 00033cea-00033d11 | src/field/chinit.c:1377-1381 | 行為相同 | `XOR EBX,EBX`；`CMP EBX,0x14` 有號 `JGE` 結束，`i` 是 `int`；元素位址 = [0x53A45] `data_fd2_battle_runtime_char_array_ptr` + i×0x50（`SHL 2`、`LEA`、`SHL 4`，指標每輪重讀）；`CMP word [EAX+0x40],0` 比 `hp_current`（16 位元，與 0 比相等不涉號性），為 0 時直接下一輪；不為 0 時只 byte 寫 0 到 +0x05 `flags`，沒有面向的寫入，src/ 也只寫 `flags` |
| 00033d13-00033d1a | src/field/chinit.c:1382 | 行為相同 | 推入 0，呼叫 0x11CAC fd2_composite_battle_frame（`skip_palette_cycle`＝0），`ADD ESP,4` 清除 |
| 00033d1d-00033d2b | src/field/chinit.c:1383 | 行為相同 | 由右至左推入亮度增量 0、最後索引 0xFF `VGA_DAC_LAST_INDEX`、起始索引 0；呼叫 0x11DF2 fd2_set_vga_palette_range_with_add（cdecl 三個參數），`ADD ESP,0xc` 清除 |
| 00033d2e-00033d38 | src/field/chinit.c:1384 | 行為相同 | 推入 0x1F4（500 毫秒），呼叫 0x375B2 delay，`ADD ESP,4` 清除 |
| 00033d3b-00033d56 | src/field/chinit.c:1385-1387 | 行為相同 | 三次推入事件編號 0x55，呼叫 0x1366A fd2_cutscene_event_trigger，每次 `ADD ESP,4` 清除；三次之間沒有其他指令 |
| 00033d59-00033d59 | src/field/chinit.c:1388 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing，沒有參數 |
| 00033d5e-00033d82 | src/field/chinit.c:1389-1390 | 行為相同 | 由右至左推入 1（眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00033d85-00033d85 | src/field/chinit.c:1391 | 行為相同 | 以 32 位元把 0 寫入 [0x51A83] `data_fd2_battle_cursor_overlay_mode`；src/ 寫 `CURSOR_OVERLAY_NONE`（值 0） |
| 00033d8f-00033d9a | src/field/chinit.c:1392 | 行為相同 | 由右至左推入出場群組 6、目標 Y 0x10、目標 X 0，呼叫 0x35822 fd2_cinematic_chapter_portrait_dump_with_white_flash（cdecl 三個參數：目標 X、目標 Y、出場群組），`ADD ESP,0xc` 清除。src/ 的引數 (0, 0x10, 6) 順序相同 |
| 00033d9d-00033da8 | src/field/chinit.c:1393 | 行為相同 | 同上，引數 (7, 0x10, 7) |
| 00033dab-00033dab | src/field/chinit.c:1394 | 行為相同 | 以 32 位元把 1 寫入 [0x51A83]；src/ 寫 `CURSOR_OVERLAY_CURSOR_ONLY`（值 1） |
| 00033db5-00033db5 | src/field/chinit.c:1395-1396 | 行為相同 | `JMP 0x33594`：此時 ESP 是入口值 −4（只剩入口推入的 EBX），跳進 fd2_chapter_15_init 的共用尾段：推入 0 呼叫 0x12D7B fd2_pan_cursor_to_char、`ADD ESP,4`、`POP EBX` 還原本函式入口保存的 EBX、`RET` 返回本函式的呼叫者。src/ 寫成 `fd2_pan_cursor_to_char(0)` 後返回，效果相同；重建版的機器碼與改寫前的建置相同 |
