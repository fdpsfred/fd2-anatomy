# fd2_chapter_17_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023b5f-00023b6b | src/field/chend1.c:770-777 | 行為相同 | `PUSH 0x58`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存字串搬移要用的兩個暫存器，`SUB ESP,0x20` 配置兩個 16 byte 區域陣列（`pos_y` 在 [ESP]、`pos_x` 在 [ESP+0x10]）。本體不讀入口 ESP 以上的位置與傳入的暫存器，與 `void (void)` 相符；經由 `data_fd2_chapter_end_handler_table` 的 CH17 項（0x51E29）間接呼叫，呼叫者不使用 EAX。重建版宣告兩個 byte 陣列，探測量、保存的暫存器與框架大小都與原版相同 |
| 00023b6e-00023b7c | src/field/chend1.c:779 | 行為相同 | `MOV ECX,4`、`LEA EDI,[ESP+0x10]`、`MOV ESI,0x521A3`、`REP MOVSD`：`data_fd2_chapter_ch17_end_scene_char_pos_x_table` 的 16 byte 整段複製到 `pos_x`，不讀表外的 byte；src/ 以 16 byte 結構 `scene_column` 指定整段複製，重建版編成相同的指令，fixup 指向同一張表；搬移前不設 `ES` 與方向旗標，與原版相同 |
| 00023b7e-00023b8a | src/field/chend1.c:780 | 行為相同 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x521B3`、`REP MOVSD`：`data_fd2_chapter_ch17_end_scene_char_pos_y_table` 的 16 byte 複製到 `pos_y` |
| 00023b8c-00023b8c | src/field/chend1.c:782 | 行為相同 | `CALL` 0x11506 fd2_save_runtime_char_to_template（無參數），不使用回傳值：在分支之前把戰場單位寫回隊伍名冊，兩條路徑都經過 |
| 00023b91-00023b9d | src/field/chend1.c:784-785 | 行為相同 | `PUSH 0x12` `CHAR_MITTI`、`CALL` 0x33499 fd2_check_party_has_char_id、`ADD ESP,4`（cdecl 1 個參數），`TEST EAX,EAX` 以 32 位元檢查回傳值，`JZ 0x23BEA` 在回傳 0（蜜蒂不在隊中）時跳到 `else` 區塊；回傳非 0 的區塊順序落下。src/ 把 `!= 0` 的區塊寫在 `if`，重建版的分支方向與區塊先後與原版相同 |
| 00023b9f-00023bc3 | src/field/chend1.c:786-787 | 行為相同 | 推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 5，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 9 個參數），`ADD ESP,0x24` 清除，不使用回傳值 |
| 00023bc6-00023bc6 | src/field/chend1.c:788 | 行為相同 | `MOV dword [0x51A83],0`：`data_fd2_battle_cursor_overlay_mode` 以 32 位元寫入 `CURSOR_OVERLAY_NONE`（0） |
| 00023bd0-00023bd9 | src/field/chend1.c:789 | 行為相同 | 由右至左推入 0xE（Y）、0x11（X），`CALL` 0x135DD fd2_pan_cursor_and_window、`ADD ESP,8`（cdecl 2 個參數）：把視窗與游標逐步平移到 (0x11, 0xE) |
| 00023bdc-00023be3 | src/field/chend1.c:790 | 行為相同 | `PUSH 3`、`CALL` 0x10B4E fd2_load_chapter_portraits_and_dump_tmp、`ADD ESP,4`：出場紀錄 +0x15 byte 等於 3 的角色進入戰場；出場群組值依資料物件紀錄保留字面值 |
| 00023be6-00023be8 | src/field/chend1.c:791 | 行為相同 | `PUSH 0x34` 後 `JMP 0x23C5F`，與另一路徑共用 0x23C5F 的 `CALL` 0x1366A fd2_cutscene_event_trigger 與 0x23C64 的 `ADD ESP,4`（編譯器合併相同結尾）。src/ 在這一路徑寫 `fd2_cutscene_event_trigger(0x34)`，重建版同樣編成 `PUSH 0x34`／`JMP` 到另一路徑的 `CALL`；過場事件編號依資料物件紀錄保留字面值 |
| 00023bea-00023c09 | src/field/chend1.c:793-797 | 行為相同 | 由右至左推入 0x11、0x11（視窗原點與游標 Y、X）、2 `FACING_UP`（額外角色面向）、0x17、0x17（額外角色 Y、X）、0x34（額外角色槽位）、0xF（範圍終點，含）、`PUSH EAX` 兩次（範圍起點 0 與第 3 個參數 0 `FACING_DOWN`：EAX 是剛由 0x23B9D `JZ` 確認為 0 的回傳值，src/ 寫字面值 0 與 `FACING_DOWN`，重建版同樣推入 EAX），再以 `LEA EAX,[ESP+0x24]`（9 次推入後指向入口 −0x28 的 `pos_y`）、`LEA EAX,[ESP+0x38]`（10 次推入後指向入口 −0x18 的 `pos_x`）推入兩個陣列位址；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 11 個參數），`ADD ESP,0x2C` 清除。第 3 個參數 0 小於 `FACING_COUNT`，callee 把它當成所有擺放角色共用的面向，而不是面向陣列位址；第 6 個參數 0x34 不是 `INTRO_NO_EXTRA_CHAR`，所以 callee 另把角色槽 0x34 擺到 (0x17, 0x17)、面向 `FACING_UP`；0x34 是 fd2_chapter_17_post_action 在 0x2088F 檢查死亡的同一個槽。0x34、0xF、0 依資料物件紀錄保留字面值 |
| 00023c0c-00023c30 | src/field/chend1.c:798-799 | 行為相同 | 與 00023b9f 那一段相同的 9 個參數，頁編號 7；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023c33-00023c44 | src/field/chend1.c:800-801 | 行為相同 | `MOV dword [0x51A83],0` 寫入 `CURSOR_OVERLAY_NONE`；`PUSH 0x32`、`CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4` |
| 00023c47-00023c50 | src/field/chend1.c:802 | 行為相同 | 推入 0xE、0x11，`CALL` 0x135DD fd2_pan_cursor_and_window、`ADD ESP,8` |
| 00023c53-00023c5a | src/field/chend1.c:803 | 行為相同 | `PUSH 3`、`CALL` 0x10B4E fd2_load_chapter_portraits_and_dump_tmp、`ADD ESP,4` |
| 00023c5d-00023c64 | src/field/chend1.c:804-805 | 行為相同 | `PUSH 0x33` 後落入 0x23C5F 的 `CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4`；這條 `CALL` 也是另一路徑 0x23BE8 `JMP` 的落點（已推入 0x34），兩條路徑在 0x23C67 會合 |
| 00023c67-00023c8b | src/field/chend1.c:807-808 | 行為相同 | 與 00023b9f 那一段相同的 9 個參數，頁編號 6；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023c8e-00023c95 | src/field/chend1.c:809 | 行為相同 | `PUSH 0x35`、`CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4`；這裡之前沒有寫游標疊圖模式，與原版相同 |
| 00023c98-00023cbc | src/field/chend1.c:810-811 | 行為相同 | 與 00023b9f 那一段相同的 9 個參數，頁編號 8；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023cbf-00023cc6 | src/field/chend1.c:812 | 行為相同 | `PUSH 0x10` `CHAR_KAILAS`、`CALL` 0x112A5 fd2_init_runtime_char_from_base_growth、`ADD ESP,4`，不使用回傳值；之後不再呼叫 fd2_save_runtime_char_to_template，與原版相同 |
| 00023cc9-00023cd4 | src/field/chend1.c:813-814 | 行為相同 | `INC dword [0x53C03]`：int32 的 `data_fd2_chapter_current_chapter_id` 加 1；`ADD ESP,0x20`、`POP EDI`、`POP ESI`、`RET` 不清參數。重建版的指令序列與原版逐條相同 |
