# fd2_set_vga_palette_range_with_add

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011df2-00011df7 | src/gfx/palette.c:142-144 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值 |
| 00011dfc-00011e0b | src/gfx/palette.c:142-148 | 行為相同 | 保存 EBX、ESI、EDI 後，入口 +8 的 end_idx 進 EDI、入口 +0xC 的 brightness_add 進 ESI、入口 +4 的 start_idx 進 EBX 當作 `idx` 的初值（`idx = start_idx`），都以 32 位元讀出；`JMP 0x11E1C` 直接到迴圈條件，所以 start_idx 大於 end_idx 時迴圈 0 次、不寫任何埠 |
| 00011e0d-00011e18 | src/gfx/palette.c:167 | 行為相同 | 每次迴圈的最後一個敘述，編譯器把它排在遞增之前，只由 0x11EA0 的 `JLE` 與 0x11EAB 的 `JMP` 進入：推入 EAX（截過的 B 分量）與 0x3C9（`VGA_DAC_DATA_PORT`）後呼叫 outp（0x37795），`ADD ESP,8` 由呼叫者清除，參數順序與 `outp(VGA_DAC_DATA_PORT, component)` 相同；這是寫索引埠之後第 3 次寫資料埠；回傳值不用 |
| 00011e1b-00011e1b | src/gfx/palette.c:148 | 行為相同 | `idx++`（`INC EBX`），32 位元 |
| 00011e1c-00011e1e | src/gfx/palette.c:148,169 | 行為相同 | `CMP EBX,EDI`、`JG`：有號比較，idx 大於 end_idx 時離開，所以範圍包含 end_idx；src/ 的 `(int)idx <= (int)end_idx` 是有號比較，重建版同樣是 `CMP EBX,EDI`／`JG`。`JG` 的目標 0x1951F 是 fd2_handle_tile_event_interaction 本體內的共用結尾（`POP EDI`、`POP ESI`、`POP EBX`、`RET`），還原的暫存器與 0x11DFC-0x11DFE 保存的相反順序一致，不清除參數（cdecl）；重建版的 `JG` 跳到 fd2_set_full_vga_palette_to_color 內內容相同的結尾，是編譯器合併相同結尾的結果，執行的指令相同 |
| 00011e24-00011e2f | src/gfx/palette.c:149 | 行為相同 | 推入 EBX（idx）與 0x3C8（`VGA_DAC_WRITE_INDEX_PORT`）後呼叫 outp，`ADD ESP,8`；`outp(VGA_DAC_WRITE_INDEX_PORT, idx)` 選定要寫的色盤項目；回傳值不用 |
| 00011e32-00011e4a | src/gfx/palette.c:151-154 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,2`、`SUB EAX,EBX` 得 idx×3（`vga_dac_color` 的大小 3）；`MOV EDX,[0x53A65]` 讀全域指標 `data_fd2_vga_palette_data_ptr`（fixup 指向它），`MOVZX EAX,byte [EDX+EAX]` 以零延伸讀第 idx 項 +0 的 `r`（`uint8`）；`ADD EAX,ESI` 加上 brightness_add（32 位元加法，號性不影響結果）；`CMP EAX,0x3F`、`JLE`：有號比較，大於 0x3F 時 `MOV EAX,0x3F`，沒有下限。src/ 的 `component` 是 `int`，與 `VGA_DAC_COMPONENT_MAX` 的比較為有號，重建版同樣是 `CMP EAX,0x3F`／`JLE`；只讀記憶體，沒有寫入。指標以 `data_fd2_vga_palette_data_ptr[idx].r` 索引，重建版與原版同樣先把指標載入 EDX 再以 `[EDX+EAX]` 讀取 |
| 00011e4f-00011e5a | src/gfx/palette.c:155 | 行為相同 | 推入 EAX（截過的 R 分量）與 0x3C9 後呼叫 outp，`ADD ESP,8`；`outp(VGA_DAC_DATA_PORT, component)`，寫索引埠之後第 1 次寫資料埠 |
| 00011e5d-00011e76 | src/gfx/palette.c:157-160 | 行為相同 | outp 呼叫之後重新算 idx×3、重新從 0x53A65 讀指標（outp 之後不沿用暫存器），`MOVZX EAX,byte [EDX+EAX+1]` 讀第 idx 項 +1 的 `g`；加 brightness_add、有號 `CMP EAX,0x3F`／`JLE`、大於時取 0x3F，與 R 分量相同 |
| 00011e7b-00011e86 | src/gfx/palette.c:161 | 行為相同 | 推入 EAX（截過的 G 分量）與 0x3C9 後呼叫 outp，`ADD ESP,8`；第 2 次寫資料埠 |
| 00011e89-00011eab | src/gfx/palette.c:163-167 | 行為相同 | 重新算 idx×3、重新讀指標，`MOVZX EAX,byte [EDX+EAX+2]` 讀第 idx 項 +2 的 `b`；加 brightness_add 後有號 `CMP EAX,0x3F`：`JLE 0x11E0D` 不大於時直接去寫資料埠，大於時 `MOV EAX,0x3F` 再 `JMP 0x11E0D`；兩條路都到 0x11E0D 的 outp（第 3 次寫資料埠），之後遞增、回到條件。每個色盤項目固定 4 次 outp，順序是索引、R、G、B |
