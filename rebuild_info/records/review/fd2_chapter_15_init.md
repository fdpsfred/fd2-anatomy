# fd2_chapter_15_init

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000334d9-000334e3 | src/field/chinit.c:830-832 | 行為相同 | `PUSH 0x2c`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX` 保存 callee-save 暫存器，由共用尾段 0x3359E `POP EBX` 還原。本體沒有指令讀入口 ESP 以上的位置或傳入的暫存器，與 `void (void)` 相符；EBX 承載 `page_base` |
| 000334e4-000334e4 | src/field/chinit.c:834 | 行為相同 | 呼叫 0x205DA fd2_init_battle_state_for_chapter，沒有參數，不使用回傳值 |
| 000334e9-000334f7 | src/field/chinit.c:835-838 | 行為相同 | 推入 0xC `CHAR_KELLY`，呼叫 0x33499 fd2_check_party_has_char_id（cdecl 一個參數），`ADD ESP,4` 清除；只取回傳值的低 byte：`XOR AL,1`、`MOV AH,3`、`MUL AH`（AX = AL × 3），0x33510 `MOVZX EBX,AL` 取乘積的低 byte 零擴展。src/ 的 `& 0xff`、`^ 1`、`* 3`、`& 0xff` 依序對應，回傳 1 得 0、回傳 0 得 3；其他回傳值同樣只看低 byte，兩邊算式相同。寫法附原版位址的註解 |
| 000334f9-0003351f | src/field/chinit.c:839-840 | 行為相同 | 由右至左推入 1（第 9 個參數，眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`，0x33510 的 `MOVZX` 夾在推入之間（不影響已推入的值），推入 EBX＝`page_base`，再以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr` 的值；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除，回傳值不使用 |
| 00033522-0003352b | src/field/chinit.c:841 | 行為相同 | 先推入 Y＝0x11、後推入 X＝0x18，呼叫 0x135DD fd2_pan_cursor_and_window（cdecl 兩個參數：目標 X、目標 Y），`ADD ESP,8` 清除。src/ 的引數順序 (0x18, 0x11) 相同 |
| 0003352e-00033554 | src/field/chinit.c:842-843 | 行為相同 | 同 0x334F9 段的九個參數，頁編號是 `LEA EAX,[EBX+1]` 算出的 `page_base + 1`（EBX 不變）；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00033557-00033557 | src/field/chinit.c:844 | 行為相同 | 以 32 位元把 0 寫入 [0x51A83] `data_fd2_battle_cursor_overlay_mode`；src/ 寫 `CURSOR_OVERLAY_NONE`（值 0） |
| 00033561-00033568 | src/field/chinit.c:845 | 行為相同 | 推入事件編號 0x30，呼叫 0x1366A fd2_cutscene_event_trigger（cdecl 一個參數），`ADD ESP,4` 清除 |
| 0003356b-00033591 | src/field/chinit.c:846-847 | 行為相同 | 同 0x334F9 段的九個參數，頁編號是 `ADD EBX,2` 後推入的 `page_base + 2`；EBX 之後只由 0x3359E 還原，不再使用；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 |
| 00033594-0003359b | src/field/chinit.c:848 | 行為相同 | 推入角色槽 0，呼叫 0x12D7B fd2_pan_cursor_to_char（cdecl 一個參數），`ADD ESP,4` 清除。這段也是 fd2_chapter_23_init（0x338BF）與 fd2_chapter_28_init（0x33DB5）以 JMP 進入的共用尾段 |
| 0003359e-0003359f | src/field/chinit.c:849 | 行為相同 | `POP EBX` 還原入口保存的 EBX，`RET` 返回，EAX 不作回傳值，與 `void` 相符；重建版的機器碼與改寫前的建置相同 |
