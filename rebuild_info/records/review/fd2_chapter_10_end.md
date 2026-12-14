# fd2_chapter_10_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000235f9-00023606 | src/field/chend1.c:444-454 | 行為相同 | `PUSH 0x4c`／`CALL __CHK` 是編譯器的堆疊探測；`PUSH EBX`、`ESI`、`EDI` 保存迴圈與區塊複製要用的暫存器，`SUB ESP,0x18` 配置兩個 11 byte 區域陣列（各占 12 byte：`pos_x` 在 [ESP]、`pos_y` 在 [ESP+0xC]，重建版先宣告 `pos_y` 得到同樣的位移）。沒有參數、沒有回傳值（`void`），只經 `data_fd2_chapter_end_handler_table` 第 9 格（0x51E0D）間接呼叫；呼叫者不使用 EAX |
| 00023609-00023614 | src/field/chend1.c:456 | 行為相同 | `pos_x` 以 11 byte 結構指定複製 `data_fd2_chapter_ch10_end_scene_char_pos_x_table`（0x52113）：`MOV EDI,ESP`、`MOV ESI,0x52113`、`MOVSD`、`MOVSD`、`MOVSW`、`MOVSB`，正好 11 byte（`sizeof` 表），不讀表外的 byte |
| 00023615-00023622 | src/field/chend1.c:457 | 行為相同 | `pos_y` 同樣複製 `data_fd2_chapter_ch10_end_scene_char_pos_y_table`（0x5211E）：`LEA EDI,[ESP+0xc]`、`MOV ESI,0x5211e`、`MOVSD`、`MOVSD`、`MOVSW`、`MOVSB` |
| 00023623-00023628 | src/field/chend1.c:459-460 | 行為相同 | `fd2_play_palette_fade_to_black()`（0x1F882）、`fd2_clear_all_chars_acted_flag()`（0x13536）：沒有參數的直接呼叫，順序與原版相同（兩次複製都在淡出之前） |
| 0002362d-00023657 | src/field/chend1.c:462-467 | 行為相同 | `i` 從 0（`XOR EAX,EAX`）起，先跳到測試；`CMP EAX,0xb`／`JL` 是有號比較，上限 `(int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table)` 等於 11，執行 11 次（0～0xA），不會 0 次。元素位址 `i * 0x50`（`SHL 2`、`ADD`、`SHL 4`）加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr` 的值）；`pos_x[i]`（[ESP+EAX]）寫 +0x00 `pos_x`，`pos_y[i]`（[ESP+EAX+0xC]）寫 +0x01 `pos_y`，+0x03 `facing` 寫 2（`FACING_UP`），都是 byte 寫入 |
| 00023659-0002366a | src/field/chend1.c:471-474 | 行為相同 | `unit = data_fd2_battle_runtime_char_array_ptr + 0x32`：讀一次指標值再 `ADD EAX,0xfa0`（0x32 × 0x50），經同一個暫存器 byte 寫 +0x00 `pos_x` = 0xF、+0x01 `pos_y` = 0x23、+0x26 `status_turns[STATUS_PARALYSIS]` = 0 |
| 0002366e-0002367f | src/field/chend1.c:475-478 | 行為相同 | 槽 0x33：重讀指標、`ADD EAX,0xff0`（0x33 × 0x50），`pos_x` = 0xE、`pos_y` = 0x23、`status_turns[STATUS_PARALYSIS]` = 0 |
| 00023683-00023694 | src/field/chend1.c:479-482 | 行為相同 | 槽 0x34：重讀指標、`ADD EAX,0x1040`（0x34 × 0x50），`pos_x` = 0x10、`pos_y` = 0x23、+0x05 `flags` 整個 byte 寫 0 |
| 00023698-000236a2 | src/field/chend1.c:483-484 | 行為相同 | 槽 5：重讀指標、`ADD EAX,0x190`（5 × 0x50），+0x05 `flags` 整個 byte 寫 0 |
| 000236a6-000236e2 | src/field/chend1.c:486-492 | 行為相同 | 七次 dword 立即數寫入，順序相同：[0x51A83] `data_fd2_battle_cursor_overlay_mode` = 0（`CURSOR_OVERLAY_NONE`）、[0x53AA9] `data_fd2_battle_view_window_origin_x` = 9、[0x53AAD] `..._origin_y` = 0x22、[0x53AB1] `data_fd2_battle_cursor_world_x` = 9、[0x53AB5] `..._world_y` = 0x22、[0x53AB9] `data_fd2_battle_cursor_screen_x` = 0、[0x53ABD] `..._screen_y` = 0 |
| 000236ec-00023705 | src/field/chend1.c:494-496 | 行為相同 | `fd2_composite_battle_frame(1)`（0x11CAC，`PUSH 1`、`ADD ESP,4`）、`fd2_play_palette_fade_in()`（0x1F525）、`delay(200)`（0x375B2，`PUSH 0xc8`、`ADD ESP,4`）：cdecl，呼叫端清除參數 |
| 00023708-0002372c | src/field/chend1.c:498-499 | 行為相同 | `fd2_display_dialog_scene(data_fd2_current_chapter_text_ptr, 4, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1)`：由右往左推入 1、0x13、0x4A、0x4C、0xCD、0x140、0xA0000、4，最後推入 [0x53A79] 的 dword 值；呼叫 0x15F84，9 個參數 `ADD ESP,0x24`；回傳值不用 |
| 0002372f-00023740 | src/field/chend1.c:500-501 | 行為相同 | [0x51A83] 再寫 0（`CURSOR_OVERLAY_NONE`）；`fd2_cutscene_event_trigger(0x25)`（0x1366A，`PUSH 0x25`、`ADD ESP,4`） |
| 00023743-00023767 | src/field/chend1.c:503-504 | 行為相同 | 同第 4 頁的呼叫，頁編號 5（`PUSH 0x5`），其餘 8 個參數相同，`ADD ESP,0x24` |
| 0002376a-00023780 | src/field/chend1.c:505-507 | 行為相同 | `fd2_save_runtime_char_to_template()`（0x11506）先於兩次招募；`fd2_init_runtime_char_from_base_growth(CHAR_SOPHIA)`（`PUSH 0xb`）、`(CHAR_LAITEN)`（`PUSH 0x6`），呼叫 0x112A5，各 `ADD ESP,4` |
| 00023783-0002378f | src/field/chend1.c:508-509 | 行為相同 | int32 的 `data_fd2_chapter_current_chapter_id`（0x53C03）`INC dword` 加 1；`ADD ESP,0x18`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 釋放框架並還原暫存器 |
