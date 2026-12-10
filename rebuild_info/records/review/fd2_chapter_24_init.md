# fd2_chapter_24_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000338c4-000338c9 | src/field/chinit.c:1255-1256 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 000338ce-000338ce | src/field/chinit.c:1257 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 000338d3-000338f7 | src/field/chinit.c:1258-1259 | 行為相同 | 由右至左推入 1（第 9 個參數，旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 0，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值（第 1 個參數）；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000338fa-00033901 | src/field/chinit.c:1260 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033904-0003390d | src/field/chinit.c:1261 | 行為相同 | 先推入 Y＝4、後推入 X＝0，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0, 4) 相同 |
| 00033910-0003391a | src/field/chinit.c:1262 | 行為相同 | 推入 0x190（400 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0003391d-00033926 | src/field/chinit.c:1263 | 行為相同 | 先推入 Y＝0x16、後推入 X＝0，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0, 0x16) 相同 |
| 00033929-00033933 | src/field/chinit.c:1264 | 行為相同 | 推入 0x190（400 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033936-0003393f | src/field/chinit.c:1265 | 行為相同 | 先推入 Y＝0x18、後推入 X＝0x1A，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x1A, 0x18) 相同 |
| 00033942-0003394c | src/field/chinit.c:1266 | 行為相同 | 推入 0x190（400 毫秒），呼叫 0x375B2 delay（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0003394f-00033958 | src/field/chinit.c:1267 | 行為相同 | 先推入 Y＝2、後推入 X＝0x1A，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x1A, 2) 相同 |
| 0003395b-00033965 | src/field/chinit.c:1268-1272 | 行為相同 | 推入 0x190（400 毫秒），呼叫 0x375B2 delay，返回後 `JMP 0x331EA`：落點在 fd2_chapter_07_init 本體，`ADD ESP,4` 清除這個參數，再推入第 1 頁對話的九個參數並呼叫（0x331ED-0x33211，0x33204 推入頁編號 1），然後 `JMP 0x33140` 到 fd2_chapter_05_init 的 `PUSH 0`／fd2_pan_cursor_to_char／`RET`，不經過清除朝向。src/ 寫成 delay(400)、第 1 頁的對話呼叫、fd2_pan_cursor_to_char(0)；整個函式沒有寫入 [0x51A83] 的指令，src/ 也沒有。重建版在同一個位移以同一條跳躍接到同一個落點（目的檔 chinit.obj 的跳躍落點與原版逐一相同），所以 src/ 把整段寫出來與原版行為相同 |
