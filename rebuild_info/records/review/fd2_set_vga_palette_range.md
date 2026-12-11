# fd2_set_vga_palette_range

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011d40-00011d45 | src/gfx/palette.c:96-98 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值 |
| 00011d4a-00011d55 | src/gfx/palette.c:96-102 | 行為相同 | 保存 EBX、ESI、EDI 後，入口 +8 的 end_idx 進 EDI（`[ESP+0x14]`）、入口 +0xC 的 brightness_subtract 進 ESI（`[ESP+0x18]`）、入口 +4 的 start_idx 進 EBX（`[ESP+0x10]`），EBX 就是迴圈的 idx；都是 32 位元載入，只讀參數，沒有記憶體寫入 |
| 00011d59-00011d59 | src/gfx/palette.c:102 | 行為相同 | `JMP 0x11D6A` 直接到迴圈條件：第一次進入不經過 0x11D5B-0x11D69 的 B 分量寫入與遞增，end_idx 小於 start_idx 時迴圈 0 次、沒有任何 outp |
| 00011d5b-00011d66 | src/gfx/palette.c:115 | 行為相同 | 每個項目的第 3 次資料埠寫入（B 分量），編譯器把它排在迴圈條件之前，只由 0x11DE5 的 `JGE` 與 0x11DED 的 `JMP` 進入：推入 EAX（0x11DCF-0x11DEB 算出並截到 0 的值）與 0x3C9（`VGA_DAC_DATA_PORT`），呼叫 outp（0x37795），`ADD ESP,8` 由呼叫者清除；參數順序與 `outp(port, value)` 相同，回傳值不用 |
| 00011d69-00011d6c | src/gfx/palette.c:102-117 | 行為相同 | `INC EBX` 是 `idx++`；`CMP EBX,EDI`、`JG` 是有號比較，idx 大於 end_idx 時離開，所以 end_idx 包含在內；src/ 的 idx 是 int32、end_idx 轉成 int32，`idx <= (int32)end_idx` 同為有號。`JG` 的目標 0x1951F 在 fd2_handle_tile_event_interaction 本體內，是編譯器合併的共用結尾 `POP EDI`、`POP ESI`、`POP EBX`、`RET`，還原的暫存器與 0x11D4A-0x11D4C 保存的順序相反、一致，不清除參數（cdecl）；重建版該函式在另一個檔，結尾是自己的同樣 4 條指令 |
| 00011d72-00011d7d | src/gfx/palette.c:103 | 行為相同 | 推入 EBX（idx）與 0x3C8（`VGA_DAC_WRITE_INDEX_PORT`）後呼叫 outp，選定接下來三次資料埠寫入的色盤項目；`ADD ESP,8` 清除兩個參數 |
| 00011d80-00011d97 | src/gfx/palette.c:105-106 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,2`、`SUB EAX,EBX` 得 idx × 3（`vga_dac_color` 的大小）；`MOV EDX,[0x53A65]` 讀 data_fd2_vga_palette_data_ptr（fixup 指向 0x53A65），`MOVZX EAX,byte [EDX+EAX]` 以零擴展讀 +0 的 r（uint8）；`SUB EAX,ESI` 減去 brightness_subtract，`TEST EAX,EAX`、`JGE` 是有號判斷，結果小於 0 時 `XOR EAX,EAX` 改成 0。src/ 的 `data_fd2_vga_palette_data_ptr[idx].r - (int32)brightness_subtract` 是 int32 的減法，`level < 0` 為有號；每個分量都重新讀一次全域指標，與原版相同 |
| 00011d99-00011da4 | src/gfx/palette.c:107 | 行為相同 | 推入截到 0 的 R 值與 0x3C9 後呼叫 outp，這個項目的第 1 次資料埠寫入；`ADD ESP,8` 清除 |
| 00011da7-00011dbf | src/gfx/palette.c:109-110 | 行為相同 | 與 R 相同的算式，`MOVZX EAX,byte [EDX+EAX+1]` 讀 +1 的 g；減去 ESI 後以 `TEST`、`JGE`（有號）判斷，小於 0 時改成 0 |
| 00011dc1-00011dcc | src/gfx/palette.c:111 | 行為相同 | 推入截到 0 的 G 值與 0x3C9 後呼叫 outp，第 2 次資料埠寫入；`ADD ESP,8` 清除 |
| 00011dcf-00011ded | src/gfx/palette.c:113-114 | 行為相同 | 與 R 相同的算式，`MOVZX EAX,byte [EDX+EAX+2]` 讀 +2 的 b；減去 ESI 後 `TEST`、`JGE 0x11D5B`（有號）：不小於 0 時直接到 B 分量的寫入，小於 0 時 `XOR EAX,EAX` 再 `JMP 0x11D5B`，兩條路都以 EAX 為要寫的值。迴圈本體沒有全域寫入，副作用只有每個項目 4 次 outp（索引埠 1 次、資料埠依 R、G、B 3 次） |
