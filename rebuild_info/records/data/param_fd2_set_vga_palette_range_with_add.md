# param_fd2_set_vga_palette_range_with_add
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_set_vga_palette_range_with_add`（0x11DF2）把基底調色盤 `data_fd2_vga_palette_data_ptr` 的一段索引加亮後寫進 VGA DAC。三個參數的意義由 asm 確定：

- 第 1 個參數（入口 +4，0x11E07 讀進 EBX）是第一個要寫的索引；第 2 個參數（入口 +8，0x11DFF 讀進 EDI）是最後一個要寫的索引，包含在內：0x11E1C `CMP EBX,EDI`、0x11E1E `JG` 離開，0x11E1B `INC EBX` 後回到比較。
- 第 3 個參數（入口 +0xC，0x11E03 讀進 ESI）是加到每個分量的亮度量：0x11E43、0x11E6F、0x11E9B `ADD EAX,ESI`，0x11E45／0x11E71／0x11E9D 與 0x3F 有號比較，大於時寫 0x3F（`VGA_DAC_COMPONENT_MAX`，由 `rest_gfx_palette` 定義）。

本單位的 41 筆候選都是常數引數，全部由 `src/include/gfx.h` 的 `enum vga_dac` 表達：

| 組 | 值 | 筆數 | 寫法 | 理由 |
| --- | --- | --- | --- | --- |
| 第 2 個參數 | 0xFF | 34 | `VGA_DAC_LAST_INDEX`（新增） | 34 個呼叫處全部是 `PUSH 0x0`（第 1 個參數）與 `PUSH 0xff`（第 2 個參數），合起來寫整個 256 色色盤；0xFF 是色盤的最後一個索引，等於 `VGA_DAC_ENTRY_COUNT - 1` |
| 第 3 個參數 | 0x3F | 4 | `VGA_DAC_COMPONENT_MAX` | 加上分量最大值後，任何基底分量（0～0x3F）都至少是 0x3F，全部被截成 0x3F：整個色盤成為白色 |
| 第 3 個參數 | 0x40 | 1 | `VGA_DAC_LEVEL_COUNT` | 該常數的註解已寫明「當亮度量使用時讓每個分量都截到極值」；`rest_gfx_palette` 交出的事項指定這個寫法 |
| 第 3 個參數 | 0xFF | 2 | 保留字面 0xFF | 同樣是使色盤全白的亮度量，但數值本身沒有分量或索引的意義，只是「任何不小於 0x3F 的值」中取的 byte 最大值；寫成 `VGA_DAC_LAST_INDEX` 會誤導成索引，另取一個名稱只能重述「很大的數」，所以保留字面 |

`VGA_DAC_LAST_INDEX` 加在 `enum vga_dac`（`rest_gfx_palette` 定義的 DAC 常數 enum）中，不另開 enum：它與 `VGA_DAC_ENTRY_COUNT` 描述的是同一個色盤的索引範圍。`rest_gfx_palette` 的交出事項也指定「若要具名，請加進 `enum vga_dac`」。具名的理由：同一個 0xFF 也是 `fd2_set_vga_palette_range` 的第 2 個參數（交給 `params_gfx_palette` 沿用），在許多呼叫處以「0 到最後一個索引」表示整個色盤，字面 0xFF 在這些呼叫中與第 3 個參數的 0xFF 亮度量（0x33835、0x35857）同形，具名後才分得開。

第 1 個參數的 0 與第 3 個參數的 0（恢復原色）不在本單位的候選中（第 1 階段歸成單純數值），維持字面。

## 型別、長度、邊界與依據

- 參數型別不變：三個參數在 src/ 都是 `uint32`，callee 以 32 位元讀出（0x11DFF、0x11E03、0x11E07）。第 2 個參數只參與 0x11E1C 的有號比較 `CMP EBX,EDI`／`JG`，比較的兩邊都是暫存器，與呼叫端常數的號性無關；不加 `/* enum */` 註解，因為它是任意索引，取值不是 `enum vga_dac` 的集合。
- 呼叫端 codegen：0xFF 在 34 處都是 5 byte 的 `PUSH 0xff`（例如 0x151BF、0x33BC3），因為 0xFF 放不進有號 imm8；`VGA_DAC_LAST_INDEX` 的值是 int 255，產生同一條指令。0x3F（0x1EEFB、0x1EF31、0x2440C、0x2BDD6）與 0x40（0x1FD2C）是 `PUSH imm8`，換成 enum 常數後值不變，指令不變。這些常數只當引數，沒有比較，不涉及 `src_conventions.md` 的有號比較轉型。
- `enum vga_dac` 沒有被註明的儲存位置，新增成員不影響任何型別大小；Ghidra 端由 `ghidra_apply.py` 依 header 更新 `/fd2/gfx` 的 enum。
- 邊界：callee 不檢查索引上限；0xFF 是 DAC 的最後一項（DAC 有 `VGA_DAC_ENTRY_COUNT` = 0x100 項）。

## 後續事項

followups.tsv 沒有分派給本單位的後續事項。已 commit 的設計紀錄中指名本單位的交出事項有一項：

1. 來源 `rest_gfx_palette`「交出的事項」：亮度增量 0x3F（0x1EEFB、0x1EF31、0x2440C、0x2BDD6）寫 `VGA_DAC_COMPONENT_MAX`，0x40（0x1FD2C）寫 `VGA_DAC_LEVEL_COUNT`。結論：照做。以 asm 核對：0x1EEFB `PUSH 0x3f`／0x1EF04 CALL、0x1EF31／0x1EF3A、0x2440C／0x24415、0x2BDD6／0x2BDDF 都是第 3 個參數（三個 PUSH 中最先推入）；0x1FD2C `PUSH 0x40`／0x1FD35 CALL 同樣是第 3 個參數。callee 在 0x11E43-0x11E4A 等處把相加結果截到 0x3F，兩個值都讓整個色盤成為白色。
2. 同一來源同一節給 `params_gfx_palette` 的一項提到「色盤最後一個索引 0xFF（fd2_set_vga_palette_range 與 fd2_set_vga_palette_range_with_add 的第 2 個參數）若要具名，請加進 `enum vga_dac`」。結論：本單位具名成 `VGA_DAC_LAST_INDEX` 並加進 `enum vga_dac`；`fd2_set_vga_palette_range` 那一半交給 `params_gfx_palette`（見「交出的事項」）。

## 重大翻案

無

## 交出的事項

- 給 `params_gfx_palette`：本單位在 `enum vga_dac`（`src/include/gfx.h`）新增 `VGA_DAC_LAST_INDEX = 0xFF`（整個色盤的最後一個索引）。`fd2_set_vga_palette_range` 第 2 個參數的 0xFF（例如 `src/gfx/palette.c` fd2_play_palette_fade_in 與 fd2_play_palette_fade_to_black 的 `fd2_set_vga_palette_range(0, 0xFF, ...)`）請沿用這個名稱，不另取一套；本單位只讀過 `fd2_set_vga_palette_range_with_add` 的 asm（0x11E1C-0x11E1E），那一個函式的上界語意請該單位以它自己的 asm 核對。

## 套用

src/ 修改（只換常數名與加一個 enum 成員，FD2.EXE 應逐 byte 不變）：

1. `src/include/gfx.h` 的 `enum vga_dac`：在 `VGA_DAC_ENTRY_COUNT` 那一行之後加一個成員，整個 enum 改成：

```c
/* VGA DAC palette: 256 entries, each with 6-bit R, G and B components. */
enum vga_dac {
    VGA_DAC_ENTRY_COUNT   = 0x100, /* palette entries (indices 0..0xFF) */
    VGA_DAC_LAST_INDEX    = 0xFF,  /* last palette index; 0..VGA_DAC_LAST_INDEX is the whole palette */
    VGA_DAC_COMPONENT_MAX = 0x3F,  /* largest value of a 6-bit component */
    VGA_DAC_LEVEL_COUNT   = 0x40   /* levels of a component; as a brightness amount it clamps every component (to 0 when subtracted) */
};
```

2. 下列 34 個 `fd2_set_vga_palette_range_with_add` 呼叫（只改程式碼，不改註解中的示意呼叫），第 2 個引數 `0xFF`／`0xff` 一律改成 `VGA_DAC_LAST_INDEX`；第 1 個引數 0 不動；第 3 個引數除了表中「第 3 個引數改成」欄列出的以外不動：

| 檔案 | 行 | 函式 | 呼叫處（原版 CALL） | 第 3 個引數改成 |
| --- | --- | --- | --- | --- |
| src/anim/aniend.c | 250 | fd2_title_attract_and_main_menu | 0x1FD35 | `0x40` → `VGA_DAC_LEVEL_COUNT` |
| src/anim/aniend.c | 423 | fd2_play_chapter_21_hidden_stage_unlock_cinematic | 0x24415 | `0x3F` → `VGA_DAC_COMPONENT_MAX` |
| src/anim/aniend.c | 425 | fd2_play_chapter_21_hidden_stage_unlock_cinematic | 0x24430 | 不動 |
| src/anim/aniend.c | 538 | fd2_play_game_ending_cinematic | 0x2BDDF | `0x3F` → `VGA_DAC_COMPONENT_MAX` |
| src/anim/aniend.c | 542 | fd2_play_game_ending_cinematic | 0x2BE20 | 不動 |
| src/anim/aniend.c | 565 | fd2_play_game_ending_cinematic | 0x2BEA8 | 不動 |
| src/anim/anispell.c | 334 | fd2_play_class_promotion_cinematic | 0x2A4B3 | 不動 |
| src/anim/aniui.c | 565 | fd2_animate_shop_transaction_feedback | 0x2F5AF | 不動 |
| src/anim/aniui.c | 570 | fd2_animate_shop_transaction_feedback | 0x2F5E2 | 不動 |
| src/anim/aniui.c | 834 | fd2_animate_palette_flash_pulse_white | 0x35E71 | 不動 |
| src/anim/aniui.c | 839 | fd2_animate_palette_flash_pulse_white | 0x35EA5 | 不動 |
| src/battle/battle.c | 923 | fd2_execute_attack_damage_calculation | 0x1EE81 | 不動 |
| src/battle/battle.c | 927 | fd2_execute_attack_damage_calculation | 0x1EEB4 | 不動 |
| src/battle/battle.c | 938 | fd2_execute_attack_damage_calculation | 0x1EF04 | `0x3f` → `VGA_DAC_COMPONENT_MAX` |
| src/battle/battle.c | 940 | fd2_execute_attack_damage_calculation | 0x1EF1F | 不動 |
| src/battle/battle.c | 942 | fd2_execute_attack_damage_calculation | 0x1EF3A | `0x3f` → `VGA_DAC_COMPONENT_MAX` |
| src/battle/battle.c | 944 | fd2_execute_attack_damage_calculation | 0x1EF55 | 不動 |
| src/battle/btl_ai.c | 393 | fd2_execute_ai_item_use | 0x151C6（呼叫起始於第 392 行，引數在第 393 行） | 不動 |
| src/field/chend2.c | 456 | fd2_chapter_23_end | 0x24A24 | 不動 |
| src/field/chend2.c | 472 | fd2_chapter_23_end | 0x24AB4 | 不動 |
| src/field/chend2.c | 913 | fd2_chapter_29_end | 0x256EB | 不動 |
| src/field/chend2.c | 919 | fd2_chapter_29_end | 0x25733 | 不動 |
| src/field/chend2.c | 1017 | fd2_chapter_30_end | 0x258CD | 不動 |
| src/field/chevt2.c | 299 | fd2_cinematic_chapter_portrait_dump_with_white_flash | 0x35863 | 不動（保留 `0xFF`） |
| src/field/chevt2.c | 301 | fd2_cinematic_chapter_portrait_dump_with_white_flash | 0x35881 | 不動 |
| src/field/chinit.c | 1267 | fd2_chapter_23_init | 0x3372D | 不動 |
| src/field/chinit.c | 1285 | fd2_chapter_23_init | 0x33841 | 不動（保留 `0xff`） |
| src/field/chinit.c | 1288 | fd2_chapter_23_init | 0x33866 | 不動 |
| src/field/chinit.c | 1551 | fd2_chapter_27_init | 0x33BCA | 不動 |
| src/field/chinit.c | 1557 | fd2_chapter_27_init | 0x33C1A | 不動 |
| src/field/chinit.c | 1564 | fd2_chapter_27_init | 0x33C77 | 不動 |
| src/field/chinit.c | 1646 | fd2_chapter_28_init | 0x33D26 | 不動 |
| src/gfx/palette.c | 362 | fd2_palette_overbright_settle_step_loop | 0x25070 | 不動 |
| src/spell/spellcin.c | 1001 | fd2_cast_screen_wide_spell_with_fade | 0x24730 | 不動 |

   行號是寫紀錄時的位置；若已移動，依函式與呼叫內容找到同一處。函式標頭註解中的示意呼叫（例如 `src/field/chevt2.c` 第 280、282 行、`src/gfx/palette.c` 第 344 行）不改，Ghidra 的 plate 因此不變。

3. tests/ 沒有引用這些字面值或新名稱，不需改動。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_set_vga_palette_range_with_add#1 | 0xff | 34 | VGA_DAC_LAST_INDEX | 00011e1c-00011e1e, 000151bf, 0001ee7a, 0001eead, 0001eefd, 0001ef18, 0001ef33, 0001ef4e, 0001fd2e, 0002440e, 00024429, 00024729, 00024a1d, 00024aad, 00025069, 000256e4, 0002572c, 000258c6, 0002a4ac, 0002bdd8, 0002be19, 0002bea1, 0002f5a8, 0002f5db, 00033726, 0003383a, 0003385f, 00033bc3, 00033c13, 00033c70, 00033d1f, 0003585c, 0003587a, 00035e6a, 00035e9e | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| param:fd2_set_vga_palette_range_with_add#2 | 0x3f | 4 | VGA_DAC_COMPONENT_MAX | 00011e43-00011e4a, 0001eefb, 0001ef31, 0002440c, 0002bdd6 | 加上分量最大值使整個色盤全白 |
| param:fd2_set_vga_palette_range_with_add#2 | 0xff | 2 | 0xFF | 00011e43-00011e4a, 00033835, 00035857 | 使色盤全白的亮度量，數值本身無名稱意義，保留字面 |
| param:fd2_set_vga_palette_range_with_add#2 | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 00011e43-00011e4a, 0001fd2c | 分量級數當亮度量使用，截成全白 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000151bf:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001ee7a:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001eead:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001eefb:0 | VGA_DAC_COMPONENT_MAX | 加上分量最大值使整個色盤全白 |
| I:0001eefd:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001ef18:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001ef31:0 | VGA_DAC_COMPONENT_MAX | 加上分量最大值使整個色盤全白 |
| I:0001ef33:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001ef4e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0001fd2c:0 | VGA_DAC_LEVEL_COUNT | 分量級數當亮度量使用，截成全白 |
| I:0001fd2e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002440c:0 | VGA_DAC_COMPONENT_MAX | 加上分量最大值使整個色盤全白 |
| I:0002440e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00024429:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00024729:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00024a1d:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00024aad:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00025069:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:000256e4:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002572c:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:000258c6:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002a4ac:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002bdd6:0 | VGA_DAC_COMPONENT_MAX | 加上分量最大值使整個色盤全白 |
| I:0002bdd8:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002be19:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002bea1:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002f5a8:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0002f5db:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033726:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033835:0 | 0xFF | 使色盤全白的亮度量，數值本身無名稱意義，保留字面 |
| I:0003383a:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0003385f:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033bc3:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033c13:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033c70:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00033d1f:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00035857:0 | 0xFF | 使色盤全白的亮度量，數值本身無名稱意義，保留字面 |
| I:0003585c:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:0003587a:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00035e6a:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
| I:00035e9e:0 | VGA_DAC_LAST_INDEX | 包含的最後一個索引；與第 1 個參數 0 合起來是整個色盤 |
