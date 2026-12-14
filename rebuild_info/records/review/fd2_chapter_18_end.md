# fd2_chapter_18_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023cd5-00023ce1 | src/field/chend1.c:838-847 | 行為相同 | `PUSH 0x74`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測；`PUSH ESI`、`PUSH EDI` 保存字串搬移要用的兩個暫存器，`SUB ESP,0x3C` 配置三個 17 byte 區域陣列（各占 20 byte：`facing` 在 [ESP]、`pos_y` 在 [ESP+0x14]、`pos_x` 在 [ESP+0x28]）。本體不讀入口 ESP 以上的位置與傳入的暫存器，與 `void (void)` 相符；經由 `data_fd2_chapter_end_handler_table` 的 CH18 項（0x51E2D）間接呼叫，呼叫者不使用 EAX。重建版宣告三個 byte 陣列，探測量、保存的暫存器與框架大小都與原版相同 |
| 00023ce4-00023cf4 | src/field/chend1.c:849 | 行為相同 | `MOV ECX,4`、`LEA EDI,[ESP+0x28]`、`MOV ESI,0x521C3`、`REP MOVSD`、`MOVSB`：`data_fd2_chapter_ch18_end_scene_char_pos_x_table` 的 17 byte 整段複製到 `pos_x`，不讀表外的 byte；src/ 以 17 byte 結構 `scene_column` 指定整段複製，重建版編成相同的指令，fixup 指向同一張表；搬移前不設 `ES` 與方向旗標，與原版相同 |
| 00023cf5-00023d05 | src/field/chend1.c:850 | 行為相同 | `MOV ECX,4`、`LEA EDI,[ESP+0x14]`、`MOV ESI,0x521D4`、`REP MOVSD`、`MOVSB`：`data_fd2_chapter_ch18_end_scene_char_pos_y_table` 的 17 byte 複製到 `pos_y` |
| 00023d06-00023d14 | src/field/chend1.c:851 | 行為相同 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x521E5`、`REP MOVSD`、`MOVSB`：`data_fd2_chapter_ch18_end_scene_char_facing_table` 的 17 byte 複製到 `facing` |
| 00023d15-00023d15 | src/field/chend1.c:853 | 行為相同 | `CALL` 0x11506 fd2_save_runtime_char_to_template（無參數），在擺放場景之前把戰場角色寫回名冊；之後的兩次招募不再寫回，與 src/ 的順序相同 |
| 00023d1a-00023d3e | src/field/chend1.c:855-859 | 行為相同 | 由右至左推入 4（視窗原點與游標 Y）、0x12（X）、1 `FACING_LEFT`（額外角色面向）、8、0x19（額外角色 Y、X）、0x11（額外角色槽位）、0x10（範圍終點，含）、0（範圍起點），再以 `LEA EAX,[ESP+0x20]`（8 次推入後指向入口 −0x44 的 `facing`）、`LEA EAX,[ESP+0x38]`（9 次推入後指向入口 −0x30 的 `pos_y`）、`LEA EAX,[ESP+0x50]`（10 次推入後指向入口 −0x1C 的 `pos_x`）推入三個陣列位址；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 11 個參數），`ADD ESP,0x2C` 清除。第 3 個參數是堆疊位址，不小於 `FACING_COUNT`，callee 以無號比較把它當成每角色面向陣列；第 6 個參數 0x11 不是 `INTRO_NO_EXTRA_CHAR`，所以 callee 另把角色槽 0x11 擺到 (0x19, 8)、面向 `FACING_LEFT`。範圍 0～0x10 正好用到三個 17 byte 陣列的每個元素；0x11、0x10、0 與座標依資料物件紀錄保留字面值 |
| 00023d41-00023d65 | src/field/chend1.c:861-862 | 行為相同 | 推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 7，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 9 個參數），`ADD ESP,0x24` 清除，不使用回傳值 |
| 00023d68-00023d79 | src/field/chend1.c:863-864 | 行為相同 | `MOV dword [0x51A83],0`：`data_fd2_battle_cursor_overlay_mode` 以 32 位元寫入 `CURSOR_OVERLAY_NONE`（0）；接著 `PUSH 0x38`、`CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4`（cdecl 1 個參數），過場事件編號依資料物件紀錄保留字面值 |
| 00023d7c-00023da0 | src/field/chend1.c:866-867 | 行為相同 | 與 00023d41 那一段相同的 9 個參數，頁編號 8；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023da3-00023db4 | src/field/chend1.c:868-869 | 行為相同 | `MOV dword [0x51A83],0` 寫入 `CURSOR_OVERLAY_NONE`；`PUSH 0x39`、`CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4` |
| 00023db7-00023ddb | src/field/chend1.c:871-872 | 行為相同 | 同樣的 9 個參數，頁編號 9；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023dde-00023def | src/field/chend1.c:873-874 | 行為相同 | `MOV dword [0x51A83],0` 寫入 `CURSOR_OVERLAY_NONE`；`PUSH 0x3A`、`CALL` 0x1366A fd2_cutscene_event_trigger、`ADD ESP,4` |
| 00023df2-00023e16 | src/field/chend1.c:876-877 | 行為相同 | 同樣的 9 個參數，頁編號 0xA；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除；之後沒有過場事件 |
| 00023e19-00023e2a | src/field/chend1.c:878-879 | 行為相同 | `PUSH 0x15` `CHAR_JONAH`、`CALL` 0x112A5 fd2_init_runtime_char_from_base_growth、`ADD ESP,4`；再 `PUSH 7` `CHAR_LANCELOT`、同一個 `CALL`、`ADD ESP,4`（cdecl 1 個參數），先約拿後蘭斯洛特，不使用回傳值 |
| 00023e2d-00023e38 | src/field/chend1.c:880-881 | 行為相同 | `INC dword [0x53C03]`：int32 的 `data_fd2_chapter_current_chapter_id` 加 1；`ADD ESP,0x3C`、`POP EDI`、`POP ESI`、`RET` 不清參數，函式自己返回，沒有與別的函式共用的結尾 |
