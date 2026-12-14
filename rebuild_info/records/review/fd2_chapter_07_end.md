# fd2_chapter_07_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000232e8-000232f4 | src/field/chend1.c:279-283 | 行為相同 | `PUSH 0x5c`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存兩個字串搬移用的暫存器，`SUB ESP,0x24` 配置三個 9 byte 區塊（各占 12 byte）。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版以函式內的 9 byte 結構宣告三個區塊，探測量、保存的暫存器與框架大小都與原版相同 |
| 000232f7-00023318 | src/field/chend1.c:285-287 | 行為相同 | 三次整段複製：`MOV ESI,0x520e4` 到框架 +0x18、`MOV ESI,0x520ed` 到 +0xC、`MOV ESI,0x520f6` 到 +0（`MOV EDI,ESP`），每次 `MOVSD`、`MOVSD`、`MOVSB` 共 9 byte。來源依序是 `data_fd2_chapter_ch07_end_scene_char_pos_x_table`、`data_fd2_chapter_ch07_end_scene_char_pos_y_table`、`data_fd2_chapter_ch07_end_scene_char_facing_table`，fixup 指向這三個全域；src/ 以 9 byte 結構指定整段複製，順序與目的位置相同。複製在分支之前，兩條路徑都會執行 |
| 00023319-00023319 | src/field/chend1.c:288 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，回傳值不使用 |
| 0002331e-0002332a | src/field/chend1.c:292 | 行為相同 | `MOV EAX,[0x53ad5]` 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOVZX EAX,byte [EAX+0x11]` 無號擴展第 0x11 項，`CMP EAX,1`／`JNZ` 0x23393：不等於 1 時直接到不招募的對話。src/ 的 `[0x11] == 1` 是 byte 與字面常數的相等比較，與 `original_compiler.md` 對照表第一列相符；`&&` 的短路使不成立時不呼叫 fd2_check_char_is_dead |
| 0002332c-00023338 | src/field/chend1.c:293 | 行為相同 | `PUSH 0x2b`／`CALL` 0x3453E fd2_check_char_is_dead（cdecl 一個參數，`ADD ESP,4` 清除）；回傳 `int`，`TEST EAX,EAX`／`JNZ` 0x23393：非 0（已死亡）時到不招募的對話。0x2B 是第 7 章戰場上凱麗的 `runtime_char` 槽位，依資料物件紀錄保留字面值 |
| 0002333a-0002335d | src/field/chend1.c:296-298 | 行為相同 | 由右至左推入 2（視窗原點與游標 Y）、6（X）、2 `FACING_UP`（額外角色面向）、7、0xC（額外角色 Y、X）、0x2B（額外角色槽位）、8（範圍終點）；範圍起點以 `PUSH EAX` 推入，此時 EAX 是經 TEST 確認為 0 的回傳值，src/ 寫 0，編譯器沿用暫存器；再以 `LEA EAX,[ESP+0x20]`、`[ESP+0x30]`、`[ESP+0x40]` 推入框架 +0、+0xC、+0x18 三個區塊的位址（面向、Y、X），對應 `facing.slot`、`pos_y.slot`、`pos_x.slot` 以 `(uint32)` 傳入。呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2c` 清除 |
| 00023360-00023384 | src/field/chend1.c:299-300 | 行為相同 | 推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 4，最後推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00023387-00023391 | src/field/chend1.c:301-302 | 行為相同 | `PUSH 0xc` `CHAR_KELLY`／`CALL` 0x112A5 fd2_init_runtime_char_from_base_growth，`ADD ESP,4` 清除；`JMP` 0x233BA 跳過 else 區塊，接到章節編號加一 |
| 00023393-000233b7 | src/field/chend1.c:303-306 | 行為相同 | 不招募路徑（0x2332A、0x23338 兩個 JNZ 的目標）：與招募路徑相同的九個參數，頁編號是 5；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除。if 區塊在前、else 在後，與原版區塊的先後相同 |
| 000233ba-000233c5 | src/field/chend1.c:308-309 | 行為相同 | `INC dword [0x53c03]`：`data_fd2_chapter_current_chapter_id`（`int32`）加一，兩條路徑都執行；`ADD ESP,0x24` 釋放框架、`POP EDI`、`POP ESI`、`RET` 不清參數，與沒有參數的 cdecl 相符 |
