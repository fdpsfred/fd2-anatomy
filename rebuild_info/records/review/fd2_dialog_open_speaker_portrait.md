# fd2_dialog_open_speaker_portrait

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001956b-00019576 | src/rsrc/rsrc.c:525-528 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX，`MOV EBX,[ESP+8]`：參數（入口 +4，肖像編號）放 EBX。cdecl，呼叫者清除 |
| 0001957a-000195ab | src/rsrc/rsrc.c:530-532 | 行為相同 | 三次 `PUSH 0xFA00`（`SCREEN_SIZE`）呼叫 malloc（0x36D16），結果依序寫入 0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr`、0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr`、0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr`；都不檢查是否為 0 |
| 000195b0-000195c5 | src/rsrc/rsrc.c:534-535 | 行為相同 | 推入 0xFA00、0xA0000（`SCREEN_BASE`）、0x53C5F 的值呼叫 memmove（0x373C4）：把畫面存進快照 |
| 000195c8-000195de | src/rsrc/rsrc.c:536-537 | 行為相同 | 推入 0xFA00、0x53C5F 的值、0x53C63 的值呼叫 memmove：快照複製到合成目標 |
| 000195e1-000195f9 | src/rsrc/rsrc.c:539-540 | 行為相同 | 由右到左推入 5（`DIALOG_FRAME_ROWS`）、0x13（`DIALOG_FRAME_COLS`）、0x70（`DIALOG_FRAME_BOTTOM_ROW`）、5（欄）、0x140（`SCREEN_PITCH`）、0x53C63 的值，呼叫 fd2_assemble_dialog_frame_layered（0x168B6，cdecl 六個參數） |
| 000195fc-00019660 | src/rsrc/rsrc.c:542-554 | 行為相同 | EBX 依序與 0x80～0x84（`UNIT_WEAPON_SHOP_SPEAKER`～`UNIT_MYSTERY_SHOP_SPEAKER`）比較，相等時把 0x10BB、0x6AB、0xF63、0x576、0xE3C 寫入 0x53C67 `data_fd2_dialog_active_portrait_blit_offset`，都不相等時寫入 0x9017（`DIALOG_PORTRAIT_POS_BOTTOM`）。五個值是列 × 0x140 + 欄：13 × 320 + 123、5 × 320 + 107、12 × 320 + 99、4 × 320 + 118、11 × 320 + 124，src/ 的 `PIXEL_ADDR(0, SCREEN_PITCH, 欄, 列)` 算出同樣的常數 |
| 0001966a-0001967e | src/rsrc/rsrc.c:556-558 | 行為相同 | 推入 EBX、0x53A85 `data_fd2_portrait_sprite_buf_ptr` 的值、0x51A70 `data_fd2_string_resource_filename_dato_dat`，呼叫 fd2_load_dat_resource（0x111BA），結果寫入 0x53A85 |
| 00019683-0001969f | src/rsrc/rsrc.c:560-564 | 行為相同 | `MOVZX EBX,byte [EAX]`、`ADD EAX,EBX`：緩衝區位址加上它第一個 byte（零延伸）；推入 0x140、這個位址、0x53C63 的值加 0x53C67 的值，呼叫 fd2_dialog_sprite_blit_mirrored（0x4E8E1，三個堆疊參數） |
| 000196a2-000196c7 | src/rsrc/rsrc.c:566-571 | 行為相同 | `MOV EBX,5` 後 `JMP 0x196C5` 先到測試；本體推入 0x53C63 的值、0x53C5B 的值、`IMUL EAX,EBX,0xD`（`DIALOG_SLIDE_ROWS_PER_FRAME`）加 0x70，呼叫 fd2_slide_panel_down_step（0x1974C，cdecl 三個參數），`DEC EBX`；`TEST EBX,EBX`、`JGE`：有號計數 5 到 0 共 6 次，src/ 的 `frame >= 0`（int）相同 |
| 000196c9-000196ca | src/rsrc/rsrc.c:572 | 行為相同 | `POP EBX`、`RET` 不清除參數。重建版與原版 84 條指令逐條相同 |
