# fd2_decode_dialog_pixel_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e916-0004e91c | src/gfx/blitspr.c:789-792 | 行為相同 | 沒有 `__CHK` 與堆疊框架；`OR AH,AH`／`JZ` 測 AH（state 高 byte）是否為 0，對應 `run_remain = (uint8)(state >> 8)` 與 `!= 0`；不為 0 時 `DEC AH` 是 8 位元減 1（AH 不為 0 所以不會借位到 AL 以外），AL 原樣保留，對應 `((run_remain - 1) << 8) \| (state & 0xFF)`；這條路徑不執行 `LODSB`，C 也不動 `*stream`；`RET` 不帶清除位元組數 |
| 0004e91d-0004e924 | src/gfx/blitspr.c:794-797 | 行為相同 | `LODSB` 讀 [ESI] 一個 byte 到 AL 並把 ESI 加 1（方向旗標由呼叫者維持清除），對應 `b = *(*stream)++`；`CMP AL,0xC0` 後接無號 `JA`，所以 0xC0 本身屬於直接像素，對應 uint8 的 `b <= RUN_PIXEL_LITERAL_MAX`（0xC0）；直接像素路徑 `XOR AH,AH` 清高 byte、AL 為 b，對應回傳 `(uint16)b`（零擴展，高 byte 為 0） |
| 0004e925-0004e92b | src/gfx/blitspr.c:799-800 | 行為相同 | `MOV AH,AL`／`SUB AH,0xC1` 在 8 位元 AH 算 b − 0xC1；此路徑 b 為 0xC1～0xFF，結果 0～0x3E 不會借位，C 以 int 算 `b - RUN_PIXEL_TAG_BASE` 再左移 8 得到相同的高 byte；第二個 `LODSB` 讀下一個 byte 到 AL 並把 ESI 再加 1，對應 `next = *(*stream)++` 與 `\| next`；一次呼叫游標最多前進 2 byte，與 C 相同；沒有全域寫入或其他副作用 |
