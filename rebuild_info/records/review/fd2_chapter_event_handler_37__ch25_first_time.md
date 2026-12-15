# fd2_chapter_event_handler_37__ch25_first_time

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000353da-000353f2 | src/field/chevt2.c:383-385 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）；`PUSH ESI`、`PUSH EDI`，`SUB ESP,0x4` 配置區域陣列 `drop_entry`；`MOV EDI,ESP`、`MOV ESI,0x5274B`、`MOVSW`、`MOVSB` 複製 3 byte 初值 {0x00, 0x0B, 0x00}，即 `{ { DROP_ITEM, ITEM_FLAME_DRAGON_SWORD } }`，在條件判斷之前、每次進入都做。唯一的堆疊參數 `event_arg` 由呼叫者清除（cdecl），沒有回傳值 |
| 000353f3-00035406 | src/field/chevt2.c:387-388 | 行為相同 | `CMP dword [ESP+0x10],0`／`JNZ 0x35478`：`event_arg` 不是 0 時跳過整段事件；`MOV EAX,[0x53AD5]` 載入 `data_fd2_field_map_tile_event_consumed_flags_ptr`，`CMP byte [EAX],0`／`JNZ 0x35478`：第 0 個旗標 byte 不是 0 時跳過。src/ 以 `&&` 短路、旗標寫成 `!ptr[0]`，產生同樣的 `CMP byte` |
| 00035408-0003542c | src/field/chevt2.c:389-390 | 行為相同 | 推入眨眼旗標 1、`DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE`、頁 0（`PUSH 0`）與 `data_fd2_current_chapter_text_ptr` 的值，`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24`，回傳值不用 |
| 0003542f-0003543d | src/field/chevt2.c:391-392 | 行為相同 | `PUSH [ESP+0x10]`（`event_arg`，此時為 0）、`PUSH 0x11`，`CALL 0x28A6C`（`fd2_play_full_combat_cinematic(0x11, event_arg)`）、`ADD ESP,8`；`CALL 0x1DB65`（`fd2_play_death_animation_and_mark_dead()`，無參數） |
| 00035442-0003544e | src/field/chevt2.c:393 | 行為相同 | `PUSH 0x11`、`CALL 0x3453E`（`fd2_check_char_is_dead`）、`ADD ESP,4`；`TEST EAX,EAX`／`JZ 0x35478`：回傳 0 時跳過，與 `!= 0` 相同 |
| 00035450-00035475 | src/field/chevt2.c:394-397 | 行為相同 | `MOV EAX,[0x53AD5]`、`MOV byte [EAX],1`：第 0 個格事件旗標設成 1（byte 寫入）；`CALL 0x12263`（`fd2_tick_tile_event_animations()`）；`PUSH 1`、`CALL 0x11CAC`（`fd2_composite_battle_frame(1)`）、`ADD ESP,4`；`MOV EAX,ESP`／`PUSH EAX`（`drop_entry` 的位址）、`PUSH 1`、`PUSH [ESP+0x18]`（`event_arg`），`CALL 0x1AA1D`（`fd2_process_battle_drop_entries`）、`ADD ESP,0xC` |
| 00035478-00035482 | src/field/chevt2.c:399-402 | 行為相同 | 所有路徑在這裡會合：`MOV dword [0x53EC8],0` 清除 `data_fd2_battle_pending_xp_credit`（32 位元寫入）；`JMP 0x34FC5` 進 fd2_chapter_event_handler_27__ch15_eye_gem_drop 的 `ADD ESP,4`、`POP EDI`、`POP ESI`、`RET`，與本函式的序言對稱。那個函式在 src/field/chevt1.c，重建版本函式有自己的同樣四條指令，只差這一條 `JMP` |
