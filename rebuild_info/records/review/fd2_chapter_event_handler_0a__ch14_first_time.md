# fd2_chapter_event_handler_0a__ch14_first_time

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034e3b-00034e40 | src/field/chevt1.c:1683-1685 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；唯一的堆疊參數 `event_arg` 本體不讀（src/ 以 `(void)event_arg` 表示），cdecl 由呼叫者清除；函式沒有保存任何 callee-saved 暫存器，也沒有回傳值 |
| 00034e45-00034e50 | src/field/chevt1.c:1687 | 行為相同 | `MOV EAX,[0x53AD5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`）的指標值；`MOVZX EAX,byte ptr [EAX+0x10]` 讀第 0x10 項，零延伸與 `uint8` 相符；`TEST EAX,EAX`／`JNZ 0x34E8F` 在不為 0 時直接跳到 RET，對應 `[0x10] == 0` 才執行本體 |
| 00034e52-00034e5c | src/field/chevt1.c:1688 | 行為相同 | 由右往左 `PUSH EAX`（此時 EAX 經 0x34E4E-0x34E50 確定為 0，即 `AI_CLASS_ATTACK_SEEK_ADVANCE`；編譯器重用已知為 0 的暫存器，與 src/ 寫成 enum 常數的建置相同）、`PUSH 0x47`、`PUSH 0x10`，`CALL 0x3419C` 呼叫 `fd2_set_combat_aux_block_byte_d_low4_for_char_range(0x10, 0x47, AI_CLASS_ATTACK_SEEK_ADVANCE)`，`ADD ESP,0xC` 清除三個參數；回傳值不用；0x10 ≤ 0x47，callee 的有號迴圈寫入 0x38 個角色槽 |
| 00034e5f-00034e83 | src/field/chevt1.c:1689-1690 | 行為相同 | 由右往左推 9 個參數：`1`（肖像眨眼旗標）、`0x13`（`DIALOG_LINE_HEIGHT`）、`0x4A`（`DIALOG_TEXT_BG_COLOR`）、`0x4C`（`DIALOG_TEXT_SHADOW_COLOR`）、`0xCD`（`DIALOG_TEXT_FILL_COLOR`）、`0x140`（`SCREEN_PITCH`）、`0xA0000`（`SCREEN_BASE`）、段落 `1`，最後 `PUSH dword ptr [0x53A79]` 推 `data_fd2_current_chapter_text_ptr` 的指標值；`CALL 0x15F84` 呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24` 清除 9 個參數，回傳值不用 |
| 00034e86-00034e8b | src/field/chevt1.c:1691 | 行為相同 | 呼叫後 EAX 已被改寫，`MOV EAX,[0x53AD5]` 重新讀指標值；`MOV byte ptr [EAX+0x10],0x1` 把第 0x10 項寫成 1，之後再進入本函式會在 0x34E50 直接返回 |
| 00034e8f | src/field/chevt1.c:1692-1693 | 行為相同 | `RET`：兩條路徑共用的結尾，bare RET 由呼叫者清除參數；EAX 不是回傳值 |
