# fd2_chapter_24_end

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024c1e-00024c2b | src/field/chend2.c:595-601 | 行為相同 | `PUSH 0x34`、`CALL 0x36CD7`（__CHK）是編譯器的堆疊探測，重建版的探測量同為 0x34；`PUSH EBX`、`ESI`、`EDI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`，區域變數都在暫存器：`brightness_subtract` 在 ESI、`scroll_rows` 在 EDI、`frame` 在 EBX。沒有讀任何堆疊參數槽或入口暫存器，與 `void (void)` 相符。`XOR ESI,ESI` 是 `brightness_subtract = 0`。重建版的指令序列與原版逐條相同（84 條） |
| 00024c2d-00024c51 | src/field/chend2.c:602-603 | 行為相同 | 由右至左推入 1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、頁編號 2，再以 32 位元讀取推入 [0x53A79] `data_fd2_current_chapter_text_ptr`；呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 由呼叫者清除，回傳值不使用 |
| 00024c54-00024c54 | src/field/chend2.c:604 | 行為相同 | `MOV dword [0x51A83],ESI`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`。ESI 此時仍是 0x24C2B 的 0，編譯器借用它寫 `CURSOR_OVERLAY_NONE`（0），重建版相同 |
| 00024c5a-00024c5f | src/field/chend2.c:606 | 行為相同 | `MOV EDI,2` 是 `scroll_rows = 2`；`JMP 0x24C7C` 先到外層條件 |
| 00024c61-00024c79 | src/field/chend2.c:608-611 | 行為相同 | 本體推入 1（不為 0：重畫時略過調色盤循環動畫）呼叫 0x11CAC fd2_composite_battle_frame、推入 1 呼叫 0x17AA9 fd2_wait_n_bios_ticks，兩者都是 cdecl 一個參數，各以 `ADD ESP,4` 清除；`INC EBX`、`CMP EBX,0x1E`／`JL` 有號比較，`frame` 是 `int`。每輪固定 30 個畫格，每格等 1 個 BIOS tick；背景的捲動由重畫時的 fd2_composite_battle_tile_map 在 tick 改變時執行 |
| 00024c7b-00024c8c | src/field/chend2.c:606-608 | 行為相同 | `INC EDI` 是 `scroll_rows++`；`CMP EDI,0xA`／`JGE 0x24C8E` 有號比較，`scroll_rows` 是 `int`，依序是 2～9，共 8 輪，不會是 0 輪；`PUSH EDI` 呼叫 0x24D22 fd2_scroll_static_bg_down_by_rows（cdecl 一個參數，`ADD ESP,4`）：參數非 0，只設定背景每次捲動的列數，不在這裡捲動；`XOR EBX,EBX` 是 `frame = 0`，`JMP 0x24C76` 先到內層條件 |
| 00024c8e-00024cb2 | src/field/chend2.c:614-615 | 行為相同 | 與 0x24C2D 段相同的九個參數，頁編號 3；呼叫 fd2_display_dialog_scene，`ADD ESP,0x24` 清除，回傳值不使用 |
| 00024cb5-00024cbf | src/field/chend2.c:616-619 | 行為相同 | `MOV dword [0x51A83],0`：32 位元寫入 `data_fd2_battle_cursor_overlay_mode`，值 `CURSOR_OVERLAY_NONE`；`JMP 0x24CED` 到第二組迴圈的條件，EDI 沒有重設，`scroll_rows` 從第一組結束時的 10 接著用，src/ 的第二個 `for` 沒有初值敘述 |
| 00024cc1-00024cea | src/field/chend2.c:621-626 | 行為相同 | 本體推入 ESI（`brightness_subtract`）、0xFF `VGA_DAC_LAST_INDEX`、0 呼叫 0x11D40 fd2_set_vga_palette_range（cdecl 三個參數，`ADD ESP,0xC`）；推入 0（重畫時照常推進調色盤循環動畫）呼叫 fd2_composite_battle_frame；推入 1 呼叫 fd2_wait_n_bios_ticks；`INC ESI` 是 `brightness_subtract++`，排在呼叫之後，所以第一格減 0；`INC EBX`、`CMP EBX,0xC`／`JL` 有號比較，每輪固定 12 個畫格。ESI 跨五輪累加，傳入的值是 0～59（0x3B），沒有到 `VGA_DAC_LEVEL_COUNT` |
| 00024cec-00024cfd | src/field/chend2.c:619-621 | 行為相同 | `INC EDI`；`CMP EDI,0xF`／`JGE 0x24CFF` 有號比較，`scroll_rows` 依序是 10～14，共 5 輪；`PUSH EDI` 呼叫 fd2_scroll_static_bg_down_by_rows 設定列數，`ADD ESP,4`；`XOR EBX,EBX`、`JMP 0x24CE7` 到內層條件 |
| 00024cff-00024d10 | src/field/chend2.c:629 | 行為相同 | 推入 0xFA00 `SCREEN_SIZE`、0、0xA0000 `SCREEN_BASE` 呼叫 0x375C0 memset，把整個畫面清成 0；`ADD ESP,0xC` 清除，回傳值不使用 |
| 00024d13-00024d21 | src/field/chend2.c:630-632 | 行為相同 | 呼叫 0x11506 fd2_save_runtime_char_to_template，沒有參數；`INC dword [0x53C03]` 把 `data_fd2_chapter_current_chapter_id` 以 32 位元加一，排在寫回名冊之後；`POP EDI`、`ESI`、`EBX` 還原，`RET` 不清參數，與沒有參數的 cdecl 相符 |
