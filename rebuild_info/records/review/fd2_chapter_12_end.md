# fd2_chapter_12_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000237d5-000237e1 | src/field/chend1.c:566-574 | 行為相同 | `PUSH 0x68`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH ESI`、`PUSH EDI` 保存區塊複製要用的兩個暫存器，`SUB ESP,0x30` 配置三個 14 byte 區域陣列（各自對齊到 16 byte）。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；經由 `data_fd2_chapter_end_handler_table` 的 CH12 項（0x51E15）間接呼叫，呼叫者不使用 EAX。重建版的探測量同為 0x68，同樣保存 ESI、EDI 並配置 0x30 byte |
| 000237e4-000237f0 | src/field/chend1.c:576 | 行為相同 | `LEA EDI,[ESP+0x20]`、`MOV ESI,0x52129` 後 MOVSD×3、MOVSW 把 `data_fd2_chapter_ch12_end_scene_char_pos_x_table` 的 14 byte 整段複製到 X 座標陣列 `pos_x`；src/ 以 14 byte struct 指定整段複製，來源符號與長度相同，複製方向由 DF 決定（Watcom 慣例保持清除），沒有其他副作用 |
| 000237f2-000237fe | src/field/chend1.c:577 | 行為相同 | `LEA EDI,[ESP+0x10]`、`MOV ESI,0x52137` 後 MOVSD×3、MOVSW 把 `data_fd2_chapter_ch12_end_scene_char_pos_y_table` 的 14 byte 整段複製到 Y 座標陣列 `pos_y`；與上一段相同的整段複製 |
| 00023800-0002380a | src/field/chend1.c:578 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x52145` 後 MOVSD×3、MOVSW 把 `data_fd2_chapter_ch12_end_scene_char_facing_table` 的 14 byte 整段複製到面向陣列 `facing`；與上一段相同的整段複製 |
| 0002380c-00023830 | src/field/chend1.c:582-583 | 行為相同 | 由右至左推入 0（第 11 個參數，視窗原點與游標世界 Y）、4（X）、0 `FACING_DOWN`（額外角色面向）、2、0xA（額外角色 Y、X）、0xE（額外擺放的 `runtime_char` 索引，第 12 章的米亞斯多德，fd2_chapter_12_post_action 在 0x2074C 檢查同一個索引）、0xD、0（擺放的索引範圍終點與起點），再以 `LEA` 推入框架內 `facing`、`pos_y`、`pos_x` 三個陣列的位址（推入時的 ESP 位移 0x20、0x34、0x48 各自指回 ESP+0、+0x10、+0x20）；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2C` 清除，回傳值不使用。src/ 的十一個引數順序與值相同，陣列位址以 `(uint32)` 轉型傳入 |
| 00023833-00023857 | src/field/chend1.c:585-586 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 3，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用。src/ 的九個引數順序與值相同，指標以 `(uint32)` 轉型後原值傳入 |
| 0002385a-00023861 | src/field/chend1.c:587 | 行為相同 | 推入過場事件編號 0x2D，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除；src/ 以 `uint32` 參數傳 0x2d |
| 00023864-00023888 | src/field/chend1.c:588-589 | 行為相同 | 與 0x23833 段相同的九個參數，頁編號改為 4；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 0002388b | src/field/chend1.c:591 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值；在招募之前執行，與 src/ 的順序相同 |
| 00023890-00023897 | src/field/chend1.c:592 | 行為相同 | 推入角色編號 0x11 `CHAR_MIASTOD`，呼叫 0x112A5 fd2_init_runtime_char_from_base_growth，`ADD ESP,4` 清除，回傳值不使用 |
| 0002389a | src/field/chend1.c:593-594 | 行為相同 | `JMP 0x239B1` 跳進 fd2_chapter_14_end 本體：0x239B1 `INC dword [0x53C03]`（int32 的 `data_fd2_chapter_current_chapter_id` 讀出加 1 寫回）、0x239B7 `ADD ESP,0x30`、`POP EDI`、`POP ESI`、0x239BC `RET`（不清參數，與沒有參數的 cdecl 相符）。兩個函式都保存 ESI、EDI 並配置 0x30 byte 框架，所以這段尾段恢復的正是本函式的框架；重建版自己寫出相同的加 1、釋放框架、還原暫存器與返回 |
