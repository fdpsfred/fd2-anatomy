# params_gfx_palette
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 src/gfx/palette.c 中三個函式的參數常數，共 42 筆必要候選：`fd2_set_vga_palette_range`（0x11D40）的三個參數、`fd2_interpolate_palette_range_toward_color`（0x286BD）的第 2 個參數，以及 `fd2_fill_palette_blink_pattern_6byte`（0x33FC1）內的迴圈上限。

callee 的參數意義由 asm 確定：

- `fd2_set_vga_palette_range`：第 1 個參數（入口 +4，0x11D55 讀進 EBX）是第一個要寫的索引；第 2 個參數（入口 +8，0x11D4D 讀進 EDI）是最後一個要寫的索引，包含在內（0x11D6A `CMP EBX,EDI`、0x11D6C `JG` 離開，0x11D69 `INC EBX`）；第 3 個參數（入口 +0xC，0x11D51 讀進 ESI）是從每個分量減去的亮度量，結果小於 0 時寫 0（0x11D91-0x11D97、0x11DB9-0x11DBF、0x11DE1-0x11DEB）。
- `fd2_interpolate_palette_range_toward_color`：第 1 個參數（入口 +4，0x286CF 讀進 EBX）是起點；第 2 個參數（入口 +8）是上限，不包含在內（0x28775 `CMP EBX,dword ptr [ESP+0x18]`、0x28779 `JL`）。

設計（全部沿用已有定義，只新增一個常數）：

| 組 | 值 | 筆數 | 寫法 | 理由 |
| --- | --- | --- | --- | --- |
| `fd2_set_vga_palette_range` 第 2 個參數 | 0xFF | 29 | `VGA_DAC_LAST_INDEX` | 29 處全部是 `PUSH 0xff` 緊接第 1 個參數（27 處 `PUSH 0x0` 或值為 0 的 EBP，2 處 `PUSH 0x10`），以包含的上界寫到色盤最後一個索引。`param_fd2_set_vga_palette_range_with_add` 已在 `enum vga_dac` 新增 `VGA_DAC_LAST_INDEX` 並交給本單位沿用 |
| `fd2_interpolate_palette_range_toward_color` 第 2 個參數 | 0xFF | 5 | `VGA_DAC_LAST_INDEX` | 5 處都是 `PUSH 0xff` 接 `PUSH 0x0`（0x1FC74、0x1FD5D、0x2840C、0x284E8、0x28531）。值是色盤最後一個索引，與上面同一個寫法的呼叫並列；但這個 callee 的上限不包含，所以索引 0xFF 本身不被改寫（0x28775-0x28779）。寫成 `VGA_DAC_LAST_INDEX` 正好表達「到最後一個索引為止、不含它」，不改變行為 |
| `fd2_set_vga_palette_range` 第 3 個參數 | 0x40 | 4 | `VGA_DAC_LEVEL_COUNT` | 減去分量的級數後每個分量都截成 0，整個色盤變黑；`rest_gfx_palette` 交出的事項指定這個寫法，常數註解也寫明這個用法 |
| `fd2_set_vga_palette_range` 第 3 個參數 | 0xFF | 1 | 保留字面 0xff | 0x2CCE9：同樣讓色盤全黑的減量，但數值只是「任何不小於 0x3F 的值」中取的 byte 最大值，沒有分量或索引的意義；與 `param_fd2_set_vga_palette_range_with_add` 對加亮量 0xFF 的處理一致，保留字面 |
| `fd2_set_vga_palette_range` 第 1 個參數 | 0x10 | 2 | `PHASE_BANNER_FADE_FIRST_INDEX`（新增） | 回合旗幟滑入（0x1F2C5）與滑出（0x1F3A7）每格以 `PUSH EDI`（亮度減量：滑入 0x1F25D 從 0 起每格加 1 到 0xF，逐漸變暗；滑出 0x1F33C 從 0x10 起每格減 1 到 0，回到原色）、`PUSH 0xff`、`PUSH 0x10` 呼叫，只調暗索引 0x10～0xFF，索引 0～0xF 始終維持原色。兩處同值同義，全部程式中只有這兩處的範圍不從 0 開始，具名後讀者看得出這是刻意保留前 16 色的界線 |
| `fd2_fill_palette_blink_pattern_6byte` 迴圈上限 | 6 | 1 | 保留字面 6 | 0x34006 `CMP EAX,0x6`／0x34009 `JL`：寫入 6 個 byte 的迴圈次數。函式沒有任何呼叫者（入口 0x33FC1 沒有引用），輸出緩衝區的長度無從由別處的宣告印證；`rest_gfx_palette` 對同一條算式的 0xF8、8、2 也都保留字面，函式名已寫出 6，保留字面 |

`PHASE_BANNER_FADE_FIRST_INDEX` 放在 `src/include/anim.h`：使用它的兩個函式定義在 `src/anim/anicombt.c`，值描述的是回合旗幟動畫的調暗範圍，不是 VGA DAC 本身的性質，所以不加進 `gfx.h` 的 `enum vga_dac`。為什麼前 16 色要保留，asm 中沒有直接說明；推論是旗幟與角落精靈（0x51）用到這些索引的顏色，讓旗幟在背景變暗時保持亮度，此點沒有核對精靈像素，只寫在本紀錄，不寫進 header 註解。

兩個 slide 函式的迴圈次數 0x10（0x1F2EE `CMP EDI,0x10`）與滑出的亮度起點 0x10 是另一種意義（亮度步數），不在本單位候選中，不受這個常數影響。

## 型別、長度、邊界與依據

- 不新增型別。三個 callee 的參數在 src/ 都是 `uint32`，callee 以 32 位元讀出（0x11D4D、0x11D51、0x11D55、0x286CB、0x286CF、0x28775）；呼叫端是 32 位元立即數 PUSH，把字面值換成 enum 常數只是寫法改變，產生的指令相同。
- 這些常數都只當函式引數，不參與 src/ 中的比較，不需要 `(int)` 轉型。callee 內的比較（0x11D6A、0x28775）兩邊都是暫存器或堆疊槽，與呼叫端常數的號性無關。
- `PHASE_BANNER_FADE_FIRST_INDEX` 是單一成員的 enum，值 0x10；邊界：被調暗的範圍是 0x10～`VGA_DAC_LAST_INDEX`（包含）。
- 0x34006 的 6：迴圈計數 DL 從 0（0x33FF4）起、每圈 `INC DL`（0x34001），`MOVZX EAX,DL` 後與 6 有號比較（0x34003-0x34009），寫入第 0～5 byte。

## 後續事項

followups.tsv 沒有後續事項。其他單位交給本單位的事項：

1. `rest_gfx_palette`「## 交出的事項」給 params_gfx_palette 一項：亮度減量 0x40（0x23590、0x2D267、0x1F917、0x1F9EC）寫 `VGA_DAC_LEVEL_COUNT`，最後一個索引 0xFF 若具名就加進 `enum vga_dac`。結論：四處 0x40 都是緊接 `PUSH 0xff`、第 1 個參數 0 的第 3 個參數（0x23590-0x23599、0x2D267-0x2D270、0x1F917-0x1F91F、0x1F9EC-0x1F9F4），照辦；0xFF 沿用已在 `enum vga_dac` 的 `VGA_DAC_LAST_INDEX`。
2. `param_fd2_set_vga_palette_range_with_add`「## 交出的事項」給 params_gfx_palette 一項：`fd2_set_vga_palette_range` 第 2 個參數的 0xFF 沿用 `VGA_DAC_LAST_INDEX`，並請以本函式自己的 asm 核對上界語意。結論：0x11D6A `CMP EBX,EDI`／0x11D6C `JG` 證實第 2 個參數是包含的最後一個索引，照辦；`fd2_interpolate_palette_range_toward_color` 的上限不包含（0x28775-0x28779），寫法同樣沿用，理由見「## 設計」。

## 重大翻案

無。

## 交出的事項

無。

## 套用

1. `src/include/anim.h`：檔中還沒有這一段就插在 `/* ---- globals ---- */` 一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

   ```c
   /* First palette entry fd2_animate_phase_banner_slide_in and
    * fd2_animate_phase_banner_slide_out dim: entries 0..0xF keep their base
    * colour while the turn banner fades, PHASE_BANNER_FADE_FIRST_INDEX..
    * VGA_DAC_LAST_INDEX are darkened. */
   enum phase_banner_fade {
       PHASE_BANNER_FADE_FIRST_INDEX = 0x10
   };
   ```

2. `src/anim/anicombt.c`：`fd2_animate_phase_banner_slide_in` 與 `fd2_animate_phase_banner_slide_out` 各有一行 `fd2_set_vga_palette_range(0x10, 0xff, fade_iter);`，兩行都改成 `fd2_set_vga_palette_range(PHASE_BANNER_FADE_FIRST_INDEX, VGA_DAC_LAST_INDEX, fade_iter);`。

3. 以下各處呼叫 `fd2_set_vga_palette_range` 的第 2 個引數 `0xFF` 或 `0xff` 改成 `VGA_DAC_LAST_INDEX`，第 1、3 個引數除非另外註明都不動（以函式名定位；同一函式有多處時全部都改）：
   - `src/anim/aniend.c` `fd2_title_attract_and_main_menu`：`fd2_set_vga_palette_range(0, 0xFF, 0x40);` 兩處改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);`；`fd2_set_vga_palette_range(0, 0xFF, 0);` 四處改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);`。
   - `src/anim/aniend.c` `fd2_play_game_ending_cinematic`：`fd2_set_vga_palette_range(0, 0xFF, brightness_sub);` 與 `fd2_set_vga_palette_range(0, 0xFF, 0);`。
   - `src/anim/aniend.c` `fd2_play_final_chapter_30_ending`：`fd2_set_vga_palette_range(0, 0xFF, brightness);`。
   - `src/field/chend1.c` `fd2_chapter_08_end`：`fd2_set_vga_palette_range(0, 0xff, 0x40);` 改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);`。
   - `src/field/chend2.c` `fd2_chapter_24_end`：`fd2_set_vga_palette_range(0, 0xFF, brightness_sub);`。
   - `src/field/chtrans.c` `fd2_cutscene_event_trigger`：跨兩行的 `fd2_set_vga_palette_range(0, 0xFF,` 那一行的 `0xFF`。
   - `src/field/chtrans.c` `fd2_chapter_transition_menu`：`fd2_set_vga_palette_range(0, 0xff, 0);` 改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0);`；`fd2_set_vga_palette_range(0, 0xff, 0xff);` 改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, 0xff);`（第 3 個引數 0xff 保留字面）。
   - `src/field/chtrans.c` `fd2_chapter_transition_with_intro`：`fd2_set_vga_palette_range(0, 0xff, (uint32)(iVar2 * 4));` 的 `0xff`；`fd2_set_vga_palette_range(0, 0xff, 0x40);` 改成 `fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT);`。
   - `src/anim/anicine.c` `fd2_play_char_intro_slide_in_anim`：兩處 `fd2_set_vga_palette_range(0, 0xFF, (uint32)frame * 6);`。
   - `src/anim/anispell.c` `fd2_play_class_promotion_cinematic`：`fd2_set_vga_palette_range(0, 0xff, zoom_iter * 6);` 與 `fd2_set_vga_palette_range(0, 0xff, 0);`。
   - `src/ui_menu/chintro.c` `fd2_run_chapter_intro_menu_main`、`fd2_run_chapter_intro_menu_typeB`、`fd2_run_chapter_intro_menu_typeC`：各一處 `fd2_set_vga_palette_range(0, 0xff, (uint32)(iVar5 << 2));`。
   - `src/life/main.c` `fd2_main_menu_dispatcher`：`fd2_set_vga_palette_range(0, 0xFF, 0);`。
   - `src/rsrc/rsrc.c` `fd2_load_and_fade_in_cinematic_image`：程式碼中的 `fd2_set_vga_palette_range(0, 0xff, 0);`（函式標頭註解第 2 步的同一段文字不動）。
   - `src/gfx/palette.c` `fd2_play_palette_fade_in` 與 `fd2_play_palette_fade_to_black`：程式碼中各一處 `fd2_set_vga_palette_range(0, 0xFF, (uint32)subtract);`（I:0001f504:0 在 Ghidra 屬於 `fd2_load_and_fade_in_cinematic_image` 內的共用淡出迴圈，src/ 的對應處是 `fd2_play_palette_fade_to_black` 這一行）。函式標頭註解與 `fd2_play_palette_fade_to_black` 的 `subtract < 0x40` 不動。

4. 以下各處呼叫 `fd2_interpolate_palette_range_toward_color` 的第 2 個引數 `0xFF` 或 `0xff` 改成 `VGA_DAC_LAST_INDEX`，其他引數不動：
   - `src/anim/aniend.c` `fd2_title_attract_and_main_menu`：`fd2_interpolate_palette_range_toward_color(0, 0xFF, (uint32)uVar5, 0x3F, 0, 0);` 與 `fd2_interpolate_palette_range_toward_color(0, 0xFF, (uint32)uVar5, 0x38, 0x3C, 0x3F);`。
   - `src/spell/spellcin.c` `fd2_execute_summon_spell_cast`：三處 `fd2_interpolate_palette_range_toward_color(0, 0xff,`。

5. `src/gfx/palette.c` `fd2_fill_palette_blink_pattern_6byte` 的 `i < 6` 不動。

6. 關卡：只改寫法，FD2.EXE 應 identical。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_set_vga_palette_range#1 | 0xff | 29 | VGA_DAC_LAST_INDEX | 00011d4d, 00011d6a, 00011d6c, 000138e0, 0001f2c0, 0001f3a2, 0001f504, 0001f538, 0001f861, 0001f919, 0001f99e, 0001f9ee, 0001fbf5, 0001fc2b, 0001fcff, 00023592, 00024cc2, 00025f97, 000291fd, 000292d9, 0002a449, 0002a534, 0002c0c6, 0002c2bd, 0002c4b8, 0002cc1a, 0002ccee, 0002d24e, 0002d269, 0002e66e, 0002ff6c, 000309e2 | 包含的最後一個色盤索引 |
| param:fd2_interpolate_palette_range_toward_color#1 | 0xff | 5 | VGA_DAC_LAST_INDEX | 0001fc74, 0001fd5d, 0002840c, 000284e8, 00028531, 00028775, 00028779 | 上限不包含，索引 0xFF 本身不被改寫 |
| param:fd2_set_vga_palette_range#2 | 0x40 | 4 | VGA_DAC_LEVEL_COUNT | 00011d91-00011d97, 0001f917, 0001f9ec, 00023590, 0002d267 | 減去後每個分量都是 0，色盤全黑 |
| param:fd2_set_vga_palette_range#0 | 0x10 | 2 | PHASE_BANNER_FADE_FIRST_INDEX | 00011d55, 0001f2bf-0001f2c7, 0001f3a1-0001f3a9 | 回合旗幟動畫只調暗索引 0x10 起的色盤 |
| param:fd2_fill_palette_blink_pattern_6byte#0 | 0x6 | 1 | 6 | 00033ff4, 00034001-00034009 | 迴圈次數，函式沒有呼叫者，保留字面 |
| param:fd2_set_vga_palette_range#2 | 0xff | 1 | 0xff | 00011d91-00011d97, 0002cce9 | 讓色盤全黑的任意大減量，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000138e0:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f2c0:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f2c5:0 | PHASE_BANNER_FADE_FIRST_INDEX | 回合旗幟動畫只調暗索引 0x10 起的色盤 |
| I:0001f3a2:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f3a7:0 | PHASE_BANNER_FADE_FIRST_INDEX | 回合旗幟動畫只調暗索引 0x10 起的色盤 |
| I:0001f504:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f538:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f861:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f917:0 | VGA_DAC_LEVEL_COUNT | 減去後每個分量都是 0，色盤全黑 |
| I:0001f919:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f99e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001f9ec:0 | VGA_DAC_LEVEL_COUNT | 減去後每個分量都是 0，色盤全黑 |
| I:0001f9ee:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001fbf5:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001fc2b:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001fc74:0 | VGA_DAC_LAST_INDEX | 上限不包含，索引 0xFF 本身不被改寫 |
| I:0001fcff:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0001fd5d:0 | VGA_DAC_LAST_INDEX | 上限不包含，索引 0xFF 本身不被改寫 |
| I:00023590:0 | VGA_DAC_LEVEL_COUNT | 減去後每個分量都是 0，色盤全黑 |
| I:00023592:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:00024cc2:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:00025f97:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002840c:0 | VGA_DAC_LAST_INDEX | 上限不包含，索引 0xFF 本身不被改寫 |
| I:000284e8:0 | VGA_DAC_LAST_INDEX | 上限不包含，索引 0xFF 本身不被改寫 |
| I:00028531:0 | VGA_DAC_LAST_INDEX | 上限不包含，索引 0xFF 本身不被改寫 |
| I:000291fd:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:000292d9:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002a449:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002a534:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002c0c6:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002c2bd:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002c4b8:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002cc1a:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002cce9:0 | 0xff | 讓色盤全黑的任意大減量，保留字面 |
| I:0002ccee:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002d24e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002d267:0 | VGA_DAC_LEVEL_COUNT | 減去後每個分量都是 0，色盤全黑 |
| I:0002d269:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002e66e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:0002ff6c:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:000309e2:0 | VGA_DAC_LAST_INDEX | 包含的最後一個色盤索引 |
| I:00034006:1 | 6 | 迴圈次數，函式沒有呼叫者，保留字面 |
