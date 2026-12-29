# fd2_chapter_event_handler_29__ch17_ice_eye_drop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034ff0-00035008 | src/field/chevt1.c:1783-1785 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）；`PUSH ESI`、`PUSH EDI`，`SUB ESP,0x4` 配置區域陣列 `drop_entry`；`MOV EDI,ESP`、`MOV ESI,0x52745`、`MOVSW`、`MOVSB` 複製 3 byte 初值 {0x00, 0xD5, 0x00}，即 `{ { DROP_ITEM, ITEM_ICE_EYE } }`。唯一的堆疊參數 `stepping_char_id` 由呼叫者清除（cdecl），沒有回傳值 |
| 00035009-0003502d | src/field/chevt1.c:1787-1788 | 行為相同 | 推入眨眼旗標 1、`DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE`、頁 3 與 `data_fd2_current_chapter_text_ptr` 的值（`PUSH [0x53A79]`），`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24`，回傳值不用 |
| 00035030-0003503e | src/field/chevt1.c:1789 | 行為相同 | `MOV EAX,ESP`／`PUSH EAX`（`drop_entry` 的位址）、`PUSH 1`、`PUSH [ESP+0x18]`（`stepping_char_id`），`CALL 0x1AA1D`（`fd2_process_battle_drop_entries`）、`ADD ESP,0xC` |
| 00035041-0003505a | src/field/chevt1.c:1790-1792 | 行為相同 | 推入同樣的固定參數與頁 4 後 `JMP 0x34FB7`，在 fd2_chapter_event_handler_27__ch15_light_eye_drop 的尾段推入 `data_fd2_current_chapter_text_ptr` 的值、呼叫 `fd2_display_dialog_scene`、`ADD ESP,0x24`、`ADD ESP,4`、`POP EDI`、`POP ESI`、`RET`，與本函式的序言對稱；是編譯器合併同一個檔中相同結尾的結果，重建版的跳躍與落點與原版相同 |
