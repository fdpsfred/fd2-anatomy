# fd2_chapter_25_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003396a-0003396f | src/field/chinit.c:1295-1296 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。整個本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x28 |
| 00033974-00033974 | src/field/chinit.c:1297 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 00033979-00033979 | src/field/chinit.c:1298 | 行為相同 | 32 位元寫入 0 到 [0x53B13] `data_fd2_audio_status_effect_sfx_handle_ptr`。之後只有參數推入與呼叫，就被 0x33994 覆寫，但 callee 可能讀這個全域，所以這筆寫入不是死寫入，src/ 照寫，重建版也產生這筆寫入（機器碼與改寫前的建置相同） |
| 00033983-00033994 | src/field/chinit.c:1299-1300 | 行為相同 | 由右至左推入資源編號 0x58 `FDOTHER_EARTHQUAKE_SFX_BANK`、舊緩衝區 0（不釋放）、0x51A4D `data_fd2_string_resource_filename_fdother_dat` 的位址（fixup 指向這個字串）；呼叫 0x111BA fd2_load_dat_resource（cdecl 三個參數），`ADD ESP,0xc` 清除，EAX 回傳值以 32 位元存入 [0x53B13]。src/ 的引數順序與值相同，回傳值轉成 `uint8 *` 原值存入 |
| 00033999-000339a2 | src/field/chinit.c:1301 | 行為相同 | 先推入 Y＝0、後推入 X＝5，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (5, 0) 相同 |
| 000339a5-000339c9 | src/field/chinit.c:1302-1303 | 行為相同 | 由右至左推入 1（第 9 個參數，眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 1，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 000339cc-000339de | src/field/chinit.c:1304 | 行為相同 | 推入長度 0x25680 `WORK_AREA_SIZE`、填入值 0，再以 32 位元讀取推入 [0x53A49] `data_fd2_graphics_work_area_ptr` 的值；呼叫 0x375C0 memset（cdecl 三個參數），`ADD ESP,0xc` 清除，回傳值不使用 |
| 000339e1-000339f0 | src/field/chinit.c:1306 | 行為相同 | 推入播放次數 1、音效索引 1，再以 32 位元讀取推入 [0x53B13] 的值；呼叫 0x25A96 fd2_play_sfx_with_handle（cdecl 三個參數），`ADD ESP,0xc` 清除。每次播放前都重新讀全域，src/ 每次呼叫也都讀 `data_fd2_audio_status_effect_sfx_handle_ptr` |
| 000339f3-000339fa | src/field/chinit.c:1307 | 行為相同 | 推入抖動畫格數 0x14，呼叫 0x24B4D fd2_animate_screen_shake（cdecl 一個參數），`ADD ESP,4` 清除 |
| 000339fd-00033a07 | src/field/chinit.c:1308 | 行為相同 | 推入 0x258（600 毫秒），呼叫 0x375B2 delay，`ADD ESP,4` 清除 |
| 00033a0a-00033a19 | src/field/chinit.c:1309 | 行為相同 | 同 0x339E1 段：fd2_play_sfx_with_handle(全域值, 1, 1) |
| 00033a1c-00033a23 | src/field/chinit.c:1310 | 行為相同 | fd2_animate_screen_shake(0x14) |
| 00033a26-00033a30 | src/field/chinit.c:1311 | 行為相同 | delay(0x258) |
| 00033a33-00033a42 | src/field/chinit.c:1312 | 行為相同 | 同 0x339E1 段：fd2_play_sfx_with_handle(全域值, 1, 1) |
| 00033a45-00033a4c | src/field/chinit.c:1313 | 行為相同 | fd2_animate_screen_shake(0x14) |
| 00033a4f-00033a59 | src/field/chinit.c:1314 | 行為相同 | delay(0x258) |
| 00033a5c-00033a6b | src/field/chinit.c:1315 | 行為相同 | 同 0x339E1 段：fd2_play_sfx_with_handle(全域值, 1, 1) |
| 00033a6e-00033a75 | src/field/chinit.c:1316 | 行為相同 | 推入抖動畫格數 0x3C，呼叫 fd2_animate_screen_shake，`ADD ESP,4` 清除；之後沒有 delay，src/ 也沒有 |
| 00033a78-00033a9c | src/field/chinit.c:1318-1319 | 行為相同 | 同 0x339A5 段的九個參數，頁編號換成 2；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，回傳值不使用 |
| 00033a9f-00033aa6 | src/field/chinit.c:1320 | 行為相同 | 推入角色槽 0，呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4` 清除 |
| 00033aa9-00033aa9 | src/field/chinit.c:1321-1322 | 行為相同 | `JMP 0x1D4F6`：ESP 已回到入口值（探測推入的值由 __CHK 清掉，其餘呼叫都已清除），所以是尾呼叫 fd2_stop_and_free_status_effect_sfx，由它的 `RET` 返回本函式的呼叫者。Ghidra 的 get_xrefs_to(0x1D4F6) 把這筆參考記成 UNCONDITIONAL_CALL，指令本身仍是 JMP（反組譯 0x33AA9），所以 src/ 依尾呼叫的語意寫。src/ 寫成最後一句呼叫後返回，沒有參數、不使用回傳值，效果相同；重建版的機器碼與改寫前的建置相同 |
