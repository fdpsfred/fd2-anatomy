# fd2_inventory_selection_modal_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b932-0001b943 | src/ui_menu/status.c:553-556 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI；`MOV EBX,[ESP+0x10]`：第 1 個參數（入口 +4，角色索引），`MOV EDI,[ESP+0x14]`：第 2 個參數（入口 +8，`usable_only`）。cdecl，呼叫者清除。重建版與原版同為 50 條指令，逐條相同 |
| 0001b947-0001b950 | src/ui_menu/status.c:558-559 | 行為相同 | 以 EBX 呼叫 fd2_open_status_screen_with_slide_in（0x17E0B，cdecl 一個參數）；0x53C57 `data_fd2_ui_menu_cursor_idx` 寫入 0 |
| 0001b95a-0001b968 | src/ui_menu/status.c:560-562 | 行為相同 | 推入 EDI、EBX 呼叫 fd2_inventory_grid_input_step（0x1B9DE，cdecl 兩個參數），結果放 ESI；`TEST EAX,EAX`、`JZ 0x1B95A`：回傳 0（`INVENTORY_SELECT_PENDING`）時再呼叫 |
| 0001b96a-0001b98d | src/ui_menu/status.c:564-571 | 行為相同 | `XOR EBX,EBX` 後 `JMP` 先到測試；本體推入 0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr`、0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr`、0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr` 的值與 EBX，呼叫 fd2_render_status_screen_slide_frame（0x18409，cdecl 四個參數），`INC EBX`；`CMP EBX,0xB`、`JLE`：有號，畫格 0 到 0xB 共 12 次，src/ 寫成 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1` 產生同一個比較常數 |
| 0001b98f-0001b9a4 | src/ui_menu/status.c:573-574 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、0x53C5F 的值、0xA0000（`SCREEN_BASE`）呼叫 memmove（0x373C4）：畫面還原成快照 |
| 0001b9a7-0001b9ce | src/ui_menu/status.c:575-577 | 行為相同 | 依序以 0x53C5B、0x53C5F、0x53C63 的值各呼叫一次 free（0x37416），順序相同；三個全域釋放後都不清 0 |
| 0001b9d1-0001b9dd | src/ui_menu/status.c:579-580 | 行為相同 | `CMP ESI,-1`（`INVENTORY_SELECT_CANCELLED`）、`SETNZ AL`、`MOVZX EAX,AL`：取消回傳 0，否則回傳 1；還原 EDI、ESI、EBX 後 `RET` |
