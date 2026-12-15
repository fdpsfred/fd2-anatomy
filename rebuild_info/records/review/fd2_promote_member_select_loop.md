# fd2_promote_member_select_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000311dc-000311f2 | src/ui_menu/promote.c:242-250 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX/ESI/EDI/EBP` 保存被呼叫者保存的暫存器；四個 PUSH 後 `[ESP+0x14]`、`[ESP+0x18]` 即入口 ESP+4、+8，以 32 位元讀第 1 個參數 `char_count`（EDI）與第 2 個參數 `char_list_ptr`（EBP），第 3 個參數 `target_form_list` 每次用時以 `[ESP+0x1C]` 讀，cdecl 由呼叫者清除（0x31463 呼叫後 `ADD ESP,0xC`）；`XOR ESI,ESI` 是 `result = MENU_SELECT_PENDING`（0），ESI 整個函式放結果碼，EBX 放滑入畫格；函式沒有區域堆疊空間 |
| 000311f4-00031225 | src/ui_menu/promote.c:252-254 | 行為相同 | 三次 `PUSH 0xFA00`、`CALL 0x36D16`（malloc，cdecl）、`ADD ESP,4`，回傳值依序寫入 0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr`、0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr`、0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr`；`SCREEN_SIZE` 值 0xFA00，順序相同；兩邊都不檢查 NULL |
| 0003122a-00031258 | src/ui_menu/promote.c:255-258 | 行為相同 | `memmove`（0x373C4，cdecl，參數由右往左推入）兩次：先 (0x53C5F, `SCREEN_BASE` 0xA0000, 0xFA00)，再 (0x53C63, 0x53C5F 的值, 0xFA00)；兩個全域在呼叫當時才讀，與 src/ 相同；各以 `ADD ESP,0xC` 清除 |
| 0003125b-0003126d | src/ui_menu/promote.c:260-263 | 行為相同 | ESI（0）寫入 0x5412F `data_fd2_ui_menu_scroll_offset` 與 0x53C57 `data_fd2_ui_menu_cursor_idx`；EBP 寫入 0x54143 `data_fd2_ui_menu_candidate_array_ptr`，EDI 寫入 0x5413F `data_fd2_ui_menu_list_item_count`，四個 32 位元寫入，順序相同 |
| 00031273-00031291 | src/ui_menu/promote.c:265-272 | 行為相同 | 0x31273 讀 0x54147 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`、`ADD EAX,[EAX+0x46]` 加上位移表第 16 項（32 位元）得面板精靈位址，接著才推入 `SCREEN_PITCH` 0x140、精靈位址，最後推入 0x53C63 + 0x8C05（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`）；`CALL 0x4E8AF` fd2_dialog_sprite_blit_normal（cdecl，`ADD ESP,0xC`）；src/ 以區域變數 `panel_sprite` 先算精靈位址，產生與原版相同的計算與推入順序 |
| 00031294-000312ab | src/ui_menu/promote.c:273-276 | 行為相同 | fd2_render_promote_candidates_grid（0x31019，cdecl，5 個參數，`ADD ESP,0x14`）依序推入 `[ESP+0x1C]` 的 `target_form_list`、EBP `char_list_ptr`、0x53C57 游標、0x53C63 合成緩衝區、EDI `char_count`；參數轉型只改變型別，不產生指令 |
| 000312ae-000312d3 | src/ui_menu/promote.c:277-281 | 行為相同 | EBX = 5，先跳到 0x312D1 `TEST EBX,EBX`／`JGE` 有號判斷 ≥ 0；本體推入 0x53C63、0x53C5B 與 `IMUL EAX,EBX,0xD`／`ADD EAX,0x70`（`frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`），`CALL 0x1974C` fd2_slide_panel_down_step（cdecl，`ADD ESP,0xC`），`DEC EBX`；畫格 5 到 0 共 6 次，與 src/ 的 `for` 相同 |
| 000312d5-000312e2 | src/ui_menu/promote.c:283-285 | 行為相同 | 迴圈頂端 `PUSH 2`（`MENU_PANEL_PORTRAIT_ROW`）、`CALL 0x2D85F` fd2_wait_input_with_chapter_dialog_blink、`ADD ESP,4`；回傳的掃描碼以完整 32 位元 EAX 與 0x48 `SCANCODE_UP` 比較，不等時跳到 0x3132A 的下移鍵判斷 |
| 000312e4-000312eb | src/ui_menu/promote.c:286 | 行為相同 | `CMP dword [0x53C57],0`／`JE 0x31378`：游標為 0 時上移鍵無效，直接到迴圈條件 |
| 000312f1-0003130a | src/ui_menu/promote.c:287-291 | 行為相同 | `DEC [0x53C57]` 後重讀游標與 0x5412F 捲動位移比較，`JGE` 有號（兩者都是 `int32`），游標小於捲動位移時 `DEC [0x5412F]` 並呼叫 0x2E26C fd2_animate_scroll_down_in_shop_dialog |
| 0003130f-00031328 | src/ui_menu/promote.c:292-294 | 行為相同 | 上移與下移兩條路徑共用的重畫（下移由 0x3135B、0x3134E 跳來，對應 src/ 第 304-306 行的同一個呼叫，編譯器把兩份相同的呼叫合併成一份）：推入 `target_form_list`、EBP、0x53C57、`SCREEN_BASE` 0xA0000、EDI，`CALL 0x31019`、`ADD ESP,0x14`，之後 `JMP 0x31378` 到迴圈條件 |
| 0003132a-00031338 | src/ui_menu/promote.c:296-297 | 行為相同 | `CMP EAX,0x50`（`SCANCODE_DOWN`）不等時跳到 0x3135D；`LEA EAX,[EDI-1]` 為 `char_count - 1`，`CMP EAX,[0x53C57]`／`JLE` 有號：人數−1 ≤ 游標時下移鍵無效，等同 src/ 的 `cursor < char_count - 1` 不成立 |
| 0003133a-0003135b | src/ui_menu/promote.c:298-306 | 行為相同 | `INC [0x53C57]`，`游標 - [0x5412F]` 以 `CMP EAX,3`／`JL` 有號比較（src/ 的 `>= MENU_PORTRAIT_ROW_VISIBLE_CELLS`，enum 常數不轉型，兩邊都是 `int32`，比較常數 3 與原版相同），未達 3 時跳到 0x3130F 的共用重畫；否則 `INC [0x5412F]`、呼叫 0x2E19B fd2_animate_scroll_up_in_shop_dialog，再 `JMP 0x3130F` 重畫 |
| 0003135d-0003136c | src/ui_menu/promote.c:308-309 | 行為相同 | `CMP EAX,0x1C`（`SCANCODE_ENTER`）相等或 `CMP EAX,0x39`（`SCANCODE_SPACE`）相等時 `MOV ESI,1`（`MENU_SELECT_CONFIRMED`），`JMP 0x31378` |
| 0003136e-00031373 | src/ui_menu/promote.c:310-312 | 行為相同 | `CMP EAX,1`（`SCANCODE_ESC`）相等時 `MOV ESI,-1`（`MENU_SELECT_CANCELLED`）；其他按鍵不改 ESI |
| 00031378-00031380 | src/ui_menu/promote.c:313-316 | 行為相同 | `TEST ESI,ESI`／`JE 0x312D5`：`MENU_SELECT_PENDING` 時再等按鍵；非 0 時 `JMP 0x2D3F8`，進入 fd2_load_chapter_shop_item_ids 的共用尾段 `MOV EAX,ESI`、`POP EBP/EDI/ESI/EBX`、`RET`，即 `return result`；src/ 以一般的 return 結束，三個緩衝區都不在這裡釋放 |
