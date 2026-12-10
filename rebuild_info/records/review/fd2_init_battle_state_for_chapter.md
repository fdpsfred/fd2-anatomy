# fd2_init_battle_state_for_chapter

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000205da-000205e4 | src/battle/btl_init.c:25-26 | 行為相同 | 入口 `PUSH 0x14`、`CALL __CHK` 是編譯器的堆疊探測；`PUSH EBX`（本體不用 EBX，保存是為了與共用結尾的 `POP EBX` 相配）。沒有參數，cdecl。重建版同樣保存 EBX |
| 000205e5-000205ef | src/battle/btl_init.c:27-28 | 行為相同 | 0x51A83 `data_fd2_battle_cursor_overlay_mode` 寫入 0（`CURSOR_OVERLAY_NONE`），0x53ECC `data_fd2_battle_end_code` 寫入 0（`BATTLE_END_CONTINUE`），都是 dword |
| 000205f9-00020604 | src/battle/btl_init.c:29 | 行為相同 | 以 0x53C03 `data_fd2_chapter_current_chapter_id` 的值呼叫 fd2_load_chapter_battle_data（0x1088D，cdecl 一個參數） |
| 00020607-00020616 | src/battle/btl_init.c:30-31 | 行為相同 | 推入 0x20（`TILE_EVENT_FLAGS_SIZE`）、0、0x53AD5 `data_fd2_field_map_tile_event_consumed_flags_ptr` 的值呼叫 memset（0x375C0） |
| 00020619-0002064b | src/battle/btl_init.c:32-37 | 行為相同 | 六個 dword 全域依序寫入 0：0x53AA9 `data_fd2_battle_view_window_origin_x`、0x53AAD `_origin_y`、0x53AB1 `data_fd2_battle_cursor_world_x`、0x53AB5 `_world_y`、0x53AB9 `data_fd2_battle_cursor_screen_x`、0x53ABD `_screen_y` |
| 00020655-0002065c | src/battle/btl_init.c:38 | 行為相同 | `PUSH 1` 呼叫 fd2_composite_battle_frame（0x11CAC，cdecl 一個參數） |
| 0002065f-00020669 | src/battle/btl_init.c:39-40 | 行為相同 | 0x51A83 寫入 1（`CURSOR_OVERLAY_CURSOR_ONLY`）；呼叫 fd2_play_palette_fade_in（0x1F525，沒有參數） |
| 0002066e-00020678 | src/battle/btl_init.c:41-43 | 行為相同 | 0x53BEF `data_fd2_battle_turn_counter` 寫入 1；`JMP 0x17EE8`：共用結尾 fd2_wrapper_clear_keyboard_buffer（`CALL fd2_clear_keyboard_buffer`、`POP EBX`、`RET`）。src/ 寫成呼叫 fd2_clear_keyboard_buffer 後返回，重建版是自己的 `CALL`、`POP EBX`、`RET`，執行的指令比原版少一條 `JMP`，內容相同 |
