# param_outp
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`outp` 是 Watcom C 執行期函式庫的埠輸出函式（0x37795：0x37798 `MOV EDX,[EBP+8]` 取第 1 個參數當埠位址，0x3779B `MOV AL,[EBP+0xC]` 取第 2 個參數的低 8 bit，0x3779E `OUT DX,AL`）。遊戲只用它寫 VGA DAC 的兩個埠：先寫寫入索引埠 0x3C8 選定色盤項目，接著寫資料埠 0x3C9 三次，DAC 依序收下該項目的 R、G、B 分量。本單位的候選是傳給 outp 的常數，分成三類：

1. **第 1 個參數：埠位址**。新增 `enum vga_dac_port`（`src/include/gfx.h`，緊接在 `enum vga_dac` 之後；Ghidra 型別在 `/fd2/gfx`）：
   - `VGA_DAC_WRITE_INDEX_PORT` = 0x3C8：DAC 寫入索引埠，寫入的 byte 是接下來要改的色盤項目。
   - `VGA_DAC_DATA_PORT` = 0x3C9：DAC 資料埠，每寫入一個項目要連寫三次（R、G、B）。
   埠位址與色盤本身的值域（`enum vga_dac` 的項目數、分量上限）是不同種類的值，所以另開一個 enum，不併進 `enum vga_dac`。手寫組語的 fd2_update_palette_cycle_anim（0x4E010 `MOV DX,0x3C8`、0x4E016 `OUT DX,AL`、0x4E017 `INC DX` 成為 0x3C9）也是同一組埠：src/ 的可攜 C 版以 `outp(VGA_DAC_WRITE_INDEX_PORT, palette_idx)` 與三個 `outp(VGA_DAC_DATA_PORT, ...)` 表達（rest_gfx_palette 交給本單位的事項）；組語版照原版寫 `mov dx,3c8h` 與 `inc dx`，內嵌組語不能引用 enum 常數。
2. **第 2 個參數：色盤索引 0**（8 筆，寫 0x3C8 時的值）。fd2_execute_combat_hit_cinematic、fd2_play_figani_animation_loop、fd2_play_spell_palette_flash_with_sfx 的閃光都只改色盤第 0 項，然後把它寫回 RGB(0,0,0)。這個 0 就是色盤項目的編號，與 `for (idx = 0; ...)` 的起點同類；asm 中沒有別的程式把第 0 項當成有專名的角色來處理，取名只會重述「第 0 項」，所以保留字面 `0`。
3. **第 2 個參數：分量最大值 0x3F**（3 筆，fd2_execute_combat_hit_cinematic 暴擊閃光把第 0 項寫成全白 RGB(0x3F,0x3F,0x3F)）：沿用已有的 `VGA_DAC_COMPONENT_MAX`（rest_gfx_palette 已定義並交代本單位沿用）。

同一處的其他 outp 引數（毒擊閃光的 R=1、G=0x20 與各次寫回 0 的分量）不是本單位的候選，不改。

## 型別、長度、邊界與依據

- 兩個埠常數只當 outp 的第 1 個引數傳遞，以 `PUSH imm32` 推入（例如 0x298AA `PUSH 0x3c8`、0x298B9 `PUSH 0x3c9`），沒有任何比較；outp 的兩個參數在 Watcom 9.5a 的 H/CONIO.H 第 29 行都宣告成 `unsigned`（`extern unsigned outp(unsigned __port, unsigned __value);`）；enum 常數當引數推入的立即數與字面相同，原版每處都是 `PUSH imm32` 後 `CALL 0x37795`（0x37798 以 `MOV EDX,[EBP+8]` 讀取埠號），所以產生的程式碼不變。
- 0x3C8 之後一定接三次 0x3C9：0x298AA／0x298B9／0x298C8／0x298D7、0x298F0／0x298FF／0x2990E／0x2991D、0x29937／0x29946／0x29955／0x29964、0x2997D／0x2998C／0x2999B／0x299AA（fd2_execute_combat_hit_cinematic）；0x2B848／0x2B85D／0x2B872／0x2B887、0x2B8A0／0x2B8AF／0x2B8BE／0x2B8CD（fd2_play_figani_animation_loop）；0x1D6F3／0x1D708／0x1D71D／0x1D732、0x1D74B／0x1D75A／0x1D769／0x1D778（fd2_play_spell_palette_flash_with_sfx）；0x203DC／0x203EA／0x203F8／0x20406（fd2_set_full_vga_palette_to_color）；0x286DE／0x28711／0x2873C／0x28767（fd2_interpolate_palette_range_toward_color）；0x11D73／0x11D9A／0x11DC2／0x11D5C（fd2_set_vga_palette_range，B 分量那一次在 0x11D5B-0x11D61，由 0x11DE5 的 JGE 與 0x11DED 的 JMP 跳入）；0x11E25／0x11E50／0x11E7C／0x11E0E（fd2_set_vga_palette_range_with_add，B 分量由 0x11EA0 的 JLE 與 0x11EAB 的 JMP 跳入）。
- 色盤索引 0：0x298A8、0x298EE、0x29935、0x2997B、0x2B846、0x2B89E、0x1D6F1、0x1D749 的 `PUSH 0x0`，都緊接在推入 0x3C8 之前，是 outp 的第 2 個參數。
- 分量最大值：0x29944、0x29953、0x29962 的 `PUSH 0x3f`，緊接在推入 0x3C9 之前；與 `VGA_DAC_COMPONENT_MAX`（6 bit 分量的最大值）同義。

## 後續事項

本單位的 followups.tsv 沒有事項。其他單位交給本單位的事項：

1. rest_gfx_palette「交出的事項」（1）I:0004e010:1（0x4E010 `MOV DX,0x3C8`）：讀過 0x4E010-0x4E021，迴圈每次重設 DX=0x3C8、0x4E016 OUT 寫入索引，0x4E017 `INC DX` 後 0x4E01A、0x4E01C、0x4E01E 三次 OUT 寫資料埠。認領為 `VGA_DAC_WRITE_INDEX_PORT`，`src/gfx/palette.c` fd2_update_palette_cycle_anim 的四個 outp 埠引數一起改（見「套用」）。
2. rest_gfx_palette「交出的事項」（2）I:00011e4a:1、I:00011e76:1、I:00011ea6:1（0x11E4A、0x11E76、0x11EA6 `MOV EAX,0x3f`）：已不在本單位的候選中（本單位的 records.tsv 沒有這三筆），由 rest_gfx_palette 認領為 `VGA_DAC_COMPONENT_MAX`，本單位不寫。
3. rest_gfx_palette「交出的事項」（3）其餘當成 outp 第 2 個引數的 0x3F（0x29944、0x29953、0x29962）：照辦，寫 `VGA_DAC_COMPONENT_MAX`。

## 重大翻案

無

## 交出的事項

無

## 套用

1. `src/include/gfx.h`：在 HEAD 的一行 `/* Blend scale of fd2_interpolate_palette_range_toward_color: a blend of` 之前插入下面一段（後面空一行）；檔中已有這一段就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* VGA DAC I/O ports, the port argument of outp. Writing an index to
 * VGA_DAC_WRITE_INDEX_PORT selects a palette entry; the next three writes to
 * VGA_DAC_DATA_PORT set its R, G and B components in that order. */
enum vga_dac_port {
    VGA_DAC_WRITE_INDEX_PORT = 0x3C8, /* palette entry to write next */
    VGA_DAC_DATA_PORT        = 0x3C9  /* R, G, B of the selected entry, one write each */
};
```

2. `src/gfx/palette.c`：每個 `outp(0x3C8,` 改成 `outp(VGA_DAC_WRITE_INDEX_PORT,`，每個 `outp(0x3C9,` 改成 `outp(VGA_DAC_DATA_PORT,`。涉及的行（HEAD 行號）：fd2_set_vga_palette_range 第 87、92、97、102 行；fd2_set_full_vga_palette_to_color 第 119～122 行；fd2_set_vga_palette_range_with_add 第 149、154、159、164 行；fd2_update_palette_cycle_anim 第 200～203 行；fd2_interpolate_palette_range_toward_color 第 319、325、330、335 行。引數的第 2 個值不動。
3. `src/anim/anicine.c`：
   - 第 974、979、985、990、1179、1187 行的 `outp(0x3C8, 0);` 改成 `outp(VGA_DAC_WRITE_INDEX_PORT, 0);`。
   - 第 975～977、980～982、991～993、1180、1182、1184、1188～1190 行的 `outp(0x3C9,` 改成 `outp(VGA_DAC_DATA_PORT,`，第 2 個引數不動。
   - 第 986～988 行的 `outp(0x3C9, 0x3F);` 改成 `outp(VGA_DAC_DATA_PORT, VGA_DAC_COMPONENT_MAX);`。
4. `src/spell/spellsel.c` fd2_play_spell_palette_flash_with_sfx：第 522、530 行的 `outp(0x3C8, 0);` 改成 `outp(VGA_DAC_WRITE_INDEX_PORT, 0);`；第 523、525、527、531～533 行的 `outp(0x3C9,` 改成 `outp(VGA_DAC_DATA_PORT,`，第 2 個引數不動。
5. 註解中描述硬體埠的 `0x3C8`／`0x3C9`（`src/anim/anicine.c` 第 730 行、`src/anim/aniui.c` 第 523、811 行、`src/spell/spellsel.c` 第 503、505 行、`src/table/anitab.c` 第 51～56、465 行）不改；`tests/play/capture.c` 是測試工具讀色盤（0x3C7／0x3C9 的 inp），不屬於遊戲程式，不改。
6. 這些改動只把字面換成同值的 enum 常數，FD2.EXE 應不變；關卡依 `rebuild_info/verification.md` 確認 identical。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:outp#0 | 0x3c9 | 36 | VGA_DAC_DATA_PORT | 00037798-0003779e, 000298b9, 00011d5c, 00011e0e, 000203ea, 00028711, 0002b85d, 0001d708 | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| param:outp#0 | 0x3c8 | 12 | VGA_DAC_WRITE_INDEX_PORT | 00037798-0003779e, 000298aa, 00011d73, 00011e25, 000203dc, 000286de, 0002b848, 0001d6f3 | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| param:outp#1 | 0x0 | 8 | 0 | 000298a8, 000298ee, 00029935, 0002997b, 0002b846, 0002b89e, 0001d6f1, 0001d749 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| param:outp#1 | 0x3f | 3 | VGA_DAC_COMPONENT_MAX | 00029944, 00029953, 00029962 | 暴擊閃光把第 0 項寫成全白，6 bit 分量的最大值 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004e010:1 | VGA_DAC_WRITE_INDEX_PORT | fd2_update_palette_cycle_anim 手寫組語的 MOV DX,0x3C8（0x4E016 OUT 寫索引，0x4E017 INC DX 成為資料埠）；rest_gfx_palette 退回本單位 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011d5c:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00011d73:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:00011d9a:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00011dc2:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00011e0e:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00011e25:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:00011e50:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00011e7c:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d6f1:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:0001d6f3:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:0001d708:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d71d:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d732:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d749:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:0001d74b:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:0001d75a:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d769:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0001d778:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000203dc:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:000203ea:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000203f8:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00020406:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000286de:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:00028711:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002873c:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00028767:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000298a8:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:000298aa:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:000298b9:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000298c8:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000298d7:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000298ee:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:000298f0:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:000298ff:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002990e:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002991d:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00029935:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:00029937:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:00029944:0 | VGA_DAC_COMPONENT_MAX | 暴擊閃光把第 0 項寫成全白，6 bit 分量的最大值 |
| I:00029946:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00029953:0 | VGA_DAC_COMPONENT_MAX | 暴擊閃光把第 0 項寫成全白，6 bit 分量的最大值 |
| I:00029955:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:00029962:0 | VGA_DAC_COMPONENT_MAX | 暴擊閃光把第 0 項寫成全白，6 bit 分量的最大值 |
| I:00029964:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002997b:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:0002997d:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:0002998c:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002999b:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:000299aa:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b846:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:0002b848:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:0002b85d:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b872:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b887:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b89e:0 | 0 | 寫到 0x3C8 的色盤項目編號 0；閃光只改第 0 項，保留字面 |
| I:0002b8a0:0 | VGA_DAC_WRITE_INDEX_PORT | DAC 寫入索引埠，選定接下來要寫的色盤項目 |
| I:0002b8af:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b8be:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0002b8cd:0 | VGA_DAC_DATA_PORT | DAC 資料埠，寫入索引後連寫三次 R、G、B；36 筆的說明只差在第幾個分量 |
| I:0004e010:1 | VGA_DAC_WRITE_INDEX_PORT | fd2_update_palette_cycle_anim 手寫組語的 MOV DX,0x3C8（0x4E016 OUT 寫索引，0x4E017 INC DX 成為資料埠）；rest_gfx_palette 退回本單位 |
