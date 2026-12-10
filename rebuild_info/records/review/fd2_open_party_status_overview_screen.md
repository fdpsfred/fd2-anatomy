# fd2_open_party_status_overview_screen

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b1e7-0001b1f4 | src/ui_menu/status.c:425-431 | 行為相同 | 入口 `PUSH 0x2C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,4` 配置一個區域變數（按鍵旗標的 byte）。EBP 沒有保存也沒有寫入。沒有參數，cdecl |
| 0001b1f7-0001b215 | src/ui_menu/status.c:433-434 | 行為相同 | 兩次 `PUSH 0xFA00`（`SCREEN_SIZE`）呼叫 malloc（0x36D16）：第一個結果放 EBX 與 EDI（快照），第二個放 ESI（面板）；都不檢查是否為 0 |
| 0001b217-0001b224 | src/ui_menu/status.c:435 | 行為相同 | 推入 0xFA00、0、EBX 呼叫 memset（0x375C0）：快照清成 0 |
| 0001b227-0001b24c | src/ui_menu/status.c:437-440 | 行為相同 | 由右到左推入 0x53AAD `data_fd2_battle_view_window_origin_y` 的值、0x53AA9 `_origin_x` 的值、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、0x53A49 `data_fd2_graphics_work_area_ptr` 的值加 0x8088（`WORK_AREA_VIEW_OFFSET`），呼叫 fd2_composite_battle_tile_map（0x11EEE，cdecl 六個參數） |
| 0001b24f-0001b24f | src/ui_menu/status.c:441 | 行為相同 | 呼叫 fd2_composite_all_chars_overlay（0x127A9，沒有參數） |
| 0001b254-0001b27f | src/ui_menu/status.c:442-443 | 行為相同 | 推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8、工作區加 0x8088、0x140（`SCREEN_PITCH`）、EBX 加 0x504（`BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0，六個堆疊參數）：戰場視窗複製到快照的同一個畫面位置 |
| 0001b282-0001b28d | src/ui_menu/status.c:444 | 行為相同 | 推入 0x140、ESI 呼叫 fd2_render_party_status_overview_content（0x1B41D，cdecl 兩個參數） |
| 0001b290-0001b292 | src/ui_menu/status.c:446 | 行為相同 | `XOR EBX,EBX` 後 `JMP 0x1B2E9` 先到測試 |
| 0001b294-0001b2a5 | src/ui_menu/status.c:447-448 | 行為相同 | 推入 0xFA00、EDI、0x53A49 的值呼叫 memmove（0x373C4）：快照複製到工作區的開頭 |
| 0001b2a8-0001b2cd | src/ui_menu/status.c:449-452 | 行為相同 | 各推入 EBX（畫格）、ESI（面板），依序呼叫 fd2_slide_panel_step_right_main（0x1AF99）、fd2_slide_panel_step_top_small（0x1B019）、fd2_slide_panel_step_bottom_main（0x1B0AD）、fd2_slide_panel_step_bottom_small（0x1B14B），都是 cdecl 兩個參數 |
| 0001b2d0-0001b2ec | src/ui_menu/status.c:453-455、446 | 行為相同 | 推入 0xFA00、0x53A49 的值、0xA0000（`SCREEN_BASE`）呼叫 memmove：工作區的開頭複製到畫面；`INC EBX`；`CMP EBX,0xC`（`PARTY_OVERVIEW_SLIDE_FRAME_COUNT`）、`JL`：有號，畫格 0 到 0xB 共 12 次 |
| 0001b2ee-0001b2f3 | src/ui_menu/status.c:457-458 | 行為相同 | 呼叫 fd2_check_keyboard_buffer_nonempty（0x10620），`MOV byte [ESP],AL`：回傳值的低 byte 存進堆疊上的旗標。src/ 的 `key_pending` 是 uint8（行為修正「fd2_open_party_status_overview_screen 等待迴圈比較 BIOS tick 與未寫入的暫存器」） |
| 0001b2f6-0001b300 | src/ui_menu/status.c:459 | 行為相同 | `MOV EBX,0x46C`、`MOVSX EAX,word [EBX]`：BIOS tick 的低 word 有號延伸；`CMP EAX,EBP`、`JE 0x1B37D`：與 EBP 比較，EBP 在本函式中從未寫入，是呼叫者留下的值。src/ 的 `last_tick` 從未指定，重建版同樣編成 `CMP EAX,EBP`（EBP 同樣沒有保存與寫入）。原本不同、已由同一個行為修正 commit 修正：修正前重建版沒有這條比較 |
| 0001b302-0001b307 | src/ui_menu/status.c:460-461 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D）、fd2_update_palette_cycle_anim（0x4DFCC），都沒有參數 |
| 0001b30c-0001b334 | src/ui_menu/status.c:462-466 | 行為相同 | 以同一組六個參數呼叫 fd2_composite_battle_tile_map，再呼叫 fd2_composite_all_chars_overlay |
| 0001b339-0001b34e | src/ui_menu/status.c:467-468 | 行為相同 | 推入 0x1C8、工作區加 0x7964（`WORK_AREA_SCREEN_OFFSET`：畫面左上角在工作區中的位置）呼叫 fd2_render_party_status_overview_content |
| 0001b351-0001b37a | src/ui_menu/status.c:469-471 | 行為相同 | 推入 0xC0、0x138、0x1C8、工作區加 0x8088、0x140、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）呼叫 fd2_blit_rectangle：戰場視窗複製到畫面 |
| 0001b37d-0001b383 | src/ui_menu/status.c:473 | 行為相同 | `MOVZX EAX,byte [ESP]`、`TEST EAX,EAX`、`JE 0x1B2EE`：旗標是 0 時再等一輪；先檢查按鍵再重畫，所以按鍵後還會重畫一次 |
| 0001b389-0001b393 | src/ui_menu/status.c:475-477 | 行為相同 | 呼叫 fd2_clear_keyboard_buffer（0x4E031）；`MOV EBX,0xB` 後 `JMP 0x1B3EA` 先到測試 |
| 0001b395-0001b3ec | src/ui_menu/status.c:478-486、477 | 行為相同 | 與滑入相同的本體，第一個步驟換成 fd2_slide_panel_step_left_main（0x1AF1E）；`DEC EBX`；`TEST EBX,EBX`、`JGE`：有號，畫格 0xB 到 0 共 12 次 |
| 0001b3ee-0001b3fe | src/ui_menu/status.c:488 | 行為相同 | 推入 0xFA00、EDI、0xA0000 呼叫 memmove：畫面還原成快照 |
| 0001b401-0001b410 | src/ui_menu/status.c:489-490 | 行為相同 | 以 EDI、ESI 各呼叫一次 free（0x37416） |
| 0001b413-0001b418 | src/ui_menu/status.c:491-492 | 行為相同 | 呼叫 fd2_clear_keyboard_buffer；`JMP 0x10C49`：共用結尾 fd2_noop_stub_c49（`ADD ESP,4` 釋放區域變數、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的結尾，指令相同、少一條 `JMP`，其餘與原版逐條相同 |
