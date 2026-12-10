# fd2_play_dialog_open_animation

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000165ac-000165b8 | src/dialog/dialog.c:354-361 | 行為相同 | 入口 `PUSH 0x28`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有另外配置區域變數。cdecl、三個堆疊參數在入口 +4、+8（格座標）、+0xC（對話框上緣的畫面列），呼叫者清除；函式把前兩個參數的堆疊位置拿來改放像素座標 |
| 000165b9-000165be | src/dialog/dialog.c:363 | 行為相同 | `CMP dword [ESP+0x18],0`、`JE 0x166A1`：第 3 個參數是 0 時走 else |
| 000165c4-000165de | src/dialog/dialog.c:364-366 | 行為相同 | `[0x51a83]` `data_fd2_battle_cursor_overlay_mode` 寫 0；推入第 2、第 1 個參數呼叫 fd2_pan_cursor_to_tile_animated（0x12CEA，cdecl 兩個參數）；再寫 1 |
| 000165e8-00016600 | src/dialog/dialog.c:368-369 | 行為相同 | `IMUL EAX,[0x53ab9],0x18`（`data_fd2_battle_cursor_screen_x` × `TILE_SIZE`）加 4 寫回第 1 個參數的位置；`[0x53abd]` `data_fd2_battle_cursor_screen_y` 同樣算出寫回第 2 個參數的位置 |
| 00016604-00016610 | src/dialog/dialog.c:370-371 | 行為相同 | EDI = `[0x53ab9]` + `[0x53abd]`；`ADD` 的結果是 0 時 `JE 0x166CB`：游標在視窗左上角格時不播移動 |
| 00016616-00016618 | src/dialog/dialog.c:372 | 行為相同 | `XOR ESI,ESI`、`JMP 0x16697` 先到測試 |
| 0001661a-0001662f | src/dialog/dialog.c:373 | 行為相同 | （x − 5）× ESI，`SAR EDX,0x1F`、`IDIV EDI`（有號除法，向零捨入），EBX = x − 商 |
| 00016631-00016647 | src/dialog/dialog.c:374 | 行為相同 | （y − 第 3 個參數）× ESI，有號除以 EDI，ECX = y − 商 |
| 00016649-00016653 | src/dialog/dialog.c:376-377 | 行為相同 | EDX = `[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`；`MOVSX EAX,word [EDX+6]`（位移表第 0 項的低 word，有號延伸）、`ADD EAX,EDX`。重建版 EAX、EDX 對調，條數相同 |
| 00016655-0001666a | src/dialog/dialog.c:378-379 | 行為相同 | 推入 ECX、EBX、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、EAX 呼叫 fd2_blit_indexed_sprite_with_alloc（0x15E9E，cdecl 五個參數），EAX 存 `[0x53a18]`（`data_fd2_dialog_frame_layer_save_buffer_ptrs[0]`） |
| 0001666f-00016679 | src/dialog/dialog.c:380-381 | 行為相同 | `PUSH 0xa` 呼叫 delay（0x375B2，毫秒）；呼叫 fd2_clear_keyboard_buffer（0x4E031） |
| 0001667e-00016693 | src/dialog/dialog.c:382-383 | 行為相同 | 推入 0x140、0xA0000、`[0x53a18]` 呼叫 fd2_cleanup_dialog_sprite_buffer（0x15E71，cdecl 三個參數） |
| 00016696-0001669f | src/dialog/dialog.c:372、384-386 | 行為相同 | `INC ESI`、`CMP ESI,EDI`、`JLE 0x1661A`（有號；含 ESI 等於 EDI 的那一格，共 EDI + 1 格）；結束後 `JMP 0x166CB` |
| 000166a1-000166b5 | src/dialog/dialog.c:387-388 | 行為相同 | `CMP dword [0x53c67],0x728`（`data_fd2_dialog_active_portrait_blit_offset` 與 `DIALOG_PORTRAIT_POS_TOP`）相等時第 3 個參數的位置寫 2（`DIALOG_FRAME_TOP_ROW`） |
| 000166b7-000166c3 | src/dialog/dialog.c:389-391 | 行為相同 | 等於 0x9017（`DIALOG_PORTRAIT_POS_BOTTOM`）時寫 0x70（`DIALOG_FRAME_BOTTOM_ROW`）；兩者都不是時第 3 個參數維持 0 |
| 000166cb-000166e7 | src/dialog/dialog.c:393-395 | 行為相同 | `XOR ESI,ESI`、先到測試；`PUSH 0x682c`（`DIALOG_FRAME_LAYER_SAVE_SIZE`）呼叫 malloc（0x36D16），EAX 存 `[ESI*4+0x53a18]`；`INC ESI`、`CMP ESI,5`、`JL`：5 個緩衝區，不檢查是否為 0 |
| 000166e9-00016717 | src/dialog/dialog.c:397-399 | 行為相同 | 推入 0x140、第 3 個參數 × 0x140 + 5（放 ESI，後四次沿用）、0xA0000、0x56（`DIALOG_BAND_HEIGHT`）、0x136（`WIDE_PANEL_WIDTH`）、`[0x53a18]` 呼叫 fd2_save_screen_block_to_buffer（0x4E96F，六個堆疊參數） |
| 0001671a-00016733 | src/dialog/dialog.c:400 | 行為相同 | 推入 2、4、第 3 個參數、5（`WIDE_PANEL_MARGIN`）、0x140、0xA0000 呼叫 fd2_assemble_dialog_frame_layered（0x168B6，cdecl 六個參數） |
| 00016736-0001673d | src/dialog/dialog.c:401 | 行為相同 | `PUSH 0xa` 呼叫 delay |
| 00016740-0001675d | src/dialog/dialog.c:403-405 | 行為相同 | 同 0x166E9，緩衝區是 `[0x53a1c]`（第 1 個），位移直接推入 ESI |
| 00016760-00016783 | src/dialog/dialog.c:406-407 | 行為相同 | 框 8 欄 3 列（推入 3、8）；delay 10 毫秒 |
| 00016786-000167a3 | src/dialog/dialog.c:409-411 | 行為相同 | 緩衝區 `[0x53a20]`（第 2 個） |
| 000167a6-000167c9 | src/dialog/dialog.c:412-413 | 行為相同 | 框 0xC 欄 4 列；delay 10 毫秒 |
| 000167cc-000167e9 | src/dialog/dialog.c:415-417 | 行為相同 | 緩衝區 `[0x53a24]`（第 3 個） |
| 000167ec-0001680f | src/dialog/dialog.c:418-419 | 行為相同 | 框 0x10 欄 5 列；delay 10 毫秒 |
| 00016812-0001682f | src/dialog/dialog.c:421-423 | 行為相同 | 緩衝區 `[0x53a28]`（第 4 個） |
| 00016832-0001684b | src/dialog/dialog.c:424-425 | 行為相同 | 框 0x13 欄 5 列（`DIALOG_FRAME_COLS`、`DIALOG_FRAME_ROWS`）；之後沒有 delay |
| 0001684e-0001685b | src/dialog/dialog.c:427-429 | 行為相同 | 呼叫 fd2_clear_keyboard_buffer；`MOV EAX,0x53a18`（緩衝區指標陣列的位址）當回傳值；`POP EDI`、`POP ESI`、`POP EBX`、`RET`：自己的結尾。重建版指令數與原版相同 |
