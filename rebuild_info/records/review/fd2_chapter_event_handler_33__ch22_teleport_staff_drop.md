# fd2_chapter_event_handler_33__ch22_teleport_staff_drop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003529a-000352b2 | src/field/chevt2.c:178-180 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）；`PUSH ESI`、`PUSH EDI`，`SUB ESP,0x4` 配置區域陣列 `drop_entry`；`MOV EDI,ESP`、`MOV ESI,0x52748`、`MOVSW`、`MOVSB` 複製 3 byte 初值 {0x00, 0x65, 0x00}，即 `{ { DROP_ITEM, ITEM_TELEPORT_STAFF } }`。唯一的堆疊參數 `stepping_char_id` 由呼叫者清除（cdecl），沒有回傳值 |
| 000352b3-000352c1 | src/field/chevt2.c:182 | 行為相同 | `MOV EAX,ESP`／`PUSH EAX`（`drop_entry` 的位址）、`PUSH 1`、`PUSH [ESP+0x18]`（`stepping_char_id`），`CALL 0x1AA1D`（`fd2_process_battle_drop_entries`）、`ADD ESP,0xC` |
| 000352c4-000352dd | src/field/chevt2.c:184-186 | 行為相同 | 推入眨眼旗標 1、`DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE` 與頁 3 後 `JMP 0x34FB7`，在 fd2_chapter_event_handler_27__ch15_light_eye_drop 的尾段推入 `data_fd2_current_chapter_text_ptr` 的值、呼叫 `fd2_display_dialog_scene`、`ADD ESP,0x24`、`ADD ESP,4`、`POP EDI`、`POP ESI`、`RET`，與本函式的序言對稱。那個函式在 src/field/chevt1.c，重建版本函式有自己的同樣七條指令，只差這一條 `JMP` |
