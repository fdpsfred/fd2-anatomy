# fd2_equip_unequip_inventory_menu

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001bffe-0001c00b | src/ui_menu/status.c:933-937 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI；`MOV EBX,[ESP+0x10]`：參數（入口 +4，角色索引）放 EBX。cdecl，呼叫者清除 |
| 0001c00f-0001c018 | src/ui_menu/status.c:939-940 | 行為相同 | 以 EBX 呼叫 fd2_open_status_screen_with_slide_in（0x17E0B，cdecl 一個參數）；0x53C57 `data_fd2_ui_menu_cursor_idx` 寫入 0 |
| 0001c022-0001c031 | src/ui_menu/status.c:943-945 | 行為相同 | 推入 0、EBX 呼叫 fd2_inventory_grid_input_step（0x1B9DE，cdecl 兩個參數），結果放 ESI；`TEST EAX,EAX`、`JE 0x1C022`：回傳 0（`INVENTORY_SELECT_PENDING`）時再呼叫 |
| 0001c033-0001c041 | src/ui_menu/status.c:947-948 | 行為相同 | 推入 0x53C57 的值、EBX 呼叫 fd2_get_inventory_slot_item_id（0x1B722，cdecl 兩個參數），整個 EAX 放 EDI；在判斷結果之前就取，取消時也取。重建版這裡是 `MOVZX EDI,AL`：ui_menu.h 把這個函式宣告成回傳 uint8，callee 以 `MOVZX EAX,byte [EAX]`（0x1B74C）回傳，EAX 的高位元是 0，兩種寫法的值相同，指令數也相同 |
| 0001c044-0001c047 | src/ui_menu/status.c:950-952 | 行為相同 | `CMP ESI,-1`（`INVENTORY_SELECT_CANCELLED`）、`JE 0x1C0D9`：取消時離開 |
| 0001c04d-0001c058 | src/ui_menu/status.c:953-955 | 行為相同 | 以 EBX 呼叫 fd2_count_occupied_inventory_slots（0x1B8A6，cdecl 一個參數），`TEST EAX,EAX`、`JE 0x1C0D9`：回傳 0 時離開 |
| 0001c05e-0001c06a | src/ui_menu/status.c:956 | 行為相同 | 推入 EDI、EBX 呼叫 fd2_check_job_can_equip_item（0x1C1C3，cdecl 兩個參數），`TEST EAX,EAX`、`JE 0x1C022`：不能裝備時回到選擇 |
| 0001c06c-0001c081 | src/ui_menu/status.c:957-958 | 行為相同 | 推入 0x53C57 的值、EBX 呼叫 fd2_equip_item_in_slot（0x1C142，cdecl 兩個參數）；以 EBX 呼叫 fd2_recalculate_combat_stats（0x1B750） |
| 0001c084-0001c099 | src/ui_menu/status.c:959-960 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、0xA0000（`SCREEN_BASE`）、0x53A49 `data_fd2_graphics_work_area_ptr` 的值呼叫 memmove（0x373C4）：畫面複製到工作區的開頭 |
| 0001c09c-0001c0b9 | src/ui_menu/status.c:961-964 | 行為相同 | 推入工作區、EBX 呼叫 fd2_render_status_screen_static_layout（0x17EEF）；推入工作區、−1（`INVENTORY_GRID_NO_HIGHLIGHT`）、EBX 呼叫 fd2_render_inventory_item_grid（0x184C0） |
| 0001c0bc-0001c0d4 | src/ui_menu/status.c:965-968 | 行為相同 | 推入 0xFA00、工作區、0xA0000 呼叫 memmove：工作區複製回畫面；`JMP 0x1C022` 回到選擇 |
| 0001c0d9-0001c0fc | src/ui_menu/status.c:971-977 | 行為相同 | `XOR EBX,EBX` 後 `JMP` 先到測試；本體推入 0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr`、0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr`、0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr` 的值與 EBX，呼叫 fd2_render_status_screen_slide_frame（0x18409，cdecl 四個參數），`INC EBX`；`CMP EBX,0xB`、`JLE`：有號，畫格 0 到 0xB 共 12 次。src/ 寫成 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1`，重建版同為 `CMP EBX,0xB`、`JLE` |
| 0001c0fe-0001c113 | src/ui_menu/status.c:979-980 | 行為相同 | 推入 0xFA00、0x53C5F 的值、0xA0000 呼叫 memmove：畫面還原成快照 |
| 0001c116-0001c13d | src/ui_menu/status.c:981-984 | 行為相同 | 以 0x53C5B、0x53C5F、0x53C63 的值各呼叫一次 free（0x37416）；最後一次之後 `JMP 0x10C49`：共用結尾 fd2_noop_stub_c49（`ADD ESP,4` 清掉 free 的參數、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版與原版同為 87 條指令，只有 0x1C03F 一條不同 |
