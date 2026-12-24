# fd2_backup_cross_menu_area_to_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000175a9-000175b4 | src/dialog/dialog.c:623-626 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測與 `PUSH EBX`、`PUSH ESI`（保存列索引與來源列指標用的兩個暫存器），由建置選項與編譯器產生，src/ 沒有對應的敘述；重建版的探測量同為 0x18。函式沒有參數，不讀任何傳入暫存器或入口 ESP 以上的堆疊槽，結尾是不帶數值的 `RET`；原型 `void fd2_backup_cross_menu_area_to_buffer(void)` 在 `dialog.h` 沒有另外的呼叫慣例宣告，與唯一的呼叫點（`fd2_open_cross_menu_with_slide`）一致 |
| 000175b5-000175c9 | src/dialog/dialog.c:628-630 | 行為相同 | `CMP dword ptr [0x53A71],0`、`JZ 0x175CC`：data_fd2_cross_menu_area_backup_buffer 是 NULL 時跳過釋放；不是 NULL 時 `PUSH dword ptr [0x53A71]`、`CALL 0x37416`（free）、`ADD ESP,4`，一個堆疊引數、呼叫者清除。兩次都是 32 位元讀取，重建版目的檔的兩筆 fixup 都指向 data_fd2_cross_menu_area_backup_buffer，呼叫的 fixup 指向 free。釋放後不把全域清成 0，緊接的下一段就覆寫它 |
| 000175cc-000175d9 | src/dialog/dialog.c:631 | 行為相同 | `PUSH 0x1440`、`CALL 0x36D16`（malloc）、`ADD ESP,4`、`MOV [0x53A71],EAX`：配置 `CROSS_MENU_AREA_BACKUP_SIZE`（0x48 × 0x48 = 0x1440）byte，回傳的指標 32 位元存進 data_fd2_cross_menu_area_backup_buffer；回傳值沒有檢查 NULL，兩邊都直接往下使用。重建版的 fixup 指向 malloc 與 data_fd2_cross_menu_area_backup_buffer |
| 000175de-00017610 | src/dialog/dialog.c:634-636 | 行為相同 | `MOV EAX,[0x53AB9]`、`DEC EAX`、`IMUL ESI,EAX,0x18` 是（data_fd2_battle_cursor_screen_x − 1）× `TILE_SIZE`；`MOV EAX,[0x53A49]`、`ADD EAX,0x8088`、`ADD ESI,EAX` 加上 data_fd2_graphics_work_area_ptr + `WORK_AREA_VIEW_OFFSET`；`MOV EDX,[0x53ABD]`、`DEC EDX` 後的 `SHL`／`ADD`／`SUB` 序列（×5、×19、×0x4C0、×0x2AC0）是（data_fd2_battle_cursor_screen_y − 1）× 0x2AC0，即 `TILE_SIZE * WORK_AREA_PITCH`（0x18 × 0x1C8），`ADD ESI,EAX` 加進來源列指標。三個全域都是 32 位元讀取，游標座標是 int32，乘法與加法都是 32 位元、溢位時兩邊同樣回繞，所以座標為 0 或負值時算出的位址兩邊相同。src/ 寫成指標加法（`uint8 *` 的工作區指標加位移），重建版這一段的指令與原版逐條相同，三筆 fixup 分別指向 data_fd2_battle_cursor_screen_x、data_fd2_graphics_work_area_ptr、data_fd2_battle_cursor_screen_y。沒有記憶體寫入 |
| 00017612-00017614 | src/dialog/dialog.c:638 | 行為相同 | `XOR EBX,EBX` 是 `row = 0`；`JMP 0x1763B` 直接到迴圈條件，第一次進入不經過遞增 |
| 00017616-00017631 | src/dialog/dialog.c:639-640 | 行為相同 | `PUSH 0x48`（第 3 個引數 n = `CROSS_MENU_AREA_BACKUP_WIDTH`）、`PUSH ESI`（第 2 個引數 src = 來源列指標）、`MOV EAX,EBX`、`SHL EAX,3`、`ADD EAX,EBX`、`SHL EAX,3`（row × 0x48）、`MOV EDX,[0x53A71]`、`ADD EAX,EDX`、`PUSH EAX`（第 1 個引數 dst = data_fd2_cross_menu_area_backup_buffer + row × `CROSS_MENU_AREA_BACKUP_WIDTH`）、`CALL 0x373C4`（memmove）、`ADD ESP,0xC`：三個堆疊引數由右至左推入、呼叫者清除。緩衝區指標每圈重新從全域讀一次（32 位元），重建版的 fixup 指向 data_fd2_cross_menu_area_backup_buffer 與 memmove。每圈把工作區的 0x48 byte 寫進備份緩衝區的第 row 列，除此之外沒有其他寫入 |
| 00017634 | src/dialog/dialog.c:641 | 行為相同 | `ADD ESI,0x1C8`：來源列指標前進一列 `WORK_AREA_PITCH` |
| 0001763a-0001763e | src/dialog/dialog.c:638 | 行為相同 | `INC EBX` 是 `row++`；`CMP EBX,0x48`、`JL 0x17616` 是有號比較，`row < CROSS_MENU_AREA_BACKUP_HEIGHT` 時繼續。src/ 的 `row` 是 int，與 enum 常數比較同為有號（`JL`）；`row` 從 0 起，迴圈固定 0x48 次，沒有 0 次的情形 |
| 00017640-00017642 | src/dialog/dialog.c:643 | 行為相同 | `POP ESI`、`POP EBX` 還原序言保存的暫存器，`RET` 不帶數值；沒有回傳值（呼叫者不讀 EAX） |
