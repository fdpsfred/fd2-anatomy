# fd2_render_promote_candidates_grid

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031019-00031027 | src/gfx/rndmenu.c:834-850 | 行為相同 | `PUSH 0x48`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x10` 配置四個 dword 區域變數（框架 −0x20 文字列基底 `text_line`、−0x1C 列數 `draw_count`、−0x18 眨眼畫格 `blink_frame`、−0x14 肖像列 `row_y`）。五個參數都從堆疊讀（入口 ESP +4～+0x14），cdecl，沒有回傳值，與原型 `void (uint32, uint32, uint32, uint8 *, uint8 *)` 相符；呼叫者 fd2_promote_member_select_loop 以 `ADD ESP,0x14` 清除 |
| 0003102a-00031038 | src/gfx/rndmenu.c:852-855 | 行為相同 | 讀 dword 全域 [0x54153]（`data_fd2_chapter_intro_dialog_subframe_anim_counter`）存進 `blink_frame`，等於 3（`CMP EAX,3`／`JNZ`，相等比較沒有號性）時改成 1 |
| 00031040-0003104d | src/gfx/rndmenu.c:857-860 | 行為相同 | 第 1 個參數存進 `draw_count`，`CMP EAX,3`／`JLE` 是有號比較，大於 3 時寫 3；src/ 以 `(int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS` 寫出有號比較，負的人數不截、迴圈一次都不執行 |
| 00031055-00031057 | src/gfx/rndmenu.c:862 | 行為相同 | 列索引 `row` 在 ESI，從 0 開始，`JMP` 到 0x31140 先做測試 |
| 0003105c-0003109a | src/gfx/rndmenu.c:884-893 | 行為相同 | 推入 0（眨眼旗標）、0（行高）、0（`DIALOG_TEXT_BG_NONE`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、EBP（`text_color`）、0x140（`SCREEN_PITCH`）；之後才以 `row_y`（框架 −0x14）+ 4 乘 0x140（SHL 2、ADD、SHL 6）加第 2 個參數算出 `text_line` 存進框架 −0x20，推入 `text_line` + 0x28；`runtime_char.char_id`（`MOVZX byte [EDI+8]`）+ 1 為頁；推入 [0x53A7D]（`data_fd2_all_game_text_ptr`），呼叫 0x15F84 `fd2_display_dialog_scene`，`ADD ESP,0x24`；回傳值不讀。src/ 把 `text_line` 的指定寫在第 3 個引數內，Watcom 由右往左推入引數，所以計算排在右邊六個 `PUSH` 之後，與原版相同 |
| 0003109d-000310ca | src/gfx/rndmenu.c:894-898 | 行為相同 | 同樣推入 0、0、0、0x4C、`text_color`、0x140，`text_line`（框架 −0x20 讀回）+ 0x82；`runtime_char.job_id`（`MOVZX byte [EDI+0x20]`）+ 0x96（`GAME_TEXT_JOB_NAME_BASE`）為頁，呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24`；EDI 由 callee 保存 |
| 000310cd-000310f5 | src/gfx/rndmenu.c:899-903 | 行為相同 | 同樣推入 0、0、0、0x4C、`text_color`、0x140，`text_line` + 0xAF；頁 0x251（`GAME_TEXT_PROMOTE_INTO`），呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24` |
| 000310f8-0003110c | src/gfx/rndmenu.c:905-906 | 行為相同 | [0x5412F]（`data_fd2_ui_menu_scroll_offset`）+ ESI + 第 5 個參數，`MOVZX` 讀 byte（目標形態）零擴展後推入，呼叫 0x4E48D `fd2_get_class_promotion_data_entry`（參數 `int`），`ADD ESP,4`；回傳的項目位址留在 EAX。回傳型別是 `const class_promotion_data_entry *`，src/ 直接存進同型別的 `promotion`，不轉型 |
| 0003110f-0003113c | src/gfx/rndmenu.c:907-911 | 行為相同 | 推入 0、0、0、0x4C、`text_color`、0x140，`text_line` + 0xEF（以 EDX 計算，EAX 仍是項目位址）；`class_promotion_data_entry.job_id`（`MOVZX byte [EAX]`）+ 0x96 為頁，呼叫 `fd2_display_dialog_scene`，`ADD ESP,0x24` |
| 0003113f-00031144 | src/gfx/rndmenu.c:862 | 行為相同 | `INC ESI`；`CMP ESI,[draw_count]`／`JGE` 是有號比較，src/ 以 `(int32)row < (int32)draw_count` 寫出；列數為 0 或負時一次都不執行 |
| 0003114a-00031168 | src/gfx/rndmenu.c:863-865 | 行為相同 | [0x5412F] + 列索引 + 第 4 個參數，`MOVZX` 讀 byte 當角色索引；× 0x50（SHL 2、ADD、SHL 4）加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`）得 `member`（EDI）。原版把角色索引放在 EBP，重建版放在 EBX，其餘指令相同；試過角色索引改成 `int`、改變區域變數的宣告順序都不改變這個選擇（`rebuild_info/original_compiler.md`「暫存器配置造成的一條搬移」所說整個函式的配置狀態），只是暫存器不同，行為相同 |
| 0003116a-00031170 | src/gfx/rndmenu.c:866 | 行為相同 | `IMUL EAX,ESI,0x1a`（`MENU_LIST_ROW_HEIGHT`）`ADD EAX,0x75` 存成 `row_y`（框架 −0x14） |
| 00031174-000311b1 | src/gfx/rndmenu.c:868-877 | 行為相同 | 角色索引 × 0x30（SHL 2、SUB、SHL 4）；讀一次 [0x53A61]（`data_fd2_portrait_sprite_cache`）到 EBP 當 `cache`，`LEA EDX,[EAX+EBP]` 得快取槽，讀第 `blink_frame` 項 dword 再加回 `cache` 得 RLE 串流（EDX）；推入 0x140、`row_y` × 0x140 + 第 2 個參數 + 0xE、串流，呼叫 0x4DF4C `fd2_tile_blit_24x24_with_dialog_bg_fill`，`ADD ESP,0xC`。角色索引的暫存器同上一段，重建版以 EBX 計算槽位移 |
| 000311b4-000311cf | src/gfx/rndmenu.c:879-882 | 行為相同 | `text_color`（EBP）預設 0xCD（`DIALOG_TEXT_FILL_COLOR`）；[0x5412F] + 列索引與第 3 個參數相等（`CMP`／`JNZ`，相等比較沒有號性）時改成 0xC9（`DIALOG_TEXT_SELECTED_FILL_COLOR`），兩條路都 `JMP` 回 0x3105C 的第一次呼叫。`text_color` 宣告成 `uint32`，指令是 dword 的 `MOV EBP,imm32`，與原版相同 |
| 000311d4-000311db | src/gfx/rndmenu.c:913 | 行為相同 | `ADD ESP,0x10`，依序取回 EBP、EDI、ESI、EBX 後 `RET`，呼叫者清除參數。重建版的迴圈出口 `JGE` 跳進同一個模組中 fd2_render_party_roster_grid 內容相同的結尾（編譯器合併相同的結尾），原版有自己的結尾；執行的指令相同 |
