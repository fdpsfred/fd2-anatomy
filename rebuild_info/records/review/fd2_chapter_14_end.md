# fd2_chapter_14_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000238dc-000238e8 | src/field/chend1.c:689-699 | 行為相同 | `PUSH 0x68`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH ESI`、`PUSH EDI` 保存 callee-saved 暫存器（給後面的 `REP MOVSD` 用），`SUB ESP,0x30` 配置三個 16 byte 區域陣列。整個本體沒有讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x68，框架同為 0x30 |
| 000238eb-000238f9 | src/field/chend1.c:701 | 行為相同 | `MOV ECX,4`、`LEA EDI,[ESP+0x20]`、`MOV ESI,0x52153`、`REP MOVSD`：把 `data_fd2_chapter_ch14_end_scene_char_pos_x_table` 的 16 byte 整段複製到框架 +0x20 的 `pos_x`（4 個 dword，不會是 0 次）。src/ 以 16 byte 結構 `struct scene_column` 指定，編成同樣的整段複製與同樣的框架位置 |
| 000238fb-00023909 | src/field/chend1.c:702 | 行為相同 | 同樣 4 個 dword，從 0x52163 `data_fd2_chapter_ch14_end_scene_char_pos_y_table` 複製到框架 +0x10 的 `pos_y` |
| 0002390b-00023917 | src/field/chend1.c:703 | 行為相同 | 同樣 4 個 dword，`MOV EDI,ESP` 以框架 +0 為目的，從 0x52173 `data_fd2_chapter_ch14_end_scene_char_facing_table` 複製到 `facing` |
| 00023919-00023920 | src/field/chend1.c:705 | 行為相同 | 推入出場群組 1，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp（cdecl 一個參數），`ADD ESP,4` 清除，回傳值不使用 |
| 00023923-00023947 | src/field/chend1.c:706-707 | 行為相同 | 由右至左推入 0xA（視窗原點與游標世界 Y）、0xC（X）、0 `FACING_DOWN`、0、0（額外角色的 Y、X）、0 `INTRO_NO_EXTRA_CHAR`、0xF（範圍終點）、0（範圍起點），再依序推入 `LEA [ESP+0x20]`（框架 +0 的 `facing`）、`LEA [ESP+0x34]`（框架 +0x10 的 `pos_y`）、`LEA [ESP+0x48]`（框架 +0x20 的 `pos_x`），位移扣掉先前推入的量後正好是三個陣列；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2C` 清除。src/ 的引數順序與值相同 |
| 0002394a-0002396e | src/field/chend1.c:709-710 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00023971-00023971 | src/field/chend1.c:711 | 行為相同 | `MOV dword [0x51A83],0`：32 位元直接寫入 `data_fd2_battle_cursor_overlay_mode`，值 `CURSOR_OVERLAY_NONE`（0） |
| 0002397b-00023982 | src/field/chend1.c:712 | 行為相同 | 推入過場事件編號 0x2F，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除，回傳值不使用 |
| 00023985-000239a9 | src/field/chend1.c:713-714 | 行為相同 | 與 0x2394A 段相同的九個參數，只有頁編號是 3；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000239ac-000239ac | src/field/chend1.c:716 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值。fd2_chapter_22_end 從 0x24613 跳進這裡共用以下尾段，src/ 中它自己寫出完整內容 |
| 000239b1-000239bc | src/field/chend1.c:717-718 | 行為相同 | `INC dword [0x53C03]`：對 `data_fd2_chapter_current_chapter_id` 做 32 位元讀改寫加 1；`ADD ESP,0x30` 釋放框架、`POP EDI`、`POP ESI` 還原、`RET` 不清參數，與沒有參數的 cdecl 相符。fd2_chapter_12_end 從 0x2389A 跳進 0x239B1 共用這段，src/ 中它自己寫出完整內容 |
