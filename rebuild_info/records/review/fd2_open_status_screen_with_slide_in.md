# fd2_open_status_screen_with_slide_in

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017e0b-00017e15 | src/ui_menu/status.c:202-204 | 行為相同 | 入口 `PUSH 0x18`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX（畫格計數）。cdecl、一個堆疊參數在入口 +4，呼叫者清除 |
| 00017e16-00017e47 | src/ui_menu/status.c:206-208 | 行為相同 | 三次 `PUSH 0xFA00`（`SCREEN_SIZE`）呼叫 malloc（0x36D16），結果依序寫入 0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr`、0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr`、0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr`；都不檢查是否為 0 |
| 00017e4c-00017e61 | src/ui_menu/status.c:210-211 | 行為相同 | 推入 0xFA00、0xA0000（`SCREEN_BASE`）、0x53C5F 的值呼叫 memmove（0x373C4）：畫面存進快照 |
| 00017e64-00017e7a | src/ui_menu/status.c:212-213 | 行為相同 | 推入 0xFA00、0x53C5F 的值、0x53C63 的值呼叫 memmove：快照複製到合成目標 |
| 00017e7d-00017e8c | src/ui_menu/status.c:215-216 | 行為相同 | 推入 0x53C63 的值、參數（`[ESP+0xC]`，PUSH 之後是入口 +4）呼叫 fd2_render_status_screen_static_layout（0x17EEF，cdecl 兩個參數） |
| 00017e8f-00017ea0 | src/ui_menu/status.c:217-218 | 行為相同 | 推入 0x53C63 的值、−1（`INVENTORY_GRID_NO_HIGHLIGHT`）、參數呼叫 fd2_render_inventory_item_grid（0x184C0，cdecl 三個參數） |
| 00017ea3-00017ea8 | src/ui_menu/status.c:220 | 行為相同 | `MOV EBX,0xB`（`STATUS_SLIDE_FRAME_COUNT - 1`）後 `JMP 0x17EC6` 先到測試 |
| 00017eaa-00017ec5 | src/ui_menu/status.c:225-229 | 行為相同 | 推入 0x53C5F 的值、0x53C63 的值、0x53C5B 的值、EBX 呼叫 fd2_render_status_screen_slide_frame（0x18409，cdecl 四個參數），`DEC EBX` |
| 00017ec6-00017ec8 | src/ui_menu/status.c:220、231-232 | 行為相同 | `TEST EBX,EBX`、`JL 0x17EE8`：有號，計數小於 0 時離開迴圈，跳到共用結尾 fd2_wrapper_clear_keyboard_buffer（清除鍵盤緩衝區、`POP EBX`、`RET`）。src/ 的 `frame >= 0`（int）相同，畫格 0xB 到 0 共 12 次 |
| 00017eca-00017ee6 | src/ui_menu/status.c:221-224 | 行為相同 | `CMP EBX,0xB`、`JE`；`CMP EBX,5`、`JNE 0x17EAA`：畫格是 0xB 或 5 時推入 1、5（`COMMON_SFX_PANEL_SLIDE_IN`）、0x53EEC `data_fd2_audio_fdother_sfx_bank_buf_ptr` 的值呼叫 fd2_play_sfx_with_handle（0x25A96，cdecl 三個參數），之後 `JMP 0x17EAA` 畫這一格。重建版的迴圈逐條相同，結尾是自己的 `CALL fd2_clear_keyboard_buffer`、`POP EBX`、`RET`（原版這三條是共用結尾，接在本函式之後） |
