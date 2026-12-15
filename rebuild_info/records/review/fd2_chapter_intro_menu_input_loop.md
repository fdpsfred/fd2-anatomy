# fd2_chapter_intro_menu_input_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d7bd-0002d7c8 | src/ui_menu/chintro.c:31-36 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX；沒有參數、沒有堆疊區域變數，`result` 放在 EBX，`XOR EBX,EBX` 設成 `MENU_SELECT_PENDING`（0）。重建版探測大小同為 0x14 |
| 0002d7ca-0002d7d1 | src/ui_menu/chintro.c:37-38 | 行為相同 | 迴圈頂端：推入 0（`MENU_PANEL_CORNER_CURSOR`）呼叫 fd2_wait_input_with_chapter_dialog_blink（0x2D85F），`ADD ESP,0x4` 由呼叫者清除；回傳的掃描碼留在 EAX 當 `scancode`。`do`／`while` 沒有先跳到測試，與原版的迴圈排列相同 |
| 0002d7d4-0002d7e8 | src/ui_menu/chintro.c:39-41 | 行為相同 | 32 位元相等比較 0x4B（`SCANCODE_LEFT`），不等跳到 0x2D806；相等時由右至左推入 1、0（`COMMON_SFX_CURSOR_MOVE`）與 0x53EEC（`data_fd2_audio_fdother_sfx_bank_buf_ptr`）的值呼叫 fd2_play_sfx_with_handle（0x25A96），`ADD ESP,0xC` 清除三個參數 |
| 0002d7eb-0002d804 | src/ui_menu/chintro.c:42-45 | 行為相同 | `DEC dword ptr [0x53c57]`（`data_fd2_ui_menu_cursor_idx`）後與 0 比較，有號 `JGE` 不小於 0 就跳到迴圈測試；小於 0 時寫 dword 3（`FACILITY_OPTION_COUNT - 1`）。全域是 `int32`，`< 0` 編成同樣的有號比較；之後 `JMP 0x2D853` 到迴圈測試 |
| 0002d806-0002d81a | src/ui_menu/chintro.c:46-48 | 行為相同 | 比較 0x4D（`SCANCODE_RIGHT`），不等跳到 0x2D838；相等時以同樣的三個參數呼叫 fd2_play_sfx_with_handle，`ADD ESP,0xC` |
| 0002d81d-0002d836 | src/ui_menu/chintro.c:49-52 | 行為相同 | `INC dword ptr [0x53c57]` 後與 3 比較，有號 `JLE` 不大於 3 就跳到迴圈測試；大於 3 時寫 dword 0 繞回第一項，再 `JMP 0x2D853`。`int32` 與 enum 常數的運算式 `FACILITY_OPTION_COUNT - 1` 比大小是有號比較（src_conventions.md「列舉、旗標與常數」），值 3 |
| 0002d838-0002d847 | src/ui_menu/chintro.c:53-54 | 行為相同 | 比較 0x1C（`SCANCODE_ENTER`）相等就跳到 0x2D842，否則比較 0x39（`SCANCODE_SPACE`），不等跳到 0x2D849；兩者任一成立時 `MOV EBX,0x1`（`MENU_SELECT_CONFIRMED`）後跳到迴圈測試。`\|\|` 的短路先後與原版相同 |
| 0002d849-0002d84e | src/ui_menu/chintro.c:55-56 | 行為相同 | 比較 0x01（`SCANCODE_ESC`），不等時直接落到迴圈測試（其他鍵不改 `result`、不改游標）；相等時 `MOV EBX,0xffffffff`（`MENU_SELECT_CANCELLED`，−1） |
| 0002d853-0002d855 | src/ui_menu/chintro.c:58 | 行為相同 | `TEST EBX,EBX`／`JZ 0x2D7CA`：結果仍是 0 就回到讀鍵；非 0 才離開，所以迴圈至少執行一次，次數由按鍵決定 |
| 0002d85b-0002d85e | src/ui_menu/chintro.c:60-61 | 行為相同 | `MOV EAX,EBX` 回傳結果碼（1 或 −1），還原 EBX 後 `RET`；選中的選項留在 `data_fd2_ui_menu_cursor_idx` 給呼叫者讀。原版 fd2_count_selected_chars 從 0x320ED 跳進這段共用尾段，屬於 Watcom 的尾段共用，不影響本函式 |
