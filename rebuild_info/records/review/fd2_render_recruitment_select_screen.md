# fd2_render_recruitment_select_screen

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031e80-00031e8d | src/gfx/rndmenu.c:947-957 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；沒有區域堆疊空間（重建版同樣是 `PUSH 0x28`、不 `SUB ESP`）。cdecl，4 個堆疊參數，沒有回傳值 |
| 00031e8e | src/gfx/rndmenu.c:949 | 行為相同 | 入口 +0xC 的 sel_state 載入 EBP，全函式不變；兩次 fd2_count_selected_chars 的引數與 0x31FCC 的逐格讀取都用它 |
| 00031e92-00031ea6 | src/gfx/rndmenu.c:959 | 行為相同 | memmove（0x373C4）引數由右至左：長度 `SCREEN_SIZE`（0xFA00）、來源 panel_buf（入口 +4）、目的 `data_fd2_ui_slide_composed_target_buf_ptr`（0x53C63）的值；呼叫者清除 0xC |
| 00031ea9-00031ec6 | src/gfx/rndmenu.c:961-963 | 行為相同 | fd2_render_decimal_number_to_buffer（0x187D6）：位數 2、`UI_SPRITE_DIGITS_WHITE`（0x1F）、required_count（入口 +8，dword 原值）、`SCREEN_PITCH`、工作區位址加 `PIXEL_ADDR(0, SCREEN_PITCH, 61, 35)`（0x2BFD）；全域每次重讀，src/ 也直接寫全域、不存區域變數 |
| 00031ec9-00031ecf | src/gfx/rndmenu.c:965 | 行為相同 | 第一次 fd2_count_selected_chars（0x320CE），回傳值 EAX 沒有被讀，src/ 同樣丟棄 |
| 00031ed2-00031edf | src/gfx/rndmenu.c:966 | 行為相同 | 第二次呼叫；入口 +8 的 required_count 減回傳值，32 位元 `SUB`，差值放 ESI（src/ 的 `cell`，之後當迴圈的格位） |
| 00031ee1-00031efb | src/gfx/rndmenu.c:967-969 | 行為相同 | fd2_render_decimal_number_to_buffer：位數 2、`UI_SPRITE_DIGITS_GREEN`（0x2A）、剩餘人數、`SCREEN_PITCH`、工作區位址加 `PIXEL_ADDR(0, SCREEN_PITCH, 61, 73)`（0x5B7D） |
| 00031efe | src/gfx/rndmenu.c:971 | 行為相同 | 呼叫 fd2_tick_chapter_palette_animation（0x1297D），沒有參數 |
| 00031f03-00031f0e | src/gfx/rndmenu.c:972-975 | 行為相同 | 讀 `data_fd2_graphics_chapter_ambient_palette_anim_idx`（0x53C0B，int32）到 EDI；等於 `CHAR_SPRITE_FRAMES_PER_FACING`（3）時改成 1，`CMP`／`JNZ` 是相等比較，與號性無關 |
| 00031f13-00031f24 | src/gfx/rndmenu.c:977-978 | 行為相同 | fd2_render_full_char_stat_panel（0x17FC0）：第 2 個參數是工作區位址（重讀全域），第 1 個是入口 +0x10 的 cursor_idx 加 1（`INC`，32 位元）；呼叫者清除 8 |
| 00031f27-00031f2d | src/gfx/rndmenu.c:980-982 | 行為相同 | `data_fd2_cursor_highlight_sprite_sheet_ptr`（0x53A4D）的值加上它 +6 的 dword：+6 是 `sizeof(tile_sheet_header)`，加 `CURSOR_SPRITE_BRACKETS`（0）×4，常數合成同一個位移 6；結果在 EBX（src/ 的 `sprite`） |
| 00031f30-00031f61 | src/gfx/rndmenu.c:983-984 | 行為相同 | 除數 `RECRUIT_GRID_COLUMNS`（10）放 ECX，兩次 `SAR EDX,0x1F`／`IDIV`：有號的商與餘數，與 src/ 的 `int32 cursor_idx` 及 `(int)` 常數一致。商 ×0x1E 加 0x68 再 ×0x140（SHL 2、ADD、SHL 6），餘數 ×0x1C 加 0x17，兩者相加在 EDX；cursor_idx 每次從堆疊讀 |
| 00031f63-00031f76 | src/gfx/rndmenu.c:985-986 | 行為相同 | fd2_tile_blit_24x24_passthrough（0x4DEDA）：`SCREEN_PITCH`、格位移加工作區位址、EBX 的游標框。原版 `MOV EAX,[0x53C63]`／`ADD EDX,EAX`，重建版是一條 `ADD EDX,[0x53C63]`：同一個 32 位元和，只差全域先載入 EAX，EAX 隨後被呼叫改寫、不再被讀；試過的寫法（整數或指標相加、加數先後、括號、`int` 或 `uint32` 的位移、先加進變數、存進另一個變數）都不能重現 |
| 00031f79-00031f86 | src/gfx/rndmenu.c:988 | 行為相同 | ESI 清 0；0x31F7D 的 `INC ESI` 是遞增；測試讀 `data_fd2_shared_menu_party_member_count`（0x53BFB，int32）減 1，`CMP ESI,EAX`／`JGE` 是有號比較，與 src/ 的 int 對 int32 相同；計數 ≤1 時 0 次。結束時跳到 fd2_run_recruitment_or_branch_screen 本體內 0x31DB9 的共用尾段（POP EBP/EDI/ESI/EBX、RET），重建版跳到同一個模組中 `fd2_render_promote_candidates_grid` 結尾內的同樣尾段（編譯器合併相同的結尾），執行的指令相同 |
| 00031f8c-00031fb9 | src/gfx/rndmenu.c:989-990 | 行為相同 | 除數 10 放 EBX，以格位 ESI 兩次有號 `IDIV`：商 ×0x1E 加 100（0x64）再 ×0x140 放 ECX，餘數 ×0x1C 加 0x17 加 ECX 得 EDX（src/ 的 `cell_offset`） |
| 00031fbb-00031fc9 | src/gfx/rndmenu.c:991-998 | 行為相同 | 索引 = 格位 ×`PORTRAIT_CACHE_SLOT_FRAME_COUNT`（0xC）+ frame + 0xC（32 位元），接著 `data_fd2_portrait_sprite_cache`（0x53A61）的值加上 `[快取 + 索引×4]`；索引恆為非負，src/ 把它暫存在 uint32 的 `sprite` 與原版的 int 索引取到同一個 dword |
| 00031fcc-00031fd0 | src/gfx/rndmenu.c:1002 | 行為相同 | `CMP byte ptr [ESI+EBP],0`／`JZ`：sel_state 第 cell 個 byte 是否為 0；src/ `if (*(uint8 *)…)` 產生同一形式，0 時走後寫的 else |
| 00031fd2-00031fed | src/gfx/rndmenu.c:1003-1006 | 行為相同 | fd2_tile_blit_24x24_passthrough：`SCREEN_PITCH`、工作區位址 + 格位移 + 0x3C0（`3 * SCREEN_PITCH`）、肖像；0x31FEA 清除 0xC 後 `JMP 0x31F7D` 回到遞增 |
| 00031fef-00032002 | src/gfx/rndmenu.c:1007-1009 | 行為相同 | fd2_tile_blit_24x24_dimmed_grayscale（0x4DE56）：`SCREEN_PITCH`、工作區位址 + 格位移、肖像；`JMP 0x31FEA` 共用上一分支的 `ADD ESP,0xC` |
