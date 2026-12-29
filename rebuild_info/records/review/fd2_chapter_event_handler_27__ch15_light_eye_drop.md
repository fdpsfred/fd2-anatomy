# fd2_chapter_event_handler_27__ch15_light_eye_drop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034f74-00034f8c | src/field/chevt1.c:1717-1719 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH ESI`、`PUSH EDI` 保存兩個暫存器，`SUB ESP,0x4` 配置區域陣列 `drop_entry`（4 byte 槽中用 3 byte）；`MOV EDI,ESP`、`MOV ESI,0x52742`、`MOVSW`、`MOVSB` 把 3 byte 初值複製進去，是 `drop_record drop_entry[1] = { { DROP_ITEM, ITEM_LIGHT_EYE } }` 的區域陣列初始化（初值 {0x00, 0xD3, 0x00} 由編譯器放在常數區）。唯一的堆疊參數 `stepping_char_id` 由呼叫者清除（cdecl），沒有回傳值 |
| 00034f8d-00034f9b | src/field/chevt1.c:1721 | 行為相同 | 由右到左推入：`MOV EAX,ESP`／`PUSH EAX` 是 `drop_entry` 的位址（`(uint32)drop_entry`），`PUSH 1` 是筆數，`PUSH [ESP+0x18]` 是 `stepping_char_id`（入口 +4，經兩個 PUSH、區域槽與前兩個推入後位移 0x18）；`CALL 0x1AA1D`（`fd2_process_battle_drop_entries`）後 `ADD ESP,0xC` 清除 3 個參數 |
| 00034f9e-00034fca | src/field/chevt1.c:1722-1724 | 行為相同 | 推入眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、頁 0xB 與 `[0x53A79]`（`data_fd2_current_chapter_text_ptr` 的值），`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24`，回傳值不用；`ADD ESP,4` 釋放區域陣列、`POP EDI`、`POP ESI`、`RET`。0x34FB7 與 0x34FC5 起的尾段也是處理函式 0x29、0x33、0x37 以 `JMP` 進入的地方，是編譯器合併相同結尾的結果，不改變本函式的行為 |
