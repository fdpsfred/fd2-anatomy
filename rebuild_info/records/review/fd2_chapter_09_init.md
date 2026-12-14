# fd2_chapter_09_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003327d-00033287 | src/field/chinit.c:528-531 | 行為相同 | `PUSH 0x2C`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；之後 `PUSH EBX` 保存迴圈要用的 EBX，不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。迴圈索引 `int i` 放在暫存器 EDX，不佔堆疊 |
| 00033288-00033288 | src/field/chinit.c:532 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 0003328d-000332aa | src/field/chinit.c:533-535 | 行為相同 | `XOR EDX,EDX` 令 i＝0 後 `JMP` 到 0x332A7 先比較；`CMP EDX,0xB`／`JL`（有號）繼續，迴圈跑 i＝0～0xA 共 11 次，至少執行一次比較、不會 0 次。每圈以 `SHL 2`、`LEA EBX,[EDX+EAX]`、`SHL 4` 算 i×0x50（`runtime_char` 元素大小），每圈重新以 32 位元讀 [0x53A45] `data_fd2_battle_runtime_char_array_ptr` 當基底，`MOV byte ptr [EBX+EAX+3],2` 寫入 +0x03 `facing`（byte）＝2 `FACING_UP`，`INC EDX`。src/ 的 `int i` 與 `i < 0xb` 產生同樣的有號比較，`.facing = FACING_UP` 是同一位移、同一大小的 byte 寫入 |
| 000332ac-000332b5 | src/field/chinit.c:536 | 行為相同 | 先推入 Y＝0、後推入 X＝6，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (6, 0) 相同 |
| 000332b8-000332dc | src/field/chinit.c:537-538 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000332df-000332df | src/field/chinit.c:539 | 行為相同 | `MOV dword ptr [0x51A83],0` 以 32 位元寫入 `data_fd2_battle_cursor_overlay_mode`＝0 `CURSOR_OVERLAY_NONE`；src/ 同一個全域、同一個值 |
| 000332e9-000332f0 | src/field/chinit.c:540 | 行為相同 | 推入過場事件編號 0x23，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000332f3-00033317 | src/field/chinit.c:541-542 | 行為相同 | 與第 0 頁的呼叫相同的九個參數，只有頁編號是 1；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，回傳值不使用。之後沒有寫入 [0x51A83] 的指令，src/ 也沒有 |
| 0003331a-00033321 | src/field/chinit.c:543 | 行為相同 | 推入角色槽 0，呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033324-0003332a | src/field/chinit.c:544-545 | 行為相同 | 呼叫 0x134E4 fd2_clear_all_chars_facing（沒有參數，把全部角色的面向改回 `FACING_DOWN`），`POP EBX` 還原、`RET`，不設定 EAX。函式本體自成一段：入口只被函式表 0x51D91 參考，本體內的跳躍落點（0x33291、0x332A7）只來自本體自己，沒有跳進其他函式的尾段 |
