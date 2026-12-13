# fd2_render_promote_members_grid

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00030a47-00030a55 | src/gfx/rndmenu.c:716-732 | 行為相同 | `PUSH 0x4C`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x14` 配置五個純量區域變數。四個參數都從堆疊讀（入口 ESP +4～+0x10），cdecl，呼叫者以 `ADD ESP,0x10` 清除；沒有回傳值，與原型 `void (uint32, uint32, uint32, uint8 *)` 相符 |
| 00030a58-00030a66 | src/gfx/rndmenu.c:734-737 | 行為相同 | 讀 dword 全域 [0x54153]（`data_fd2_chapter_intro_dialog_subframe_anim_counter`）存進框架 −0x20 的 `blink_frame`，等於 3（`CMP EAX,3`／`JNZ`，相等比較沒有號性）時改寫成 1 |
| 00030a6e-00030a7a | src/gfx/rndmenu.c:739-742 | 行為相同 | 第 1 個參數存進框架 −0x24 的 `draw_count`；`CMP EAX,3`／`JLE` 是有號比較，大於 3 時寫 3（`MENU_PORTRAIT_ROW_VISIBLE_CELLS`）；src/ 以 `(int32)candidate_count > (int)MENU_PORTRAIT_ROW_VISIBLE_CELLS` 寫出有號比較，負數與 0 保持原值 |
| 00030a81-00030a83 | src/gfx/rndmenu.c:747 | 行為相同 | 列索引 `row` 在 EDI，從 0 開始，跳到迴圈條件 0x30B7D |
| 00030a88-00030ac2 | src/gfx/rndmenu.c:770-775 | 行為相同 | 推入 0（逐字眨眼旗標）、0（行高）、0（`DIALOG_TEXT_BG_NONE`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、EBX（`text_color`）、0x140（`SCREEN_PITCH`）；框架 −0x14 的列頂（`row_offset` + 0x75）+ 4 乘 0x140（SHL 2、ADD、SHL 6）加第 2 個參數得 `text_line`（EBP），推入 `text_line` + 0x28；`runtime_char.char_id`（`MOVZX byte [ESI+8]`）+ 1 為頁；推入 [0x53A7D]（`data_fd2_all_game_text_ptr`），呼叫 0x15F84 `fd2_display_dialog_scene`，`ADD ESP,0x24`；回傳值不讀。src/ 的 `(row_offset + 0x79)` 是同一個列 |
| 00030ac5-00030aef | src/gfx/rndmenu.c:776-780 | 行為相同 | 同上的後 6 個參數；推入 `text_line` + 0x82；`runtime_char.race_id`（`MOVZX byte [ESI+0x1F]`）+ 0x8C（`GAME_TEXT_RACE_NAME_BASE`）為頁；ESI 與 EBP 跨過 callee 保存，呼叫 0x15F84，`ADD ESP,0x24` |
| 00030af2-00030b1c | src/gfx/rndmenu.c:781-785 | 行為相同 | 同上的後 6 個參數；`ADD EBP,0xAF` 後推入（`text_line` + 0xAF，EBP 之後不再使用）；`runtime_char.job_id`（`MOVZX byte [ESI+0x20]`）+ 0x96（`GAME_TEXT_JOB_NAME_BASE`）為頁；呼叫 0x15F84，`ADD ESP,0x24` |
| 00030b1f-00030b4f | src/gfx/rndmenu.c:787-790 | 行為相同 | 推入 0xF（`MENU_SCREEN_SPRITE_GOLD`）、[0x54147]（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）、0x140；列頂 + 8 乘 0x140 加第 2 個參數得 `price_line`（EBX），推入 `price_line` + 0xDC，呼叫 0x1685C `fd2_blit_sheet_sprite_at_offset`，`ADD ESP,0x10`。src/ 的 `(row_offset + 0x7d)` 是同一個列 |
| 00030b52-00030b79 | src/gfx/rndmenu.c:791-796 | 行為相同 | 推入 5（位數）、0x77（`UI_SPRITE_DIGITS_YELLOW`）；框架 −0x18 的 `job_id` − 1 以倍率 2 讀 int16 表 0x5266B（`data_fd2_ui_per_job_revive_or_promote_cost_table`），`MOVSX` 有號擴展，`IMUL` 框架 −0x1C 的等級（零擴展的 byte）；src/ 寫 `(int32)表值 * (uint32)level`，32 位元乘積的低 32 位元與有號乘法相同；推入乘積、0x140、`price_line` + 0xE4，呼叫 0x187D6 `fd2_render_decimal_number_to_buffer`，`ADD ESP,0x14` |
| 00030b7c-00030b80 | src/gfx/rndmenu.c:747-748 | 行為相同 | `INC EDI`；`CMP EDI,[ESP]`／`JGE` 是有號比較，`row` 達到 `draw_count` 時跳到 0x2D7B5（與 fd2_animate_chapter_intro_dialog_wings 共用的編譯器尾段：`ADD ESP,0x14`、POP 四個暫存器、RET）；`draw_count` 為 0 或負時一次都不執行。src/ 在條件中讀 `data_fd2_battle_runtime_char_array_ptr` 的寫法只影響編譯器的排程，讀取本身在 0x30B9E |
| 00030b86-00030b91 | src/gfx/rndmenu.c:749-750 | 行為相同 | dword [0x5412F]（`data_fd2_ui_menu_scroll_offset`）+ `row` + 第 4 個參數，`MOVZX` 讀一個 byte 當 `char_idx`（EBX） |
| 00030b94-00030bb3 | src/gfx/rndmenu.c:747, 751-752 | 行為相同 | `char_idx` × 0x50（SHL 2、ADD、SHL 4）加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`）得 ESI；`runtime_char.job_id`（+0x20）零擴展後減 1 存進框架 −0x18，`runtime_char.level`（+0x21）零擴展後存進框架 −0x1C。src/ 的 `job_id`、`level` 是 uint8，用到時才擴展並減 1，值相同 |
| 00030bb7-00030bbd | src/gfx/rndmenu.c:753 | 行為相同 | `IMUL EAX,EDI,0x1A`（`MENU_LIST_ROW_HEIGHT`）`ADD EAX,0x75` 存進框架 −0x14 當列頂；src/ 的 `row_offset` 不含 0x75，每次使用都加上對應的位移（0x75、0x79、0x7D），編譯器合併成同一個列頂 |
| 00030bc1-00030bff | src/gfx/rndmenu.c:755-763 | 行為相同 | `char_idx` × 0x30（SHL 2、SUB、SHL 4）加 [0x53A61]（`data_fd2_portrait_sprite_cache`），讀第 `blink_frame` 項 dword 再加回快取起點，得 RLE 串流；推入 0x140、列頂 × 0x140 + 第 2 個參數 + 0xE、串流，呼叫 0x4DF4C `fd2_tile_blit_24x24_with_dialog_bg_fill`，`ADD ESP,0xC` |
| 00030c02-00030c1d | src/gfx/rndmenu.c:765-768 | 行為相同 | `text_color`（EBX）預設 0xCD（`DIALOG_TEXT_FILL_COLOR`）；捲動位移 + `row` 與第 3 個參數相等（`CMP`／`JNZ`，相等比較沒有號性）時改成 0xC9（`DIALOG_TEXT_SELECTED_FILL_COLOR`）；兩條路都跳回 0x30A88 畫文字 |
