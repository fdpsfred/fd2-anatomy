# fd2_cursor_move_left

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011c59-00011c5e | src/ui_menu/cursor.c:176-177 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（本體不讀入口堆疊與暫存器），也沒有回傳值 |
| 00011c63-00011c6a | src/ui_menu/cursor.c:178 | 行為相同 | `CMP dword ptr [0x53AB1],0`／`JZ 0x11CA1`：`data_fd2_battle_cursor_world_x`（uint32，dword 存取）等於 0 時不移動，直接到函式尾的重繪；與 0 比較相等，號性無關 |
| 00011c6c-00011c73 | src/ui_menu/cursor.c:179 | 行為相同 | `CMP dword ptr [0x53AB9],2`／`JGE 0x11C8C`：`data_fd2_battle_cursor_screen_x` 是 int32，`< (int)BATTLE_CURSOR_SCROLL_MARGIN`（2）為有號比較，大於等於 2 時走 else 那一邊；邊界值 2 不捲動，負值走捲動的判斷 |
| 00011c75-00011c7c | src/ui_menu/cursor.c:180 | 行為相同 | `CMP dword ptr [0x53AA9],0`／`JZ 0x11C8C`：`data_fd2_battle_view_window_origin_x`（uint32）等於 0 時也走 else 那一邊；`&&` 的短路順序與 asm 的兩次比較順序相同 |
| 00011c7e-00011c8a | src/ui_menu/cursor.c:182-184 | 行為相同 | `DEC dword ptr [0x53AB1]`、`DEC dword ptr [0x53AA9]`：游標世界欄與視窗原點欄各減 1，寫入順序相同，都是 dword；之後 `JMP 0x11CA1` 到重繪 |
| 00011c8c-00011c92 | src/ui_menu/cursor.c:186-187 | 行為相同 | `DEC dword ptr [0x53AB1]`、`DEC dword ptr [0x53AB9]`：游標世界欄與游標視窗欄各減 1，寫入順序相同；視窗欄沒有下限檢查，可以減到負值 |
| 00011c98-00011c9f | src/ui_menu/cursor.c:188-190 | 行為相同 | `CMP dword ptr [0x51A83],0`／`JZ 0x11CAB`：`data_fd2_battle_cursor_overlay_mode`（uint32）等於 `CURSOR_OVERLAY_NONE`（0）時直接返回、不重繪；不為 0 時落到 0x11CA1 |
| 00011ca1-00011ca8 | src/ui_menu/cursor.c:194 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl，一個堆疊參數 0（不略過調色盤循環動畫），由呼叫者清除堆疊；三條路徑（世界欄為 0、捲動視窗、視窗內左移且有疊圖）都到這裡，呼叫一次 |
| 00011cab-00011cab | src/ui_menu/cursor.c:189,195 | 行為相同 | `RET`：沒有保存的暫存器、沒有參數要清除；提早返回與函式尾共用這一條，EAX 不是回傳值 |
