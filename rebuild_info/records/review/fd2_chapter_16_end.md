# fd2_chapter_16_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00023a0a-00023a17 | src/field/chend1.c:906-915 | 行為相同 | `PUSH 0x64`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX`、`ESI`、`EDI` 保存 callee-saved 暫存器，0x23B5B-0x23B5D 還原；`SUB ESP,0x28` 配置兩個 16 byte 陣列與兩個 byte 區域變數。本體沒有讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x64 |
| 00023a1a-00023a1a | src/field/chend1.c:917 | 行為相同 | `MOV byte [ESP+0x24],0`：8 位元寫入「陣亡部下太多」旗標的初值 0，對應 `uint8 too_many_dead = 0` |
| 00023a1f-00023a3b | src/field/chend1.c:908-912, 918-919 | 行為相同 | 兩次 `MOV ECX,4`／`REP MOVSD`：從 0x52183 `data_fd2_chapter_ch16_end_scene_char_pos_x_table` 複製 16 byte 到 `[ESP+0x10]`（`pos_x`），從 0x52193 `data_fd2_chapter_ch16_end_scene_char_pos_y_table` 複製 16 byte 到 `[ESP]`（`pos_y`）；方向旗標是預設的遞增。src/ 以長度 sizeof(表) 的 struct 指派整段複製，產生同樣的區塊搬移；X 先於 Y，順序相同 |
| 00023a3d-00023a3d | src/field/chend1.c:921 | 行為相同 | `MOV byte [ESP+0x20],0`：8 位元寫入陣亡人數 `uint8 dead_count` 的初值 0 |
| 00023a42-00023a63 | src/field/chend1.c:922-923 | 行為相同 | 由右至左推入 0x19、0x16（視窗與游標原點 Y、X）、2 `FACING_UP`（額外角色面向）、0x1E、0x1C（額外角色 Y、X）、0x41（額外角色的 runtime char 索引）、0xF、0（擺放的索引終點與起點）、0 `FACING_DOWN`（小於 `FACING_COUNT`，當作所有角色共用的面向值），再推入 `pos_y`（`LEA EAX,[ESP+0x24]`，已推入 0x24 byte）與 `pos_x`（`LEA EAX,[ESP+0x38]`）的位址；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2C` 清除，回傳值不使用 |
| 00023a66-00023a6e | src/field/chend1.c:925 | 行為相同 | `XOR EBX,EBX` 索引起點 0，`JMP` 先去比較；`INC EBX` 每圈加 1；`CMP EBX,8`／`JGE` 有號比較，`i` 是 `int`，共 8 圈，不會是 0 次 |
| 00023a70-00023a84 | src/field/chend1.c:926-928 | 行為相同 | `LEA EAX,[EBX+0x42]` 推入 runtime char 索引 i + 0x42，呼叫 0x3453E fd2_check_char_is_dead（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ` 存活時回到迴圈頭，死亡時 `INC byte [ESP+0x20]` 以 8 位元加一，不提前結束 |
| 00023a86-00023a90 | src/field/chend1.c:930-933 | 行為相同 | `MOVZX EAX,byte [ESP+0x20]` 無號擴展 `dead_count`，`CMP EAX,4`／`JLE` 有號比較 `CH16_MITTI_RECRUIT_MAX_DEAD`（src/ 寫 `(int)` 保持有號；值 0～8，號性不影響），大於 4 時 `MOV byte [ESP+0x24],1` 設旗標 |
| 00023a95-00023a95 | src/field/chend1.c:935 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值 |
| 00023a9a-00023abb | src/field/chend1.c:937-941 | 行為相同 | 依序檢查，第一個成立就跳到 0x23ABD 不招募分支：`CMP dword [0x53BEF],0x12`／`JG` 是 `data_fd2_battle_turn_counter`（`int32`）有號大於 `CH16_MITTI_RECRUIT_MAX_TURN`；`MOVZX EAX,byte [ESP+0x24]`、`CMP EAX,1`／`JZ` 是 `too_many_dead == 1`；`MOV EAX,[0x53A45]` 以 32 位元讀出 `data_fd2_battle_runtime_char_array_ptr`，`MOVZX EAX,word [EAX+0x42]` 讀第 0 個元素的 `hp_max`（uint16 無號擴展），`CMP EAX,0x140`／`JGE` 有號大於等於 `CH16_MITTI_RECRUIT_MIN_HP_MAX` 時跳到 0x23B21 招募分支，否則落入不招募分支。src/ 的 `\|\|` 條件以不招募分支為 `if` 本體，產生同樣的跳躍與分支順序；三個條件都失敗才招募，與原版「三者皆成立才招募」相同 |
| 00023abd-00023ae1 | src/field/chend1.c:942-943 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，再以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00023ae4-00023ae4 | src/field/chend1.c:944 | 行為相同 | `MOV dword [0x51A83],0`：32 位元直接寫入 `data_fd2_battle_cursor_overlay_mode`，值 `CURSOR_OVERLAY_NONE`（0） |
| 00023aee-00023af5 | src/field/chend1.c:945 | 行為相同 | 推入過場事件編號 0x31，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除，回傳值不使用 |
| 00023af8-00023b1f | src/field/chend1.c:946-948 | 行為相同 | 與 0x23ABD 段相同的九個參數，頁編號 3；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除；`JMP 0x23B52` 跳過招募分支到會合點 |
| 00023b21-00023b45 | src/field/chend1.c:949-951 | 行為相同 | 與 0x23ABD 段相同的九個參數，頁編號 4；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023b48-00023b4f | src/field/chend1.c:952-953 | 行為相同 | 推入 0x12 `CHAR_MITTI`，呼叫 0x112A5 fd2_init_runtime_char_from_base_growth（cdecl 一個參數），`ADD ESP,4` 清除，回傳值不使用；落到會合點 |
| 00023b52-00023b5e | src/field/chend1.c:955-956 | 行為相同 | `INC dword [0x53C03]`：32 位元把 `data_fd2_chapter_current_chapter_id` 加一；`ADD ESP,0x28` 釋放區域變數，`POP EDI`、`ESI`、`EBX` 還原，`RET` 不清參數，與沒有參數的 cdecl 相符 |
