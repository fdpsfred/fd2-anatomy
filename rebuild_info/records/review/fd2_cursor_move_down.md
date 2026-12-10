# fd2_cursor_move_down

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011b9b-00011ba0 | src/ui_menu/cursor.c:82-83 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（本體不讀入口堆疊與暫存器），也沒有回傳值 |
| 00011ba5-00011bb1 | src/ui_menu/cursor.c:86-87 | 行為相同 | `MOV EAX,[0x53AC5]`、`DEC EAX`、`CMP EAX,dword ptr [0x53AB5]`／`JZ 0x11BEF`：`data_fd2_battle_map_height_tiles`（int32，dword）減 1 存進區域變數 `last_row`（EAX），與 `data_fd2_battle_cursor_world_y`（uint32，dword）比較相等時不移動，直接到函式尾的重繪；比的是相等，號性無關 |
| 00011bb3-00011bba | src/ui_menu/cursor.c:91-92 | 行為相同 | `CMP dword ptr [0x53ABD],5`／`JLE 0x11BDA`：`data_fd2_battle_cursor_screen_y` 是 int32，`> (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（8 − 2 − 1 = 5）為有號比較，小於等於 5（含負值）時走 else 那一邊；邊界值 5 在視窗內下移、6 才進入捲動的判斷 |
| 00011bbc-00011bca | src/ui_menu/cursor.c:93-94 | 行為相同 | `MOV EAX,[0x53AC5]`、`SUB EAX,8`、`CMP EAX,dword ptr [0x53AAD]`／`JZ 0x11BDA`：地圖高度減 `BATTLE_VIEW_ROWS`（8）與 `data_fd2_battle_view_window_origin_y`（uint32）相等（視窗已在地圖最下方）時也走 else 那一邊；`&&` 的短路順序與 asm 的兩次比較順序相同，地圖高度在這裡重新讀一次 |
| 00011bcc-00011bd8 | src/ui_menu/cursor.c:96-98 | 行為相同 | `INC dword ptr [0x53AB5]`、`INC dword ptr [0x53AAD]`：游標世界列與視窗原點列各加 1，寫入順序相同，都是 dword；之後 `JMP 0x11BEF` 到重繪 |
| 00011bda-00011be0 | src/ui_menu/cursor.c:100-101 | 行為相同 | `INC dword ptr [0x53AB5]`、`INC dword ptr [0x53ABD]`：游標世界列與游標視窗列各加 1，寫入順序相同；視窗列沒有上限檢查，視窗在地圖最下方時可以加到 8 以上 |
| 00011be6-00011bed | src/ui_menu/cursor.c:102-104 | 行為相同 | `CMP dword ptr [0x51A83],0`／`JZ 0x11BF9`：`data_fd2_battle_cursor_overlay_mode`（uint32）等於 `CURSOR_OVERLAY_NONE`（0）時直接返回、不重繪；不為 0 時落到 0x11BEF |
| 00011bef-00011bf6 | src/ui_menu/cursor.c:108 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl，一個堆疊參數 0（不略過調色盤循環動畫），由呼叫者清除堆疊；三條路徑（已在最後一列、捲動視窗、視窗內下移且有疊圖）都到這裡，呼叫一次 |
| 00011bf9-00011bf9 | src/ui_menu/cursor.c:103,109 | 行為相同 | `RET`：沒有保存的暫存器、沒有參數要清除；提早返回與函式尾共用這一條，EAX 不是回傳值 |
