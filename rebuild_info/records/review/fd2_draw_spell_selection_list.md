# fd2_draw_spell_selection_list

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001ceed-0001cefa | src/spell/spellsel.c:134-136 | 行為相同 | 編譯器序言 `PUSH 0x5c`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`、`ESI`、`EDI`、`EBP` 保存 callee-saved 暫存器（watcom_abi.md） |
| 0001cefb-0001cf0d | src/spell/spellsel.c:137-146 | 行為相同 | `SUB ESP,0x24` 配置 `spell_ids[32]`（[ESP]，每項 `uint8`）與 `spell_count`（[ESP+0x20]）；`MOV EAX,ESP`／`PUSH EAX` 推入陣列位址，`PUSH [ESP+0x3C]` 推入入口 +4 的 `caster_idx`，`CALL fd2_build_usable_spell_list`（0x1C269）、`ADD ESP,8` 清除 2 個參數，回傳的已學法術數存進 `spell_count`。callee 寫入的筆數不受限，陣列只有 0x20 byte，重建版的框架配置相同 |
| 0001cf11-0001cf13 | src/spell/spellsel.c:148 | 行為相同 | `XOR ESI,ESI` 把 `cell` 設為 0，`JMP 0x1CFA4` 先跳到迴圈條件；`spell_count` ≤ 0 時迴圈 0 次 |
| 0001cf18-0001cf21 | src/spell/spellsel.c:163-166 | 行為相同 | 由右往左推入 fd2_display_dialog_scene 的第 9～4 個參數：眨眼旗標 0、行高 0、`DIALOG_TEXT_BG_NONE`（0）、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、EAX 中的 `color`、`SCREEN_PITCH`（0x140） |
| 0001cf26-0001cf38 | src/spell/spellsel.c:165 | 行為相同 | 已推入 6 個參數後 `[ESP+0x58]` 是入口 +0xC 的 `render_buf`，`ADD EDI,EBX` 加上 `cell_x` 得 `render_buf + cell_x`；`name_y` ×5 再 SHL 6 即 ×`SCREEN_PITCH`，加 EDI 後推入當第 3 個參數。32 位元加法與乘以正常數，號性無關 |
| 0001cf39-0001cf4f | src/spell/spellsel.c:163-164 | 行為相同 | `MOVZX EAX,byte [ESP+ESI+0x1C]`（已推入 7 個參數，即 `spell_ids[cell]`，零擴展）加 `GAME_TEXT_SPELL_NAME_BASE`（0x1B9）推入當頁編號，`PUSH [0x53A7D]`（`data_fd2_all_game_text_ptr`），`CALL fd2_display_dialog_scene`（0x15F84）後 `ADD ESP,0x24` 清掉 9 個參數，回傳值不用 |
| 0001cf52-0001cf77 | src/spell/spellsel.c:168-171 | 行為相同 | 推入 `UI_SPRITE_SPELL_LIST_MP`（0x5C）、`[0x53A81]`（`data_fd2_ui_anim_sprite_sheet_ptr`）、`SCREEN_PITCH`；`LEA EDX,[EBP+5]` 後 ×5、SHL 6 得 `mp_row = (name_y + 5) * SCREEN_PITCH` 留在 EBP；`LEA EAX,[EDI+0x32]`、`ADD EAX,EBP` 即 `render_buf + cell_x + 0x32 + mp_row`；`CALL fd2_blit_sheet_sprite_at_offset`（0x1685C）、`ADD ESP,0x10` |
| 0001cf7a-0001cf84 | src/spell/spellsel.c:173 | 行為相同 | `MOVZX EAX,byte [ESP+ESI]` 讀 `spell_ids[cell]` 推入，`CALL fd2_get_spell_effect_entry`（0x4E516）、`ADD ESP,4`；回傳的項目位址在 EAX 即 `effect` |
| 0001cf87-0001cfa0 | src/spell/spellsel.c:174-176 | 行為相同 | 推入位數 2、`UI_SPRITE_DIGITS_GREEN`（0x2A）、`MOVZX EAX,byte [EAX+5]`（`effect->mp_cost`，零擴展）、`SCREEN_PITCH`，再以 `ADD EDI,0x49`、`ADD EDI,EBP` 得 `render_buf + cell_x + 0x49 + mp_row`；`CALL fd2_render_decimal_number_to_buffer`（0x187D6）、`ADD ESP,0x14` |
| 0001cfa3-0001cfa8 | src/spell/spellsel.c:148,178 | 行為相同 | `INC ESI` 是 `cell++`；`CMP ESI,[ESP+0x20]`／`JGE` 是有號的 `cell < spell_count`（兩者都是 `int`）。離開迴圈時原版跳進 fd2_display_dialog_scene 的共用尾段 0x15309（`ADD ESP,0x24`、POP EBP/EDI/ESI/EBX、RET），重建版是自己相同內容的結尾，不設 EAX，函式為 void |
| 0001cfae-0001cfc0 | src/spell/spellsel.c:151 | 行為相同 | `SAR EDX,0x1F`、`SHL EDX,2`、`SBB EAX,EDX`、`SAR EAX,2` 是 `int` 的 `cell / 4`（向 0 取整的有號除法），`IMUL 0x64`、`LEA EBX,[EAX+0x12]` 得 `cell_x`，留在 EBX |
| 0001cfc3-0001cfd4 | src/spell/spellsel.c:152 | 行為相同 | `MOV EDI,4`、符號擴展後 `IDIV EDI` 的餘數是 `int` 的 `cell % 4`，`IMUL 0x16`、`LEA EBP,[EDX+0x67]` 得 `name_y` |
| 0001cfd7-0001cfeb | src/spell/spellsel.c:155-158 | 行為相同 | `MOV EAX,0xCD`（`DIALOG_TEXT_FILL_COLOR`）後 `CMP ESI,[ESP+0x3C]`（入口 +8 的 `highlighted_idx`）／`JNZ 0x1CF18`，相等時 `MOV EAX,0xC9`（`DIALOG_TEXT_SELECTED_FILL_COLOR`）再 `JMP 0x1CF18`；只做相等比較，號性無關，`SPELL_LIST_NO_HIGHLIGHT`（−1）不會等於任何 `cell` |
