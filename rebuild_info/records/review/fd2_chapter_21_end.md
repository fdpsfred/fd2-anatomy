# fd2_chapter_21_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000240fa-00024107 | src/field/chend2.c:205-216 | 行為相同 | `PUSH 0x98`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX`、`ESI`、`EDI` 保存 callee-saved 暫存器，0x24332-0x24334 還原；`SUB ESP,0x5C` 配置三個 25 byte 陣列與兩個 byte 迴圈變數。本體沒有讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x98 |
| 0002410a-0002413a | src/field/chend2.c:207-212, 218-220 | 行為相同 | 三次 `MOV ECX,6`／`REP MOVSD`／`MOVSB`：從 0x52228 `data_fd2_chapter_ch21_end_scene_char_pos_x_table` 複製 25 byte 到 `[ESP+0x38]`（`pos_x`），從 0x52241 `data_fd2_chapter_ch21_end_scene_char_pos_y_table` 到 `[ESP+0x1C]`（`pos_y`），從 0x5225A `data_fd2_chapter_ch21_end_scene_char_facing_table` 到 `[ESP]`（`facing`）；6 個 dword 加 1 byte 正好 25 byte，方向旗標是預設的遞增。src/ 以長度 sizeof(表) 的 struct 指派整段複製，產生同樣的區塊搬移；X、Y、面向的順序相同 |
| 0002413b-00024160 | src/field/chend2.c:222-224 | 行為相同 | `XOR EBX,EBX` 是命中計數 `int hits` 的初值 0（放在 EBX，同時當作推入的 0）；由右至左推入 0xA、0xE（視窗與游標原點 Y、X）、1 `FACING_LEFT`（額外角色面向）、0xE、0x17（額外角色 Y、X）、0x19（額外角色的 runtime char 索引）、0x18（擺放的索引終點）、EBX＝0（起點），再推入 `facing`（`LEA EAX,[ESP+0x20]`，已推入 0x20 byte）、`pos_y`（`[ESP+0x40]`）與 `pos_x`（`[ESP+0x60]`）的位址；呼叫 0x233C6 fd2_setup_chars_and_camera_for_intro（cdecl 十一個參數），`ADD ESP,0x2C` 清除，回傳值不使用 |
| 00024163-00024187 | src/field/chend2.c:225-226 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 5，再以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 0002418a-0002419f | src/field/chend2.c:231 | 行為相同 | `MOV byte [ESP+0x54],0xD1` 是 `uint8 item_id = ITEM_GOLD_BADGE`，`JMP` 先去比較；`INC byte [ESP+0x54]` 8 位元加一；`MOVZX EAX,byte [ESP+0x54]` 無號擴展、`CMP EAX,0xD7`／`JGE` 有號比較 `(int)(ITEM_FIRE_EYE + 1)`（值 0xD1～0xD7，號性不影響），共 6 圈，不會是 0 次；結束時跳到 0x241CD 的計數比較 |
| 000241a1-000241b4 | src/field/chend2.c:232 | 行為相同 | `MOV byte [ESP+0x58],0` 是 `uint8 char_idx = 0`，`JMP` 先去比較；`INC byte [ESP+0x58]` 8 位元加一；`MOVZX EAX,byte [ESP+0x58]`、`CMP EAX,0x10`／`JGE` 有號比較，共 16 圈，結束時回到 0x24191 換下一個道具 |
| 000241b6-000241cb | src/field/chend2.c:228-230, 233-235 | 行為相同 | `MOVZX EDX,byte [ESP+0x54]` 推入 `item_id`（無號擴展），再推入迴圈比較時載入 EAX 的 `char_idx`（src/ 寫 `(int)char_idx`，讓編譯器沿用同一個值；轉成原型的 `uint32` 後值不變）；呼叫 0x31860 fd2_find_inventory_slot_with_item（cdecl 兩個參數），`ADD ESP,8` 清除；`CMP EAX,-1`／`JZ` 回傳 `INVENTORY_SLOT_NOT_FOUND` 時回到遞增，否則 `INC EBX` 把 `hits` 加一再回到遞增；每個（道具, 角色）至多加一 |
| 000241cd-000241d0 | src/field/chend2.c:239, 263 | 行為相同 | `CMP EBX,6`／`JNZ 0x242E9`：`hits` 不等於 `ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1`（6）時跳到第 6 段對話，等於時落入移除與給予天空之鑰的路徑；src/ 的 `if` 本體是等於的那一邊，與原版的區塊順序相同 |
| 000241d6-000241eb | src/field/chend2.c:240 | 行為相同 | 與 0x2418A 段相同的外層迴圈：`item_id` 從 0xD1 起、8 位元遞增、`MOVZX` 後 `CMP EAX,0xD7`／`JGE` 有號比較，共 6 圈；結束時跳到 0x24222 |
| 000241ed-00024200 | src/field/chend2.c:241 | 行為相同 | 與 0x241A1 段相同的內層迴圈，但比較值載入 EBX：`MOVZX EBX,byte [ESP+0x58]`、`CMP EBX,0x10`／`JGE` 有號比較，共 16 圈，結束時回到 0x241DD |
| 00024202-00024214 | src/field/chend2.c:242-243 | 行為相同 | `MOVZX EAX,byte [ESP+0x54]` 推入 `item_id`，再推入 EBX 中的 `char_idx`（`(int)char_idx`，同上）；呼叫 0x31860 fd2_find_inventory_slot_with_item，`ADD ESP,8` 清除；回傳值留在 EAX 當 `int item_slot`，`CMP EAX,-1`／`JZ` 等於 `INVENTORY_SLOT_NOT_FOUND` 時回到遞增 |
| 00024216-00024220 | src/field/chend2.c:244 | 行為相同 | 推入 EAX（`item_slot`）與 EBX（`char_idx`），呼叫 0x1B8E7 fd2_remove_inventory_slot_at（cdecl 兩個參數，`uint32 char_idx, uint32 slot`；`item_slot` 此時不是 −1，轉成 `uint32` 值不變），`ADD ESP,8` 清除，`JMP` 回到遞增；每個（道具, 角色）只移除第一個相符格 |
| 00024222-00024229 | src/field/chend2.c:248 | 行為相同 | 推入 0x64 `ITEM_SKY_KEY`，呼叫 0x1C220 fd2_give_item_to_first_player_char（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0002422c-00024250 | src/field/chend2.c:249-250 | 行為相同 | 與 0x24163 段相同的九個參數，頁編號 7；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00024253-00024264 | src/field/chend2.c:251-252 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值 `CURSOR_OVERLAY_NONE`（0）；推入過場事件編號 0x3F，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除 |
| 00024267-0002428b | src/field/chend2.c:253-254 | 行為相同 | 與 0x24163 段相同的九個參數，頁編號 8；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 0002428e-0002429f | src/field/chend2.c:255-256 | 行為相同 | `MOV dword [0x51A83],0` 寫入 `CURSOR_OVERLAY_NONE`；推入過場事件編號 0x40，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除 |
| 000242a2-000242c6 | src/field/chend2.c:257-258 | 行為相同 | 與 0x24163 段相同的九個參數，頁編號 9；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000242c9-000242c9 | src/field/chend2.c:259 | 行為相同 | 呼叫 0x24336 fd2_play_chapter_21_hidden_stage_unlock_cinematic，沒有參數，不使用回傳值 |
| 000242ce-000242e7 | src/field/chend2.c:260-261 | 行為相同 | 推入頁編號 10 之前的八個參數（1、`DIALOG_LINE_HEIGHT`、`DIALOG_TEXT_BG_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`、`DIALOG_TEXT_FILL_COLOR`、`SCREEN_PITCH`、`SCREEN_BASE`、10），`JMP 0x24302` 進入與第 6 段對話共用的尾段：推入 `data_fd2_current_chapter_text_ptr` 與 CALL。src/ 兩個分支各寫一次完整呼叫，編譯器合併相同的尾段，產生同樣的跳躍 |
| 000242e9-00024300 | src/field/chend2.c:263-264 | 行為相同 | 不等於 6 的分支：推入同樣的八個參數，頁編號 6，落入共用尾段 |
| 00024302-0002430d | src/field/chend2.c:260-261, 264-265 | 行為相同 | 兩個分支的共用尾段：以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`，呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，回傳值不使用 |
| 00024310-00024321 | src/field/chend2.c:268-269 | 行為相同 | 推入 0x18 `CHAR_SYLPHA`、呼叫 0x112A5 fd2_init_runtime_char_from_base_growth、`ADD ESP,4`；推入 0x17 `CHAR_ROLAND`、同一呼叫、`ADD ESP,4`；cdecl 一個參數，回傳值不使用，順序相同 |
| 00024324-00024324 | src/field/chend2.c:270 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值；在兩個角色加入之後 |
| 00024329-00024335 | src/field/chend2.c:271-272 | 行為相同 | `INC dword [0x53C03]`：32 位元把 `data_fd2_chapter_current_chapter_id` 加一；`ADD ESP,0x5C` 釋放區域變數，`POP EDI`、`ESI`、`EBX` 還原，`RET` 不清參數，與沒有參數的 cdecl 相符 |
