# fd2_close_dialog_panels_then_slide_out_to_cursor

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016b43-00016b54 | src/dialog/dialog.c:466-478 | 行為相同 | 入口 `PUSH 0x30`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,8` 配置兩個區域槽（[ESP+4] 終點 x、[ESP] 終點 y）。cdecl、兩個堆疊參數在入口 +4（緩衝區指標陣列的位址 `open_box`）、+8（對話框的畫面列 `box_row`），五個呼叫點以 `ADD ESP,8` 清除；ESI 載入第 1 個參數當 `layers`。重建版陣列放 EBX、計數放 ESI，兩者對調，條數相同 |
| 00016b58-00016b5d | src/dialog/dialog.c:480 | 行為相同 | `MOV EBX,4`（`DIALOG_FRAME_LAYER_COUNT - 1`）、`JMP 0x16B7E` 先到測試 |
| 00016b5f-00016b7a | src/dialog/dialog.c:481-482 | 行為相同 | 推入 0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、`[EAX]`（`layers[layer]`）呼叫 fd2_cleanup_dialog_sprite_buffer（0x15E71，cdecl 三個參數，呼叫者清除）；`PUSH 0xa` 呼叫 delay（0x375B2，毫秒） |
| 00016b7d-00016b87 | src/dialog/dialog.c:480 | 行為相同 | `DEC EBX`；測試處 EAX = EBX × 4 + ESI（`&layers[layer]`）、`TEST EBX,EBX`、`JG`（有號）：還原第 4～1 個，共 4 次 |
| 00016b89-00016b9a | src/dialog/dialog.c:484-486 | 行為相同 | 迴圈結束時 EBX 為 0，以測試處算好的 EAX 推入 `[EAX]`（第 0 個）、0xA0000、0x140 呼叫 fd2_cleanup_dialog_sprite_buffer，之後沒有 delay。src/ 以 `layers[layer]` 寫出，與原版相同沿用迴圈測試算出的位址 |
| 00016b9d-00016ba2 | src/dialog/dialog.c:488 | 行為相同 | `CMP dword [ESP+0x20],0`、`JZ 0x10B46`：`box_row` 為 0 時直接到結尾 |
| 00016ba8-00016bc0 | src/dialog/dialog.c:489-491 | 行為相同 | `IMUL EAX,[0x53ab9],0x18`（`data_fd2_battle_cursor_screen_x` × `TILE_SIZE`）、`ADD EAX,4`（`BATTLE_VIEW_SCREEN_X`）存 [ESP+4]；`[0x53abd]` `data_fd2_battle_cursor_screen_y` 同樣算出加 4（`BATTLE_VIEW_SCREEN_Y`）存 [ESP]。重建版兩個槽的位置與原版相同 |
| 00016bc3-00016bcf | src/dialog/dialog.c:492-493 | 行為相同 | EDI = `[0x53ab9]` + `[0x53abd]`；`ADD` 的結果為 0 時 `JZ 0x10B46`：游標在視窗左上角格時不播移動 |
| 00016bd5-00016bd7 | src/dialog/dialog.c:494 | 行為相同 | `XOR EBX,EBX`、`JMP 0x16C4E` 先到測試。重建版計數放 ESI |
| 00016bd9-00016bf1 | src/dialog/dialog.c:495 | 行為相同 | （5 − 終點 x）× EBX，`SAR EDX,0x1F`、`IDIV EDI`（有號除法，向零捨入），ECX = 5（`WIDE_PANEL_MARGIN`）− 商。重建版同樣算在 ECX |
| 00016bf3-00016c0a | src/dialog/dialog.c:496 | 行為相同 | （`box_row` − 終點 y）× EBX，有號除以 EDI；原版 `MOV EDX,[ESP+0x20]`、`SUB EDX,EAX`、`MOV EAX,EDX` 把 y 放進 EAX，重建版 `MOV EBP,[ESP+0x20]`、`SUB EBP,EAX` 直接放 EBP，少一條暫存器間的搬移（`original_compiler.md`「暫存器配置造成的一條搬移」）；把結果放進 EBX 計數之外的哪個暫存器不影響行為 |
| 00016c0c-00016c16 | src/dialog/dialog.c:497-499 | 行為相同 | EDX = `[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`；`MOVSX EBP,word [EDX+6]`（位移表第 0 項，有號延伸）、`ADD EDX,EBP`：表指標是被加數。重建版表指標放 EAX、位移放 EDX，條數相同 |
| 00016c18-00016c2d | src/dialog/dialog.c:500-501 | 行為相同 | 推入 y、x、0x140、0xA0000、精靈位址呼叫 fd2_blit_indexed_sprite_with_alloc（0x15E9E，cdecl 五個參數：第 4 個是畫面 x、第 5 個是畫面 y），`ADD ESP,0x14`；EAX 存 `[ESI]`（`layers[0]`，覆寫已釋放的第 0 個指標） |
| 00016c2f-00016c36 | src/dialog/dialog.c:502 | 行為相同 | `PUSH 0xa` 呼叫 delay |
| 00016c39-00016c4a | src/dialog/dialog.c:503 | 行為相同 | 推入 0x140、0xA0000、`[ESI]`（`layers[0]`）呼叫 fd2_cleanup_dialog_sprite_buffer |
| 00016c4d-00016c52 | src/dialog/dialog.c:494、504-507 | 行為相同 | `INC EBX`、`CMP EBX,EDI`、`JLE 0x16BD9`（有號；含 EBX 等於 EDI 的那一格，共 EDI + 1 格）；結束後 `JMP 0x10B46` 跳進共用的 `ADD ESP,8`、`POP EBP/EDI/ESI/EBX`、`RET` 尾段，重建版是自己的同樣結尾 |
