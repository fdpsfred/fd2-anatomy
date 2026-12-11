# fd2_set_full_vga_palette_to_color

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000203bd-000203c2 | src/gfx/palette.c:140-141 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值 |
| 000203c7-000203d3 | src/gfx/palette.c:140-142 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後，入口 +4 的 r 進 ESI、入口 +8 的 g 進 EBP、入口 +0xC 的 b 進 EDI；三個參數都是 32 位元讀取，只讀不寫，沒有記憶體寫入 |
| 000203d7-000203d9 | src/gfx/palette.c:144 | 行為相同 | `idx = 0`（EBX 清 0）後直接跳到迴圈條件；0 小於 0x100，第一次條件恆成立，迴圈不會 0 次 |
| 000203db-000203e6 | src/gfx/palette.c:145 | 行為相同 | 推入 idx（EBX）與 0x3C8（`VGA_DAC_WRITE_INDEX_PORT`）呼叫 outp（0x37795），`ADD ESP,8` 由呼叫者清除；參數順序與 `outp(port, value)` 相同，回傳值不用；I/O 副作用是選定要寫的色盤項目 |
| 000203e9-000203f4 | src/gfx/palette.c:146 | 行為相同 | 推入 r（ESI）與 0x3C9（`VGA_DAC_DATA_PORT`）呼叫 outp，寫入這個項目的 R 分量；參數原值傳入，截成位元組由 outp 本身處理，兩邊相同 |
| 000203f7-00020402 | src/gfx/palette.c:147 | 行為相同 | 推入 g（EBP）與 0x3C9 呼叫 outp，寫入 G 分量；順序在 R 之後、B 之前，與 DAC 依序收 R、G、B 相符 |
| 00020405-00020410 | src/gfx/palette.c:148 | 行為相同 | 推入 b（EDI）與 0x3C9 呼叫 outp，寫入 B 分量；每個項目固定 4 次 outp |
| 00020413-0002041a | src/gfx/palette.c:144 | 行為相同 | `idx++`（`INC EBX`）後與 0x100（`VGA_DAC_ENTRY_COUNT`）比較，`JL` 是有號比較；src/ 的 idx 是 `int32`，與 enum 常數比大小是有號比較，同樣編成 `CMP EBX,0x100`／`JL`；索引 0～0xFF 共 256 次 |
| 0002041c-00020420 | src/gfx/palette.c:150 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
