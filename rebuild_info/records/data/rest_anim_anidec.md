# rest_anim_anidec
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/anim/anidec.c` 中 ANI.DAT 畫格解碼器的三種常數：調色盤區的 byte 數、RLE 命令 byte 的 run 標頭標記，以及 run 標頭的長度欄遮罩。全域（0x52760～0x52769）與分派表屬於 object2_00052539，參數屬於 params_anim_anidec，本單位不處理。

1. **調色盤區的大小 0x300**：沿用已 commit 的 param_malloc 的寫法 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`（`src/include/gfx.h` 已有 `VGA_DAC_ENTRY_COUNT = 0x100` 與 `ASSERT_SIZE(vga_dac_color, 3)`），不另取名稱。依據：呼叫者 `fd2_play_ani_file_animation_sequence` 以 0x300 byte 配置調色盤區（0x2045B），推成 `fd2_ani_decoder_set_target_buffer` 的第 3 個參數（0x2047F）；四個調色盤 chunk 處理函式都以 [0x52766] 為寫入基底（0x36AF8、0x36B01、0x36B18、0x36B52），其中逐色塊的函式 `fd2_ani_decoder_chunk_palette_load_run_pairs` 以「起始色號 × 3」定位（0x36B61-0x36B6D），所以這塊是 256 項、每項 3 byte 的色盤。
   - `fd2_ani_decoder_chunk_palette_fill_byte` 的 0xC0（0x36AF3 `MOV ECX,0xc0` 後 0x36AFE `REP STOSD`）與 `fd2_ani_decoder_chunk_palette_load_literal` 的 0xC0（0x36B07 `MOV ECX,0xc0` 後 0x36B0C `REP MOVSD`）是 0x300 byte 以 dword 計的次數。兩個函式的組語版照原版寫字面值 0xC0；可攜 C 版中 fill_byte 是 `memset` 的 byte 長度 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`，load_literal 照原版由前往後逐 dword 複製，次數寫成 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) / sizeof(uint32)`。
   - `fd2_ani_decoder_chunk_palette_load_rle` 的 0x300（0x36B14 `MOV DX,0x300`）是解碼輸出的總 byte 數，迴圈在 16 位元的已寫入 byte 數 BX 等於 DX 時結束（0x36B1E `CMP BX,DX`、0x36B21 `JZ`）。組語版照原版寫字面值 0x300；可攜 C 版以 `uint16` 的已寫入數寫成 `written != VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`，相等比較與號性無關，不需要轉型。
2. **RLE 命令 byte**：兩個 RLE 解碼函式（`fd2_ani_decoder_chunk_palette_load_rle` 0x36B27-0x36B4E、`fd2_ani_decoder_chunk_pixels_decode_rle` 0x36BE9-0x36C10）用同一種格式：讀一個命令 byte，高 2 bit 都是 1 時是 run 標頭，低 6 bit 是 run 長度，下一個 byte 寫 run 長度次；否則命令 byte 本身就是一個輸出 byte。新增 `enum ani_rle_code`（`src/include/anim.h`）：
   - `ANI_RLE_RUN_TAG = 0xC0`：遮罩與判斷值共用一個名稱，寫成 `(b & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG`，意思是「兩個標記位元都是 1」。asm 中遮罩（0x36B2A `AND AH,0xc0`、0x36BEC）與比較值（0x36B2D `CMP AH,0xc0`、0x36BEF）是同一個數、測的是同一組位元，分成兩個名稱沒有讀者需要的區別。
   - `ANI_RLE_RUN_LENGTH_MASK = 0x3F`：0x36B36 `AND AL,0x3f`、0x36BF8 `AND AL,0x3f` 取出 run 長度，放進 CL（ECX 在 0x36B12、0x36BD7 清 0）加到 BX（0x36B3A、0x36BFC）。長度可以是 0（命令 byte 0xC0）：仍會讀掉下一個 byte，只是不寫任何 byte（0x36B3D-0x36B47、0x36BFF-0x36C09，REP 次數 0）。
   - 名稱用 `ANI_RLE_` 前綴：這是 ANI.DAT 畫格串流的格式，與 `fd2_rle_blit_sprite` 的精靈 RLE 格式（`enum rle_palette_op`）及對話像素串流（rest_gfx_blitspr 的 0x4E91E）無關。

## 型別、長度、邊界與依據

- `enum ani_rle_code` 只當整數常數用，沒有欄位、參數或全域以 `/* enum ani_rle_code */` 註明，不涉及儲存寬度。本單位的使用處是 `&` 與 `==`（相等比較，0x36B30、0x36BF2 是 `JNZ`）以及指定，號性不影響產生的指令。
- 0x300 的比較在 0x36B21 是 16 bit 相等比較，src/ 的可攜 C 版同樣以 16 位元的已寫入數比較相等（`!=` 結束迴圈）：run 使已寫入數越過 0x300 時兩邊都繼續解碼，直到 16 位元繞回相等為止。
- `memset` 的長度參數是 `size_t`，運算式值 0x300；load_literal 的複製次數運算式值 0xC0，與 0x36B07 的字面值相同。

## 後續事項

- followups.tsv 沒有後續事項。
- base_work_area_geometry「交出的事項」（0x36B2A、0x36B2D、0x36BEC、0x36BEF、0x36AF3、0x36B07）：屬實。前四筆是 RLE run 標頭的遮罩與判斷值（0x36B2A-0x36B30、0x36BEC-0x36BF2），寫成 `ANI_RLE_RUN_TAG`；後兩筆是色盤區 0x300 byte 以 dword 計的 REP 次數（0x36AF3-0x36AFE、0x36B07-0x36B0C），寫成 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`。都不是視窗高。
- rest_gfx_palette「交出的事項」（I:00036b14:1，0x36B14）：屬實，0x300 是 256 項 × 3 byte。依 param_malloc 已 commit 的寫法用 `sizeof(vga_dac_color)` 代替建議的 `* 3`，值相同（0x36B14、0x2045B）。

## 重大翻案

無

## 交出的事項

- 給第 36 張（逐函式改寫），位置 `src/anim/anidec.c` 的 `fd2_ani_decoder_chunk_palette_load_rle` 與 `fd2_ani_decoder_chunk_pixels_decode_rle`：原版的迴圈結束條件是 16 bit 已寫入數與目標數相等（0x36B1E `CMP BX,DX`、0x36B21 `JZ`；0x36BE0 `CMP BX,DX`、0x36BE3 `JZ`），已寫入數也以 16 bit 累加（0x36B3A `ADD BX,CX`、0x36B4C `INC BX`；0x36BFC、0x36C0E）。src/ 寫成 int 的 `pos < 目標數`，run 越過目標數時原版會繼續解碼到 16 bit 繞回相等為止，src/ 則立即停止；行為一致需要依原版改寫迴圈條件與計數器寬度。

## 套用

1. `src/include/anim.h`：檔中還沒有下面這一段就插在 `/* FIGANI.DAT resource index = runtime_char.form_id * FIGANI_SHEETS_PER_FORM` 這一行之前（前面留一個空行，與上一個 enum 隔開；段落結尾接一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Code byte of the RLE format used by the ANI.DAT palette and pixel chunks
 * (fd2_ani_decoder_chunk_palette_load_rle, fd2_ani_decoder_chunk_pixels_decode_rle).
 * A code byte with both ANI_RLE_RUN_TAG bits set is a run header: the next
 * byte is written (code & ANI_RLE_RUN_LENGTH_MASK) times (0 to 63; a length
 * of 0 still consumes the fill byte). Any other code byte is one literal
 * output byte. */
enum ani_rle_code {
    ANI_RLE_RUN_TAG         = 0xC0, /* tag bits; (code & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG marks a run header */
    ANI_RLE_RUN_LENGTH_MASK = 0x3F  /* run length of a run header */
};
```

2. `src/anim/anidec.c` `fd2_ani_decoder_chunk_palette_fill_byte`：`memset((void *)data_fd2_animation_ani_decoder_palette_buf, val, 768);` → `memset((void *)data_fd2_animation_ani_decoder_palette_buf, val, VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color));`（必要時在逗號後換行，縮排對齊 `(` 之後）。函式標頭的「768-byte」不動。
3. `src/anim/anidec.c` `fd2_ani_decoder_chunk_palette_load_literal`：`g_ani_cursor, 768);` → `g_ani_cursor, VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color));`；下一行 `g_ani_cursor += 768;` → `g_ani_cursor += VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color);`。函式標頭的「Copy 768 bytes」不動。
4. `src/anim/anidec.c` `fd2_ani_decoder_chunk_palette_load_rle`：`while (pos < 0x300) {` → `while (pos < (int)(VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color))) {`；`if ((b & 0xC0) == 0xC0) {` → `if ((b & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG) {`；`run_len = b & 0x3F;` → `run_len = b & ANI_RLE_RUN_LENGTH_MASK;`。
5. `src/anim/anidec.c` `fd2_ani_decoder_chunk_pixels_decode_rle`：`if ((b & 0xC0) == 0xC0) {` → `if ((b & ANI_RLE_RUN_TAG) == ANI_RLE_RUN_TAG) {`；`run_len = b & 0x3F;` → `run_len = b & ANI_RLE_RUN_LENGTH_MASK;`。第 4、5 項的兩行在兩個函式中逐字相同，各換一次。函式標頭的「C0-FF = run header」不動。
6. 套用後 build，FD2.EXE 應與套用前相同（只換常數寫法）；不同就停下回報。

### 手動

- 無。`enum ani_rle_code` 由 ghidra_apply.py 依 header 建立在 /fd2/anim；沒有參數、欄位或全域註明這個 enum。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_palette_load_rle:unaff_ESI\|ptr:b:?\|ptr:b:?[]+0x0[]+0x0[]+0x0[]+0x0 | 0xc0 | 2 | ANI_RLE_RUN_TAG | 00036b28, 00036b2a, 00036b2d, 00036b30 | 色盤 RLE 命令 byte 的 run 標頭標記：遮罩（0x36B2A）與判斷值（0x36B2D）測同一組位元 |
| m:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?+0x0[]\|ptr:b:local:fd2_ani_decoder_chunk_pixels_decode_rle:unaff_ESI\|ptr:b:?\|ptr:b:?[]+0x0[]+0x0[]+0x0[]+0x0 | 0xc0 | 2 | ANI_RLE_RUN_TAG | 00036bea, 00036bec, 00036bef, 00036bf2 | 像素 RLE 命令 byte 的 run 標頭標記，與色盤 RLE 同一種格式 |
| expr:INT_ADD | 0x300 | 1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | 00036b14, 00036b1e, 00036b21 | 色盤 RLE 解碼的總 byte 數（256 項 × 3 byte）；16 位元已寫入數與它相等時結束 |
| local:fd2_ani_decoder_chunk_palette_fill_byte:iVar2 | 0xc0 | 1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | 00036af3, 00036afe | REP STOSD 的次數 = 0x300 byte ÷ 4；src/ 寫 memset 的 byte 長度 |
| local:fd2_ani_decoder_chunk_palette_load_literal:iVar1 | 0xc0 | 1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) / sizeof(uint32) | 00036b07, 00036b0c | REP MOVSD 的次數 = 0x300 byte ÷ 4；可攜 C 版逐 dword 複製的次數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00036b36:1 | ANI_RLE_RUN_LENGTH_MASK | 色盤 RLE run 標頭的長度欄（AND AL,0x3F） |
| I:00036bf8:1 | ANI_RLE_RUN_LENGTH_MASK | 像素 RLE run 標頭的長度欄（AND AL,0x3F） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00036af3:1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | REP STOSD 的次數 = 0x300 byte ÷ 4；src/ 寫 memset 的 byte 長度 |
| I:00036b07:1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) / sizeof(uint32) | REP MOVSD 的次數 = 0x300 byte ÷ 4；可攜 C 版逐 dword 複製的次數 |
| I:00036b14:1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | 色盤 RLE 解碼的總 byte 數（256 項 × 3 byte）；16 位元已寫入數與它相等時結束 |
| I:00036b2a:1 | ANI_RLE_RUN_TAG | 色盤 RLE 命令 byte 的 run 標頭標記：遮罩（0x36B2A）與判斷值（0x36B2D）測同一組位元 |
| I:00036b2d:1 | ANI_RLE_RUN_TAG | 色盤 RLE 命令 byte 的 run 標頭標記：遮罩（0x36B2A）與判斷值（0x36B2D）測同一組位元 |
| I:00036b36:1 | ANI_RLE_RUN_LENGTH_MASK | 色盤 RLE run 標頭的長度欄（AND AL,0x3F） |
| I:00036bec:1 | ANI_RLE_RUN_TAG | 像素 RLE 命令 byte 的 run 標頭標記，與色盤 RLE 同一種格式 |
| I:00036bef:1 | ANI_RLE_RUN_TAG | 像素 RLE 命令 byte 的 run 標頭標記，與色盤 RLE 同一種格式 |
| I:00036bf8:1 | ANI_RLE_RUN_LENGTH_MASK | 像素 RLE run 標頭的長度欄（AND AL,0x3F） |
