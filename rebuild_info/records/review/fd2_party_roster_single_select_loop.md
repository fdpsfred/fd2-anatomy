# fd2_party_roster_single_select_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002e6b8-0002e6c4 | src/ui_menu/chintro.c:578-584 | 行為相同 | `PUSH 0x18`／`CALL 0x36CD7`（`__CHK`）是編譯器的堆疊探測；保存 EBX、ESI，沒有堆疊參數，與原型 `int (void)` 相符；`XOR ESI,ESI` 把結果 `result` 設成 0（`MENU_SELECT_PENDING`），ESI 之後也當 0 的來源 |
| 0002e6c6-0002e6f7 | src/ui_menu/chintro.c:585-587 | 行為相同 | 三次推入 0xFA00（`SCREEN_SIZE`）呼叫 0x36D16 `malloc`、`ADD ESP,4`，回傳值依序存入 [0x53C5B]（`data_fd2_ui_slide_anim_accumulator_buf_ptr`）、[0x53C5F]（`data_fd2_ui_slide_bg_snapshot_buf_ptr`）、[0x53C63]（`data_fd2_ui_slide_composed_target_buf_ptr`），都不檢查 NULL |
| 0002e6fc-0002e72a | src/ui_menu/chintro.c:588-591 | 行為相同 | 推入 0xFA00、0xA0000（`SCREEN_BASE`）、[0x53C5F]，呼叫 0x373C4 `memmove`、`ADD ESP,0xC`：畫面存進背景快照；再推入 0xFA00、[0x53C5F]、[0x53C63] 呼叫 `memmove`：快照複製到合成緩衝區；參數順序是 (目的, 來源, 長度) |
| 0002e72d-0002e733 | src/ui_menu/chintro.c:592-593 | 行為相同 | ESI（0）寫入 dword [0x5412F]（`data_fd2_ui_menu_scroll_offset`）與 [0x53C57]（`data_fd2_ui_menu_cursor_idx`），順序相同 |
| 0002e739-0002e757 | src/ui_menu/chintro.c:594-598 | 行為相同 | 讀 [0x54147]（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）加上 dword [圖集 +0x46] 得精靈資料；推入 0x140（`SCREEN_PITCH`）、精靈、[0x53C63] + 0x8C05（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`），呼叫 0x4E8AF `fd2_dialog_sprite_blit_normal`，`ADD ESP,0xC` |
| 0002e75a-0002e76b | src/ui_menu/chintro.c:599-600 | 行為相同 | 推入 [0x53C63]、[0x53C57]，呼叫 0x2EA90 `fd2_render_party_roster_grid`（cursor, 目的基底），`ADD ESP,8` |
| 0002e76e-0002e793 | src/ui_menu/chintro.c:601-605 | 行為相同 | 畫格 EBX 從 5 起；推入 [0x53C63]、[0x53C5B]、`IMUL EAX,EBX,0xd`／`ADD EAX,0x70`（`frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`），呼叫 0x1974C `fd2_slide_panel_down_step`、`ADD ESP,0xC`；`DEC EBX`／`TEST EBX,EBX`／`JGE` 是有號的 ≥ 0，src/ 的 `frame_iter` 是 `int`，迴圈 6 次（5 到 0） |
| 0002e795-0002e79c | src/ui_menu/chintro.c:607-608 | 行為相同 | 迴圈開頭；推入 3（`MENU_PANEL_ROSTER_GRID`）呼叫 0x2D85F `fd2_wait_input_with_chapter_dialog_blink`，`ADD ESP,4`，回傳的掃描碼留在 EAX 供後續比較 |
| 0002e79f-0002e7b0 | src/ui_menu/chintro.c:609-611 | 行為相同 | `CMP EAX,0x4D`（`SCANCODE_RIGHT`）不相等跳 0x2E802；[0x53BFB]（`data_fd2_shared_menu_party_member_count`）− 1 與游標相等（`JZ`，相等比較沒有號性）時跳到迴圈條件 0x2E8C2，不動作 |
| 0002e7b6-0002e7c8 | src/ui_menu/chintro.c:612-614 | 行為相同 | 推入 1、0（`COMMON_SFX_CURSOR_MOVE`）、[0x53EEC]（`data_fd2_audio_fdother_sfx_bank_buf_ptr`），呼叫 0x25A96 `fd2_play_sfx_with_handle`、`ADD ESP,0xC`；`INC dword [0x53C57]` 游標加 1 |
| 0002e7ce-0002e7e5 | src/ui_menu/chintro.c:615-622 | 行為相同 | 標籤 `check_bottom_edge`（↓ 由 0x2E8A2 跳入）：游標 − 捲動位移，`CMP EAX,6`／`JL` 有號，不跳（≥ 6，即 > `MENU_GRID_VISIBLE_CELLS - 1`）時捲動位移 `ADD 2`（`MENU_GRID_COLUMNS`）並呼叫 0x2E19B `fd2_animate_scroll_up_in_shop_dialog`；三個變數都是 int32，src/ 的比較是有號的 |
| 0002e7ea-0002e7fd | src/ui_menu/chintro.c:623-626 | 行為相同 | 標籤 `redraw_grid`（←、↑ 由 0x2E837、0x2E845 跳入）：推入 0xA0000（`SCREEN_BASE`）、[0x53C57]，呼叫 0x2EA90 `fd2_render_party_roster_grid`、`ADD ESP,8`；`JMP 0x2E8C2` 到迴圈條件，`result` 不變 |
| 0002e802-0002e80e | src/ui_menu/chintro.c:627-628 | 行為相同 | `CMP EAX,0x4B`（`SCANCODE_LEFT`）不相等跳 0x2E847；游標等於 0（`CMP`／`JZ`）時跳到迴圈條件，不動作 |
| 0002e814-0002e826 | src/ui_menu/chintro.c:629-631 | 行為相同 | 同 0x2E7B6 的游標音效呼叫；`DEC dword [0x53C57]` 游標減 1 |
| 0002e82c-0002e845 | src/ui_menu/chintro.c:632-639 | 行為相同 | 標籤 `check_top_edge`（↑ 由 0x2E872 跳入）：游標與捲動位移 `CMP`／`JGE` 有號，游標較小時捲動位移 `SUB 2`（`MENU_GRID_COLUMNS`）並呼叫 0x2E26C `fd2_animate_scroll_down_in_shop_dialog`；兩條路徑都到 0x2E7EA 重畫（`goto redraw_grid`） |
| 0002e847-0002e853 | src/ui_menu/chintro.c:641-642 | 行為相同 | `CMP EAX,0x48`（`SCANCODE_UP`）不相等跳 0x2E874；`CMP [游標],2`／`JL` 有號，游標 < 2（不 > `MENU_GRID_COLUMNS - 1`）時跳到迴圈條件，不動作 |
| 0002e859-0002e872 | src/ui_menu/chintro.c:643-646 | 行為相同 | 同 0x2E7B6 的游標音效呼叫；游標 `SUB 2`（`MENU_GRID_COLUMNS`），`JMP 0x2E82C`（`goto check_top_edge`） |
| 0002e874-0002e887 | src/ui_menu/chintro.c:648-650 | 行為相同 | `CMP EAX,0x50`（`SCANCODE_DOWN`）不相等跳 0x2E8A7；人數 − 2 與游標 `CMP`／`JLE` 有號，人數 − 2 ≤ 游標時跳到迴圈條件；src/ 寫成游標 < 人數 − `MENU_GRID_COLUMNS` 才動作，兩邊都是 int32 的有號比較 |
| 0002e889-0002e8a2 | src/ui_menu/chintro.c:651-654 | 行為相同 | 同 0x2E7B6 的游標音效呼叫；游標 `ADD 2`（`MENU_GRID_COLUMNS`），`JMP 0x2E7CE`（`goto check_bottom_edge`） |
| 0002e8a7-0002e8b6 | src/ui_menu/chintro.c:656-657 | 行為相同 | `CMP EAX,0x1C`（`SCANCODE_ENTER`）相等或 `CMP EAX,0x39`（`SCANCODE_SPACE`）相等時 ESI = 1（`MENU_SELECT_CONFIRMED`），跳到迴圈條件 |
| 0002e8b8-0002e8bd | src/ui_menu/chintro.c:658-659 | 行為相同 | `CMP EAX,1`（`SCANCODE_ESC`）相等時 ESI = −1（`MENU_SELECT_CANCELLED`）；其他按鍵直接到迴圈條件 |
| 0002e8c2-0002e8ce | src/ui_menu/chintro.c:661-664 | 行為相同 | `TEST ESI,ESI`／`JZ 0x2E795`：`result` 為 0（`MENU_SELECT_PENDING`）時繼續；`MOV EAX,ESI` 回傳結果，還原 ESI、EBX，`RET` 不帶 byte 數（cdecl）。本函式不釋放三個緩衝區，由呼叫者接著呼叫的 `fd2_close_intro_dialog_with_slide_out` 釋放 |
