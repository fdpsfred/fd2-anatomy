# fd2_decode_dialog_pixel_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e916-0004e91c | src/gfx/blitspr.c:790-793（組語版）、774-777（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架，組語版的外層函式在 `#pragma off (check_stack)` 之下只展開本體。`OR AH,AH`／`JZ` 測 AH（剩餘重複次數）是否為 0，不為 0 時 `DEC AH` 8 位元減 1（AH 不為 0，不會借位）、AL 原樣保留後 `RET`，不執行 `LODSB`、ESI 不動；組語版四條指令逐條相同（`jz D1` 是短跳，目標是下一段的 `LODSB`）。C 版以 `state >> 8` 取 AH、`!= 0` 判斷，回傳 `((run_remain - 1) << 8) \| (state & 0xFF)`，不動 `*stream` |
| 0004e91d-0004e924 | src/gfx/blitspr.c:794-798（組語版）、779-782（可攜 C 版） | 行為相同 | `LODSB` 讀 [ESI] 一個 byte 到 AL、ESI 加 1（方向旗標由呼叫者維持清除）；`CMP AL,0xC0` 後接無號 `JA`，0xC0 本身屬於直接像素；直接像素路徑 `XOR AH,AH` 清 AH 後 `RET`。組語版 `lodsb`、`cmp al,0c0h`、`ja D2`、`xor ah,ah`、`ret` 逐條相同，立即值 0xC0 即 `RUN_PIXEL_LITERAL_MAX`（組語字串中只能寫字面值）。C 版 `b = *(*stream)++`、uint8 的 `b <= RUN_PIXEL_LITERAL_MAX`（無號比較）、回傳零擴展的 b（高 byte 為 0） |
| 0004e925-0004e92b | src/gfx/blitspr.c:799-801、808（組語版）、784-785（可攜 C 版） | 行為相同 | `MOV AH,AL`／`SUB AH,0xC1` 在 8 位元 AH 算標記減 0xC1（此路徑 AL 為 0xC1～0xFF，結果 0～0x3E 不借位），第二個 `LODSB` 讀連續段的像素值到 AL、ESI 再加 1，`RET` 不帶清除位元組數。組語版 `mov ah,al`、`sub ah,0c1h`、`lodsb` 逐條相同（0xC1 即 `RUN_PIXEL_TAG_BASE`），結尾的 `RET` 由編譯器在外層函式本體之後產生（建置的組語逐條比對 13 對全部相同）；`value [ax]` 讓回傳值就是 AX、不補任何指令，gfx.h 的 `modify [eax ecx edx esi]` 讓編譯器不在外層保存 ESI。C 版 `((b - RUN_PIXEL_TAG_BASE) << 8) \| next`，一次呼叫游標最多前進 2 byte；沒有全域寫入或其他副作用 |
