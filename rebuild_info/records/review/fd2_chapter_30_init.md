# fd2_chapter_30_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033e3c-00033e41 | src/field/chinit.c:1612-1613 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033e46-00033e46 | src/field/chinit.c:1614 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033e4b-00033e52 | src/field/chinit.c:1615 | 行為相同 | 推入過場事件編號 0x57，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033e55-00033e5e | src/field/chinit.c:1616 | 行為相同 | 先推入 Y＝0x13、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 0x13) 相同 |
| 00033e61-00033e85 | src/field/chinit.c:1617-1618 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033e88-00033e88 | src/field/chinit.c:1619 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00033e92-00033e9b | src/field/chinit.c:1620 | 行為相同 | 先推入 Y＝1、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 1) 相同 |
| 00033e9e-00033ea9 | src/field/chinit.c:1621 | 行為相同 | 由右至左推入目標格 y＝5、x＝0x15、角色槽 0x15，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033eac-00033eb7 | src/field/chinit.c:1622 | 行為相同 | 由右至左推入目標格 y＝5、x＝0x17、角色槽 0x16，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033eba-00033ec5 | src/field/chinit.c:1623 | 行為相同 | 由右至左推入目標格 y＝5、x＝0x14、角色槽 0x17，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033ec8-00033ed3 | src/field/chinit.c:1624 | 行為相同 | 由右至左推入目標格 y＝5、x＝0x18、角色槽 0x18，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033ed6-00033efa | src/field/chinit.c:1625-1626 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033efd-00033efd | src/field/chinit.c:1627 | 行為相同 | 呼叫 0x35E5A fd2_animate_palette_flash_pulse_white，沒有參數 |
| 00033f02-00033f26 | src/field/chinit.c:1628-1629 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 00033f29-00033f29 | src/field/chinit.c:1630 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_NONE` |
| 00033f33-00033f3c | src/field/chinit.c:1631 | 行為相同 | 先推入 Y＝0xE、後推入 X＝0x10，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x10, 0xE) 相同 |
| 00033f3f-00033f4a | src/field/chinit.c:1632 | 行為相同 | 由右至左推入目標格 y＝0x12、x＝0x16、角色槽 0x18，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033f4d-00033f58 | src/field/chinit.c:1633 | 行為相同 | 由右至左推入目標格 y＝0x12、x＝0x15、角色槽 0x19，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033f5b-00033f66 | src/field/chinit.c:1634 | 行為相同 | 由右至左推入目標格 y＝0x12、x＝0x17、角色槽 0x1A，呼叫 0x33F78 fd2_cinematic_warp_char_to_tile（cdecl 三個參數：角色槽、格 x、格 y），`ADD ESP,0xC` 清除。src/ 的引數順序相同 |
| 00033f69-00033f69 | src/field/chinit.c:1635 | 行為相同 | `MOV dword [0x51A83],1`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值是 `CURSOR_OVERLAY_CURSOR_ONLY` |
| 00033f73-00033f73 | src/field/chinit.c:1636-1638 | 行為相同 | `JMP 0x3313B`：落點在 fd2_chapter_05_init 本體，呼叫 0x134E4 fd2_clear_all_chars_facing、`PUSH 0`／呼叫 0x12D7B fd2_pan_cursor_to_char／`ADD ESP,4`、`RET`（0x3313B-0x3314A）。跳躍時堆疊已清乾淨，`RET` 取回本函式的返回位址。src/ 寫成 fd2_clear_all_chars_facing()、fd2_pan_cursor_to_char(0) 兩句。重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
