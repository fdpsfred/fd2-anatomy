# fd2_cursor_move_up

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011b48-00011b4d | src/ui_menu/cursor.c:36-37 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（本體不讀入口堆疊與暫存器），也沒有回傳值 |
| 00011b52-00011b59 | src/ui_menu/cursor.c:38 | 行為相同 | `CMP dword ptr [0x53AB5],0`／`JZ 0x11B90`：`data_fd2_battle_cursor_world_y`（uint32，dword 存取）等於 0 時不移動，直接到函式尾的重繪；與 0 比較相等，號性無關 |
| 00011b5b-00011b62 | src/ui_menu/cursor.c:39 | 行為相同 | `CMP dword ptr [0x53ABD],2`／`JGE 0x11B7B`：`data_fd2_battle_cursor_screen_y` 是 int32，`< (int)BATTLE_CURSOR_SCROLL_MARGIN`（2）為有號比較，大於等於 2 時走 else 那一邊；邊界值 2 不捲動，負值走捲動的判斷 |
| 00011b64-00011b6b | src/ui_menu/cursor.c:40 | 行為相同 | `CMP dword ptr [0x53AAD],0`／`JZ 0x11B7B`：`data_fd2_battle_view_window_origin_y`（uint32）等於 0 時也走 else 那一邊；`&&` 的短路順序與 asm 的兩次比較順序相同 |
| 00011b6d-00011b79 | src/ui_menu/cursor.c:42-44 | 行為相同 | `DEC dword ptr [0x53AB5]`、`DEC dword ptr [0x53AAD]`：游標世界列與視窗原點列各減 1，寫入順序相同，都是 dword；之後 `JMP 0x11B90` 到重繪 |
| 00011b7b-00011b81 | src/ui_menu/cursor.c:46-47 | 行為相同 | `DEC dword ptr [0x53AB5]`、`DEC dword ptr [0x53ABD]`：游標世界列與游標視窗列各減 1，寫入順序相同；視窗列沒有下限檢查，可以減到負值 |
| 00011b87-00011b8e | src/ui_menu/cursor.c:48-50 | 行為相同 | `CMP dword ptr [0x51A83],0`／`JZ 0x11B9A`：`data_fd2_battle_cursor_overlay_mode`（uint32）等於 `CURSOR_OVERLAY_NONE`（0）時直接返回、不重繪；不為 0 時落到 0x11B90 |
| 00011b90-00011b97 | src/ui_menu/cursor.c:54 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl，一個堆疊參數 0（不略過調色盤循環動畫），由呼叫者清除堆疊；三條路徑（世界列為 0、捲動視窗、視窗內上移且有疊圖）都到這裡，呼叫一次 |
| 00011b9a-00011b9a | src/ui_menu/cursor.c:49,55 | 行為相同 | `RET`：沒有保存的暫存器、沒有參數要清除；提早返回與函式尾共用這一條，EAX 不是回傳值 |
