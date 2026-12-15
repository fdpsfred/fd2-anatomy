# fd2_party_roster_class_select_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002e8cf-0002e8e5 | src/ui_menu/chintro.c:698-706 | 行為相同 | `PUSH 0x28`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域堆疊框架。第 1 個參數（入口 +4，`[ESP+0x14]`）載入 EDI、第 3 個參數（入口 +0xC，`[ESP+0x1C]`）載入 EBP；`XOR ESI,ESI` 是 `result = MENU_SELECT_PENDING`（0）。三個參數都從堆疊讀，cdecl、回傳 int，與原型 `int /* enum menu_select_result */ (uint32, uint32, uint32)` 相符；呼叫者 0x2F327 以 `ADD ESP,0xC` 清除 |
| 0002e8e7-0002e918 | src/ui_menu/chintro.c:707-709 | 行為相同 | 三次推入 0xFA00（`SCREEN_SIZE`）呼叫 0x36D16 `malloc`，`ADD ESP,4`，回傳值依序存進 [0x53C5B] `data_fd2_ui_slide_anim_accumulator_buf_ptr`、[0x53C5F] `data_fd2_ui_slide_bg_snapshot_buf_ptr`、[0x53C63] `data_fd2_ui_slide_composed_target_buf_ptr`；不檢查 NULL，兩邊相同 |
| 0002e91d-0002e932 | src/ui_menu/chintro.c:710-711 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、0xA0000（`SCREEN_BASE`）、[0x53C5F]，呼叫 0x373C4 `memmove`，`ADD ESP,0xC`：把 VGA 畫面存成背景快照 |
| 0002e935-0002e94b | src/ui_menu/chintro.c:712-713 | 行為相同 | 推入 0xFA00、來源 [0x53C5F]、目的 [0x53C63]，呼叫 `memmove`：合成緩衝區以背景快照為底 |
| 0002e94e-0002e954 | src/ui_menu/chintro.c:714-715 | 行為相同 | 以 ESI（此時為 0）寫 dword [0x5412F] `data_fd2_ui_menu_scroll_offset` 與 [0x53C57] `data_fd2_ui_menu_cursor_idx`，順序相同 |
| 0002e95a-0002e978 | src/ui_menu/chintro.c:717-726 | 行為相同 | [0x54147]（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）加上 dword [圖集 +0x46] 得面板精靈，這個計算排在推入 0x140 之前；src/ 存進區域變數 `panel_sprite` 才得到這個順序（寫在呼叫內時 0x140 先推入），變數沒有佔用堆疊或多的暫存器。推入 0x140（`SCREEN_PITCH`）、精靈、[0x53C63] + 0x8C05（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`），呼叫 0x4E8AF `fd2_dialog_sprite_blit_normal`，`ADD ESP,0xC` |
| 0002e97b-0002e992 | src/ui_menu/chintro.c:727-730 | 行為相同 | 由右至左推入 [0x53C63]、[0x53C57]（游標）、EBP（第 3 個參數）、`[ESP+0x24]`（此時 ESP 為入口 −0x1C，即入口 +8 的第 2 個參數）、EDI（第 1 個參數），呼叫 0x2EBE0 `fd2_render_party_roster_with_item_stat_preview`，`ADD ESP,0x14` |
| 0002e995-0002e9ba | src/ui_menu/chintro.c:731-735 | 行為相同 | EBX = 5，先跳到 0x2E9B8 的測試；`TEST EBX,EBX`／`JGE` 有號，`frame_iter` 是 `int`，跑 5～0 共 6 次。本體推入 [0x53C63]、[0x53C5B]、`IMUL EAX,EBX,0xd`（`DIALOG_SLIDE_ROWS_PER_FRAME`）`ADD EAX,0x70`（`DIALOG_FRAME_BOTTOM_ROW`），呼叫 0x1974C `fd2_slide_panel_down_step`，`ADD ESP,0xC`，`DEC EBX` |
| 0002e9bc-0002e9c9 | src/ui_menu/chintro.c:737-739 | 行為相同 | 推入 2（`MENU_PANEL_PORTRAIT_ROW`）呼叫 0x2D85F `fd2_wait_input_with_chapter_dialog_blink`，`ADD ESP,4`；回傳的掃描碼在 EAX 以全寬比較，`CMP EAX,0x50`（`SCANCODE_DOWN`）／`JNZ 0x2EA28` |
| 0002e9cb-0002e9d4 | src/ui_menu/chintro.c:740 | 行為相同 | `LEA EAX,[EDI-1]` 與 dword [0x53C57] 相等比較（沒有號性），相等時 `JZ 0x2EA83` 不移動也不重畫 |
| 0002e9da-0002e9e9 | src/ui_menu/chintro.c:741-742 | 行為相同 | 推入 1、0（`COMMON_SFX_CURSOR_MOVE`）、[0x53EEC]（`data_fd2_audio_fdother_sfx_bank_buf_ptr`），呼叫 0x25A96 `fd2_play_sfx_with_handle`，`ADD ESP,0xC` |
| 0002e9ec-0002ea08 | src/ui_menu/chintro.c:743-748 | 行為相同 | `INC dword [0x53C57]`；游標減 [0x5412F]，`CMP EAX,3`（`MENU_PORTRAIT_ROW_VISIBLE_CELLS`）／`JL` 有號：兩個全域都是 `int32`，差也是 `int`，src/ 寫成 `>= MENU_PORTRAIT_ROW_VISIBLE_CELLS` 得到同一個常數 3 與 `JL`（寫成 `> 常數 - 1` 時比較的是 2）。不跳時 `INC dword [0x5412F]`、呼叫 0x2E19B `fd2_animate_scroll_up_in_shop_dialog` |
| 0002ea0d-0002ea26 | src/ui_menu/chintro.c:749-753 | 行為相同 | 重畫：推入 0xA0000（`SCREEN_BASE`）、[0x53C57]、EBP、`[ESP+0x24]`（第 2 個參數）、EDI，呼叫 `fd2_render_party_roster_with_item_stat_preview`，`ADD ESP,0x14`，`JMP 0x2EA83` 到迴圈測試；上鍵路徑由 0x2EA59、0x2EA66 跳進來（src/ 的 `goto redraw_roster`） |
| 0002ea28-0002ea34 | src/ui_menu/chintro.c:755-756 | 行為相同 | `CMP EAX,0x48`（`SCANCODE_UP`）／`JNZ 0x2EA68`；`CMP dword [0x53C57],0`／`JZ 0x2EA83`，游標為 0 時不動 |
| 0002ea36-0002ea45 | src/ui_menu/chintro.c:757-758 | 行為相同 | 同 0x2E9DA：推入 1、0、[0x53EEC]，呼叫 `fd2_play_sfx_with_handle` |
| 0002ea48-0002ea66 | src/ui_menu/chintro.c:759-764 | 行為相同 | `DEC dword [0x53C57]`；游標與 [0x5412F] 比較，`JGE 0x2EA0D` 有號（兩者都是 `int32`），不跳時 `DEC dword [0x5412F]`、呼叫 0x2E26C `fd2_animate_scroll_down_in_shop_dialog`，`JMP 0x2EA0D` 進入共用的重畫 |
| 0002ea68-0002ea77 | src/ui_menu/chintro.c:766-767 | 行為相同 | `CMP EAX,0x1C`（`SCANCODE_ENTER`）相等時、或 `CMP EAX,0x39`（`SCANCODE_SPACE`）相等時，ESI = 1（`MENU_SELECT_CONFIRMED`），`JMP 0x2EA83` |
| 0002ea79-0002ea7e | src/ui_menu/chintro.c:768-769 | 行為相同 | `CMP EAX,1`（`SCANCODE_ESC`）相等時 ESI = −1（`MENU_SELECT_CANCELLED`）；其他按鍵不改 ESI |
| 0002ea83-0002ea85 | src/ui_menu/chintro.c:771 | 行為相同 | `TEST ESI,ESI`／`JZ 0x2E9BC`：結果仍為 0（`MENU_SELECT_PENDING`）時回到讀鍵 |
| 0002ea8b | src/ui_menu/chintro.c:773-774 | 行為相同 | `JMP 0x2D3F8` 進入 `fd2_load_chapter_shop_item_ids` 本體內的 `MOV EAX,ESI` 與 POP EBP、EDI、ESI、EBX、`RET`：編譯器合併相同的結尾；重建版以自己的同一段結尾回傳 ESI，暫存器恢復順序與 `RET` 相同 |
