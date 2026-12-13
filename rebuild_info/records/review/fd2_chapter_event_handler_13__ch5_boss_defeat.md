# fd2_chapter_event_handler_13__ch5_boss_defeat

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034716-00034721 | src/field/chevt1.c:807-812 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX` 保存迴圈計數器用的 EBX，`SUB ESP,0x4` 配置 1 byte 的旗標 `any_alive`（框架 −8）；唯一的堆疊參數 `event_arg` 本體沒有讀取（`(void)event_arg`），由呼叫者清除（cdecl），沒有回傳值 |
| 00034724-00034724 | src/field/chevt1.c:814 | 行為相同 | `MOV byte [ESP],0x0`：在呼叫任何 callee 之前把 `any_alive` 設成 0，byte 大小的寫入 |
| 00034728-00034733 | src/field/chevt1.c:815 | 行為相同 | 由右到左 `PUSH 7`（`AI_CLASS_ESCAPE_AT_TILE`）、`PUSH 0x24`、`PUSH 7` 後 `CALL 0x3419C`（`fd2_set_combat_aux_block_byte_d_low4_for_char_range`），三個參數依序是起始索引 7、結束索引 0x24（含）與 AI 行為類別 7；`ADD ESP,0xC` 由本函式清除三個參數（cdecl）；回傳值不使用 |
| 00034736-0003475a | src/field/chevt1.c:816-817 | 行為相同 | 由右到左推入 9 個參數：眨眼旗標 1、`DIALOG_LINE_HEIGHT`（0x13）、`DIALOG_TEXT_BG_COLOR`（0x4A）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、`DIALOG_TEXT_FILL_COLOR`（0xCD）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE`（0xA0000）、段落編號 8，最後 `PUSH dword [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的值；`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數（cdecl）；回傳值不使用 |
| 0003475d-0003477b | src/field/chevt1.c:818-822 | 行為相同 | `MOV EBX,0x7` 設初值後跳到 0x34765 的條件；`CMP EBX,0x25`／`JGE 0x3477D` 是有號比較、不含 0x25，與 `int32 char_idx` 的 `char_idx < 0x25` 相同，迴圈執行 30 次（7～0x24），不會 0 次；`PUSH EBX`、`CALL 0x3453E`（`fd2_check_char_is_dead`）、`ADD ESP,0x4` 以 char_idx 為唯一參數（cdecl，參數型別 `uint32`，值 7～0x24 轉型不變）；`TEST EAX,EAX`／`JNZ 0x34764`：回傳非 0（已死亡）時直接遞增，回傳 0 時 `MOV byte [ESP],0x1` 把 `any_alive` 設成 1 再跳回 0x34764 遞增；沒有提早離開迴圈，與 src/ 相同 |
| 0003477d-00034784 | src/field/chevt1.c:823 | 行為相同 | `MOVZX EAX,byte [ESP]` 零擴展讀 `any_alive`，`CMP EAX,0x1`／`JNZ 0x347AC`：不等於 1 時跳過第二段對話，與 `any_alive == 1` 相同（相等比較沒有號性問題） |
| 00034786-000347a9 | src/field/chevt1.c:824-825 | 行為相同 | 第一個推入的 `PUSH EAX` 是剛比較過、此時必為 1 的旗標值，即眨眼旗標 1；其餘依序推 `DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE`、段落編號 0xB 與 `data_fd2_current_chapter_text_ptr` 的值（`PUSH dword [0x53A79]`）；`CALL 0x15F84`（`fd2_display_dialog_scene`）後 `ADD ESP,0x24` 清除 9 個參數；回傳值不使用 |
| 000347ac-000347b0 | src/field/chevt1.c:826-827 | 行為相同 | 兩條路徑都在這裡會合：`ADD ESP,0x4` 釋放旗標，`POP EBX` 還原 EBX，bare `RET` 由呼叫者清除參數；EAX 不是回傳值 |
