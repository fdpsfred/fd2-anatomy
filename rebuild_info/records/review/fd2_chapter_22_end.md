# fd2_chapter_22_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000244b6-000244c2 | src/field/chend2.c:314-322 | 行為相同 | `PUSH 0x68`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH ESI`、`EDI` 保存 callee-saved 暫存器（由共用尾段 0x239BA-0x239BB 還原）；`SUB ESP,0x30` 配置三個 16 byte 陣列。本體沒有讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x68 |
| 000244c5-000244f1 | src/field/chend2.c:324-326 | 行為相同 | 三次 `MOV ECX,4`／`REP MOVSD`：從 0x52273 `data_fd2_chapter_ch22_end_scene_char_pos_x_table` 複製 16 byte 到 `[ESP+0x20]`（`pos_x`），從 0x52283 `data_fd2_chapter_ch22_end_scene_char_pos_y_table` 到 `[ESP+0x10]`（`pos_y`），從 0x52293 `data_fd2_chapter_ch22_end_scene_char_facing_table` 到 `[ESP]`（`facing`，`MOV EDI,ESP`）；方向旗標是預設的遞增。src/ 以長度 sizeof(表) 的 struct 指派整段複製，產生同樣的區塊搬移；X、Y、面向的順序相同 |
| 000244f3-00024517 | src/field/chend2.c:328-329 | 行為相同 | 由右至左推入 0x12、0x10（視窗與游標原點 Y、X）、2 `FACING_UP`（額外角色面向）、0x19、0x16（額外角色 Y、X）、0x48（額外角色的 runtime char 索引）、0xF、0（擺放的索引終點與起點），再推入 `facing`（`LEA EAX,[ESP+0x20]`，已推入 0x20 byte）、`pos_y`（`LEA EAX,[ESP+0x34]`）與 `pos_x`（`LEA EAX,[ESP+0x48]`）的位址；`facing` 是堆疊位址，不小於 4，callee 當成每角色面向陣列。呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2C` 清除，回傳值不使用 |
| 0002451a-0002453e | src/field/chend2.c:330-331 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 4，再以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00024541-00024548 | src/field/chend2.c:332 | 行為相同 | 推入過場事件編號 0x41，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除，回傳值不使用 |
| 0002454b-0002456f | src/field/chend2.c:333-334 | 行為相同 | 與 0x2451A 段相同的九個參數，頁編號 5；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00024572-0002457b | src/field/chend2.c:335 | 行為相同 | 先推入 0x10（第 2 個參數，目標原點 Y）再推入 0x10（第 1 個參數，目標原點 X），呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個 `int` 參數），`ADD ESP,8` 清除 |
| 0002457e-00024585 | src/field/chend2.c:336 | 行為相同 | 推入過場事件編號 0x42，呼叫 fd2_cutscene_event_trigger，`ADD ESP,4` 清除 |
| 00024588-000245ac | src/field/chend2.c:337-338 | 行為相同 | 與 0x2451A 段相同的九個參數，頁編號 6；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000245af-000245b8 | src/field/chend2.c:339 | 行為相同 | 先推入 0xE（目標原點 Y）再推入 0x10（目標原點 X），呼叫 fd2_pan_cursor_and_window，`ADD ESP,8` 清除 |
| 000245bb-000245d3 | src/field/chend2.c:341-343 | 行為相同 | 推入 8（第 4 個參數，每畫格的半徑增量）、0xA（第 3 個參數，第一個畫格的半徑）；`MOV EAX,[0x53ABD]` 以 32 位元讀 `data_fd2_battle_cursor_screen_y`，`ADD EAX,3` 後推入（第 2 個參數，32 位元加法，號性不影響結果）；以 32 位元讀取推入 [0x53AB9] `data_fd2_battle_cursor_screen_x`（第 1 個參數）；呼叫 0x24618 fd2_cast_screen_wide_spell_with_fade（cdecl 四個參數），`ADD ESP,0x10` 清除，回傳值不使用 |
| 000245d6-000245e0 | src/field/chend2.c:344 | 行為相同 | 推入 0x1F4（500 毫秒），呼叫 0x375B2 delay（cdecl），`ADD ESP,4` 清除 |
| 000245e3-000245f7 | src/field/chend2.c:345 | 行為相同 | 由右至左推入 0xFA00 `SCREEN_SIZE`、0xFF `CHAPTER_END_FLASH_COLOR`、0xA0000 `SCREEN_BASE`，呼叫 0x375C0 memset（cdecl 三個參數），`ADD ESP,0xC` 清除，回傳值不使用：整個畫面填成色盤索引 0xFF |
| 000245fa-000245fa | src/field/chend2.c:346 | 行為相同 | 呼叫 0x1F882 fd2_play_palette_fade_to_black，沒有參數，不使用回傳值 |
| 000245ff-00024610 | src/field/chend2.c:347 | 行為相同 | 由右至左推入 0xFA00 `SCREEN_SIZE`、0、0xA0000 `SCREEN_BASE`，呼叫 memset，`ADD ESP,0xC` 清除：整個畫面清成色盤索引 0 |
| 00024613-00024613 | src/field/chend2.c:349-351 | 行為相同 | `JMP 0x239AC` 進 fd2_chapter_14_end 本體內的共用尾段：`CALL 0x11506` fd2_save_runtime_char_to_template（沒有參數）、`INC dword [0x53C03]` 以 32 位元把 `data_fd2_chapter_current_chapter_id` 加一、`ADD ESP,0x30` 釋放與本函式同大小的框架、`POP EDI`、`POP ESI`、`RET` 不清參數。兩個函式保存相同的暫存器、框架同為 0x30，尾段做的事與 src/ 寫出的三句相同；重建版寫出自己的尾段（CALL、INC、ADD ESP,0x30、POP、RET），順序相同 |
