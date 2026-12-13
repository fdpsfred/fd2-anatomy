# fd2_render_party_roster_with_item_stat_preview

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002ebe0-0002ebee | src/gfx/rndmenu.c:473-498 | 行為相同 | `PUSH 0x70`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x38` 配置區域變數，框架 +0 起 0x10 byte 是 `equip_preview_stats preview`。五個參數都從堆疊讀（入口 ESP +4～+0x14），cdecl，沒有回傳值，與原型 `void (uint32, uint32, uint32, int32, int32)` 相符 |
| 0002ebf1-0002ebff | src/gfx/rndmenu.c:499-502 | 行為相同 | 讀 dword 全域 [0x54153]（`data_fd2_chapter_intro_dialog_subframe_anim_counter`）存進眨眼畫格，等於 3（`CMP EAX,3`／`JNZ`，相等比較沒有號性）時改成 1 |
| 0002ec07-0002ec14 | src/gfx/rndmenu.c:504-507 | 行為相同 | 第 1 個參數存進列數，`CMP EAX,3`／`JLE` 是有號比較，大於 3 時寫 3；src/ 以 `(int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS` 寫出有號比較 |
| 0002ec1c-0002ec25 | src/gfx/rndmenu.c:509 | 行為相同 | 列索引在 EBP，從 0 開始，`CMP EBP,[列數]`／`JGE` 有號比較；列數為 0 或負時一次都不執行，直接到 0x2EF87 結尾 |
| 0002ec2b-0002ec37 | src/gfx/rndmenu.c:510-511 | 行為相同 | [0x5412F]（`data_fd2_ui_menu_scroll_offset`）+ 列索引 + 第 2 個參數，`MOVZX` 讀一個 byte 當角色索引（EDI） |
| 0002ec3a-0002ec47 | src/gfx/rndmenu.c:513 | 行為相同 | `MOV EAX,ESP` 取框架 +0 的 `preview` 位址（只以位址傳出的堆疊實體），依序推入 &preview、第 3 個參數、角色索引，呼叫 0x2EFB7 `fd2_compute_equipped_stats_with_item_preview`，`ADD ESP,0xC` 清除 |
| 0002ec4a-0002ec78 | src/gfx/rndmenu.c:515-519 | 行為相同 | 角色索引 × 0x50（SHL 2、ADD、SHL 4）加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`）；`MOVZX` 讀 word +0x48 `ap`、+0x4A `dp`、+0x4C `hit`、+0x4E `evade`，零擴展後存進四個區域變數 |
| 0002ec7c-0002ec82 | src/gfx/rndmenu.c:520 | 行為相同 | `IMUL EAX,EBP,0x1a`（`MENU_LIST_ROW_HEIGHT`）`ADD EAX,0x75` 存成肖像列 `row_y` |
| 0002ec86-0002ecc3 | src/gfx/rndmenu.c:524-528 | 行為相同 | 角色索引 × 0x30（SHL 2、SUB、SHL 4）加 [0x53A61]（`data_fd2_portrait_sprite_cache`），讀第「眨眼畫格」項 dword 再加回快取起點，得 RLE 串流；目的 `row_y` × 0x140 + 第 5 個參數 + 0xE；推入 0x140、目的、串流，呼叫 0x4DF4C `fd2_tile_blit_24x24_with_dialog_bg_fill`，`ADD ESP,0xC` |
| 0002ecc6-0002ecd9 | src/gfx/rndmenu.c:530-533 | 行為相同 | 名稱顏色預設 0xCD（`DIALOG_TEXT_FILL_COLOR`）；捲動位移 + 列索引與第 4 個參數相等（`CMP`／`JNZ`，相等比較）時改成 0xC9（`DIALOG_TEXT_SELECTED_FILL_COLOR`） |
| 0002ecde-0002ed1c | src/gfx/rndmenu.c:536, 540-545 | 行為相同 | 推入 0（`blink_flag`）、0（`line_height`）、0（`DIALOG_TEXT_BG_NONE`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、名稱顏色、0x140；(`row_y` + 4) × 0x140 + 第 5 個參數存成 `name_line`（框架 +0x10），推入 `name_line` + 0x28；`runtime_char.char_id`（`MOVZX byte [ESI+8]`）+ 1 為頁；推入 [0x53A7D]（`data_fd2_all_game_text_ptr`），呼叫 0x15F84 `fd2_display_dialog_scene`，`ADD ESP,0x24`；回傳值不讀。src/ 的 `upper_line`、`lower_line`、`lower_arrow_line` 與 `atlas` 寫在這之前，原版在各自第一次使用處才計算，三者都是區域運算、`atlas` 每次使用前重新讀全域，順序不影響行為 |
| 0002ed1f-0002ed2d | src/gfx/rndmenu.c:548 | 行為相同 | 推入 `preview.ap`（框架 +0）再推入目前攻擊力，呼叫 0x2EF8F `fd2_pick_stat_compare_color`（參數 `int`、`int`），結果存在 EDI 當數字組 |
| 0002ed30-0002ed5e | src/gfx/rndmenu.c:535, 549-550 | 行為相同 | 讀 [0x54147]（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）加上 [圖集 +0x4E]（精靈 0x12 攻擊力標籤）；(`row_y` + 3) × 0x140 + 第 5 個參數得 `upper_line`（ESI），推入 0x140、精靈、`upper_line` + 0x7A，呼叫 0x4E8AF `fd2_dialog_sprite_blit_normal`，`ADD ESP,0xC` |
| 0002ed61-0002ed79 | src/gfx/rndmenu.c:551-552 | 行為相同 | 推入 3、數字組、目前攻擊力、0x140、`upper_line` + 0x89，呼叫 0x187D6 `fd2_render_decimal_number_to_buffer`，`ADD ESP,0x14` |
| 0002ed7c-0002ed99 | src/gfx/rndmenu.c:553-554 | 行為相同 | 圖集 + [圖集 +0x5E]（精靈 0x16 箭頭），目的 `name_line` + 0x9D（框架 +0x10 讀回），呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002ed9c-0002edb4 | src/gfx/rndmenu.c:555-556 | 行為相同 | 推入 3、數字組、`preview.ap`、0x140、`upper_line` + 0xA5，呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002edb7-0002edc8 | src/gfx/rndmenu.c:559 | 行為相同 | 推入 `preview.dp`（框架 +4）與目前防禦力，呼叫 `fd2_pick_stat_compare_color`，結果存進框架 +0x18 |
| 0002edcb-0002edf9 | src/gfx/rndmenu.c:537, 560-561 | 行為相同 | 圖集 + [圖集 +0x52]（精靈 0x13 防禦力標籤）；(`row_y` + 0xC) × 0x140 + 第 5 個參數得 `lower_line`（EDI），目的 `lower_line` + 0x7A，呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002edfc-0002ee17 | src/gfx/rndmenu.c:562-563 | 行為相同 | 推入 3、數字組、目前防禦力、0x140、`lower_line` + 0x89，呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002ee1a-0002ee4f | src/gfx/rndmenu.c:538, 564-565 | 行為相同 | 圖集 + [圖集 +0x5E]（箭頭）；(`row_y` + 0xD) × 0x140 + 第 5 個參數存成 `lower_arrow_line`（框架 +0x14），目的 `lower_arrow_line` + 0x9D，呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002ee52-0002ee6d | src/gfx/rndmenu.c:566-567 | 行為相同 | 推入 3、數字組、`preview.dp`、0x140、`lower_line` + 0xA5，呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002ee70-0002ee81 | src/gfx/rndmenu.c:570 | 行為相同 | 推入 `preview.hit`（框架 +8）與目前命中，呼叫 `fd2_pick_stat_compare_color`，結果存進框架 +0x18 |
| 0002ee84-0002ee9e | src/gfx/rndmenu.c:571-572 | 行為相同 | 圖集 + [圖集 +0x56]（精靈 0x14 命中標籤），目的 `upper_line` + 0xC4（ESI），呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002eea1-0002eebc | src/gfx/rndmenu.c:573-574 | 行為相同 | 推入 3、數字組、目前命中、0x140、`upper_line` + 0xD6，呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002eebf-0002eedc | src/gfx/rndmenu.c:575-576 | 行為相同 | 圖集 + [圖集 +0x5E]（箭頭），目的 `name_line` + 0xEA，呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002eedf-0002eefa | src/gfx/rndmenu.c:577-578 | 行為相同 | 推入 3、數字組、`preview.hit`、0x140、`upper_line` + 0xF2（`ADD ESI,0xf2`），呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002eefd-0002ef0c | src/gfx/rndmenu.c:581 | 行為相同 | 推入 `preview.evade`（框架 +0xC）與目前閃避，呼叫 `fd2_pick_stat_compare_color`，結果存在 ESI |
| 0002ef0f-0002ef29 | src/gfx/rndmenu.c:582-583 | 行為相同 | 圖集 + [圖集 +0x5A]（精靈 0x15 閃避標籤），目的 `lower_line` + 0xC4（EDI），呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002ef2c-0002ef44 | src/gfx/rndmenu.c:584-585 | 行為相同 | 推入 3、數字組、目前閃避、0x140、`lower_line` + 0xD6，呼叫 `fd2_render_decimal_number_to_buffer` |
| 0002ef47-0002ef64 | src/gfx/rndmenu.c:586-587 | 行為相同 | 圖集 + [圖集 +0x5E]（箭頭），目的 `lower_arrow_line` + 0xEA（框架 +0x14 讀回），呼叫 `fd2_dialog_sprite_blit_normal` |
| 0002ef67-0002ef82 | src/gfx/rndmenu.c:588-590 | 行為相同 | 推入 3、數字組、`preview.evade`、0x140、`lower_line` + 0xF2，呼叫 `fd2_render_decimal_number_to_buffer`；`JMP 0x2EC20` 回到列索引遞增 |
| 0002ef87-0002ef8e | src/gfx/rndmenu.c:591 | 行為相同 | `ADD ESP,0x38`，依序取回 EBP、EDI、ESI、EBX 後 `RET`，呼叫者清除參數 |
