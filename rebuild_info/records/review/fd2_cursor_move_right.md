# fd2_cursor_move_right

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011bfa-00011bff | src/ui_menu/cursor.c:137-138 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（本體不讀入口堆疊與暫存器），也沒有回傳值 |
| 00011c04-00011c10 | src/ui_menu/cursor.c:139-142 | 行為相同 | `MOV EAX,[0x53AC1]`、`DEC EAX`、`CMP EAX,dword ptr [0x53AB1]`／`JZ 0x11C4E`：`data_fd2_battle_map_width_tiles`（int32，dword）減 1 存進區域變數 `last_col`（uint32，EAX），與 `data_fd2_battle_cursor_world_x`（uint32，dword）比較相等時不移動，直接到函式尾的重繪；比的是相等，號性無關 |
| 00011c12-00011c19 | src/ui_menu/cursor.c:143-147 | 行為相同 | `CMP dword ptr [0x53AB9],0xA`／`JLE 0x11C39`：`data_fd2_battle_cursor_screen_x` 是 int32，`> (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（13 − 2 − 1 = 10）為有號比較，小於等於 10（含負值）時走 else 那一邊；邊界值 10 在視窗內右移、11 才進入捲動的判斷；比較方向與兩邊的排列照原版寫，註解附上位址 |
| 00011c1b-00011c29 | src/ui_menu/cursor.c:148-149 | 行為相同 | `MOV EAX,[0x53AC1]`、`SUB EAX,0xD`、`CMP EAX,dword ptr [0x53AA9]`／`JZ 0x11C39`：地圖寬度減 `BATTLE_VIEW_COLS`（13）與 `data_fd2_battle_view_window_origin_x`（uint32）相等（視窗已在地圖最右方）時也走 else 那一邊；`&&` 的短路順序與 asm 的兩次比較順序相同，地圖寬度在這裡重新讀一次 |
| 00011c2b-00011c37 | src/ui_menu/cursor.c:150-153 | 行為相同 | `INC dword ptr [0x53AB1]`、`INC dword ptr [0x53AA9]`：游標世界欄與視窗原點欄各加 1，寫入順序相同，都是 dword；之後 `JMP 0x11C4E` 到重繪 |
| 00011c39-00011c3f | src/ui_menu/cursor.c:154-156 | 行為相同 | `INC dword ptr [0x53AB1]`、`INC dword ptr [0x53AB9]`：游標世界欄與游標視窗欄各加 1，寫入順序相同；視窗欄沒有上限檢查，視窗在地圖最右方時可以加到 13 以上 |
| 00011c45-00011c4c | src/ui_menu/cursor.c:157-160 | 行為相同 | `CMP dword ptr [0x51A83],0`／`JZ 0x11C58`：`data_fd2_battle_cursor_overlay_mode`（uint32）等於 `CURSOR_OVERLAY_NONE`（0）時直接返回、不重繪；不為 0 時落到 0x11C4E |
| 00011c4e-00011c55 | src/ui_menu/cursor.c:161-163 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl，一個堆疊參數 0（不略過調色盤循環動畫），由呼叫者清除堆疊；三條路徑（已在最後一欄、捲動視窗、視窗內右移且有疊圖）都到這裡，呼叫一次 |
| 00011c58-00011c58 | src/ui_menu/cursor.c:158,164 | 行為相同 | `RET`：沒有保存的暫存器、沒有參數要清除；提早返回與函式尾共用這一條，EAX 不是回傳值 |
