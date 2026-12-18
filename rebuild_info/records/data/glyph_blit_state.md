# glyph_blit_state
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`glyph_blit_state` 是全域 `data_fd2_graphics_glyph_blit_state`（0x627A3，17 byte；全域本身已由 `object3_00060000` 定型為這個 struct）的版面。它是三個手寫組語函式放在記憶體裡的運算元，全程式沒有其他程式碼碰它（17 個 byte 的全部存取見下表，取自 0x4E9E4-0x4E9FE、0x4E9FF-0x4EA29、0x4EA2A-0x4EAE5 三段完整的 asm）：

- fd2_blit_glyph_1bpp_with_outline（0x4EA2A）一進來就把 7 個堆疊參數依序寫進 7 個欄位（0x4EA2E-0x4EA62），之後讀回其中 6 個；
- fd2_blit_sprite_with_stride_setup（0x4E9E4）只寫 +0（0x4E9F1），緊接著呼叫的 fd2_blit_sprite_with_stride_loop（0x4E9FF）在 0x4EA0D 讀回 +0 當列距。

### 版面（定案）

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0 | 2 | `pitch` | uint16 | 目的區相鄰兩列起點相隔的 byte 數。字形繪製：第 4 個參數的低 16 位元寫入（0x4EA46-0x4EA49），清 EBP 後以 BP 讀回（0x4EA67-0x4EA69），每列結束加到目的指標（0x4EA90、0x4EADD），陰影寫在「像素位址 + 列距 − 1」與「像素位址 + 列距」（0x4EAB1-0x4EAB3、0x4EAD0、0x4EAD3）。精靈繪製：第 3 個參數的低 16 位元寫入（0x4E9EE-0x4E9F1），清 EBX 後以 BX 讀回（0x4EA0B-0x4EA0D），每列結束加到目的指標（0x4EA23） |
| +2 | 1 | `fill_color` | uint8 | 字形本體的色盤索引：第 5 個參數的低 byte 寫入（0x4EA4F-0x4EA52），讀到 DL（0x4EAB4），寫到每個點亮的像素（0x4EACE） |
| +3 | 1 | `bg_color` | uint8 | 背景填色的色盤索引：第 7 個參數的低 byte 寫入（0x4EA5F-0x4EA62）。寫了之後全程式沒有讀取（Ghidra 對 0x627A6 只有 0x4EA62 這一筆寫入參考）；要不要填背景與填入的值都直接用暫存器 AL（0x4EA70-0x4EA7C） |
| +4 | 1 | `outline_color` | uint8 | 字形陰影的色盤索引：第 6 個參數的低 byte 寫入（0x4EA57-0x4EA5A），讀到 DH（0x4EABA），寫到每個點亮像素的左下方與正下方（0x4EAD0、0x4EAD3） |
| +5 | 4 | `dst_buf` | uint8 * | 16×16 目的字格左上角像素的位址：第 3 個參數整個 dword 寫入（0x4EA3E-0x4EA41），讀到 EDI 當背景填色的起點（0x4EA7F、`REP STOSD` 0x4EA8D）與畫字形的起點（0x4EAAB、byte 寫入 0x4EACE） |
| +9 | 4 | `font_data` | uint8 * | 1bpp 字模表的基底位址：第 1 個參數整個 dword 寫入（0x4EA2E-0x4EA31），讀到 ESI 後加上字形位移（0x4EAA3-0x4EAA9），以 `LODSW` 逐列讀出（0x4EAC2） |
| +13 | 4 | `glyph_idx` | uint32 | 字形編號：第 2 個參數整個 dword 寫入（0x4EA36-0x4EA39），讀回後與 10 比較，相等就不畫（0x4EA96-0x4EA9E），否則左移 5 位（每個字形 0x20 byte）當字模表內的位移（0x4EAA0） |

```c
typedef struct {
    uint16 pitch;          /* +0  bytes between the starts of two destination rows; shared by the glyph blitter and the stride-blit pair */
    uint8  fill_color;     /* +2  palette index of the glyph body */
    uint8  bg_color;       /* +3  palette index of the background fill (0 = no fill); stored only, the original tests the register copy and never reads it back */
    uint8  outline_color;  /* +4  palette index of the drop shadow */
    uint8 *dst_buf;        /* +5  top-left pixel of the 16x16 destination cell */
    uint8 *font_data;      /* +9  1bpp font sheet base (0x20 bytes per glyph) */
    uint32 glyph_idx;      /* +13 glyph index into the font sheet (10 = blank, draws nothing) */
} glyph_blit_state;
```

### 裁決

- **欄位名**：7 個匈牙利式欄位名（`wPitch`、`bFill_color`、`bBg_color`、`bOutline_color`、`pDst_buf`、`pFont_data`、`nGlyph_idx`）去掉前綴，改成 `pitch`、`fill_color`、`bg_color`、`outline_color`、`dst_buf`、`font_data`、`glyph_idx`。每個欄位存的就是 fd2_blit_glyph_1bpp_with_outline 同名參數的值（0x4EA2E-0x4EA62 逐一把參數寫入），所以欄位名與 src/ 的參數名相同。
- **+0 的名稱**：`pitch`，不叫 `stride`。它同時是字形繪製的第 4 個參數（src/ 名 `pitch`）與精靈繪製的第 3 個參數（src/ 名 `stride`）；兩者是同一個量（相鄰兩列起點的距離，0x4EA23 與 0x4EADD 都是每列結束把它加到目的指標），`gfx.h` 的 `SCREEN_PITCH` 已把這個量稱為 pitch，沿用。struct 的註解寫明兩組函式共用這一欄。
- **struct 名**：維持 `glyph_blit_state`。7 個欄位中只有 +0 被精靈繪製那一對函式使用，其餘 6 個只屬於字形繪製；全域名 `data_fd2_graphics_glyph_blit_state` 也已由 `object3_00060000` 定案，不改。
- **`glyph_idx` 的號性**：由 `int32` 改成 `uint32`。asm 對這個 dword 只做三件事：整個寫入（0x4EA39）、與 10 比較後 `JZ`（0x4EA9B-0x4EA9E）、`SHL EAX,5`（0x4EAA0），沒有任何有號或無號的條件跳躍、也沒有擴展指令，號性沒有 asm 證據。它是字模表的索引，存的是 src/ 宣告成 `uint32` 的第 2 個參數整個 dword，所以欄位宣告成同一個型別；src/ 因此少掉兩個轉型（見「套用」）。相等比較與乘以 0x20 在兩種號性下產生相同的指令（這一點是推論，由套用時的關卡確認）。
- **兩個指標欄位**：維持 `uint8 *`。`dst_buf` 指向的是逐 byte 寫入的像素區（0x4EACE、0x4EAD0、0x4EAD3，背景以 dword 填入 0x4EA8D），`font_data` 指向的是以 word 逐列讀出的字模位元資料（0x4EAC2），兩者都是沒有欄位結構的 raw byte 緩衝區。
- **`bg_color` 的去留**：欄位保留。0x4EA62 確實寫入這個 byte，struct 版面必須涵蓋它；「寫了沒人讀」寫在欄位註解。src/ 的函式本體與原版相同，只寫入這個欄位，判斷要不要填背景與填入的值都用第 7 個參數的低 byte（組語版以 AL，0x4EA70-0x4EA7C；可攜 C 版以 `(uint8)bg_color`）。
- **常數**：本單位沒有立即數候選，不新增 enum。

## 型別、長度、邊界與依據

- struct 大小 17 byte：最後一個欄位 +13 是 dword（0x4EA39 的 `MOV [0x627B0],EAX`），結束於 0x627B4；0x627B4 是下一個全域 `data_fd2_graphics_rle_blit_cur_width`。前一個物件 `data_fd2_battle_spell_learning_table` 結束於 0x627A3。`ASSERT_SIZE(glyph_blit_state, 17)` 與 7 個 `ASSERT_OFFSET` 的值取自下列 asm 的存取位址減 0x627A3，也與 Ghidra 現有 struct 的版面（`get_struct_layout`：0、2、3、4、5、9、13，大小 17）相同。
- `pitch`（+0，word）：`MOV [0x627A3],AX`（0x4E9F1、0x4EA49）、`MOV BX,word ptr [0x627A3]`（0x4EA0D）、`MOV BP,word ptr [0x627A3]`（0x4EA69）。兩處讀取都先把 32 位元暫存器清 0（0x4EA0B、0x4EA67），是零擴展，`uint16`。
- `fill_color`（+2，byte）：`MOV [0x627A5],AL`（0x4EA52）、`MOV DL,byte ptr [0x627A5]`（0x4EAB4）。只原樣寫到像素，沒有號性問題，`uint8`。
- `bg_color`（+3，byte）：`MOV [0x627A6],AL`（0x4EA62），沒有讀取。`uint8`。
- `outline_color`（+4，byte）：`MOV [0x627A7],AL`（0x4EA5A）、`MOV DH,byte ptr [0x627A7]`（0x4EABA）。`uint8`。
- `dst_buf`（+5，dword）：`MOV [0x627A8],EAX`（0x4EA41）、`MOV EDI,dword ptr [0x627A8]`（0x4EA7F、0x4EAAB）。
- `font_data`（+9，dword）：`MOV [0x627AC],EAX`（0x4EA31）、`MOV ESI,dword ptr [0x627AC]`（0x4EAA3）。
- `glyph_idx`（+13，dword）：`MOV [0x627B0],EAX`（0x4EA39）、`MOV EAX,[0x627B0]`（0x4EA96）。
- +0 的 4 筆存取（0x4E9F1、0x4EA0D、0x4EA49、0x4EA69）是直接指向全域起點的位址，屬於封閉事實，沒有逐筆歸類紀錄；其餘 12 筆存取就是本單位的 12 筆候選，全部認領（「個別決定」）。

## 後續事項

- 單位的 followups.tsv 沒有任何一則。
- 別的單位交來的事項（以單位名稱 `glyph_blit_state`、位址 0x627A3 與本單位 12 筆候選的 key 搜尋已提交設計紀錄的「交出的事項」，只有下面一項）：
  - 來源 `rebuild_info/records/data/object3_00060000.md`「給 `glyph_blit_state`：本單位退回的 12 筆欄位紀錄（0x4EA31～0x4EABA）；+0 的 word（列距）不只字形繪製在用」：確認並處理。12 筆逐筆讀過 asm 後全部認領（「個別決定」）。+0 確實由兩組函式共用：fd2_blit_sprite_with_stride_setup 在 0x4E9F1 以 `MOV [0x627A3],AX` 寫入第 3 個堆疊參數的低 16 位元，fd2_blit_sprite_with_stride_loop 在 0x4EA0B-0x4EA0D 清 EBX 後以 BX 讀回，0x4EA23 每列結束加到 EDI；字形繪製在 0x4EA49 寫入、0x4EA69 讀回。欄位名 `pitch` 與 struct、欄位的註解都涵蓋這兩組函式（「裁決」的「+0 的名稱」與「套用」第 1 項）。

## 重大翻案

無

## 交出的事項

- 給編排者（知識庫與工具）：欄位改名要反映到 `program_info/dialog.md` 第 107～108 行列出的 7 個舊欄位名（`wPitch / bFill_color / bBg_color / bOutline_color / pDst_buf / pFont_data / nGlyph_idx`），以及 `tools/src_refine/data/src_info.json` 中 fd2_blit_sprite_with_stride_setup、fd2_blit_sprite_with_stride_loop、fd2_blit_glyph_1bpp_with_outline 三筆描述裡的舊欄位名。同一段 `program_info/dialog.md` 說這個結構「供後續只更新單一欄位的呼叫端沿用」，asm 的事實是只有 +0 被另一組函式（0x4E9F1 寫、0x4EA0D 讀）使用，其餘 6 個欄位只有字形繪製自己讀寫（0x4EA31-0x4EABA）。套用者的提交範圍不含這兩個檔案。
- 給 Ghidra plate 對齊（`tools/ghidra_align/`）：fd2_blit_sprite_with_stride_setup（0x4E9E4）、fd2_blit_sprite_with_stride_loop（0x4E9FF）、fd2_blit_glyph_1bpp_with_outline（0x4EA2A）三個函式的 plate 是與 src/ 標頭不同的舊文字，裡面還寫著 `wPitch` 等 7 個舊欄位名；本單位只改 src/ 標頭中的欄位名，plate 等對齊時整份換成 src/ 標頭。
- 給逐函式改寫 fd2_blit_glyph_1bpp_with_outline 的人（`phase1_followups.tsv` 第 93 則已記錄，這裡補上與 struct 有關的部分）：src/ 的本體以 `data_fd2_graphics_glyph_blit_state.bg_color` 判斷要不要填背景並取填入值，原版在 0x4EA70-0x4EA7C 直接用暫存器 AL（第 7 個參數的低 byte），+3（0x627A6）寫入後沒有任何讀取。行為相同，改寫時照 asm 改；本單位不動函式本體的運算。

## 套用

src/ 的修改只有欄位改名、`glyph_idx` 的型別、註解，以及隨型別去掉的兩個轉型；不改任何運算。FD2.EXE 預期不變，以 `apply.py gate` 判定。`tests/` 沒有使用這個 struct 的欄位，不必改。

1. `src/include/gfx.h`：`glyph_blit_state` 的註解、定義與斷言整段替換。替換前：

```c
/* glyph_blit_state @ 0x627A3 -- shared scratch render-state for the 1bpp glyph
 * blitter (fd2_blit_glyph_1bpp_with_outline) and the stride-blit pair
 * (fd2_blit_sprite_with_stride_setup / _loop). Inside the packed region, so it
 * is 17B alignment-1, byte-identical to the Ghidra struct layout. */
typedef struct {
    uint16 wPitch;          /* +0  destination row stride (bytes) */
    uint8  bFill_color;     /* +2  glyph body palette index */
    uint8  bBg_color;       /* +3  background fill palette index (0 = skip) */
    uint8  bOutline_color;  /* +4  drop-shadow palette index */
    uint8 *pDst_buf;        /* +5  destination base linear address */
    uint8 *pFont_data;      /* +9  1bpp font sheet base */
    int32  nGlyph_idx;      /* +13 glyph index into the font sheet */
} glyph_blit_state;

ASSERT_OFFSET(glyph_blit_state, wPitch,         0);
ASSERT_OFFSET(glyph_blit_state, bFill_color,    2);
ASSERT_OFFSET(glyph_blit_state, bBg_color,      3);
ASSERT_OFFSET(glyph_blit_state, bOutline_color, 4);
ASSERT_OFFSET(glyph_blit_state, pDst_buf,       5);
ASSERT_OFFSET(glyph_blit_state, pFont_data,     9);
ASSERT_OFFSET(glyph_blit_state, nGlyph_idx,     13);
ASSERT_SIZE(glyph_blit_state, 17);
```

   替換後：

```c
/* glyph_blit_state @ 0x627A3 -- memory operands of the hand-written blitters.
 * fd2_blit_glyph_1bpp_with_outline stores its seven arguments here on entry
 * and reads six of them back (every field but bg_color).
 * fd2_blit_sprite_with_stride_setup stores only pitch, which
 * fd2_blit_sprite_with_stride_loop reads back as its row stride. Nothing else
 * touches the struct. */
typedef struct {
    uint16 pitch;          /* +0  bytes between the starts of two destination rows; shared by the glyph blitter and the stride-blit pair */
    uint8  fill_color;     /* +2  palette index of the glyph body */
    uint8  bg_color;       /* +3  palette index of the background fill (0 = no fill); stored only, the original tests the register copy and never reads it back */
    uint8  outline_color;  /* +4  palette index of the drop shadow */
    uint8 *dst_buf;        /* +5  top-left pixel of the 16x16 destination cell */
    uint8 *font_data;      /* +9  1bpp font sheet base (0x20 bytes per glyph) */
    uint32 glyph_idx;      /* +13 glyph index into the font sheet (10 = blank, draws nothing) */
} glyph_blit_state;

ASSERT_OFFSET(glyph_blit_state, pitch,         0);
ASSERT_OFFSET(glyph_blit_state, fill_color,    2);
ASSERT_OFFSET(glyph_blit_state, bg_color,      3);
ASSERT_OFFSET(glyph_blit_state, outline_color, 4);
ASSERT_OFFSET(glyph_blit_state, dst_buf,       5);
ASSERT_OFFSET(glyph_blit_state, font_data,     9);
ASSERT_OFFSET(glyph_blit_state, glyph_idx,     13);
ASSERT_SIZE(glyph_blit_state, 17);
```

   `extern glyph_blit_state data_fd2_graphics_glyph_blit_state;` 那一行不動。
2. `src/gfx/blitspr.c` fd2_blit_sprite_with_stride_loop：
   - 標頭註解：` *   stride     = data_fd2_graphics_glyph_blit_state.wPitch   // 0x627A3` 改成 ` *   stride     = data_fd2_graphics_glyph_blit_state.pitch    // 0x627A3`；` * into the wPitch global; they are exposed here as explicit parameters to` 改成 ` * into the pitch field; they are exposed here as explicit parameters to`。
   - 本體：`stride = data_fd2_graphics_glyph_blit_state.wPitch;` 改成 `stride = data_fd2_graphics_glyph_blit_state.pitch;`。
3. `src/gfx/blitspr.c` fd2_blit_glyph_1bpp_with_outline：
   - 標頭註解：` * reuses just wPitch as its stride).` 改成 ` * reuses just pitch as its stride).`。
   - 本體的 7 行寫入，替換前：

```c
    data_fd2_graphics_glyph_blit_state.pFont_data = (uint8 *)font_data;
    data_fd2_graphics_glyph_blit_state.nGlyph_idx = (int)glyph_idx;
    data_fd2_graphics_glyph_blit_state.pDst_buf = (uint8 *)dst_buf;
    data_fd2_graphics_glyph_blit_state.wPitch = (uint16)pitch;
    data_fd2_graphics_glyph_blit_state.bFill_color = (uint8)fill_color;
    data_fd2_graphics_glyph_blit_state.bOutline_color = (uint8)outline_color;
    data_fd2_graphics_glyph_blit_state.bBg_color = (uint8)bg_color;

    pitch_val = data_fd2_graphics_glyph_blit_state.wPitch;

    if (data_fd2_graphics_glyph_blit_state.bBg_color != 0) {
        bg_dword = (uint32)data_fd2_graphics_glyph_blit_state.bBg_color
                   * 0x01010101;
        dst_row = (uint32)data_fd2_graphics_glyph_blit_state.pDst_buf;
```

     替換後：

```c
    data_fd2_graphics_glyph_blit_state.font_data = (uint8 *)font_data;
    data_fd2_graphics_glyph_blit_state.glyph_idx = glyph_idx;
    data_fd2_graphics_glyph_blit_state.dst_buf = (uint8 *)dst_buf;
    data_fd2_graphics_glyph_blit_state.pitch = (uint16)pitch;
    data_fd2_graphics_glyph_blit_state.fill_color = (uint8)fill_color;
    data_fd2_graphics_glyph_blit_state.outline_color = (uint8)outline_color;
    data_fd2_graphics_glyph_blit_state.bg_color = (uint8)bg_color;

    pitch_val = data_fd2_graphics_glyph_blit_state.pitch;

    if (data_fd2_graphics_glyph_blit_state.bg_color != 0) {
        bg_dword = (uint32)data_fd2_graphics_glyph_blit_state.bg_color
                   * 0x01010101;
        dst_row = (uint32)data_fd2_graphics_glyph_blit_state.dst_buf;
```

   - 本體後半，替換前：

```c
    fill_byte = data_fd2_graphics_glyph_blit_state.bFill_color;
    outline_byte = data_fd2_graphics_glyph_blit_state.bOutline_color;

    if (data_fd2_graphics_glyph_blit_state.nGlyph_idx != 10) {
        glyph_row = (uint32)data_fd2_graphics_glyph_blit_state.pFont_data
                    + (uint32)data_fd2_graphics_glyph_blit_state.nGlyph_idx
                      * 0x20;
        dst_row = (uint32)data_fd2_graphics_glyph_blit_state.pDst_buf;
```

     替換後：

```c
    fill_byte = data_fd2_graphics_glyph_blit_state.fill_color;
    outline_byte = data_fd2_graphics_glyph_blit_state.outline_color;

    if (data_fd2_graphics_glyph_blit_state.glyph_idx != 10) {
        glyph_row = (uint32)data_fd2_graphics_glyph_blit_state.font_data
                    + data_fd2_graphics_glyph_blit_state.glyph_idx
                      * 0x20;
        dst_row = (uint32)data_fd2_graphics_glyph_blit_state.dst_buf;
```

4. `src/gfx/blitspr.c` fd2_blit_sprite_with_stride_setup：
   - 標頭註解的 5 行：` *   data_fd2_graphics_glyph_blit_state.wPitch = (uint16)stride` 改成 ` *   data_fd2_graphics_glyph_blit_state.pitch = (uint16)stride`；` * lets the inner loop be entered directly when the wPitch field is already` 改成 ` * lets the inner loop be entered directly when the pitch field is already`；` * caller needs a stride different from whatever was last left in wPitch.` 改成 ` * caller needs a stride different from whatever was last left in pitch.`；` * Only the low 16 bits of stride are stored (the wPitch field is a word);` 改成 ` * Only the low 16 bits of stride are stored (the pitch field is a word);`；` *   stride     -- bytes to advance dst per row (stored as wPitch word)` 改成 ` *   stride     -- bytes to advance dst per row (stored as the pitch word)`。
   - 本體：`data_fd2_graphics_glyph_blit_state.wPitch = (uint16)stride;` 改成 `data_fd2_graphics_glyph_blit_state.pitch = (uint16)stride;`。
5. 改完後 `src/` 與 `tests/` 的 `.c`、`.h` 中不應再有 `wPitch`、`bFill_color`、`bBg_color`、`bOutline_color`、`pDst_buf`、`pFont_data`、`nGlyph_idx` 任何一個（改前共 27 處在 `src/gfx/blitspr.c`、14 處在 `src/include/gfx.h`，上面各項已全部涵蓋）。
6. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改寫法。

Ghidra：struct `glyph_blit_state`（現在在根 category，欄位名 `wPitch`、`bFill_color`、`bBg_color`、`bOutline_color`、`pDst_buf`、`pFont_data`、`nGlyph_idx`，+13 的型別是 `int`）由 `ghidra_apply.py` 依 header 移到 `/fd2/gfx` 並就地改成新的欄位名，+13 改成 `uint`；大小與各欄位的位移不變，所以以值使用它的全域 0x627A3 不受影響。全域的型別與標籤已由 `object3_00060000` 的「全域型別」表套用，本單位不重列。

### 手動

- 0x627A3 的 PRE 註解（資料項目 `data_fd2_graphics_glyph_blit_state` 上方的註解，現在的內容列著 7 個舊欄位名與已不存在的函式名 `fd2_blit_glyph_2bpp_with_outline`）整段換成下面的文字（以設定 PRE 註解的 MCP 呼叫寫入，例如 `set_decompiler_comment` 或 `batch_set_comments` 的 pre 註解；寫入後以 `get_comment` 或快照確認）：

```
data_fd2_graphics_glyph_blit_state -- memory operands of the hand-written blitters (glyph_blit_state, 17 B).
  +0  pitch          (u16)   bytes between the starts of two destination rows
  +2  fill_color     (u8)    palette index of the glyph body
  +3  bg_color       (u8)    palette index of the background fill (0 = no fill); stored only, never read back
  +4  outline_color  (u8)    palette index of the drop shadow
  +5  dst_buf        (byte*) top-left pixel of the 16x16 destination cell
  +9  font_data      (byte*) 1bpp font sheet base (0x20 bytes per glyph)
  +13 glyph_idx      (uint)  glyph index into the font sheet (10 = blank, draws nothing)
fd2_blit_glyph_1bpp_with_outline stores its seven arguments here on entry (0x4EA31-0x4EA62) and reads six of them back.
fd2_blit_sprite_with_stride_setup stores only pitch (0x4E9F1); fd2_blit_sprite_with_stride_loop reads it back (0x4EA0D).
Initial value: zeroed (.object3 image).
```

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0004ea31:W | glyph_blit_state.font_data | 第 1 個參數整個 dword 寫入 0x627AC（+9） |
| M:0004ea39:W | glyph_blit_state.glyph_idx | 第 2 個參數整個 dword 寫入 0x627B0（+13） |
| M:0004ea41:W | glyph_blit_state.dst_buf | 第 3 個參數整個 dword 寫入 0x627A8（+5） |
| M:0004ea52:W | glyph_blit_state.fill_color | 第 5 個參數的低 byte 寫入 0x627A5（+2） |
| M:0004ea5a:W | glyph_blit_state.outline_color | 第 6 個參數的低 byte 寫入 0x627A7（+4） |
| M:0004ea62:W | glyph_blit_state.bg_color | 第 7 個參數的低 byte 寫入 0x627A6（+3）；之後沒有任何讀取 |
| M:0004ea7f:R | glyph_blit_state.dst_buf | 讀到 EDI，背景填色第 0 列的起點 |
| M:0004ea96:R | glyph_blit_state.glyph_idx | 讀回後與 10 比較，不相等時左移 5 位當字模表內的位移 |
| M:0004eaa3:R | glyph_blit_state.font_data | 讀到 ESI，加上字形位移後以 LODSW 逐列讀出 |
| M:0004eaab:R | glyph_blit_state.dst_buf | 讀到 EDI，畫字形第 0 列的起點 |
| M:0004eab4:R | glyph_blit_state.fill_color | 讀到 DL，寫到每個點亮的像素 |
| M:0004eaba:R | glyph_blit_state.outline_color | 讀到 DH，寫到每個點亮像素的左下方與正下方 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0004ea31:W | glyph_blit_state.font_data | 第 1 個參數整個 dword 寫入 0x627AC（+9） |
| M:0004ea39:W | glyph_blit_state.glyph_idx | 第 2 個參數整個 dword 寫入 0x627B0（+13） |
| M:0004ea41:W | glyph_blit_state.dst_buf | 第 3 個參數整個 dword 寫入 0x627A8（+5） |
| M:0004ea52:W | glyph_blit_state.fill_color | 第 5 個參數的低 byte 寫入 0x627A5（+2） |
| M:0004ea5a:W | glyph_blit_state.outline_color | 第 6 個參數的低 byte 寫入 0x627A7（+4） |
| M:0004ea62:W | glyph_blit_state.bg_color | 第 7 個參數的低 byte 寫入 0x627A6（+3）；之後沒有任何讀取 |
| M:0004ea7f:R | glyph_blit_state.dst_buf | 讀到 EDI，背景填色第 0 列的起點 |
| M:0004ea96:R | glyph_blit_state.glyph_idx | 讀回後與 10 比較，不相等時左移 5 位當字模表內的位移 |
| M:0004eaa3:R | glyph_blit_state.font_data | 讀到 ESI，加上字形位移後以 LODSW 逐列讀出 |
| M:0004eaab:R | glyph_blit_state.dst_buf | 讀到 EDI，畫字形第 0 列的起點 |
| M:0004eab4:R | glyph_blit_state.fill_color | 讀到 DL，寫到每個點亮的像素 |
| M:0004eaba:R | glyph_blit_state.outline_color | 讀到 DH，寫到每個點亮像素的左下方與正下方 |
