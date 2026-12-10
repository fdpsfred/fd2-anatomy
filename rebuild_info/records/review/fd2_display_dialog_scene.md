# fd2_display_dialog_scene

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015f84-00015f92 | src/dialog/dialog.c:83-100 | 行為相同 | 入口 `PUSH 0x5c`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x24`（12 byte 的數字字串在框架底，另有下一個運算碼的位址、數字迴圈計數、對話框列、對話框緩衝區、行號、數字位數）。cdecl、九個堆疊參數在入口 +4～+0x24（指令中的 `[ESP+0x38]`～`[ESP+0x58]`），呼叫者清除；回傳值在 EAX |
| 00015f95-00015fbd | src/dialog/dialog.c:102-106 | 行為相同 | 第 1 個參數載入 ESI 當 bytecode 游標；行號 `[ESP+0x1C]`、對話框緩衝區 `[ESP+0x18]`、對話框列 `[ESP+0x14]` 清 0；第 3 個參數（繪製位置）放 EBP；`MOVSX EAX,word [ESI+EAX*2]`（頁位移表第「第 2 個參數」項，有號延伸）、`ADD ESI,EAX`。重建版的游標在 EDI（原版的 ESI、EDI 對調），條數相同 |
| 00015fbf-00015fbf | src/dialog/dialog.c:108 | 行為相同 | `JMP 0x1630D` 先到迴圈的測試 |
| 00015fc4-00015fc7 | src/dialog/dialog.c:119 | 行為相同 | `CMP EAX,-3`（`DIALOG_OP_PAGE_BREAK`）、`JNE 0x16049` |
| 00015fcd-00015ff1 | src/dialog/dialog.c:120-125 | 行為相同 | `[0x53c67]` `data_fd2_dialog_active_portrait_blit_offset` 等於 0x728 或 0x9017，而且行號等於 3（`PORTRAIT_DIALOG_TEXT_LAST_LINE`）時呼叫 fd2_scroll_portrait_dialog_text_up_one_line（0x16E24，沒有參數）、行號減 1 |
| 00015ff5-0001600d | src/dialog/dialog.c:126-128 | 行為相同 | EAX = 第 4 個參數（列距）× 第 8 個參數（行高），`INC dword [ESP+0x1c]`，再乘行號（`IMUL`，低 32 位元）；EBP = 第 3 個參數 + EAX；`ADD ESI,2` |
| 00016010-0001602f | src/dialog/dialog.c:129-132 | 行為相同 | 肖像位置是 0x728 或 0x9017 時 `PUSH 0` 呼叫 fd2_paint_portrait_to_dialog_area（0x16559） |
| 00016032-00016044 | src/dialog/dialog.c:133-134 | 行為相同 | `PUSH 1` 呼叫 fd2_wait_for_input_dialog_with_blink（0x16C57）；第 9 個參數的位置寫 1；`JMP 0x1630D` |
| 00016049-0001604c | src/dialog/dialog.c:136 | 行為相同 | `LEA EDX,[ESI+2]` 存 `[ESP+0xC]`：下一個運算碼的位址 |
| 00016050-00016081 | src/dialog/dialog.c:137-142 | 行為相同 | `CMP EAX,-4`（`DIALOG_OP_EMBED_LAST_ACTION_TEXT`）；相等時推入 1、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C、0xCD、第 4 個參數、EBP、`[0x53ad9]` `data_fd2_dialog_last_action_text_id_param`、`[0x53a7d]` `data_fd2_all_game_text_ptr` 遞迴呼叫自己（0x15F84），EAX 當新的繪製位置放 EBP；游標換成 `[ESP+0xC]`。0x1606D 起是下一個分支共用的呼叫 |
| 00016086-000160a3 | src/dialog/dialog.c:143-148 | 行為相同 | `CMP EAX,-5`（`DIALOG_OP_EMBED_DROP_SWAP_TEXT`）；同樣的引數，頁碼是 `[0x53add]` `data_fd2_dialog_drop_swap_text_id_param`，`JMP 0x1606D` |
| 000160a5-000160a8 | src/dialog/dialog.c:149 | 行為相同 | `CMP EAX,-6`（`DIALOG_OP_EMBED_NUMBER`）、`JNE 0x16140` |
| 000160ae-000160d1 | src/dialog/dialog.c:150-151 | 行為相同 | 推入 `[0x53ae1]` `data_fd2_dialog_last_action_value_param`、0x5014C（"%d"）、框架底的緩衝區呼叫 sprintf（0x377D9）；再以緩衝區呼叫 strlen（0x37805），AL 存 `[ESP+0x20]`（只留低 byte） |
| 000160d5-000160ef | src/dialog/dialog.c:152 | 行為相同 | 計數 `[ESP+0x10]` 清 0、先到測試；0x160DF `ADD EBP,0x10`（`GLYPH_WIDTH`）、`INC` 計數；`MOVZX EAX,byte [ESP+0x20]`、`CMP EAX,[ESP+0x10]`、`JLE 0x16362`（有號；位數零延伸）：結束時到 0x16362 的 `ADD ESI,2` |
| 000160f5-0001611e | src/dialog/dialog.c:153-155 | 行為相同 | 四條 `PUSH dword [ESP+0x50]` 依序推入第 7、6、5、4 個參數（整個 dword，沒有擴展）；推入 EBP、`MOVZX EAX,byte [ESP+EAX+0x14]`（第 i 個字元，零延伸）減 0x30、`[0x53a75]` `data_fd2_chinese_font_sheet` 呼叫 fd2_blit_glyph_1bpp_with_outline（0x4EA2A，七個堆疊參數）。第 7 個參數的原型是 `uint32` 時重建版同樣是 `PUSH dword [ESP+0x50]` |
| 00016121-0001613e | src/dialog/dialog.c:156-161 | 行為相同 | 呼叫 fd2_check_keyboard_buffer_nonempty（0x10620），`TEST EAX,EAX`：不是 0 時第 9 個參數的位置寫 0；該位置不是 0 時呼叫 fd2_portrait_blink_animation_step（0x164E8）；回到 0x160DF |
| 00016140-00016143 | src/dialog/dialog.c:163 | 行為相同 | `CMP EAX,-0x11`（`DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID`）、`JNE 0x1622A` |
| 00016149-00016171 | src/dialog/dialog.c:164-168 | 行為相同 | `[ESP+0x18]` 不是 0（已有開著的對話框）時：`PUSH 0` 呼叫 fd2_paint_portrait_to_dialog_area、`PUSH 0` 呼叫 fd2_wait_for_input_dialog_with_blink、推入對話框列與對話框緩衝區呼叫 fd2_close_dialog_panels_then_slide_out_to_cursor（0x16B43，cdecl 兩個參數） |
| 00016174-0001619a | src/dialog/dialog.c:169-174 | 行為相同 | `[0x53c67]` 寫 0x728（`DIALOG_PORTRAIT_POS_TOP`）；`MOVZX EBP,word [ESI+2]`（運算元，零延伸）；以它呼叫 fd2_find_char_by_id_or_template（0x12C60）；`CMP EAX,-1`（`CHAR_IDX_NONE`）：找得到時對話框列 = 2（`DIALOG_FRAME_TOP_ROW`），找不到時 0 |
| 000161a2-000161ad | src/dialog/dialog.c:175-178 | 原本不同、已由行為修正 commit 修正 | `CMP EBP,0x27`、`JE 0x161B1`：運算元不是 0x27 時 `MOV EDI,[0x53c1b]`（`data_fd2_dialog_current_speaker_char_ptr`）、`MOVZX EBP,byte [EDI+7]`（`form_id`）；是 0x27 時 EDI 不載入，保留先前的值（進入函式後沒寫過就是呼叫者留下的值，開過對話框後是上一張肖像圖的位址）。src/ 的 `record` 在這條路徑同樣不指定。行為修正的 commit：「src/dialog/dialog.c: 行為修正——fd2_display_dialog_scene 的說話者紀錄與肖像圖共用同一個未初始化的暫存器（0x161A2-0x161EC、0x1628C-0x162D1）」 |
| 000161b1-000161c5 | src/dialog/dialog.c:179-181 | 行為相同 | 推入 EBP、`[0x53a85]` `data_fd2_portrait_sprite_buf_ptr`、0x51A70（"DATO.DAT"）呼叫 fd2_load_dat_resource（0x111BA），EAX 寫回 `[0x53a85]` |
| 000161ca-000161df | src/dialog/dialog.c:182-183 | 原本不同、已由行為修正 commit 修正 | 推入對話框列、`MOVZX EAX,byte [EDI+1]`（`pos_y`）、`MOVZX EAX,byte [EDI]`（`pos_x`）呼叫 fd2_play_dialog_open_animation（0x165AC，cdecl 三個參數），EAX 存 `[ESP+0x18]`。EDI 就是 0x161A7 的那個暫存器，運算元是 0x27 時讀的是保留值所指的兩個 byte；src/ 經同一個變數 `record` 讀。0x161CE 起是 `DIALOG_OP_SPEAKER_TOP_BY_SLOT` 共用的尾段 |
| 000161e3-00016205 | src/dialog/dialog.c:184-187 | 原本不同、已由行為修正 commit 修正 | `MOV EDI,[0x53a85]`、`MOVZX EAX,byte [EDI]`、`ADD EDI,EAX`：肖像圖的位址寫進同一個暫存器（之後運算元 0x27 的路徑讀到的就是它）；推入 0x140、EDI、0xA0000 + `[0x53c67]` 呼叫 fd2_dialog_sprite_blit_normal（0x4E8AF） |
| 00016208-00016225 | src/dialog/dialog.c:188-192 | 行為相同 | 第 9 個參數的位置寫 1、行號清 0、第 3 個參數的位置與 EBP 都寫 0xA0B4F（0xA0000 + 9 × 0x140 + 15）；`JMP 0x1630A`（`ADD ESI,4`） |
| 0001622a-0001622d | src/dialog/dialog.c:193 | 行為相同 | `CMP EAX,-0x12`（`DIALOG_OP_SPEAKER_BOTTOM_BY_CHAR_ID`）、`JNE 0x16367` |
| 00016233-0001625b | src/dialog/dialog.c:194-198 | 行為相同 | 與 0x16149-0x16171 相同：關掉已開著的對話框 |
| 0001625e-00016284 | src/dialog/dialog.c:199-204 | 行為相同 | `[0x53c67]` 寫 0x9017（`DIALOG_PORTRAIT_POS_BOTTOM`）；運算元零延伸放 EBP、呼叫 fd2_find_char_by_id_or_template；找得到時對話框列 = 0x70（`DIALOG_FRAME_BOTTOM_ROW`），找不到時 0 |
| 0001628c-000162c4 | src/dialog/dialog.c:205-211 | 原本不同、已由行為修正 commit 修正 | 不比較 0x27：一律 `MOV EDI,[0x53c1b]`、`MOVZX EBP,byte [EDI+7]`；fd2_load_dat_resource 的呼叫同上；推入對話框列、`byte [EDI+1]`、`byte [EDI]` 呼叫 fd2_play_dialog_open_animation，EAX 存 `[ESP+0x18]`。0x162B3 起是 `DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT` 共用的尾段。src/ 改成與上一個分支同一個變數 `record` |
| 000162c8-000162ea | src/dialog/dialog.c:212-215 | 原本不同、已由行為修正 commit 修正 | 肖像圖的位址寫進 EDI；推入 0x140、EDI、0xA0000 + `[0x53c67]` 呼叫 fd2_dialog_sprite_blit_mirrored（0x4E8E1） |
| 000162ed-00016305 | src/dialog/dialog.c:216-219 | 行為相同 | 第 9 個參數的位置寫 1、行號清 0、第 3 個參數的位置與 EBP 都寫 0xA951F（0xA0000 + 119 × 0x140 + 95） |
| 0001630a-0001630a | src/dialog/dialog.c:192、220、244、268 | 行為相同 | `ADD ESI,4`：四個開對話框的運算碼都帶一個 word 運算元 |
| 0001630d-0001631c | src/dialog/dialog.c:108-109 | 行為相同 | `MOVSX EAX,word [ESI]`（運算碼，有號延伸）；`CMP EAX,-1`（`DIALOG_OP_END`）、`JE 0x164AC`；`CMP EAX,-2`（`DIALOG_OP_LINE_ADVANCE`）、`JNE 0x15FC4` |
| 00016322-00016346 | src/dialog/dialog.c:110-115 | 行為相同 | 與 0x15FCD-0x15FF1 相同：肖像對話框的第 3 行先把文字往上捲一行 |
| 0001634a-00016360 | src/dialog/dialog.c:116-117 | 行為相同 | `MOV EAX,[ESP+0x44]`、`IMUL EAX,[ESP+0x54]`、`INC dword [ESP+0x1c]`、`IMUL EAX,[ESP+0x1c]`、`MOV EBP,[ESP+0x40]`、`ADD EBP,EAX`。重建版把乘積直接算在 EBP，最後是 `ADD EBP,[ESP+0x40]`，少 0x1635C 的 `MOV EBP,[ESP+0x40]` 一條，值相同；同一句在 0x15FF5-0x1600B 兩邊都是 6 條。這是整個函式的暫存器配置造成的差別，沒有自然的寫法能重現原版（`rebuild_info/original_compiler.md`「暫存器配置造成的一條搬移」、`tests/timing/register_move.tsv`） |
| 00016362-00016365 | src/dialog/dialog.c:118、162 | 行為相同 | `ADD ESI,2`、`JMP 0x1630D`：換行與數字兩個分支共用 |
| 00016367-0001636a | src/dialog/dialog.c:221 | 行為相同 | `CMP EAX,-0x13`（`DIALOG_OP_SPEAKER_TOP_BY_SLOT`）、`JNE 0x163E3` |
| 0001636c-00016394 | src/dialog/dialog.c:222-226 | 行為相同 | 與 0x16149-0x16171 相同：關掉已開著的對話框 |
| 00016397-000163de | src/dialog/dialog.c:227-235 | 行為相同 | `[0x53c67]` 寫 0x728；`MOVZX EDI,word [ESI+2]`（運算元，零延伸）×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr` 放 EDI；`MOVZX EBP,byte [EDI+7]`；對話框列 = 2；fd2_load_dat_resource 的呼叫同上；`PUSH 2`、`JMP 0x161CE`（共用的尾段從 EDI 讀 `pos_y`、`pos_x`）。沒有範圍檢查 |
| 000163e3-000163e6 | src/dialog/dialog.c:245 | 行為相同 | `CMP EAX,-0x14`（`DIALOG_OP_SPEAKER_BOTTOM_BY_SLOT`）、`JNE 0x1645F` |
| 000163e8-00016410 | src/dialog/dialog.c:246-250 | 行為相同 | 與 0x16149-0x16171 相同 |
| 00016413-0001645a | src/dialog/dialog.c:251-259 | 行為相同 | 與 0x16397-0x163DE 相同，肖像位置 0x9017、對話框列 0x70，`PUSH 0x70`、`JMP 0x162B3` |
| 0001645f-0001647c | src/dialog/dialog.c:269-271 | 行為相同 | 其餘的值是字形編號：四條 `PUSH dword [ESP+0x50]`（第 7、6、5、4 個參數）、EBP、EAX（有號延伸的運算碼）、`[0x53a75]` 呼叫 fd2_blit_glyph_1bpp_with_outline |
| 0001647f-000164a7 | src/dialog/dialog.c:272-278 | 行為相同 | `ADD EBP,0x10`；游標換成 `[ESP+0xC]`；呼叫 fd2_check_keyboard_buffer_nonempty，不是 0 時第 9 個參數的位置寫 0；該位置不是 0 時呼叫 fd2_portrait_blink_animation_step；回到 0x1630D |
| 000164ac-000164e3 | src/dialog/dialog.c:282-289 | 行為相同 | `[ESP+0x18]` 不是 0 時：fd2_paint_portrait_to_dialog_area(0)、fd2_wait_for_input_dialog_with_blink(0)、fd2_close_dialog_panels_then_slide_out_to_cursor（對話框緩衝區、對話框列），`[0x53c67]` 寫 0；`MOV EAX,EBP`（回傳目前的繪製位置）；`JMP 0x15309`：另一個函式本體內相同的結尾（`ADD ESP,0x24`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的同一組指令、少一條 `JMP`（`tests/timing/shared_epilogue.tsv`） |
