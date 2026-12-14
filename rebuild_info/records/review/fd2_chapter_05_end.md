# fd2_chapter_05_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000231f9-00023205 | src/field/chend1.c:201-210 | 行為相同 | `PUSH 0x50`／`CALL __CHK` 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存區塊複製要用的兩個暫存器，`SUB ESP,0x18` 配置三個 7 byte 區域陣列（各占 8 byte：`facing` 在 [ESP]、`pos_y` 在 [ESP+8]、`pos_x` 在 [ESP+0x10]）。沒有參數、沒有回傳值（`void`），經由 `data_fd2_chapter_end_handler_table` 的 CH05 項（0x51DF9）間接呼叫；呼叫者不使用 EAX |
| 00023208-00023214 | src/field/chend1.c:212 | 行為相同 | `pos_x` 以 7 byte 結構指定複製 `data_fd2_chapter_ch05_end_scene_char_pos_x_table`（0x520CF）：`LEA EDI,[ESP+0x10]`、`MOV ESI,0x520CF`、`MOVSD`、`MOVSW`、`MOVSB`，正好 7 byte，不讀表外的 byte；重建版以同樣的指令與框架位移產生 |
| 00023215-00023221 | src/field/chend1.c:213 | 行為相同 | `pos_y` 同樣複製 `data_fd2_chapter_ch05_end_scene_char_pos_y_table`（0x520D6）：`LEA EDI,[ESP+8]`、`MOV ESI,0x520D6`、`MOVSD`、`MOVSW`、`MOVSB` |
| 00023222-0002322c | src/field/chend1.c:214 | 行為相同 | `facing` 同樣複製 `data_fd2_chapter_ch05_end_scene_char_facing_table`（0x520DD，值是 `enum facing`）：`MOV EDI,ESP`、`MOV ESI,0x520DD`、`MOVSD`、`MOVSW`、`MOVSB` |
| 0002322d-00023251 | src/field/chend1.c:216-217 | 行為相同 | `fd2_setup_chars_and_camera_for_intro((uint32)pos_x, (uint32)pos_y, (uint32)facing, 0, 6, 0x29, 0xc, 8, FACING_DOWN, 6, 4)`：由右往左推入 4、6、0（`FACING_DOWN`）、8、0xC、0x29、6、0，再以 `LEA EAX,[ESP+0x20]`（8 次推入後指向 `facing`）、`LEA EAX,[ESP+0x2C]`（指向 `pos_y`）、`LEA EAX,[ESP+0x38]`（指向 `pos_x`）推入三個陣列位址；11 個參數 cdecl `ADD ESP,0x2C`。第 3 個參數是框架位址（不小於 `FACING_COUNT`），callee 0x23412 以無號比較把它當成每角色面向陣列；第 6 個參數 0x29 不是 `INTRO_NO_EXTRA_CHAR`，所以 callee 另把角色槽 0x29 擺到 (0xC, 8)、面向 `FACING_DOWN` |
| 00023254-00023278 | src/field/chend1.c:218-219 | 行為相同 | `fd2_display_dialog_scene(data_fd2_current_chapter_text_ptr, 9, SCREEN_BASE, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR, DIALOG_TEXT_SHADOW_COLOR, DIALOG_TEXT_BG_COLOR, DIALOG_LINE_HEIGHT, 1)`：由右往左推入 1、0x13、0x4A、0x4C、0xCD、0x140、0xA0000、9，最後推入 [0x53A79]（`data_fd2_current_chapter_text_ptr` 的 dword 值），9 個參數 cdecl `ADD ESP,0x24` |
| 0002327b-00023282 | src/field/chend1.c:220 | 行為相同 | `fd2_init_runtime_char_from_base_growth(CHAR_MARIN)`：`PUSH 0xA`、`CALL`、`ADD ESP,4`。原版 0x2327D 起的尾段也是 fd2_chapter_08_end 從 0x235B7 跳入的共用尾段（那條路徑自己推入角色編號）；重建版的編譯器同樣把 fd2_chapter_08_end 的結尾（`PUSH 5`／`JMP`）併進這段尾段，與原版相同 |
| 00023285 | src/field/chend1.c:221 | 行為相同 | `fd2_save_runtime_char_to_template()`：沒有參數的直接呼叫 |
| 0002328a-00023295 | src/field/chend1.c:222-223 | 行為相同 | int32 的 `data_fd2_chapter_current_chapter_id`（0x53C03）`INC dword` 加 1，接著 `ADD ESP,0x18`、`POP EDI`、`POP ESI`、`RET` 釋放框架並還原暫存器。原版 0x2328A 起也是 fd2_chapter_03_end（0x23160、0x231B7）跳入的共用尾段；重建版的編譯器同樣把 fd2_chapter_03_end 兩條路徑的結尾併進這段尾段，與原版相同 |
