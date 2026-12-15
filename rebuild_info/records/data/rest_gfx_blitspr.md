# rest_gfx_blitspr
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/gfx/blitspr.c` 中其他單位沒有列為候選的 44 筆必要紀錄。它們分屬下列幾個資料物件；兩個是新的定義，其餘沿用 `src/include/gfx.h` 已有的定義並補成員。

1. **新增 struct `image_header`（gfx.h，4 byte）：圖像開頭的寬、高。** 繪製函式讀的圖像都以「uint16 寬、uint16 高」開頭，像素資料從 +4 起一列接一列：
   - 原始像素圖：fd2_blit_sprite_raw_with_header（0x4E9C8、0x4E9CD 兩次 `LODSW`，寬放 BP、高放 DX，每列 `REP MOVSB` 寬度 byte）、fd2_blit_sprite_with_stride_loop（0x4E9FF、0x4EA04）、fd2_blit_sprite_scaled_with_skip（0x4EB0E、0x4EB16，存進來源寬、高兩個全域）。
   - 遮罩：fd2_blit_palette_remap_with_sprite_mask（0x4E457 清 EAX 後 0x4E459 `LODSW`，寬度零擴展後存進 0x6017B 並從列距減掉；0x4E463 高度放 DX）。
   - RLE 圖像：fd2_rle_blit_sprite（0x4E646、0x4E64E，存進 0x627B4、0x627B6，ESI 之後指向 +4 的命令串流）、fd2_rle_blit_with_palette_remap（0x4E58C、0x4E594，同樣兩個全域）。`anim_frame` 註解說的「+9 起的 RLE 圖像」就是這個版面。
   - 連續段編碼圖：fd2_blit_sprite_with_decoded_pixels（0x4E868、0x4E86D）、fd2_dialog_sprite_blit_normal（0x4E8BC、0x4E8C1）、fd2_dialog_sprite_blit_mirrored（0x4E8EE、0x4E8F3）；兩次 `LODSW` 之後 ESI 停在 +4，交給 0x4E916 逐 byte 解碼。fd2_blit_indexed_sprite_with_alloc（0x15EB3、0x15EB9）與 fd2_alloc_and_blit_indexed_sprite_chunk（0x15F2B、0x15F31）讀同一個檔頭算備份緩衝區大小，再把同一個指標交給上面兩個繪製函式（0x15EF9-0x15EFF 交給 fd2_blit_sprite_with_stride_setup，0x15F71-0x15F77 交給 fd2_blit_sprite_with_decoded_pixels）。
   - 章節背景：fd2_blit_buffer_with_per_row_offset 0x4EB99 `ADD ESI,0x4` 跳過檔頭（本函式不讀它）。params_gfx_blitspr 已核對 `fd2_game_files/FDOTHER.DAT` 資源 0x0F、0x37 開頭都是 `40 01 c8 00`（寬 0x140、高 0xC8）。
   - 金錢數字圖條：fd2_blit_money_digit_sprite 0x2D63C-0x2D63F 取圖集位移表第 2 項（圖集 +0xE）的圖像後 `ADD EBX,0x4`。我讀了 `fd2_game_files/FDOTHER.DAT` 資源 0x0C、0x0D、0x0E、0x1D（使用這個函式的選單圖集）的這一項，四筆開頭都是 `06 00 63 00`：寬 6、高 0x63 = 99 = 11 × 9，所以這 4 byte 也是 `image_header`，數字圖條是一張寬 `MONEY_DIGIT_WIDTH` 的直立圖像。
   兩個 uint16 欄位分別叫 `width`、`height`。`saved_screen_block_header`（+0 寬、+2 高、+4 位移，8 byte）開頭雖然也是寬、高，但它是備份緩衝區的檔頭、多一個位移欄，由不同的一對函式讀寫，維持成獨立的 struct，不改成內含 `image_header`。
2. **沿用 `saved_screen_block_header`（gfx.h 已有）。** fd2_save_screen_block_to_buffer 0x4E97F、0x4E98A 兩次 `STOSW`、0x4E992 `STOSD` 依序寫 +0 寬、+2 高、+4 位移；fd2_restore_screen_block_from_buffer 0x4E933、0x4E93B `LODSW`、0x4E946 `LODSD` 依序讀回，0x4E947 把位移加到目的基底，之後 ESI = 緩衝區 +8 是像素起點。兩個 malloc 大小中的 8（0x15ED0、0x15F48，寬 × 高 + 8）就是這個檔頭的大小，寫 `sizeof(saved_screen_block_header)`（param_malloc 交來的事項）。
3. **新增 enum `run_pixel_stream`（gfx.h）：fd2_decode_dialog_pixel_byte 的串流格式。** 0x4E91D `LODSB` 後 0x4E91E `CMP AL,0xC0`、0x4E920 無號 `JA`：0x00～0xC0 是直接像素值（0x4E922 清 AH 回傳）；大於 0xC0 是連續段標記，0x4E925-0x4E927 `MOV AH,AL`、`SUB AH,0xC1` 得到這次之後還要重複的次數，0x4E92A 讀下一個 byte 當像素值；之後的呼叫在 0x4E916-0x4E91C 先把 AH 減 1、沿用 AL。所以一個標記 b 畫出 (b − 0xC1) + 1 個像素（1～0x3F 個）。成員：`RUN_PIXEL_LITERAL_MAX = 0xC0`、`RUN_PIXEL_TAG_BASE = RUN_PIXEL_LITERAL_MAX + 1`。0xC1 與 0xC0 在 asm 是兩個不同的運算元（一個是比較的上限、一個是減數），但 0xC1 就是第一個標記值，寫成上限加 1 表示兩者的關係。名稱不用 `DIALOG_` 前綴：這個格式除了對話框，也由 fd2_alloc_and_blit_indexed_sprite_chunk（戰鬥面板、回合旗幟等 8 個呼叫者）經 fd2_blit_sprite_with_decoded_pixels 使用；也與 ANI.DAT 的 `ANI_RLE_`（rest_anim_anidec）、`fd2_rle_blit_sprite` 的 RLE 命令無關。
4. **字形格（gfx.h `enum font_glyph_geometry` 加 `GLYPH_HEIGHT`，新增 enum `font_glyph_index`）。** fd2_blit_glyph_1bpp_with_outline：
   - 背景填色 0x4EA85 `MOV BL,0x10`、每列 0x4EA92 `DEC BL`/`JNZ`，16 列；字形 0x4EAC0 `MOV CH,0x10`、0x4EADF `DEC CH`/`JNZ`，16 列：兩筆都是字形格的列數，新增 `GLYPH_HEIGHT = 0x10`。
   - 每列像素 0x4EAC7 `MOV CL,0x10`、0x4EAD8 `DEC CL`/`JNZ`，每像素 `SHL AX,1` 一個位元，16 個：是格寬 `GLYPH_WIDTH`。
   - 背景每列 0x4EA88 `MOV ECX,0x4`、0x4EA8D `REP STOSD`：4 個 dword 填滿格寬 16 byte，寫 `GLYPH_WIDTH / sizeof(uint32)`。
   - 0x4EA96-0x4EA9E 字形編號等於 10 就 `JZ` 到 0x4EAE3 的 `POPAD`，不讀字模；背景填色在 0x4EA70-0x4EA94，已經在比較之前做完。新增 `enum font_glyph_index { GLYPH_IDX_SKIPPED = 0x0A }`。我讀了 `fd2_game_files/FDOTHER.DAT` 資源 4（字模表）的第 10 筆 32 byte：`0180 0180 03c0 03c0 0660 0660 0c30 0c30 0ff0 1818 1818 300c 300c 781e 0000 0000`，是一個「A」，與 `resource_info/chinese_glyph_encoding.md` 的「0x0A..0x23 = 'A'..'Z'」一致；這一筆字模不是空白，只是這個函式永遠不畫它。所以名稱寫成「略過的字形編號」，不寫成空白字形。我另外掃過 `fd2_game_files/FDTXT.DAT` 全部 34 筆、每頁到 `DIALOG_OP_END` 為止的非負代碼（跳過四個說話者控制碼的運算元），51155 個字形代碼中只有 1 個是 10，在第 0 筆第 0 頁，而那一頁是 0、1、2、3…依序排列的字形清單；DIALOG_OP_EMBED_NUMBER 的數字是 `'0'`～`'9'` 減 `'0'`（`src/dialog/dialog.c` 第 153-155 行），不會產生 10。為什麼要略過 10，asm 沒有說明，名稱只寫出行為。
5. **金錢數字（沿用 `enum money_digit_geometry`）。** fd2_blit_money_digit_sprite 0x2D65B `ADD EBX,0x6`：來源每列推進一列，圖條寬 6 byte、列距等於寬度，寫 `MONEY_DIGIT_WIDTH`；0x2D65F `CMP ESI,0x9`、0x2D662 有號 `JL`：每次複製 9 列，寫 `MONEY_DIGIT_HEIGHT`，有號比較所以 src/ 寫 `(int)MONEY_DIGIT_HEIGHT`（與 `src/anim/aniui.c` 的寫法一致）。param_memmove 交來的 0x2D642 `IMUL ESI,[ESP+0x1C],0x6`（I:0002d642:2，stride_part，不在候選中）是同一條圖條的列距，一併寫 `MONEY_DIGIT_WIDTH`，見「個別決定」。
6. **疊色色帶（沿用 `enum tint_ramp`）。** fd2_rle_blit_sprite 疊色模式的三種命令都把像素換成 ((來源 + BH) & 7) + BL：0x4E790-0x4E794（連續填色）、0x4E7AB-0x4E7AF（隔點填色）、0x4E7C9-0x4E7CD（逐像素複製）。這與 `fd2_tile_blit_24x24_with_tint_offset`（0x4DC6B-0x4DC6F）是同一個 8 色色帶，遮罩寫 `TINT_RAMP_COLOR_COUNT - 1`，與 rest_anim_anicombt 訂的寫法一致。

## 型別、長度、邊界與依據

- `image_header` 大小 4：+0 與 +2 各一個 word（每個讀取者都是兩次 `LODSW`，或 0x15EB3/0x15EB9、0x15F2B/0x15F31 的 `MOVSX r32, word ptr [reg]`、`[reg+2]`），像素或命令串流從 +4 起（0x4EB99、0x2D63F 的 `+4`，以及 `LODSW` 兩次後的 ESI）。
- 欄位號性 `uint16`：手寫組語的讀者都把它們當 16 位元計數，沒有有號運算——0x4E457/0x4E459 清 EAX 後 `LODSW` 是零擴展，之後 `SUB EBX,EAX`；0x4E9D2/0x4E9D5、0x4E8C6/0x4E8CC 把寬放進已清 0 的 ECX 低 16 位元當 `REP`/`LOOP` 次數；高度都以 `DEC DX`/`JNZ` 倒數（高度 0 會跑 0x10000 列）。只有兩個 C 編譯的讀者（fd2_blit_indexed_sprite_with_alloc 0x15EB3、0x15EB9，fd2_alloc_and_blit_indexed_sprite_chunk 0x15F2B、0x15F31）用 `MOVSX`：原本的 C 寫成有號 short，src/ 在這兩個函式寫 `(int16)` 轉型保留有號擴展（「套用」第 3、4 項）。實際資料的寬高都小於 0x8000（例如 0x140、0xC8、6、0x63），兩種號性的值相同。
- `saved_screen_block_header` 版面不變（0、2、4，大小 8）。
- `RUN_PIXEL_LITERAL_MAX`、`RUN_PIXEL_TAG_BASE`：與 uint8 的 `b` 做 `<=` 比較與減法；原版的比較是無號 `JA`（0x4E920），src/ 寫成 `b <= RUN_PIXEL_LITERAL_MAX`，常數不轉型。
- `GLYPH_HEIGHT`、`GLYPH_WIDTH`、`GLYPH_IDX_SKIPPED`：存進 uint8 計數或與 uint32 欄位做相等比較，號性不影響指令。
- `TINT_RAMP_COLOR_COUNT - 1`：uint8 的 `&` 遮罩，號性不影響指令。
- `MONEY_DIGIT_HEIGHT` 用在有號比較（0x2D662 `JL`），寫 `(int)MONEY_DIGIT_HEIGHT`。

## 後續事項

本單位的 followups.tsv 沒有項目。以單位名稱 rest_gfx_blitspr 與本單位候選的 key、位址搜尋已提交紀錄的「交出的事項」，有下列各項：

1. param_malloc（0x4E96F-0x4E992、0x15E9E）：兩處 malloc 的 8 寫 `sizeof(saved_screen_block_header)`——成立，讀過 0x15ECA-0x15ED4、0x15F42-0x15F4C 與 0x4E973-0x4E992，已採用（I:00015ed0:1、I:00015f48:1）。同一項建議把 fd2_save_screen_block_to_buffer 的 `out_buf`、fd2_restore_screen_block_from_buffer 的 `saved_block`、fd2_cleanup_dialog_sprite_buffer 的第 1 個參數與 fd2_blit_indexed_sprite_with_alloc 的回傳改成 `saved_screen_block_header *`：版面上成立（0x15EEC 把 malloc 的回傳以第 1 個參數交給 0x4E96F，0x15F07 回傳同一個指標）。src/ 中 fd2_blit_indexed_sprite_with_alloc 的回傳是 `saved_screen_block_header *`（0x15ED4 malloc、0x15EEC 交給 0x4E96F、0x15F07 `MOV EAX,ESI` 回傳），fd2_cleanup_dialog_sprite_buffer 的第 1 個參數是 `saved_screen_block_header *saved_block`（0x15E84 推給 0x4E92C、0x15E90 推給 free）；fd2_save_screen_block_to_buffer 的 `out_buf` 與 fd2_restore_screen_block_from_buffer 的 `saved_block` 是 `uint32`，本單位不改簽章，交給逐函式改寫（「交出的事項」）。
2. param_memmove（0x2D642、0x2D65B、0x2D65F）：來源每列推進 6 寫 `MONEY_DIGIT_WIDTH`、列數 9 寫 `MONEY_DIGIT_HEIGHT`、0x2D642 的 × 6 也寫 `MONEY_DIGIT_WIDTH`——成立，讀過 0x2D636-0x2D662，三筆都採用。標頭「sprite stride within row」的說法不精確——成立，sprite_idx 是寬 6 的直條中的起始列（0x2D642 列號 × 列距 6），改寫標頭註解（「套用」第 5 項）。
3. params_gfx_blitspr（0x4EB99）：4 byte 是背景資源的 uint16 寬、uint16 高檔頭，應與 I:0002d63f:1 一起寫成本單位定的標頭大小——成立，讀過 0x4EB96-0x4EBBB 與 0x2D63C-0x2D647，兩筆都寫 `sizeof(image_header)`。
4. base_work_area_geometry（0x4E91E）：0xC0 是對話像素串流格式的常數，退回本單位——成立，寫 `RUN_PIXEL_LITERAL_MAX`（設計第 3 項）。
5. base_screen_buffer（0x1F713）：已由該單位認領，本單位不必處理——確認，D:0001f713:1 不在本單位的候選中，不寫。
6. consts_figani_resource（0x29375、0x2937A、0x2937D、0x2938F）：fd2_blit_indexed_sprite 的精靈表版面一律用 `anim_sheet`、`anim_frame`——確認，這四筆已由該單位認領，不在本單位的候選中；本單位的 `image_header` 是 `anim_frame` 之後 +9 那個 RLE 圖像的檔頭，不是另一套精靈表名稱。

## 重大翻案

- 字形編號 10 不是「空白字形」：字模表第 10 筆是一個「A」的點陣，只是 fd2_blit_glyph_1bpp_with_outline 遇到 10 就不畫（0x4EA9B-0x4EA9E）；而且不畫的只有字形，非 0 的背景色仍會先填滿格子（0x4EA70-0x4EA94）。`src/include/gfx.h` 與 `src/gfx/blitspr.c` 註解裡的「10 = blank, draws nothing」「the space glyph」「10 = space, paints nothing」都要改。
- fd2_blit_money_digit_sprite 跳過的 4 byte 不是「區段檔頭」而是一般圖像的寬、高（寬 6、高 99），sprite_idx 是這張直立圖條的起始列，不是「列內的精靈間距」（0x2D63C-0x2D647）。
- fd2_blit_indexed_sprite_with_alloc 的標頭註解說備份檔頭是「width, height, src_ptr」：+4 是區塊左上角相對基底的位移，不是指標（0x4E98F-0x4E993 把第 5 個參數寫進 +4，0x4E993 再加到第 4 個參數上當來源）。

## 交出的事項

- 給逐函式改寫（fd2_save_screen_block_to_buffer、fd2_restore_screen_block_from_buffer 的改寫者）：這兩個函式傳遞的備份緩衝區是 `saved_screen_block_header` 開頭的區塊（0x4E973-0x4E992、0x4E930-0x4E946），`out_buf`、`saved_block` 參數可改成 `saved_screen_block_header *`，與 src/ 中 fd2_blit_indexed_sprite_with_alloc 的回傳（0x15ED4-0x15EED、0x15F07）、fd2_cleanup_dialog_sprite_buffer 的第 1 個參數（0x15E84、0x15E90）一致；繪製函式的 `sprite_hdr`、`rle_stream`、`sprite_mask`、`src_buf` 參數（0x4E9C2、0x4E9FF、0x4EAEA、0x4E44E、0x4E643、0x4E589、0x4E862、0x4E8B6、0x4E8E8、0x4EB96）都指向 `image_header` 開頭的圖像，可改成 `image_header *`。本單位只在函式內轉型，不改簽章。
- 給知識庫翻新（`resource_info/chinese_glyph_encoding.md` 與說明字形繪製的文件）：fd2_blit_glyph_1bpp_with_outline 永遠不畫字形編號 10（字模表的「A」），只填背景（0x4EA70-0x4EA9E）；FDTXT.DAT 的一般文字頁沒有使用代碼 10（只有第 0 筆第 0 頁的字形清單有），所以遊戲中看不到這個「A」以外的差別。

## 套用

前置單位：無。本單位只改 `src/include/gfx.h` 與 `src/gfx/blitspr.c`。

1. `src/include/gfx.h`，`enum font_glyph_geometry` 與它的註解整段換成：

   換前：
   ```
   /* Font glyph geometry. fd2_blit_glyph_1bpp_with_outline draws one glyph of
    * the 1bpp font sheet into a cell GLYPH_WIDTH pixels wide (16 rows of one
    * 16-bit word each, 0x20 bytes per glyph); text renderers advance the output
    * address by GLYPH_WIDTH after each glyph. */
   enum font_glyph_geometry {
       GLYPH_WIDTH = 0x10   /* 16 pixels: width of a font glyph cell */
   };
   ```
   換後：
   ```
   /* Font glyph geometry. fd2_blit_glyph_1bpp_with_outline draws one glyph of
    * the 1bpp font sheet into a cell GLYPH_WIDTH pixels wide and GLYPH_HEIGHT
    * rows high (one 16-bit word per row, 0x20 bytes per glyph); text renderers
    * advance the output address by GLYPH_WIDTH after each glyph. */
   enum font_glyph_geometry {
       GLYPH_WIDTH  = 0x10,  /* 16 pixels: width of a font glyph cell */
       GLYPH_HEIGHT = 0x10   /* 16 rows: height of a font glyph cell */
   };

   /* Glyph index that fd2_blit_glyph_1bpp_with_outline does not draw: it only
    * fills the background (when bg_color is not 0). The font sheet entry with
    * this index holds an 'A', which this blitter therefore never shows. */
   enum font_glyph_index {
       GLYPH_IDX_SKIPPED = 0x0A
   };
   ```
2. `src/include/gfx.h`，在 `enum rle_palette_op` 的註解（以 `/* palette_op of fd2_rle_blit_sprite and fd2_blit_indexed_sprite.` 開頭的那一行）之前插入：
   ```
   /* Byte stream of the run-encoded images decoded by
    * fd2_decode_dialog_pixel_byte (drawn by fd2_blit_sprite_with_decoded_pixels,
    * fd2_dialog_sprite_blit_normal and fd2_dialog_sprite_blit_mirrored after
    * the image_header). A byte 0..RUN_PIXEL_LITERAL_MAX is one pixel value. A
    * larger byte b is a run tag: the byte after it is the pixel value, drawn
    * (b - RUN_PIXEL_TAG_BASE) + 1 times (1..0x3F pixels). */
   enum run_pixel_stream {
       RUN_PIXEL_LITERAL_MAX = 0xC0,                      /* largest byte that is a pixel value */
       RUN_PIXEL_TAG_BASE    = RUN_PIXEL_LITERAL_MAX + 1  /* 0xC1: first run tag; tag - RUN_PIXEL_TAG_BASE = pixels after the first */
   };

   ```
3. `src/include/gfx.h`，在 `/* Header of a battle tile sheet. In the FDSHAP.DAT tile sheet it is followed` 這一行之前（`#pragma pack(1)` 區內）插入：
   ```
   /* Header of an image: the pixel data follows at +4, row after row. Raw
    * images (fd2_blit_sprite_raw_with_header, fd2_blit_sprite_with_stride_loop,
    * fd2_blit_sprite_scaled_with_skip), the mask of
    * fd2_blit_palette_remap_with_sprite_mask, the RLE images of
    * fd2_rle_blit_sprite and fd2_rle_blit_with_palette_remap, the run-encoded
    * images of enum run_pixel_stream, the 320x200 chapter backgrounds of
    * fd2_blit_buffer_with_per_row_offset and the money digit strip of
    * fd2_blit_money_digit_sprite all start with it. The hand-written blitters
    * use both fields as 16-bit counters; fd2_blit_indexed_sprite_with_alloc
    * and fd2_alloc_and_blit_indexed_sprite_chunk read them sign-extended. */
   typedef struct {
       uint16 width;    /* +0  pixels per row */
       uint16 height;   /* +2  rows */
   } image_header;

   ASSERT_OFFSET(image_header, width,  0);
   ASSERT_OFFSET(image_header, height, 2);
   ASSERT_SIZE(image_header, 4);

   ```
4. `src/include/gfx.h`，`glyph_blit_state` 的 `glyph_idx` 欄位註解只換括號內的文字：`(10 = blank, draws nothing)` 換成 `(GLYPH_IDX_SKIPPED is not drawn)`。
5. `src/gfx/blitspr.c`，fd2_blit_indexed_sprite_with_alloc（第 99 行起）：
   - 標頭註解 `snapshot header (width, height, src_ptr) written by` 換成 `saved_screen_block_header (width, height, block offset) written by`。
   - `width = *(int16 *)sprite_hdr;` 換成 `width = (int16)((image_header *)sprite_hdr)->width;`
   - `height = *(int16 *)(sprite_hdr + 2);` 換成 `height = (int16)((image_header *)sprite_hdr)->height;`
   - `save_buf = malloc(width * height + 8);` 換成 `save_buf = malloc(width * height + sizeof(saved_screen_block_header));`
6. `src/gfx/blitspr.c`，fd2_alloc_and_blit_indexed_sprite_chunk（第 163 行起）：
   - `width = *(int16 *)sprite_hdr;` 換成 `width = (int16)((image_header *)sprite_hdr)->width;`
   - `height = *(int16 *)(sprite_hdr + 2);` 換成 `height = (int16)((image_header *)sprite_hdr)->height;`
   - `save_buf = malloc(width * height + 8);` 換成 `save_buf = malloc(width * height + sizeof(saved_screen_block_header));`
   - 標頭註解 `snapshot header written by fd2_save_screen_block_to_buffer), the` 換成 `saved_screen_block_header written by fd2_save_screen_block_to_buffer), the`。
7. `src/gfx/blitspr.c`，fd2_blit_money_digit_sprite（第 331 行起）：
   - 程式：`+ 4 + sprite_idx * 6;` 換成 `+ sizeof(image_header) + sprite_idx * MONEY_DIGIT_WIDTH;`；`for (row = 0; (int32)row < 9; row = row + 1) {` 換成 `for (row = 0; (int32)row < (int)MONEY_DIGIT_HEIGHT; row = row + 1) {`；`src_row += 6;` 換成 `src_row += MONEY_DIGIT_WIDTH;`。
   - 標頭註解：`in atlas[+0xE]; a 4-byte section header is skipped, then sprite_idx` 換成 `in atlas[+0xE]: an image_header (width 6, height 99), then the strip`；`selects a 6-byte-wide row run:` 換成 `rows; sprite_idx is the first strip row to copy:`；`+ 4                          // skip 4-byte section header` 換成 `+ sizeof(image_header)       // skip the image_header`；`+ sprite_idx * 6             // sprite stride within row` 換成 `+ sprite_idx * 6             // first row; rows are 6 bytes apart`。
8. `src/gfx/blitspr.c`，fd2_blit_palette_remap_with_sprite_mask（第 384 行起）：
   - `data_fd2_graphics_sprite_mask_blit_width = *sprite_mask;` 換成 `data_fd2_graphics_sprite_mask_blit_width = ((image_header *)sprite_mask)->width;`
   - `mask_ptr = (uint8 *)(sprite_mask + 2);` 換成 `mask_ptr = (uint8 *)sprite_mask + sizeof(image_header);`
   - `row_remain = sprite_mask[1];` 換成 `row_remain = ((image_header *)sprite_mask)->height;`
9. `src/gfx/blitspr.c`，fd2_rle_blit_sprite（第 467 行起）：
   - `data_fd2_graphics_rle_blit_cur_width = *(uint16 *)rle_stream;` 換成 `data_fd2_graphics_rle_blit_cur_width = ((image_header *)rle_stream)->width;`
   - `data_fd2_graphics_rle_blit_remaining_rows = *(uint16 *)(rle_stream + 2);` 換成 `data_fd2_graphics_rle_blit_remaining_rows = ((image_header *)rle_stream)->height;`
   - `stream = (uint8 *)(rle_stream + 4);` 換成 `stream = (uint8 *)(rle_stream + sizeof(image_header));`
   - 三處 `((src_byte + rotation_key) & 7) + color_base;` 換成 `((src_byte + rotation_key) & (TINT_RAMP_COLOR_COUNT - 1)) + color_base;`；第 541 行註解 `/* TRANSLUCENT OVERLAY: out = ((src + rot) & 7) + base. */` 換成 `/* TRANSLUCENT OVERLAY: out = ((src + rot) & (TINT_RAMP_COLOR_COUNT - 1)) + base. */`。
10. `src/gfx/blitspr.c`，fd2_decode_dialog_pixel_byte（第 776 行起）：`if (b <= 0xC0) {` 換成 `if (b <= RUN_PIXEL_LITERAL_MAX) {`；`return (uint16)(((b - 0xC1) << 8) | next);` 換成 `return (uint16)(((b - RUN_PIXEL_TAG_BASE) << 8) | next);`。標頭註解不改。
11. `src/gfx/blitspr.c`，fd2_rle_blit_with_palette_remap（第 845 行起）：
    - `data_fd2_graphics_rle_blit_cur_width = *rle_stream;` 換成 `data_fd2_graphics_rle_blit_cur_width = ((image_header *)rle_stream)->width;`
    - `data_fd2_graphics_rle_blit_remaining_rows = rle_stream[1];` 換成 `data_fd2_graphics_rle_blit_remaining_rows = ((image_header *)rle_stream)->height;`
    - `stream = (uint8 *)(rle_stream + 2);` 換成 `stream = (uint8 *)rle_stream + sizeof(image_header);`
12. `src/gfx/blitspr.c`，fd2_blit_sprite_raw_with_header（第 1059 行起）與 fd2_blit_sprite_with_stride_loop（第 1114 行起），兩個函式各自：
    - `width = *(uint16 *)sprite_hdr;` 換成 `width = ((image_header *)sprite_hdr)->width;`
    - `src_pixels = sprite_hdr + 4;` 換成 `src_pixels = sprite_hdr + sizeof(image_header);`
    - `row_remain = *(uint16 *)(sprite_hdr + 2);` 換成 `row_remain = ((image_header *)sprite_hdr)->height;`
13. `src/gfx/blitspr.c`，fd2_blit_glyph_1bpp_with_outline（第 1202 行起）：
    - 程式：兩處 `row_remain = 0x10;` 換成 `row_remain = GLYPH_HEIGHT;`；`for (fill_iter = 4; fill_iter != 0; fill_iter--) {` 換成 `for (fill_iter = GLYPH_WIDTH / sizeof(uint32); fill_iter != 0; fill_iter--) {`；`if (data_fd2_graphics_glyph_blit_state.glyph_idx != 10) {` 換成 `if (data_fd2_graphics_glyph_blit_state.glyph_idx != GLYPH_IDX_SKIPPED) {`；`col_remain = 0x10;` 換成 `col_remain = GLYPH_WIDTH;`。
    - 標頭註解：`2. If glyph_idx != 10 (whitespace skip):` 換成 `2. If glyph_idx != GLYPH_IDX_SKIPPED (10):`；`shadow at its lower-left. glyph_idx 10 paints nothing (the space` 換成 `shadow at its lower-left. glyph_idx GLYPH_IDX_SKIPPED paints no glyph (the`；下一行 `glyph), but a non-zero bg fill still runs for it.` 換成 `font sheet holds an 'A' there), but a non-zero bg fill still runs for it.`；`glyph_idx     -- index into the font sheet (10 = space, paints nothing)` 換成 `glyph_idx     -- index into the font sheet (GLYPH_IDX_SKIPPED: no glyph)`。
14. `src/gfx/blitspr.c`，fd2_blit_sprite_scaled_with_skip（第 1332 行起）：
    - `src_width = *(uint16 *)sprite_hdr;` 換成 `src_width = ((image_header *)sprite_hdr)->width;`
    - `data_fd2_graphics_sprite_blit_src_height = *(uint16 *)(sprite_hdr + 2);` 換成 `data_fd2_graphics_sprite_blit_src_height = ((image_header *)sprite_hdr)->height;`
    - `src_row_ptr = sprite_hdr + 4;` 換成 `src_row_ptr = sprite_hdr + sizeof(image_header);`
15. `src/gfx/blitspr.c`，fd2_blit_buffer_with_per_row_offset（第 1427 行起）：`src_row_base = src_buf + 4;` 換成 `src_row_base = src_buf + sizeof(image_header);`。
16. `src/gfx/blitspr.c`，fd2_blit_sprite_with_decoded_pixels（第 1500 行起）：
    - `col_remain = *(uint16 *)sprite_hdr;` 換成 `col_remain = ((image_header *)sprite_hdr)->width;`
    - `row_remain = *(uint16 *)(sprite_hdr + 2);` 換成 `row_remain = ((image_header *)sprite_hdr)->height;`
    - `cursor = (uint8 *)(sprite_hdr + 4);` 換成 `cursor = (uint8 *)(sprite_hdr + sizeof(image_header));`
17. `src/gfx/blitspr.c`，fd2_dialog_sprite_blit_normal（第 1587 行起）與 fd2_dialog_sprite_blit_mirrored（第 1671 行起），兩個函式各自：
    - `width_remain = *(uint16 *)sprite_hdr;` 換成 `width_remain = ((image_header *)sprite_hdr)->width;`
    - `row_remain = *(uint16 *)(sprite_hdr + 2);` 換成 `row_remain = ((image_header *)sprite_hdr)->height;`
    - `cursor = (uint8 *)(sprite_hdr + 4);` 換成 `cursor = (uint8 *)(sprite_hdr + sizeof(image_header));`
18. `src/gfx/blitspr.c`，fd2_restore_screen_block_from_buffer（第 1741 行起）：
    - `data_fd2_graphics_rle_blit_cur_width = *(uint16 *)saved_block;` 換成 `data_fd2_graphics_rle_blit_cur_width = ((saved_screen_block_header *)saved_block)->width;`
    - `data_fd2_graphics_rle_blit_remaining_rows = *(uint16 *)(saved_block + 2);` 換成 `data_fd2_graphics_rle_blit_remaining_rows = ((saved_screen_block_header *)saved_block)->height;`
    - `restore_dst = dst + *(uint32 *)(saved_block + 4);` 換成 `restore_dst = dst + ((saved_screen_block_header *)saved_block)->offset;`
    - `src = saved_block + 8;` 換成 `src = saved_block + sizeof(saved_screen_block_header);`
19. `src/gfx/blitspr.c`，fd2_save_screen_block_to_buffer（第 1814 行起）：
    - `*(uint16 *)out_buf = (uint16)width;` 換成 `((saved_screen_block_header *)out_buf)->width = (uint16)width;`
    - `*(uint16 *)(out_buf + 2) = (uint16)height;` 換成 `((saved_screen_block_header *)out_buf)->height = (uint16)height;`
    - `*(uint32 *)(out_buf + 4) = src_offset;` 換成 `((saved_screen_block_header *)out_buf)->offset = src_offset;`
    - `dst = out_buf + 8;` 換成 `dst = out_buf + sizeof(saved_screen_block_header);`

全部改動只換寫法、不改運算：`sizeof` 與 enum 常數在編譯時摺成同一個立即數，struct 欄位的位移與寬度和原本的指標運算相同；第 5、6 項的 `(int16)` 保留原本的有號擴展。套用後以驗證關卡確認 FD2.EXE 不變。tests/ 不必改（沒有改名）。

### 手動

- 無。新增的 struct 與 enum、`font_glyph_geometry` 的新成員由 `ghidra_apply.py` 依 header 建立；本單位沒有以 `/* enum X */` 註明的參數、回傳或欄位，也沒有要改的全域型別。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0x7 | 3 | TINT_RAMP_COLOR_COUNT - 1 | 0004e790-0004e794, 0004e7ab-0004e7af, 0004e7c9-0004e7cd | 疊色模式 8 色色帶內的色號遮罩，與 fd2_tile_blit_24x24_with_tint_offset 同一個色帶 |
| expr:INT_MULT | 0x8 | 2 | sizeof(saved_screen_block_header) | 00015ecd-00015ed4, 00015f45-00015f4c, 0004e973-0004e992 | 備份緩衝區大小是寬 × 高加檔頭；檔頭由 fd2_save_screen_block_to_buffer 寫入 |
| expr:INT_ADD | 0x6 | 1 | MONEY_DIGIT_WIDTH | 0002d64d-0002d651, 0002d65b | 金錢數字圖條的寬度，也是它的列距 |
| local:fd2_blit_glyph_1bpp_with_outline:cVar2 | 0x10 | 1 | GLYPH_HEIGHT | 0004eac0, 0004eadf, 0004eae1 | 字形的列數 |
| local:fd2_blit_glyph_1bpp_with_outline:col_remain | 0x10 | 1 | GLYPH_WIDTH | 0004eac7, 0004eac9, 0004ead8, 0004eada | 每列的像素數，一個位元一個像素 |
| local:fd2_blit_glyph_1bpp_with_outline:fill_dword_iter | 0x4 | 1 | GLYPH_WIDTH / sizeof(uint32) | 0004ea88, 0004ea8d | 背景每列以 REP STOSD 填格寬，次數是格寬的 dword 數 |
| local:fd2_blit_glyph_1bpp_with_outline:row_remain | 0x10 | 1 | GLYPH_HEIGHT | 0004ea85, 0004ea92, 0004ea94 | 背景填色的列數 |
| local:fd2_blit_money_digit_sprite:row | 0x9 | 1 | MONEY_DIGIT_HEIGHT | 0002d65e, 0002d65f, 0002d662 | 每次複製的列數；有號比較，src/ 寫成 (int)MONEY_DIGIT_HEIGHT |
| m:b:local:fd2_decode_dialog_pixel_byte:stream_cursor+0x0 | 0xc0 | 1 | RUN_PIXEL_LITERAL_MAX | 0004e91e, 0004e920, 0004e922 | 直接像素值的上限（無號 JA） |
| m:b:local:fd2_decode_dialog_pixel_byte:stream_cursor+0x0 | 0xc1 | 1 | RUN_PIXEL_TAG_BASE | 0004e925, 0004e927, 0004e92a, 0004e916-0004e91c | 第一個連續段標記值，標記減去它是之後還要重複的次數 |
| m:b:m:g:data_fd2_ui_menu_screen_sprite_atlas_buf_ptr+0x0[] | 0x4 | 1 | sizeof(image_header) | 0002d63c, 0002d63f, 0002d647 | 跳過金錢數字圖條的寬、高檔頭（檔中是寬 6、高 99） |
| m:g:data_fd2_graphics_glyph_blit_state.glyph_idx | 0xa | 1 | GLYPH_IDX_SKIPPED | 0004ea96, 0004ea9b, 0004ea9e | 不畫字形的編號；字模表這一筆其實是「A」 |
| param:fd2_blit_buffer_with_per_row_offset#0 | 0x4 | 1 | sizeof(image_header) | 0004eb96, 0004eb99, 0004ebb1, 0004ebb2 | 跳過章節背景資源的寬、高檔頭 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00015eb3:R | image_header.width | MOVSX 有號讀出，src/ 寫成 (int16) 轉型；同一個指標在 0x15EF9 交給 fd2_blit_sprite_with_stride_setup |
| M:00015eb9:R | image_header.height | MOVSX 有號讀出，src/ 寫成 (int16) 轉型 |
| M:00015f2b:R | image_header.width | MOVSX 有號讀出，src/ 寫成 (int16) 轉型；同一個指標在 0x15F71 交給 fd2_blit_sprite_with_decoded_pixels |
| M:00015f31:R | image_header.height | MOVSX 有號讀出，src/ 寫成 (int16) 轉型 |
| M:0004e459:R | image_header.width | 遮罩的寬，零擴展後存進 data_fd2_graphics_sprite_mask_blit_width |
| M:0004e463:R | image_header.height | 遮罩的列數，DX 倒數 |
| M:0004e58c:R | image_header.width | RLE 圖像的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e594:R | image_header.height | RLE 圖像的列數，存進 data_fd2_graphics_rle_blit_remaining_rows |
| M:0004e646:R | image_header.width | RLE 圖像的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e64e:R | image_header.height | RLE 圖像的列數，存進 data_fd2_graphics_rle_blit_remaining_rows |
| M:0004e868:R | image_header.width | 連續段編碼圖的寬，每列 LOOP 次數 |
| M:0004e86d:R | image_header.height | 連續段編碼圖的列數，DX 倒數 |
| M:0004e8bc:R | image_header.width | 連續段編碼圖的寬，每列 LOOP 次數 |
| M:0004e8c1:R | image_header.height | 連續段編碼圖的列數，DX 倒數 |
| M:0004e8ee:R | image_header.width | 連續段編碼圖（左右鏡像）的寬，每列 LOOP 次數 |
| M:0004e8f3:R | image_header.height | 連續段編碼圖（左右鏡像）的列數，DX 倒數 |
| M:0004e933:R | saved_screen_block_header.width | 備份區塊的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e93b:R | saved_screen_block_header.height | 備份區塊的高，存進 data_fd2_graphics_rle_blit_remaining_rows |
| M:0004e946:R | saved_screen_block_header.offset | 區塊左上角相對基底的位移，加到還原目的基底 |
| M:0004e97f:W | saved_screen_block_header.width | STOSW 寫入區塊寬 |
| M:0004e98a:W | saved_screen_block_header.height | STOSW 寫入區塊高 |
| M:0004e992:W | saved_screen_block_header.offset | STOSD 寫入第 5 個參數（區塊位移） |
| M:0004e9c8:R | image_header.width | 原始像素圖的寬，每列 REP MOVSB 次數 |
| M:0004e9cd:R | image_header.height | 原始像素圖的列數，DX 倒數 |
| M:0004e9ff:R | image_header.width | 原始像素圖的寬，每列 LOOP 次數 |
| M:0004ea04:R | image_header.height | 原始像素圖的列數，DX 倒數 |
| M:0004eb0e:R | image_header.width | 來源圖的寬，存進 data_fd2_graphics_sprite_blit_src_width |
| M:0004eb16:R | image_header.height | 來源圖的高，存進 data_fd2_graphics_sprite_blit_src_height |
| I:0002d642:2 | MONEY_DIGIT_WIDTH | 不在候選中（stride_part，param_memmove 交來）：IMUL 的 6 是數字圖條的列距，乘起始列號 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00015eb3:R | image_header.width | MOVSX 有號讀出，src/ 寫成 (int16) 轉型；同一個指標在 0x15EF9 交給 fd2_blit_sprite_with_stride_setup |
| M:00015eb9:R | image_header.height | MOVSX 有號讀出，src/ 寫成 (int16) 轉型 |
| I:00015ed0:1 | sizeof(saved_screen_block_header) | 備份緩衝區大小是寬 × 高加檔頭；檔頭由 fd2_save_screen_block_to_buffer 寫入 |
| M:00015f2b:R | image_header.width | MOVSX 有號讀出，src/ 寫成 (int16) 轉型；同一個指標在 0x15F71 交給 fd2_blit_sprite_with_decoded_pixels |
| M:00015f31:R | image_header.height | MOVSX 有號讀出，src/ 寫成 (int16) 轉型 |
| I:00015f48:1 | sizeof(saved_screen_block_header) | 備份緩衝區大小是寬 × 高加檔頭；檔頭由 fd2_save_screen_block_to_buffer 寫入 |
| I:0002d63f:1 | sizeof(image_header) | 跳過金錢數字圖條的寬、高檔頭（檔中是寬 6、高 99） |
| I:0002d642:2 | MONEY_DIGIT_WIDTH | 不在候選中（stride_part，param_memmove 交來）：IMUL 的 6 是數字圖條的列距，乘起始列號 |
| I:0002d65b:1 | MONEY_DIGIT_WIDTH | 金錢數字圖條的寬度，也是它的列距 |
| I:0002d65f:1 | MONEY_DIGIT_HEIGHT | 每次複製的列數；有號比較，src/ 寫成 (int)MONEY_DIGIT_HEIGHT |
| M:0004e459:R | image_header.width | 遮罩的寬，零擴展後存進 data_fd2_graphics_sprite_mask_blit_width |
| M:0004e463:R | image_header.height | 遮罩的列數，DX 倒數 |
| M:0004e58c:R | image_header.width | RLE 圖像的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e594:R | image_header.height | RLE 圖像的列數，存進 data_fd2_graphics_rle_blit_remaining_rows |
| M:0004e646:R | image_header.width | RLE 圖像的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e64e:R | image_header.height | RLE 圖像的列數，存進 data_fd2_graphics_rle_blit_remaining_rows |
| I:0004e792:1 | TINT_RAMP_COLOR_COUNT - 1 | 疊色模式 8 色色帶內的色號遮罩，與 fd2_tile_blit_24x24_with_tint_offset 同一個色帶 |
| I:0004e7ad:1 | TINT_RAMP_COLOR_COUNT - 1 | 疊色模式 8 色色帶內的色號遮罩，與 fd2_tile_blit_24x24_with_tint_offset 同一個色帶 |
| I:0004e7cb:1 | TINT_RAMP_COLOR_COUNT - 1 | 疊色模式 8 色色帶內的色號遮罩，與 fd2_tile_blit_24x24_with_tint_offset 同一個色帶 |
| M:0004e868:R | image_header.width | 連續段編碼圖的寬，每列 LOOP 次數 |
| M:0004e86d:R | image_header.height | 連續段編碼圖的列數，DX 倒數 |
| M:0004e8bc:R | image_header.width | 連續段編碼圖的寬，每列 LOOP 次數 |
| M:0004e8c1:R | image_header.height | 連續段編碼圖的列數，DX 倒數 |
| M:0004e8ee:R | image_header.width | 連續段編碼圖（左右鏡像）的寬，每列 LOOP 次數 |
| M:0004e8f3:R | image_header.height | 連續段編碼圖（左右鏡像）的列數，DX 倒數 |
| I:0004e91e:1 | RUN_PIXEL_LITERAL_MAX | 直接像素值的上限（無號 JA） |
| I:0004e927:1 | RUN_PIXEL_TAG_BASE | 第一個連續段標記值，標記減去它是之後還要重複的次數 |
| M:0004e933:R | saved_screen_block_header.width | 備份區塊的寬，存進 data_fd2_graphics_rle_blit_cur_width |
| M:0004e93b:R | saved_screen_block_header.height | 備份區塊的高，存進 data_fd2_graphics_rle_blit_remaining_rows |
| M:0004e946:R | saved_screen_block_header.offset | 區塊左上角相對基底的位移，加到還原目的基底 |
| M:0004e97f:W | saved_screen_block_header.width | STOSW 寫入區塊寬 |
| M:0004e98a:W | saved_screen_block_header.height | STOSW 寫入區塊高 |
| M:0004e992:W | saved_screen_block_header.offset | STOSD 寫入第 5 個參數（區塊位移） |
| M:0004e9c8:R | image_header.width | 原始像素圖的寬，每列 REP MOVSB 次數 |
| M:0004e9cd:R | image_header.height | 原始像素圖的列數，DX 倒數 |
| M:0004e9ff:R | image_header.width | 原始像素圖的寬，每列 LOOP 次數 |
| M:0004ea04:R | image_header.height | 原始像素圖的列數，DX 倒數 |
| I:0004ea85:1 | GLYPH_HEIGHT | 背景填色的列數 |
| I:0004ea88:1 | GLYPH_WIDTH / sizeof(uint32) | 背景每列以 REP STOSD 填格寬，次數是格寬的 dword 數 |
| I:0004ea9b:1 | GLYPH_IDX_SKIPPED | 不畫字形的編號；字模表這一筆其實是「A」 |
| I:0004eac0:1 | GLYPH_HEIGHT | 字形的列數 |
| I:0004eac7:1 | GLYPH_WIDTH | 每列的像素數，一個位元一個像素 |
| M:0004eb0e:R | image_header.width | 來源圖的寬，存進 data_fd2_graphics_sprite_blit_src_width |
| M:0004eb16:R | image_header.height | 來源圖的高，存進 data_fd2_graphics_sprite_blit_src_height |
| I:0004eb99:1 | sizeof(image_header) | 跳過章節背景資源的寬、高檔頭 |
