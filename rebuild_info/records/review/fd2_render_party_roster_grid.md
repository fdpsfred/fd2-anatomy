# fd2_render_party_roster_grid

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002ea90-0002ea9e | src/gfx/rndmenu.c:375-385 | 行為相同 | `PUSH 0x44`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0xC` 配置三個 dword 區域變數：[ESP] `blink_frame`、[ESP+4] `draw_count`、[ESP+8] `row_y`；ESI 是 `cell`、EBX 是 `char_idx`（之後是 `portrait_src`）、EDI 是 `member`、EBP 是 `col_x`、EAX 是 `name_color`。兩個參數都從堆疊讀（入口 ESP +4、+8），cdecl，沒有回傳值，與原型相符。重建版 109 條指令與原版逐條相同 |
| 0002eaa1-0002eaae | src/gfx/rndmenu.c:387-390 | 行為相同 | 讀 dword 全域 [0x54153]（`data_fd2_chapter_intro_dialog_subframe_anim_counter`）存進 `blink_frame`，等於 3（`CMP EAX,3`／`JNZ`，相等比較沒有號性）時改寫成 1 |
| 0002eab5-0002eac3 | src/gfx/rndmenu.c:392-394 | 行為相同 | [0x53BFB]（`data_fd2_shared_menu_party_member_count`，int32）存進 `draw_count`；`CMP EAX,6`／`JLE` 是有號比較，大於 6 時寫 6（`MENU_GRID_VISIBLE_CELLS`）；6 以下（含 0 與負數）保持原值並跳過尾端的判斷 |
| 0002eacb-0002eadb | src/gfx/rndmenu.c:395-399 | 行為相同 | 只在人數大於 6 時執行：[0x5412F]（`data_fd2_ui_menu_scroll_offset`，int32）+ 6，再與記憶體中的人數比較，`JLE` 有號，大於人數時 `draw_count` 改寫成 5（`MENU_GRID_VISIBLE_CELLS - 1`），等於時仍是 6 |
| 0002eae3-0002eae5 | src/gfx/rndmenu.c:401 | 行為相同 | `cell`（ESI）從 0 開始，`JMP` 到 0x2EB25 先做測試 |
| 0002eae7-0002eb21 | src/gfx/rndmenu.c:428-432 | 行為相同 | 由右往左推入 0（逐字眨眼旗標）、0（行高）、0（`DIALOG_TEXT_BG_NONE`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、EAX（`name_color`）、0x140（`SCREEN_PITCH`）；6 次推入後 [ESP+0x20] 是 `row_y`，+ 4 後乘 0x140（SHL 2、ADD、SHL 6），加 [ESP+0x3C]（第 2 個參數）、0x28、EBP（`col_x`）得輸出位址；`runtime_char.char_id`（`MOVZX byte [EDI+8]`，零擴展）+ 1 是文字頁；[0x53A7D]（`data_fd2_all_game_text_ptr`）；呼叫 0x15F84 `fd2_display_dialog_scene`，`ADD ESP,0x24` 清除 9 個參數，不用回傳值 |
| 0002eb24-0002eb29 | src/gfx/rndmenu.c:401 | 行為相同 | `INC ESI`；`CMP ESI,[draw_count]`／`JGE` 是有號比較，與 int32 的 `cell < draw_count` 相同；格數為 0 或負時一次都不執行 |
| 0002eb2f-0002eb47 | src/gfx/rndmenu.c:402-408 | 行為相同 | [0x5412F] + `cell` 得 `char_idx`（EBX）；× 0x50（SHL 2、ADD、SHL 4）加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`）得 `member`（EDI），跨過 0x4DF4C 的呼叫仍保存。寫成整數和的理由在 src/ 的註解，位址與陣列索引相同 |
| 0002eb49-0002eb5e | src/gfx/rndmenu.c:409 | 行為相同 | EBP = 2（`MENU_GRID_COLUMNS`），`SAR EDX,0x1F`／`IDIV EBP` 是有號除法，取餘數；× 0x84（SHL 5、ADD、SHL 2）得 `col_x`（EBP） |
| 0002eb61-0002eb72 | src/gfx/rndmenu.c:410 | 行為相同 | 有號除以 2（`SAR EDX,0x1F`／`SUB EAX,EDX`／`SAR EAX,1`，向零取整）得列，`IMUL 0x1A`（`MENU_LIST_ROW_HEIGHT`）加 0x75，存進 `row_y` |
| 0002eb76-0002eb8f | src/gfx/rndmenu.c:412-419 | 行為相同 | `char_idx` × 0x30（SHL 2、SUB、SHL 4，即 `PORTRAIT_CACHE_SLOT_FRAME_COUNT` 項 × 4 byte）加 [0x53A61]（`data_fd2_portrait_sprite_cache`），讀第 `blink_frame` 項 dword，再加回快取起點，得 `portrait_src`（EBX） |
| 0002eb91-0002ebb4 | src/gfx/rndmenu.c:420-422 | 行為相同 | 推入 0x140（`SCREEN_PITCH`）；1 次推入後 [ESP+0xC] 是 `row_y`，乘 0x140，加 [ESP+0x28]（第 2 個參數）、0xE、`col_x` 後推入；推入 `portrait_src`；呼叫 0x4DF4C `fd2_tile_blit_24x24_with_dialog_bg_fill`，`ADD ESP,0xC` |
| 0002ebb7-0002ebd3 | src/gfx/rndmenu.c:424-427 | 行為相同 | `name_color`（EAX）預設 0xCD（`DIALOG_TEXT_FILL_COLOR`）；重讀 [0x5412F] + `cell` 與第 1 個參數（[ESP+0x20]）比較，`CMP`／`JNZ` 是相等比較，沒有號性，相等時改成 0xC9（`DIALOG_TEXT_SELECTED_FILL_COLOR`）；兩條路都跳回 0x2EAE7 畫名字 |
| 0002ebd8-0002ebdf | src/gfx/rndmenu.c:434 | 行為相同 | `ADD ESP,0xC`，依序取回 EBP、EDI、ESI、EBX 後 `RET`，參數由呼叫者清除（0x2E768、0x2E7FA 的 `ADD ESP,8`） |
