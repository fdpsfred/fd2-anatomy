# fd2_chapter_02_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022f37-00022f41 | src/field/chend1.c:59-64 | 行為相同 | `PUSH 0x2C`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX` 保存 callee-saved 暫存器，在 0x230F0 `POP EBX` 還原。整個本體沒有讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符。重建版的探測量同為 0x2C |
| 00022f42-00022f4f | src/field/chend1.c:66-67 | 行為相同 | `XOR CL,CL` 把旗標歸 0（`uint8 villager_dead = 0`，8 位元暫存器與 `uint8` 區域變數相符）；`MOV EDX,5` 是迴圈索引起點；`MOV EBX,[0x53A45]` 以 32 位元讀出 `data_fd2_battle_runtime_char_array_ptr` 的指標值，迴圈中不再重讀（迴圈內只有讀取，沒有寫入或呼叫，不會改變它）；`JMP` 先去比較 |
| 00022f51-00022f55 | src/field/chend1.c:67 | 行為相同 | `INC EDX` 每圈加 1；`CMP EDX,0xB`／`JGE` 是有號比較，`i` 是 `int`，索引 5～0xA 都是正數，號性不影響；共 6 圈，不會是 0 次 |
| 00022f57-00022f6a | src/field/chend1.c:68-72 | 行為相同 | `EAX = EDX`、`SHL 2`、`ADD EDX`、`SHL 4` 得 i×0x50（`runtime_char` 元素大小）；`TEST byte [EBX+EAX+5],1` 測第 i 個元素 +0x05 `flags` 的位元 0 `CHARFLAG_DEAD`，8 位元讀取；`JZ` 跳過存活者，死亡時 `MOV CL,1`；兩條路徑都回到 0x22F51，找到後不提前結束。src/ 以 `(int)CHARFLAG_DEAD` 遮罩，產生同樣的 `TEST byte` |
| 00022f6c-00022f71 | src/field/chend1.c:74-75 | 行為相同 | `MOVZX EAX,CL` 無號擴展後 `TEST EAX,EAX`；`JNZ 0x22FA9` 在有人陣亡時跳到第 7 段對話，全部存活時落下。src/ 的 `if (villager_dead == 0)` 對 `uint8` 產生同樣的擴展與測試，分支順序相同 |
| 00022f73-00022f97 | src/field/chend1.c:76-77 | 行為相同 | 由右至左推入 1（第 9 個參數，肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 6，最後以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00022f9a-00022fa7 | src/field/chend1.c:78-79 | 行為相同 | 推入 0xC6 `ITEM_POWER_POTION`，呼叫 0x1C220 fd2_give_item_to_first_player_char（cdecl 一個參數），`ADD ESP,4` 清除，回傳值不使用；`JMP 0x22FD0` 跳過陣亡分支 |
| 00022fa9-00022fcd | src/field/chend1.c:80-83 | 行為相同 | 與 0x22F73 段相同的九個參數，只有頁編號是 7；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，落到會合點 0x22FD0 |
| 00022fd0-00022fd9 | src/field/chend1.c:85 | 行為相同 | 先推入 2（目標 Y）再推入 0xE（目標 X），呼叫 0x135DD fd2_pan_cursor_and_window，`ADD ESP,8` 清除；src/ 的引數順序 `(0xe, 2)` 相同 |
| 00022fdc-00022fe3 | src/field/chend1.c:86 | 行為相同 | 推入出場群組 4，呼叫 0x10B4E fd2_load_chapter_portraits_and_dump_tmp，`ADD ESP,4` 清除，回傳值不使用 |
| 00022fe6-00022fed | src/field/chend1.c:87 | 行為相同 | 推入 0x64（100），呼叫 0x375B2 delay，`ADD ESP,4` 清除 |
| 00022ff0-00022ff7 | src/field/chend1.c:88 | 行為相同 | 推入過場事件編號 0xE，呼叫 0x1366A fd2_cutscene_event_trigger，`ADD ESP,4` 清除，回傳值不使用 |
| 00022ffa-0002301e | src/field/chend1.c:90-91 | 行為相同 | 與 0x22F73 段相同的九個參數，頁編號 8；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023021-00023021 | src/field/chend1.c:92 | 行為相同 | `MOV dword [0x51A83],0`：32 位元直接寫入 `data_fd2_battle_cursor_overlay_mode`，值 `CURSOR_OVERLAY_NONE`（0） |
| 0002302b-0002303f | src/field/chend1.c:93-94 | 行為相同 | 推入 0xC8（200）呼叫 delay、`ADD ESP,4`；推入 0xF 呼叫 fd2_cutscene_event_trigger、`ADD ESP,4`，回傳值不使用 |
| 00023042-00023066 | src/field/chend1.c:96-97 | 行為相同 | 與 0x22F73 段相同的九個參數，頁編號 9；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00023069-00023069 | src/field/chend1.c:98 | 行為相同 | 再次以 32 位元把 `CURSOR_OVERLAY_NONE`（0）寫入 [0x51A83] `data_fd2_battle_cursor_overlay_mode` |
| 00023073-000230ad | src/field/chend1.c:99-103 | 行為相同 | 依序：delay(0xC8)；先推入 1 再推入 0xE 呼叫 fd2_pan_cursor_and_window、`ADD ESP,8`；delay(0xC8)；推入 0x10 呼叫 fd2_cutscene_event_trigger；delay(0xC8)。每次呼叫後以 `ADD ESP` 清除自己推入的參數，回傳值都不使用；src/ 的順序與引數相同 |
| 000230b0-000230d4 | src/field/chend1.c:105-106 | 行為相同 | 與 0x22F73 段相同的九個參數，頁編號 0xA（src/ 寫 10）；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 000230d7-000230de | src/field/chend1.c:107 | 行為相同 | 推入 8 `CHAR_CELIA`，呼叫 0x112A5 fd2_init_runtime_char_from_base_growth，`ADD ESP,4` 清除，回傳值不使用 |
| 000230e1-000230e1 | src/field/chend1.c:108 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數，不使用回傳值 |
| 000230e6-000230f1 | src/field/chend1.c:109-110 | 行為相同 | `MOV dword [0x53C03],2`：32 位元直接寫入 `data_fd2_chapter_current_chapter_id`，值是 `CH03`（0 起算的章節索引 2），不是讀出再加一；`POP EBX` 還原、`RET` 不清參數，與沒有參數的 cdecl 相符 |
