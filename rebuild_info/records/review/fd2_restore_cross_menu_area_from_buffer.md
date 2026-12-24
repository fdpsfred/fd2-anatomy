# fd2_restore_cross_menu_area_from_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017643-0001764e | src/dialog/dialog.c:712-715 | 行為相同 | 編譯器序言：`PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測與 `PUSH EBX`、`PUSH ESI`（保存列索引與目的列指標用的兩個暫存器），src/ 沒有對應的敘述；重建版的探測量同為 0x18。函式沒有參數，不讀傳入的暫存器或入口 ESP 以上的堆疊槽，沒有回傳值；兩個呼叫者（fd2_open_cross_menu_with_slide、fd2_close_cross_menu_with_slide）都不傳引數。重建版整個函式的 42 條指令與原版逐條相同 |
| 0001764f-00017681 | src/dialog/dialog.c:717-720 | 行為相同 | `MOV EAX,[0x53AB9]`、`DEC EAX`、`IMUL ESI,EAX,0x18` 是（data_fd2_battle_cursor_screen_x − 1）× `TILE_SIZE`；`MOV EAX,[0x53A49]`、`ADD EAX,0x8088`、`ADD ESI,EAX` 加上 data_fd2_graphics_work_area_ptr + `WORK_AREA_VIEW_OFFSET`；`MOV EDX,[0x53ABD]`、`DEC EDX` 之後的 `SHL`／`ADD`／`SUB`（×5、×19、×0x4C0、×0x2AC0）是（data_fd2_battle_cursor_screen_y − 1）× `TILE_SIZE * WORK_AREA_PITCH`（0x18 × 0x1C8），`ADD ESI,EAX` 加進目的列指標。三個全域都是 32 位元讀取，乘法與加法都是 32 位元，座標為 0 時減 1 得 −1，兩邊同樣往前退一格。沒有記憶體寫入 |
| 00017683-00017685 | src/dialog/dialog.c:722 | 行為相同 | `XOR EBX,EBX` 是 `row = 0`；`JMP 0x176AC` 先到迴圈條件，第一次不經過遞增 |
| 00017687-000176a2 | src/dialog/dialog.c:723-724 | 行為相同 | `PUSH 0x48`（第 3 個引數 n = `CROSS_MENU_AREA_BACKUP_WIDTH`）；`MOV EAX,EBX`、`SHL EAX,3`、`LEA EDX,[EBX+EAX]`、`SHL EDX,3`（row × 0x48）、`MOV EAX,[0x53A71]`、`ADD EAX,EDX`、`PUSH EAX`（第 2 個引數 src = data_fd2_cross_menu_area_backup_buffer + row × `CROSS_MENU_AREA_BACKUP_WIDTH`）；`PUSH ESI`（第 1 個引數 dst = 工作區的目的列）；`CALL 0x373C4`（memmove）、`ADD ESP,0xC` 由呼叫者清除三個引數。緩衝區指標每圈從全域重讀一次，不檢查 NULL，兩邊相同。每圈只寫工作區的 0x48 byte，備份緩衝區只讀不寫、不釋放 |
| 000176a5 | src/dialog/dialog.c:725 | 行為相同 | `ADD ESI,0x1C8`：目的列指標前進一列 `WORK_AREA_PITCH` |
| 000176ab-000176af | src/dialog/dialog.c:722 | 行為相同 | `INC EBX` 是 `row++`；`CMP EBX,0x48`、`JL 0x17687` 是有號比較，`row < CROSS_MENU_AREA_BACKUP_HEIGHT` 時繼續，src/ 的 `row` 是 int，同為有號。`row` 從 0 起，固定 0x48 次，沒有 0 次的情形 |
| 000176b1-000176b3 | src/dialog/dialog.c:727 | 行為相同 | `POP ESI`、`POP EBX` 還原序言保存的暫存器，`RET` 不帶數值；EAX 留著最後一次 memmove 的回傳值，呼叫者不讀 |
