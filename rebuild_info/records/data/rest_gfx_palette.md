# rest_gfx_palette
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/gfx/palette.c` 各函式中沒有其他單位列為候選的 17 筆紀錄：VGA DAC 色盤的硬體數值、色盤內插的刻度、色盤循環動畫的色盤區段、兩個動畫的 tick 門檻、閃爍圖樣函式的算式常數，以及三筆 BIOS tick 的讀取。本單位沒有全域（`palette.c` 定義的四個全域分別屬於 `object3_00060000` 與 `object2_00053a81`），也沒有 Ghidra 項目。設計在 `src/include/gfx.h` 新增兩個 enum、擴充一個既有的 enum：

**`enum vga_dac`（新增）：VGA DAC 色盤的硬體數值。** 256 個色盤項目、每個 R／G／B 分量 6 bit，是 VGA 硬體的規格，全遊戲所有調色盤函式共用。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| VGA_DAC_ENTRY_COUNT | 0x100 | 色盤項目數：fd2_set_full_vga_palette_to_color 的索引 EBX 從 0 起（0x203D7），每圈 INC（0x20413），0x20414 `CMP EBX,0x100`／0x2041A JL（有號），索引 0～0xFF 共 256 項全部寫入 |
| VGA_DAC_COMPONENT_MAX | 0x3F | 6 bit 分量的最大值：fd2_set_vga_palette_range_with_add 把「基底分量 + 亮度量」截到這個值，R 在 0x11E45 `CMP EAX,0x3F`／0x11E48 JLE／0x11E4A `MOV EAX,0x3F`，G 在 0x11E71／0x11E74／0x11E76，B 在 0x11E9D／0x11EA0／0x11EA6 |
| VGA_DAC_LEVEL_COUNT | 0x40 | 6 bit 分量的級數（最大值加 1）：當亮度量使用時，減去它會讓每個分量都截到 0（全黑）。fd2_play_palette_fade_in 以它當亮度減量的起點（0x1F530 `MOV EBX,0x40`），0x1F537 推入成為 fd2_set_vga_palette_range 的第 3 個參數，0x1F551 DEC、0x1F552-0x1F554 `TEST`／JGE 遞減到 0（含），由全黑到原色 |

**`enum palette_blend`（新增）：fd2_interpolate_palette_range_toward_color 混合程度的刻度。**

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| PALETTE_BLEND_FULL | 0x28 | 混合程度的滿刻度：0x286D3 `MOV EBP,0x28`，三個分量都算「(基底分量 − 目標分量) × 混合程度 ÷ 0x28 + 目標分量」（R：0x28702 SUB、0x28704 IMUL、0x28709 `SAR EDX,0x1F`、0x2870C `IDIV EBP`、0x2870E ADD；G：0x2872D-0x28739；B：0x28758-0x28764）。混合程度等於 0x28 時寫出基底調色盤、等於 0 時寫出目標色，所以它是呼叫者與本函式共用的刻度（呼叫者以 0x28 當混合程度的起點或終點，見「交出的事項」） |

**`enum palette_cycle`（既有，`object3_00060000` 定義了 `PALETTE_CYCLE_FRAME_COUNT`）：加入色盤循環動畫佔用的色盤區段。**

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| PALETTE_CYCLE_FIRST_INDEX | 0xE0 | 循環色盤區段的第一個色盤索引：0x4E00E `MOV AH,0xE0`，每圈 0x4E014 `MOV AL,AH`、0x4E016 OUT 到 DAC 寫入索引埠，0x4E01F `INC AH` |
| PALETTE_CYCLE_ENTRY_COUNT | 16 | 區段的色盤項目數，也是每個畫格寫入的 RGB 組數：0x4E009 `MOV ECX,0x10`，0x4E021 LOOP 回到 0x4E010，每圈寫一個索引與三個分量（0x4E019-0x4E01E 三組 LODSB／OUT），共寫索引 0xE0～0xEF |

`PALETTE_CYCLE_ENTRY_COUNT` 與 `PALETTE_CYCLE_FRAME_COUNT` 的值都是 16，但意義不同（前者是每格寫入的色盤項目數，後者是畫格數；RGB 表 93 byte =（16 − 1）× 3 + 16 × 3 中兩者各出現一次），分成兩個名稱。

**保留字面值的五筆。**

- 兩個 tick 門檻：fd2_update_palette_cycle_anim 的 2（0x4DFDA `CMP AX,2`／0x4DFDE JC，16 bit 無號差值小於 2 就不前進）與 fd2_tick_chapter_palette_animation 的 4（0x12995 `CMP EAX,4`／0x12998 JG，有號差值大於 4 才前進）。兩者都只在各自函式的一個比較中出現，運算式本身（tick 差值與一個 tick 數比較）已經說明意義，取名不會更好讀，保留字面值。
- fd2_fill_palette_blink_pattern_6byte 的遮罩 0xF8（0x33FDB `AND CH,0xF8`）、除數 8（0x33FDE 存進堆疊槽、0x33FEA `IDIV dword ptr [ESP]`）與位移 2（0x33FF2 `MOV CL,2`）：三個數是同一條算式「base = 索引 & 0xF8；餘數 = 索引 % 8；餘數大於 3 時多加 2」的係數，函式標頭已寫出整條算式；這個函式沒有任何呼叫者（Ghidra 中沒有任何指向入口 0x33FC1 的引用），這幾個數所描述的色盤配置無從由其他程式碼印證，取名只能重述數字，保留字面值。
**退回的四筆。**

- fd2_update_palette_cycle_anim 的 VGA DAC 寫入索引埠 0x3C8（0x4E010 `MOV DX,0x3C8`，0x4E016 OUT，0x4E017 `INC DX` 成為資料埠 0x3C9）：埠位址的詞彙屬於 `param_outp`（outp 的第 1 個參數，全遊戲 50 多處），這一筆在 src/ 可攜 C 版的寫法正是 `outp(VGA_DAC_WRITE_INDEX_PORT, palette_idx)` 的第 1 個引數（組語版照原版寫 `mov dx,3c8h`），由該單位統一決定寫法。
- fd2_tick_chapter_palette_animation 三次讀 BIOS tick 計數的 word（0x1298C、0x1299F、0x129CA 都是 `MOVSX EAX,word ptr [EAX]`，EAX 剛載入 0x46C）：存取的對象是 BIOS 資料區的計時器 tick 計數，屬於 `base_bios_tick`（該單位已有這三處載入位址 0x46C 的立即數 I:00012987:1、I:0001299a:1、I:000129c5:1）。src/ 現在的寫法是 `BIOS_TICK_WORD`。

**同一個敘述中的另外三筆由本單位一併認領。** fd2_set_vga_palette_range_with_add 截斷後寫出的值 0x3F（0x11E4A、0x11E76、0x11EA6 的 `MOV EAX,0x3F`）是 `param_outp` 的候選（它之後成為 outp 的第 2 個引數），但它與本單位的三筆比較（0x11E45、0x11E71、0x11E9D）在 src/ 是同一個敘述 `if (component > VGA_DAC_COMPONENT_MAX) component = VGA_DAC_COMPONENT_MAX;` 的兩個數，意義就是同一個分量最大值，所以寫在「個別決定」由本單位認領成 `VGA_DAC_COMPONENT_MAX`，並請 `param_outp` 退回（見「交出的事項」）。

## 型別、長度、邊界與依據

- 本設計中用在有號運算的三處，另一個運算元都是有號數；與有號數比大小或相除的 enum 常數加不加轉型指令都相同（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」的「其他用法」）：
  - 0x20414／0x2041A 是有號 JL，`idx` 是 `int32`：`idx < VGA_DAC_ENTRY_COUNT`。
  - 0x11E45／0x11E48、0x11E71／0x11E74、0x11E9D／0x11EA0 是有號 JLE，`component` 是 `int`：`component > VGA_DAC_COMPONENT_MAX`。
  - 0x2870C、0x28737、0x28762 是有號 IDIV（前面是 `SAR EDX,0x1F` 符號擴展），被除數是 int32：`/ (int32)PALETTE_BLEND_FULL`。
- fd2_update_palette_cycle_anim 的迴圈不做大小比較：原版是手寫組語的 `MOV ECX,0x10`（0x4E009）加 LOOP（0x4E021），組語版照寫；可攜 C 版照 LOOP 寫成 `uint32 entries_left = PALETTE_CYCLE_ENTRY_COUNT` 的 do-while，每圈減 1 到 0 為止，常數只用在指定，不需要轉型。
- 不需要轉型的三處是指定：`component = VGA_DAC_COMPONENT_MAX`（`int`）、`subtract = VGA_DAC_LEVEL_COUNT`（`int`，0x1F530 是 32 位元的 `MOV EBX,0x40`）、`palette_idx = PALETTE_CYCLE_FIRST_INDEX`（`uint8`，0x4E00E 是 8 位元的 `MOV AH,0xE0`）。
- 邊界：色盤索引 0～0xFF（0x20414 的上限 0x100 不含）；分量 0～0x3F；循環區段 0xE0～0xEF（0xE0 + 16 − 1）；混合程度的刻度 0～0x28，函式本身不檢查混合程度的範圍（0x28704 直接相乘）。
- 沒有任何儲存位置以這三個 enum 取值（亮度量與混合程度是數量，不是值的集合），所以不加 `/* enum */` 註解；Ghidra 端由腳本把 `vga_dac`、`palette_blend` 建立在 `/fd2/gfx`，`palette_cycle` 已在 `/fd2/gfx`、跟著 header 增加成員。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 是空的）。已 commit 的其他設計紀錄的「交出的事項」中指名本單位的有一項：

- `object3_00060000`（「給 `rest_gfx_palette`」，位址 0x4E009、0x4E00E）：成立，兩筆都由本單位認領。I:0004e009:1 是每個畫格寫入的色盤項目數（0x4E009 `MOV ECX,0x10`、0x4E021 LOOP），寫成 `PALETTE_CYCLE_ENTRY_COUNT`；I:0004e00e:1 是起始色盤索引（0x4E00E `MOV AH,0xE0`），寫成 `PALETTE_CYCLE_FIRST_INDEX`；兩個常數加進該單位定義的 `enum palette_cycle`，畫格數沿用它的 `PALETTE_CYCLE_FRAME_COUNT`。依據：0004e009, 0004e00e, 0004e021

## 重大翻案

- `src/gfx/palette.c` 說章節環境色盤動畫「每 4 個 BIOS tick 前進一格」不對：程式是在 tick 差值「大於 4」時才前進（至少隔 5 個 tick），另外差值是負數時（計時器歸零或回繞）也會前進。依據：0001298f-00012998, 000129a2-000129aa

## 交出的事項

下列各項中其他單位的 key，除了註明讀過 asm 的以外，都是依第 1 階段的說明列出，本單位沒有讀那些位置的 asm；寫法由各該單位讀 asm 後決定，這裡只是請它們沿用本單位定義的名稱。

- 給 `param_outp`：（1）本單位退回 I:0004e010:1（0x4E010，fd2_update_palette_cycle_anim 的 `MOV DX,0x3C8`）；原版是手寫組語，src/ 寫成 `outp(0x3C8, palette_idx)`，同一個迴圈的三個 `outp(0x3C9, ...)` 在原版沒有各自的立即數（0x4E017 `INC DX`），該單位決定埠位址的寫法後，`src/gfx/palette.c` 這四個引數一起改。（2）該單位的候選 I:00011e4a:1、I:00011e76:1、I:00011ea6:1（0x11E4A、0x11E76、0x11EA6，本單位讀過 asm）已由本單位認領成 `VGA_DAC_COMPONENT_MAX`，請退回給 `rest_gfx_palette`。（3）其餘當成 outp 第 2 個引數的分量最大值 0x3F（例如 0x29944、0x29953、0x29962）請寫 `VGA_DAC_COMPONENT_MAX`。
- 給 `base_bios_tick`：本單位退回 M:0001298c:R、M:0001299f:R、M:000129ca:R（0x1298C、0x1299F、0x129CA，fd2_tick_chapter_palette_animation 讀 0x46C 的 word 並有號擴展）；src/ 現在寫成 `(int)(int16)BIOS_TICK_WORD`。
- 給 `param_fd2_set_vga_palette_range_with_add`：亮度增量 0x3F（0x1EEFB、0x1EF31、0x2440C、0x2BDD6）請寫 `VGA_DAC_COMPONENT_MAX`，0x40（0x1FD2C）請寫 `VGA_DAC_LEVEL_COUNT`。
- 給 `params_gfx_palette`：fd2_set_vga_palette_range 第 3 個參數的亮度減量 0x40（0x23590、0x2D267、0x1F917、0x1F9EC）請寫 `VGA_DAC_LEVEL_COUNT`。色盤最後一個索引 0xFF（fd2_set_vga_palette_range 與 fd2_set_vga_palette_range_with_add 的第 2 個參數）若要具名，請加進本單位的 `enum vga_dac`（值等於 `VGA_DAC_ENTRY_COUNT - 1`）。
- 給 `rest_rsrc_rsrc`：I:0001f51e:1（0x1F51E，fd2_play_palette_fade_to_black 跳入的共用淡出迴圈的上界 0x40）請寫 `VGA_DAC_LEVEL_COUNT`；它在 src/ 的位置是 `src/gfx/palette.c` fd2_play_palette_fade_to_black 的 `subtract < 0x40`（`int` 的比較，要不要 `(int)` 轉型依該處跳躍的號性）。
- 給 `rest_anim_aniend`：fd2_title_attract_and_main_menu 中混合程度的起點與終點 I:0001fc66:1（0x1FC66）、I:0001fd77:1（0x1FD77）請寫 `PALETTE_BLEND_FULL`；fd2_play_game_ending_cinematic 的亮度量起點 0x3F（0x2BE11、0x2BED2）請寫 `VGA_DAC_COMPONENT_MAX`。
- 給 `rest_spell_spellcin`：fd2_execute_summon_spell_cast 中混合程度的上限 I:00028404:1（0x28404）、I:0002854b:1（0x2854B）請寫 `PALETTE_BLEND_FULL`；fd2_cast_screen_wide_spell_with_fade 的加亮階數 I:00024745:1（0x24745）請寫 `VGA_DAC_LEVEL_COUNT`。
- 給 `rest_anim_aniui`（I:00035e84:1、I:0002f5c4:1，0x35E84、0x2F5C4）、`rest_battle_btl_ai`（I:000151b7:1，0x151B7）、`rest_field_chend2`（I:00024a39:1、I:000256fe:1，0x24A39、0x256FE）、`object2_00053a81`（I:000138c1:1，0x138C1）：這些亮度量的階數或上限 0x40 請寫 `VGA_DAC_LEVEL_COUNT`。
- 給 `param_malloc`（I:0002045b:0，0x2045B）與 `rest_anim_anidec`（I:00036b14:1，0x36B14）：調色盤緩衝區的 byte 數 0x300 是 256 項 × 3 byte，可以寫成 `VGA_DAC_ENTRY_COUNT * 3`。
- 給 `object2_00053a81`（0x53C0B `data_fd2_graphics_chapter_ambient_palette_anim_idx`、0x53C0F 的 tick latch）：`src/gfx/palette.c` 中 `data_fd2_graphics_chapter_ambient_palette_anim_idx` 定義前的註解寫「every 4 BIOS ticks」，實際是 tick 差值大於 4 或為負時才前進（0x12995-0x12998、0x129A8-0x129AA）；該單位改這個全域的註解時一併改正。
- 給逐函式改寫：（1）fd2_tick_chapter_palette_animation 的函式標頭「Slow cycle: every 4 BIOS ticks」同上，改寫該函式時改成「tick 差值大於 4 或為負」（0x12995-0x12998、0x129A8-0x129AA）；本單位不動函式標頭。（2）`src/gfx/palette.c` 各函式標頭中提到 0x3F、0x40、0x28、0xE0 的說明，改寫時可改用本單位的常數名。

## 套用

src/ 的修改只有新增 enum 與把字面值換成常數名（加轉型），不改任何運算；FD2.EXE 預期逐 byte 不變，以關卡判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。

1. `src/include/gfx.h`：
   - 把

```c
/* Palette-cycle animation of fd2_update_palette_cycle_anim: the frame index
 * data_fd2_animation_palette_cycle_frame_idx wraps to 0 at this count. */
enum palette_cycle {
    PALETTE_CYCLE_FRAME_COUNT = 16
};
```

     改成

```c
/* VGA DAC palette: 256 entries, each with 6-bit R, G and B components. */
enum vga_dac {
    VGA_DAC_ENTRY_COUNT   = 0x100, /* palette entries (indices 0..0xFF) */
    VGA_DAC_COMPONENT_MAX = 0x3F,  /* largest value of a 6-bit component */
    VGA_DAC_LEVEL_COUNT   = 0x40   /* levels of a component; as a brightness amount it clamps every component (to 0 when subtracted) */
};

/* Blend scale of fd2_interpolate_palette_range_toward_color: a blend of
 * PALETTE_BLEND_FULL writes the base palette, a blend of 0 the target colour. */
enum palette_blend {
    PALETTE_BLEND_FULL = 0x28
};

/* Palette-cycle animation of fd2_update_palette_cycle_anim: the frame index
 * data_fd2_animation_palette_cycle_frame_idx wraps to 0 at
 * PALETTE_CYCLE_FRAME_COUNT; every frame rewrites the PALETTE_CYCLE_ENTRY_COUNT
 * palette entries that start at PALETTE_CYCLE_FIRST_INDEX. */
enum palette_cycle {
    PALETTE_CYCLE_FRAME_COUNT = 16,
    PALETTE_CYCLE_FIRST_INDEX = 0xE0, /* first palette index of the cycled range (0xE0..0xEF) */
    PALETTE_CYCLE_ENTRY_COUNT = 16    /* palette entries written per frame */
};
```

2. `src/gfx/palette.c`（只改下列程式碼行，函式標頭與其他註解不動）：
   - fd2_set_full_vga_palette_to_color：`for (idx = 0; (int)idx < 0x100; idx++) {` 改成 `for (idx = 0; (int)idx < (int)VGA_DAC_ENTRY_COUNT; idx++) {`。
   - fd2_set_vga_palette_range_with_add：三處 `if (val > 0x3F) val = 0x3F;` 都改成 `if (val > (int)VGA_DAC_COMPONENT_MAX) val = VGA_DAC_COMPONENT_MAX;`。
   - fd2_update_palette_cycle_anim：`palette_idx = 0xE0;` 改成 `palette_idx = PALETTE_CYCLE_FIRST_INDEX;`；`for (i = 0; i < 16; i++) {` 改成 `for (i = 0; i < (int)PALETTE_CYCLE_ENTRY_COUNT; i++) {`。同函式的 `< 2`、`outp(0x3C8, ...)`、`outp(0x3C9, ...)` 不動。
   - fd2_interpolate_palette_range_toward_color：三處 `* (int)blend / 0x28 + tgt);` 都改成 `* (int)blend / (int)PALETTE_BLEND_FULL + tgt);`。
   - fd2_play_palette_fade_in：`for (subtract = 0x40; subtract >= 0; subtract--) {` 改成 `for (subtract = VGA_DAC_LEVEL_COUNT; subtract >= 0; subtract--) {`。
   - fd2_tick_chapter_palette_animation（`delta > 4`）、fd2_fill_palette_blink_pattern_6byte（`% 8`、`bump = 2`、`& 0xF8`）、fd2_play_palette_fade_to_black（`subtract < 0x40`，屬於 `rest_rsrc_rsrc` 的 key）都不動。
3. tests/ 與其他 .c 沒有要改的地方（新增的常數只用在上列各行；沒有改名）。

### 手動

- 無（新增的 enum 由腳本依 header 建立，沒有全域、標籤、參數或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0x3f | 3 | VGA_DAC_COMPONENT_MAX | 00011e45, 00011e71, 00011e9d | 加亮後分量的上限，有號比較，src/ 寫成 (int)VGA_DAC_COMPONENT_MAX |
| expr:INT_MULT | 0x28 | 1 | PALETTE_BLEND_FULL | 000286d3, 0002870c, 00028737, 00028762 | 混合程度的滿刻度（有號除數），src/ 寫成 (int)PALETTE_BLEND_FULL |
| expr:INT_SUB | 0x2 | 1 | 2 | 0004dfd3-0004dfde | 色盤循環動畫的 tick 門檻，只在這一個比較出現，保留字面 |
| expr:INT_SUB | 0x4 | 1 | 4 | 0001298f-00012998 | 環境色盤動畫的 tick 門檻（差值大於 4 才前進），只在這一個比較出現，保留字面 |
| local:fd2_fill_palette_blink_pattern_6byte:bVar3 | 0x2 | 1 | 2 | 00033fed-00033ff2, 00033ffa | 閃爍圖樣算式的位移，函式沒有呼叫者，保留字面 |
| local:fd2_play_palette_fade_in:uVar1 | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 0001f530, 0001f537-0001f53f, 0001f551-0001f554 | 淡入的亮度減量起點：減去後每個分量都是 0 |
| local:fd2_set_full_vga_palette_to_color:idx | 0x100 | 1 | VGA_DAC_ENTRY_COUNT | 000203d7, 00020413-0002041a | 色盤項目數，有號比較，src/ 寫成 (int)VGA_DAC_ENTRY_COUNT |
| local:fd2_update_palette_cycle_anim:color_iter | 0x10 | 1 | PALETTE_CYCLE_ENTRY_COUNT | 0004e009, 0004e021 | 每個畫格寫入的色盤項目數；與畫格數 PALETTE_CYCLE_FRAME_COUNT 同值不同義 |
| local:fd2_update_palette_cycle_anim:palette_idx | 0xe0 | 1 | PALETTE_CYCLE_FIRST_INDEX | 0004e00e, 0004e014-0004e016, 0004e01f | 循環色盤區段的第一個索引 |
| stack:fd2_fill_palette_blink_pattern_6byte | 0x8 | 1 | 8 | 00033fde-00033fea | 閃爍圖樣算式的除數，函式沒有呼叫者，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00033fdb:1 | 0xF8 | 閃爍圖樣算式的遮罩（AND CH,0xF8），與除數 8 同一條算式，保留字面 |
| I:0004e010:1 | - | → param_outp VGA DAC 寫入索引埠 0x3C8，src/ 是 outp 的第 1 個引數，埠位址的寫法由該單位統一決定 |
| M:0001298c:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| M:0001299f:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| M:000129ca:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| I:00011e4a:1 | VGA_DAC_COMPONENT_MAX | R 分量截斷後寫出的值（MOV EAX,0x3F），與 0x11E45 的比較是同一個敘述；param_outp 的候選，由本單位認領 |
| I:00011e76:1 | VGA_DAC_COMPONENT_MAX | G 分量截斷後寫出的值，與 0x11E71 的比較是同一個敘述；param_outp 的候選，由本單位認領 |
| I:00011ea6:1 | VGA_DAC_COMPONENT_MAX | B 分量截斷後寫出的值，與 0x11E9D 的比較是同一個敘述；param_outp 的候選，由本單位認領 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011e45:1 | VGA_DAC_COMPONENT_MAX | 加亮後分量的上限，有號比較，src/ 寫成 (int)VGA_DAC_COMPONENT_MAX |
| I:00011e4a:1 | VGA_DAC_COMPONENT_MAX | R 分量截斷後寫出的值（MOV EAX,0x3F），與 0x11E45 的比較是同一個敘述；param_outp 的候選，由本單位認領 |
| I:00011e71:1 | VGA_DAC_COMPONENT_MAX | 加亮後分量的上限，有號比較，src/ 寫成 (int)VGA_DAC_COMPONENT_MAX |
| I:00011e76:1 | VGA_DAC_COMPONENT_MAX | G 分量截斷後寫出的值，與 0x11E71 的比較是同一個敘述；param_outp 的候選，由本單位認領 |
| I:00011e9d:1 | VGA_DAC_COMPONENT_MAX | 加亮後分量的上限，有號比較，src/ 寫成 (int)VGA_DAC_COMPONENT_MAX |
| I:00011ea6:1 | VGA_DAC_COMPONENT_MAX | B 分量截斷後寫出的值，與 0x11E9D 的比較是同一個敘述；param_outp 的候選，由本單位認領 |
| M:0001298c:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| I:00012995:1 | 4 | 環境色盤動畫的 tick 門檻（差值大於 4 才前進），只在這一個比較出現，保留字面 |
| M:0001299f:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| M:000129ca:R | - | → base_bios_tick 讀 BIOS 資料區 0x46C 的 tick 計數 word，存取的對象屬於該單位 |
| I:0001f530:1 | VGA_DAC_LEVEL_COUNT | 淡入的亮度減量起點：減去後每個分量都是 0 |
| I:00020414:1 | VGA_DAC_ENTRY_COUNT | 色盤項目數，有號比較，src/ 寫成 (int)VGA_DAC_ENTRY_COUNT |
| I:000286d3:1 | PALETTE_BLEND_FULL | 混合程度的滿刻度（有號除數），src/ 寫成 (int)PALETTE_BLEND_FULL |
| I:00033fdb:1 | 0xF8 | 閃爍圖樣算式的遮罩（AND CH,0xF8），與除數 8 同一條算式，保留字面 |
| I:00033fde:1 | 8 | 閃爍圖樣算式的除數，函式沒有呼叫者，保留字面 |
| I:00033ff2:1 | 2 | 閃爍圖樣算式的位移，函式沒有呼叫者，保留字面 |
| I:0004dfda:1 | 2 | 色盤循環動畫的 tick 門檻，只在這一個比較出現，保留字面 |
| I:0004e009:1 | PALETTE_CYCLE_ENTRY_COUNT | 每個畫格寫入的色盤項目數；與畫格數 PALETTE_CYCLE_FRAME_COUNT 同值不同義 |
| I:0004e00e:1 | PALETTE_CYCLE_FIRST_INDEX | 循環色盤區段的第一個索引 |
| I:0004e010:1 | - | → param_outp VGA DAC 寫入索引埠 0x3C8，src/ 是 outp 的第 1 個引數，埠位址的寫法由該單位統一決定 |
