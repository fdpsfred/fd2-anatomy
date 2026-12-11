# fd2_interpolate_palette_range_toward_color

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000286bd-000286c2 | src/gfx/palette.c:368-371 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 6 個參數（`watcom_abi.md`），呼叫者以 `ADD ESP,0x18` 清除，沒有回傳值 |
| 000286c7-000286d8 | src/gfx/palette.c:368-376 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後，入口 +0xC 的 blend 進 EDI（`[ESP+0x1C]`）、入口 +4 的 start_idx 進 EBX（`[ESP+0x14]`），EBX 就是迴圈的 idx；`MOV EBP,0x28` 是除數 `PALETTE_BLEND_FULL`，整個函式不改 EDI 與 EBP；`JMP 0x28775` 直接到迴圈條件，start_idx 不小於 end_idx 時迴圈 0 次、沒有任何 outp。都是 32 位元載入，只讀參數 |
| 000286dd-000286e8 | src/gfx/palette.c:377 | 行為相同 | 推入 EBX（idx）與 0x3C8（`VGA_DAC_WRITE_INDEX_PORT`）後呼叫 outp（0x37795），選定接下來三次資料埠寫入的色盤項目；`ADD ESP,8` 清除兩個參數，回傳值不用 |
| 000286eb-0002870e | src/gfx/palette.c:379-382 | 行為相同 | `MOV ESI,EBX`、`SHL ESI,2`、`SUB ESI,EBX` 得 idx × 3（`vga_dac_color` 的大小），ESI 在 B 分量讀取前不變；`MOV EAX,[0x53A65]` 讀 data_fd2_vga_palette_data_ptr（fixup 指向 0x53A65），`MOVZX EAX,byte [ESI+EAX]` 零擴展讀 +0 的 r（uint8）；`MOVZX ECX,byte [ESP+0x20]` 只讀入口 +0x10 的 target_r 最低 byte，對應 `(uint8)target_r`；`SUB`、`IMUL EDX,EDI` 是 int32 的 (base − target) × blend，`SAR EDX,0x1F` 加 `IDIV EBP` 是有號除以 0x28，`ADD EAX,ECX` 加回 target。src/ 的 `(base - target) * (int32)blend / (int32)PALETTE_BLEND_FULL + target` 全是 int32 運算，乘除同為有號 |
| 00028710-0002871b | src/gfx/palette.c:381-382 | 行為相同 | 推入內插後的 R 值與 0x3C9（`VGA_DAC_DATA_PORT`）後呼叫 outp，這個項目的第 1 次資料埠寫入；`ADD ESP,8` 清除 |
| 0002871e-00028739 | src/gfx/palette.c:384-387 | 行為相同 | 重新讀 data_fd2_vga_palette_data_ptr（0x53A65），`MOVZX EDX,byte [ESI+EAX+1]` 讀 +1 的 g；`MOVZX ECX,byte [ESP+0x24]` 是入口 +0x14 的 target_g 最低 byte；同一個有號算式（`IMUL EDX,EDI`、`SAR EDX,0x1F`、`IDIV EBP`、`ADD EAX,ECX`）。每個分量都重新讀一次全域指標，與 src/ 每次以 `data_fd2_vga_palette_data_ptr[idx]` 存取相同 |
| 0002873b-00028746 | src/gfx/palette.c:386-387 | 行為相同 | 推入內插後的 G 值與 0x3C9 後呼叫 outp，第 2 次資料埠寫入；`ADD ESP,8` 清除 |
| 00028749-00028764 | src/gfx/palette.c:389-392 | 行為相同 | 重新讀全域指標，`MOVZX EDX,byte [ESI+EAX+2]` 讀 +2 的 b；`MOVZX ESI,byte [ESP+0x28]` 是入口 +0x18 的 target_b 最低 byte（覆蓋 idx × 3，下一個項目在 0x286EB 重算）；同一個有號算式 |
| 00028766-00028771 | src/gfx/palette.c:391-392 | 行為相同 | 推入內插後的 B 值與 0x3C9 後呼叫 outp，第 3 次資料埠寫入；`ADD ESP,8` 清除。迴圈本體沒有全域寫入，副作用只有每個項目 4 次 outp（索引埠 1 次、資料埠依 R、G、B 3 次） |
| 00028774-00028779 | src/gfx/palette.c:376 | 行為相同 | `INC EBX` 是 `idx++`；`CMP EBX,[ESP+0x18]`（入口 +8 的 end_idx）、`JL 0x286DD` 是有號比較，idx 小於 end_idx 才繼續，所以 end_idx 不寫；src/ 的 idx 是 int32、end_idx 轉成 int32，`idx < (int32)end_idx` 同為有號 |
| 0002877f-00028783 | src/gfx/palette.c:393-394 | 行為相同 | `POP EBP`、`POP EDI`、`POP ESI`、`POP EBX` 與 0x286C7-0x286CA 保存的順序相反，`RET` 不清除參數（cdecl） |
