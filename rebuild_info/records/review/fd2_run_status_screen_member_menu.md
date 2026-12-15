# fd2_run_status_screen_member_menu

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002ffa5-0002ffb1 | src/ui_menu/status.c:1088-1091 | 行為相同 | `PUSH 0x1c`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有區域堆疊框架。沒有讀取入口堆疊的參數、`RET` 不帶位元組數、不設定 EAX，與原型 `void (void)` cdecl 相符。`sel` 同時放在 EBX 與 ESI、`saved_blit_offset` 放在 EDI，都不佔堆疊；重建版的指令與原版逐條相同 |
| 0002ffb2-0002ffb7 | src/ui_menu/status.c:1093 | 行為相同 | dword [0x53BFB] `data_fd2_shared_menu_party_member_count` 經 EAX 寫進 dword [0x5413F] `data_fd2_ui_menu_list_item_count`，迴圈前只做一次 |
| 0002ffbc-0002ffc3 | src/ui_menu/status.c:1094-1095 | 行為相同 | 迴圈開頭（0x30009 的 `JNZ` 回到這裡）；呼叫 0x2E6B8 `fd2_party_roster_single_select_loop`，回傳值 `MOV EBX,EAX`、`MOV ESI,EAX` 各存一份 |
| 0002ffc5-0002ffca | src/ui_menu/status.c:1096-1097 | 行為相同 | 呼叫 0x2D31B `fd2_close_intro_dialog_with_slide_out`（無參數）；之後讀 dword [0x53C67] `data_fd2_dialog_active_portrait_blit_offset` 進 EDI，兩條路徑都先讀，順序與 src/ 相同 |
| 0002ffd0-0002ffd3 | src/ui_menu/status.c:1098 | 行為相同 | `CMP EBX,-0x1`（`MENU_SELECT_CANCELLED`）／`JE 0x30009`：相等比較沒有號性，取消時跳過狀態畫面與重新載入肖像，直接到迴圈測試 |
| 0002ffd5-0002ffe0 | src/ui_menu/status.c:1099 | 行為相同 | 推入 dword [0x53C57] `data_fd2_ui_menu_cursor_idx`，呼叫 0x17AED `fd2_open_char_status_screen`，`ADD ESP,4` 由呼叫者清除；`int32` 游標以 32 位元原值傳給 `uint32 char_idx` |
| 0002ffe3 | src/ui_menu/status.c:1100 | 行為相同 | EDI 寫回 dword [0x53C67]：只在非取消路徑還原狀態畫面改過的肖像繪製位移 |
| 0002ffe9-00030004 | src/ui_menu/status.c:1101-1104 | 行為相同 | `MOVZX EAX, byte [0x52659]`（`data_fd2_chapter_intro_menu_speaker_portrait_id_table[0]`，`uint8` 零擴展）推入，再推入 dword [0x53A85] `data_fd2_portrait_sprite_buf_ptr` 與 0x51A70 `data_fd2_string_resource_filename_dato_dat`，參數由右至左；呼叫 0x111BA `fd2_load_dat_resource`，`ADD ESP,0xC`，回傳的 EAX 寫回 [0x53A85] |
| 00030009-00030011 | src/ui_menu/status.c:1105-1107 | 行為相同 | `CMP ESI,-0x1`（`MENU_SELECT_CANCELLED`）／`JNZ 0x2FFBC`：`do`-`while` 的迴圈條件以 ESI 中同一個 `sel` 再比一次，只有取消時落下；POP EDI、ESI、EBX，`RET` |
