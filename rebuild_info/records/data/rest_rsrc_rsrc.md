# rest_rsrc_rsrc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/rsrc/rsrc.c` 中其他單位沒有列為候選的 20 筆必要紀錄。它們分屬下列幾個資料物件；兩個是新的定義（`enum parallax_bg_height`、`enum battle_party_slot`），一個是與 rest_battle_btl_init 共用的新定義（`enum item_id_marker`），其餘沿用 HEAD 已有的名稱。

1. **兩層視差背景的寬與高（gfx.h，沿用 `enum parallax_bg_width`、新增 `enum parallax_bg_height`）。** fd2_load_chapter_background_layers 在 0x10660 `MOV EDI,0x1ce`、0x10665 `MOV ESI,0xe2` 設預設的寬與高（CH18，章號 0x11），0x10701／0x10706（CH22，章號 0x15）改成 0x198／0x114，0x10718／0x1071D（CH23，章號 0x16）改成 0x198／0x100，0x1072F（CH28，章號 0x1B）只改高為 0xF4、寬沿用 0x1CE。0x10736-0x10738 `MOV EAX,EDI`／`IMUL EAX,ESI` 是 malloc 的大小；EDI 在 0x10767、0x10799 推給 fd2_rle_blit_sprite 當目的列距；ESI 在 0x107A0-0x107AB 以有號除 2（`SAR EDX,0x1f`／`SUB`／`SAR 1`）得下半張的起始列。Ghidra 的區域變數 EDI 叫 `bg_width`、ESI 叫 `bg_height`，與 src/ 一致（證據檔中「bg_height」「bg_width」的 subject 只是工具的標記，與數值對調，不是 Ghidra 名稱有誤）。
   - 寬：0x1CE 寫 `PARALLAX_BG_WIDTH_CH18_CH28`、0x198 寫 `PARALLAX_BG_WIDTH_CH22_CH23`，與 fd2_composite_battle_tile_map 0x12018／0x1201F 的來源列距是同一個量（param_fd2_composite_battle_tile_map 已定名並交給本單位）。
   - 高：四章各不相同，新增 `enum parallax_bg_height`：`PARALLAX_BG_HEIGHT_CH18` 0xE2、`PARALLAX_BG_HEIGHT_CH22` 0x114、`PARALLAX_BG_HEIGHT_CH23` 0x100、`PARALLAX_BG_HEIGHT_CH28` 0xF4。高只在這個函式出現（合成時 fd2_composite_battle_tile_map 只用寬），放在 gfx.h `enum parallax_bg_width` 之後。
2. **FDFIELD.DAT 每章資源組（rsrc.h，沿用 `enum fdfield_resource`）。** 0x108CD-0x108D2 EBX = 章號 ×3；0x108D4 `LEA EAX,[EBX+0x2]` 的資源載入後寫 [0x53A59]（出場位置表，`data_fd2_chapter_char_spawn_pos_table`），0x108F0 `LEA EAX,[EBX+0x1]` 的寫 [0x53A55]（`data_fd2_chapter_battle_setup_ptr`，`chapter_battle_setup`）。D:000108d4:1 寫 `FDFIELD_SPAWN_POS_TABLE`、D:000108f0:1 寫 `FDFIELD_BATTLE_SETUP`；同時把 src/ 的 `* 3` 寫成 `FDFIELD_RESOURCES_PER_CHAPTER`（I:000108cf:1 是 stride_part，不在候選中，只改 src/ 文字），FDSHAP 的 `* 2`、`* 2 + 1`（0x1093C-0x1095A：`ADD EBX,EBX`、`INC EBX`）寫成 `FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`（param_fd2_load_dat_resource 交給本單位）。
3. **出場位置表的游標（rsrc.h，沿用 `char_spawn_pos_table`、`char_spawn_pos`）。** 0x10A5B-0x10A6A：EAX = 出場紀錄數 [0x53BE3] ×6 + [0x53A59]，`LEA ESI,[EAX+0x2]`；0x10A83 `MOVZX EDX,byte ptr [ESI]` 讀 x 的低 byte、0x10A86 `[ESI+0x2]` 讀 y 的低 byte，0x10A97 `ADD ESI,0x6` 前進一筆。+2 是表頭 `count`（uint16）之後 `positions` 的位移，x 是 `char_spawn_pos` 的 +0：D:00010a6a:1 寫 `offsetof(char_spawn_pos_table, positions)`；I:00010a97:1 的 6 寫 `sizeof(char_spawn_pos)`。0x10A5B 的乘數 6（I:00010a5b:2，stride_part，不在候選中）不動。
4. **第 6 個我方欄位保留給鐵諾（rsrc.h，新增 `enum battle_party_slot`）。** 0x10AD9-0x10B17 的迴圈中 EBP 是欄位索引（0x10AC5 也當 fd2_recalculate_combat_stats 的參數）、EBX 是目的 `runtime_char`、EDI 是名冊游標。0x10AE1 章號小於 0xD（`(int)CH14`，params_rsrc_rsrc 已認領）、0x10AE8 `CMP EBP,0x6`／0x10AEB `JNZ` 欄位索引是 6、0x10AED-0x10AF4 名冊目前這筆的 +8 `char_id` 不是 2（`CHAR_TINO`）時，跳到 0x10B06-0x10B13 把這一格清 0 並寫 `CHARFLAG_DEAD`，而且名冊游標 EDI 不前進（0x10ACE 只在放入角色的分支）：這一格空著，名冊這筆移到下一格。所以第 6 格在 CH14 之前只能放鐵諾。新增 `enum battle_party_slot { BATTLE_SLOT_RESERVED_FOR_TINO = 6 }`，I:00010ae8:1 寫它。比較是相等比較，號性無關。
5. **肖像快取每槽的精靈數（rsrc.h，沿用 `MAP_SPRITE_CACHE_SLOT_FRAME_COUNT`）。** fd2_load_map_sprites_to_cache：0x110E1-0x110FD 與 0x1116E-0x11196 兩個迴圈各寫 12 個位移到快取開頭的位移表（0x110F6 `[EBX+EDX*4]`、0x1118F `[ECX+EDX*4]`，EDX = 快取數 ×0xC + i），上限 0xC 就是每個快取槽的精靈數，寫 `(int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT`。0x11066-0x1107A 的迴圈從 FDICON.B24 的位移表讀第 portrait_id ×0xC + i 項（i = 0～12）到堆疊陣列 [ESP+i*4]，上限 0xD：前 12 項是本肖像 12 格的起點，第 13 項是下一個肖像的起點，0x1107C-0x11083 以 [ESP+0x30] − [ESP] 得資料長度。寫 `(int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1`，陣列宣告寫 `sprite_file_offsets[MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1]`，讀第 13 項（[ESP+0x30]）寫 `sprite_file_offsets[MAP_SPRITE_CACHE_SLOT_FRAME_COUNT]`。三個迴圈都是 `CMP EAX,imm`／`JL` 有號比較；常數的 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）。
6. **對話框滑入的停駐列（dialog.h，沿用 `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`）。** fd2_dialog_open_speaker_portrait 0x196A2 EBX = 5、0x196B5 `IMUL EAX,EBX,0xd`、0x196B8 `ADD EAX,0x70`、0x196BC 推給 fd2_slide_panel_down_step 當列號；最後一格（EBX = 0）停在下方對話框的列 0x70，與同函式 fd2_assemble_dialog_frame_layered 畫框的列（src/ 第 523 行已寫 `DIALOG_FRAME_BOTTOM_ROW`）相同。I:000196b8:1 寫 `DIALOG_FRAME_BOTTOM_ROW`；同一式的 0xD 依 rest_dialog_dialog 的交出事項寫 `DIALOG_SLIDE_ROWS_PER_FRAME`（與 dialog.c fd2_close_intro_dialog_with_slide_out 的寫法相同）。
7. **淡出迴圈的上界（gfx.h，沿用 `VGA_DAC_LEVEL_COUNT`）。** 0x1F503-0x1F524 是 fd2_play_palette_fade_to_black（0x1F882，0x1F88D 把 EBX 設 0 後跳入）共用的迴圈本體：每圈以 EBX 為亮度減量呼叫 fd2_set_vga_palette_range（0x1F50B），0x1F51D `INC EBX`、0x1F51E `CMP EBX,0x40`、0x1F521 `JL` 有號。0x40 是 DAC 分量的級數，減量 0x3F 時每個分量都被夾到 0。src/ 的位置是 `src/gfx/palette.c` fd2_play_palette_fade_to_black 的 `subtract < 0x40`（`subtract` 是 `int`），寫 `subtract < (int)VGA_DAC_LEVEL_COUNT`（rest_gfx_palette 交給本單位）。
8. **商店清單長度與結束值（table.h 沿用 `CHAPTER_SHOP_WEAPON_SLOTS`、`CHAPTER_SHOP_ITEM_SLOTS`；common.h 新增共用的 `ITEM_ID_EMPTY`）。** fd2_load_chapter_shop_item_ids：0x2D3A0 `MOV EBP,0x8`、狀態 1 時 0x2D3AE `MOV EBP,0xc`，EBP 是 0x2D3E0 `CMP EDX,EBP`／0x2D3E2 `JGE` 的迴圈上限；來源位移 3（0x2D3B3）、0xF（0x2D3C3）、0x17（0x2D3CA）依序是 `weapon_shop_items[12]`、`item_shop_items[8]`、`mystery_shop_items[8]`。0xC 寫 `CHAPTER_SHOP_WEAPON_SLOTS`、8 寫 `CHAPTER_SHOP_ITEM_SLOTS`（object3_00060000 交給本單位；常數已在 HEAD 的 table.h）。上限是寫進變數 `list_len` 的值，比較的兩邊都是變數，不需轉型。0x2D3ED `MOVZX EBX,byte ptr [EAX]`、0x2D3F0 `CMP EBX,0xff`、0x2D3F6 `JNZ`：讀到道具編號 0xFF 就結束清單。0xFF 是「沒有道具」的道具編號，與 rest_battle_btl_init 為出場紀錄與角色基本資料的道具清單新增的 `ITEM_ID_EMPTY` 是同一個值的同一種意義（不是任何道具，道具編號 0x00～0xD6），沿用它；定義段照抄 rest_battle_btl_init「## 套用」第 1 項（該單位未審核，見「## 交出的事項」）。比較是零擴展後的相等比較，號性無關。

## 型別、長度、邊界與依據

- `enum parallax_bg_height`：0xE2、0x114、0x100、0xF4，只用來指定給 `int` 區域變數 `bg_height`（0x10665、0x10706、0x1071D、0x1072F 的 `MOV ESI,imm32`），之後只做乘法（0x10738）與 `bg_height / 2` 的有號除法（0x107A0-0x107AB，變數本身是有號型別），號性不受常數影響。最大值 0x114，Ghidra 端需要 2 byte。
- `PARALLAX_BG_WIDTH_*`：`MOV EDI,imm32`（0x10660、0x10701、0x10718）指定給 `int bg_width`，只做乘法與推入。
- `enum battle_party_slot`：值 6，0x10AE8 `CMP EBP,0x6`／`JNZ` 相等比較；src/ `slot == BATTLE_SLOT_RESERVED_FOR_TINO`（`slot` 是 `int`），號性無關。Ghidra 端 1 byte。
- `FDFIELD_*`、`FDSHAP_*`：加在 `uint32` 運算式上（0x108CD-0x108F0、0x1093C-0x1095A），值不變，指令不變。
- `offsetof(char_spawn_pos_table, positions)` = 2（rsrc.h 已有 `ASSERT_OFFSET(char_spawn_pos_table, positions, 0x02)`）、`sizeof(char_spawn_pos)` = 6（已有 `ASSERT_SIZE(char_spawn_pos, 6)`）：一個加在 uint32 位址上（0x10A6A），一個加在 `uint8 *` 游標上（0x10A97 `ADD ESI,0x6`）。
- `MAP_SPRITE_CACHE_SLOT_FRAME_COUNT` = 12：0x110FA、0x11193 `CMP EAX,0xc`／`JL`，0x11077 `CMP EAX,0xd`／`JL`，`i` 是 `int`，常數轉 `(int)`；`(int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1` 是 `int` 13。堆疊陣列 13 個 int32（[ESP]～[ESP+0x30]，0x11073、0x1107C）。
- `DIALOG_FRAME_BOTTOM_ROW` 0x70、`DIALOG_SLIDE_ROWS_PER_FRAME` 0xD：`fd2_dialog_open_speaker_portrait` 的 `int frame` 的乘加（0x196B5、0x196B8），常數不參與比較。
- `VGA_DAC_LEVEL_COUNT` 0x40：0x1F51E `CMP EBX,0x40`／0x1F521 `JL` 有號，寫 `(int)VGA_DAC_LEVEL_COUNT`。
- `CHAPTER_SHOP_WEAPON_SLOTS` 12、`CHAPTER_SHOP_ITEM_SLOTS` 8：`MOV EBP,imm32` 指定給 `int list_len`（0x2D3A0、0x2D3AE）；比較是 `i < list_len`（0x2D3E0 `CMP EDX,EBP`／0x2D3E2 `JGE`），兩邊都是 `int` 變數，本來就是有號比較。
- `ITEM_ID_EMPTY` 0xFF：0x2D3ED `MOVZX`、0x2D3F0 `CMP EBX,0xff`、0x2D3F6 `JNZ`；src/ `*src == ITEM_ID_EMPTY`（`src` 是 `const uint8 *`），uint8 與 0xFF 的相等比較。Ghidra 端 1 byte（rest_battle_btl_init 定義）。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. param_fd2_composite_battle_tile_map.md「## 交出的事項」（0x10660、0x10701、0x10718 寫 `PARALLAX_BG_WIDTH_CH18_CH28`／`PARALLAX_BG_WIDTH_CH22_CH23`）：成立，採用（設計第 1 項）。EDI 在 0x10738 乘高、在 0x10767、0x10799 當目的列距。依據：00010660, 00010701, 00010718, 00010738, 00010767, 00010799。
2. param_fd2_load_dat_resource.md「## 交出的事項」（D:000108d4:1、D:000108f0:1、乘 3、FDSHAP 的 ×2 與 ×2+1）：成立，採用（設計第 2 項，套用第 4 項 a～e）。同一項說 fd2_load_chapter_background_layers 標頭「all others -> idx 0x10」與 asm 不符：核對 0x1084A-0x10888，章號不是 9／0x18／0x19（索引 0xF）、0x1C／0x1D（索引 0x37）、0x11／0x15／0x16／0x1B（兩層背景）、0x17（往下捲動的背景）時，0x1085A `JNZ 0x10888` 直接返回、不載入任何背景；src/ 程式碼正確、只有標頭錯。函式標頭與 Ghidra plate 是同一份文字，交給第 36 張（見「## 交出的事項」）。依據：0001084a, 0001085a, 00010888。
3. params_dialog_dialog.md「## 交出的事項」（I:000196b8:1 寫 `DIALOG_FRAME_BOTTOM_ROW`）：成立，採用（設計第 6 項）；`DIALOG_FRAME_BOTTOM_ROW` 已在 HEAD 的 dialog.h。依據：000196b5, 000196b8, 000196bc。
4. rest_dialog_dialog.md「## 交出的事項」（0x196B5 的 0xD 沿用 `DIALOG_SLIDE_ROWS_PER_FRAME`）：成立，採用（設計第 6 項）；常數已在 HEAD 的 dialog.h。依據：000196b5。
5. rest_gfx_palette.md「## 交出的事項」（I:0001f51e:1 寫 `VGA_DAC_LEVEL_COUNT`，視跳躍號性加 `(int)`）：成立；0x1F521 是 `JL`，寫 `(int)VGA_DAC_LEVEL_COUNT`（設計第 7 項）。依據：0001f51d, 0001f51e, 0001f521, 0001f88d。
6. object3_00060000.md「## 交出的事項」給本單位的一項（未 commit、未審核；0xC 寫 `CHAPTER_SHOP_WEAPON_SLOTS`、8 寫 `CHAPTER_SHOP_ITEM_SLOTS`、I:0002d3b3:1／I:0002d3c3:1／I:0002d3ca:1 的 offsetof、標頭的舊欄位名）：0xC 與 8 成立，採用（設計第 8 項；兩個常數已在 HEAD 的 table.h）。三筆 offsetof 已由 object2_00053f42 認領（其「## 後續事項」第 3 則）且 src/ 已寫成 `offsetof(chapter_town_metadata_entry, …)`（rsrc.c 第 669、671、673 行），不在本單位候選，本單位不認領。標頭的 `bWeapons[12]`、`bItems[8]`、`bMystery[8]` 屬函式標頭與 plate，交給第 36 張。依據：0002d3a0, 0002d3ae, 0002d3b3, 0002d3c3, 0002d3ca, 0002d3e0。
7. param_malloc.md「## 交出的事項」給本單位的一項（0x32A00、0x1A40、6、8 的寫法）：已由 params_library 採用並套用（rsrc.c 第 211-213、223、470、625 行已寫 `MAP_SPRITE_FILE_HEADER_SIZE`、`MAP_SPRITE_FILE_OFFSET_TABLE_SIZE`、`MAP_SPRITE_CACHE_SIZE`，第 52、54 行已寫 `2 * sizeof(uint32)`），本單位不需處理。依據：00011035, 00011056, 00010c2e, 00029149, 00011228。
8. params_rsrc_rsrc.md（已審核）的 0x10AE1 `(int)CH14`：已套用（rsrc.c 第 376 行），本單位只處理同一條件中的 0x10AE8（設計第 4 項）。依據：00010ae1, 00010ae8。

## 重大翻案

- src/rsrc/rsrc.c fd2_load_chapter_background_layers 的標頭說「其他章載入 FDOTHER 索引 0x10 當單張背景」，其實其他章節不載入任何背景、直接返回（0x1085A、0x10888）。

## 交出的事項

- 給編排者（共用定義）：本單位沿用 rest_battle_btl_init（未審核）新增的 `enum item_id_marker`／`ITEM_ID_EMPTY`，「## 套用」第 1 項逐字照抄它「## 套用」第 1 項那一段與錨點，0x2D3F0 寫 `ITEM_ID_EMPTY`。該段的註解只說到單位的道具清單（`char_spawn_record.item_ids`、`character_base.carried_items`），沒有提章節開場商店清單（`chapter_town_metadata_entry` 的三個清單，0xFF 結束清單，0x2D3F0）；建議定案時在該段註解補上這個用途，兩份紀錄一起改成逐字相同。若該段文字在審核中改變，本紀錄的第 1 項要隨之改成逐字相同；套用時兩段不同就會在第 1 項停下回報 blocked。依據：0002d3ed, 0002d3f0, 0002d3f6。
- 給第 36 張（逐函式改寫）：src/rsrc/rsrc.c 的兩處函式標頭與 Ghidra plate 一起改：fd2_load_chapter_background_layers 標頭第 81-83 行「all others -> idx 0x10」改成其他章節不載入背景、直接返回（0x1084A-0x10888）；fd2_load_chapter_shop_item_ids 標頭第 647-648 行的 `bWeapons[12]`、`bItems[8]`、`bMystery[8]` 改成 `weapon_shop_items`、`item_shop_items`、`mystery_shop_items`（0x2D3B3、0x2D3C3、0x2D3CA）。本單位不動函式標頭。依據：0001084a, 0001085a, 00010888, 0002d3b3, 0002d3c3, 0002d3ca。

## 套用

**前置單位**：無。用到的既有名稱 `PARALLAX_BG_WIDTH_CH18_CH28`、`PARALLAX_BG_WIDTH_CH22_CH23`、`VGA_DAC_LEVEL_COUNT`（gfx.h）、`FDFIELD_RESOURCES_PER_CHAPTER`、`FDFIELD_SPAWN_POS_TABLE`、`FDFIELD_BATTLE_SETUP`、`FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`、`char_spawn_pos_table`、`char_spawn_pos`、`MAP_SPRITE_CACHE_SLOT_FRAME_COUNT`（rsrc.h）、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`（dialog.h）、`CHAPTER_SHOP_WEAPON_SLOTS`、`CHAPTER_SHOP_ITEM_SLOTS`（table.h）都已在 HEAD 的 header 中。第 1 項的 `enum item_id_marker` 與 rest_battle_btl_init 共用，可能已由該單位先插入，依「沒有才插入」的規則套用，不是前置條件；第 2、3 項的 enum 只有本單位定義。src/ 修改只新增 enum、把字面值換成常數、`offsetof`、`sizeof`，FD2.EXE 應逐 byte 不變。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. （與 rest_battle_btl_init 共用的定義）`src/include/common.h`：檔中還沒有下面這一段就插在 `/* The equip logic sorts equipped items into two classes by item id alone and` 這一行之前（前面留一個空行、後面留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Item id that marks an entry without an item in the item lists units are
 * made from (char_spawn_record.item_ids, character_base.carried_items).
 * item_ids[2..7] and carried_items entries equal to it give their inventory
 * slot SLOT_EMPTY. When item_ids[0] equals it, item_ids[1] moves to slot 0
 * and slot 1 gets SLOT_EMPTY; item_ids[1] is never compared with it. */
enum item_id_marker {
    ITEM_ID_EMPTY = 0xFF
};
```

2. `src/include/gfx.h`：在 `/* Battle character sprites have this many frames per facing. The animation` 這一行之前插入下面這一段（段後空一行）：

```c
/* Height in rows of the two-part parallax background that
 * fd2_load_chapter_background_layers builds in
 * data_fd2_graphics_map_bg_buffer_ptr: the buffer is width * height
 * bytes (width from enum parallax_bg_width), the top half sprite is drawn
 * at row 0 and the bottom half at row height / 2. */
enum parallax_bg_height {
    PARALLAX_BG_HEIGHT_CH18 = 0xE2,  /* 226: chapter index 0x11 */
    PARALLAX_BG_HEIGHT_CH22 = 0x114, /* 276: chapter index 0x15 */
    PARALLAX_BG_HEIGHT_CH23 = 0x100, /* 256: chapter index 0x16 */
    PARALLAX_BG_HEIGHT_CH28 = 0xF4   /* 244: chapter index 0x1B */
};

```

3. `src/include/rsrc.h`：在 `/* Spawn position table: FDFIELD.DAT resource chapter * 3 + 2, pointed to by` 這一行之前插入下面這一段（段後空一行）：

```c
/* Index into data_fd2_battle_runtime_char_array_ptr that
 * fd2_load_chapter_battle_data keeps for 鐵諾 before CH14: when the next
 * party roster entry is not CHAR_TINO, this slot is left empty
 * (CHARFLAG_DEAD) and the entry goes to the next slot. */
enum battle_party_slot {
    BATTLE_SLOT_RESERVED_FOR_TINO = 6
};

```

4. `src/rsrc/rsrc.c` fd2_load_chapter_battle_data：
   - a. 第 311 行 `    fdfield_x3 = chapter_id * 3;` → `    fdfield_x3 = chapter_id * FDFIELD_RESOURCES_PER_CHAPTER;`
   - b. 第 314 行 `        (uint32)data_fd2_chapter_char_spawn_pos_table, fdfield_x3 + 2);` → `        (uint32)data_fd2_chapter_char_spawn_pos_table, fdfield_x3 + FDFIELD_SPAWN_POS_TABLE);`
   - c. 第 317 行 `        (uint32)data_fd2_chapter_battle_setup_ptr, fdfield_x3 + 1);` → `        (uint32)data_fd2_chapter_battle_setup_ptr, fdfield_x3 + FDFIELD_BATTLE_SETUP);`
   - d. 第 330 行 `        (uint32)data_fd2_battle_scene_tile_gfx_ptr, (uint32)scene_id * 2);` → `        (uint32)data_fd2_battle_scene_tile_gfx_ptr, (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET);`
   - e. 第 333 行 `        (uint32)data_fd2_tile_attribute_table_ptr, (uint32)scene_id * 2 + 1);` → `        (uint32)data_fd2_tile_attribute_table_ptr, (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES);`
   - f. 第 370 行 `        + data_fd2_chapter_spawn_record_count * 6 + 2);` → `        + data_fd2_chapter_spawn_record_count * 6 + offsetof(char_spawn_pos_table, positions));`（`* 6` 不動）
   - g. 第 376 行 `        if (((int)chapter_id < (int)CH14 && char_iter == 6` → `        if (((int)chapter_id < (int)CH14 && char_iter == BATTLE_SLOT_RESERVED_FOR_TINO`
   - h. 第 388 行 `            field_pos += 6;` → `            field_pos += sizeof(char_spawn_pos);`
5. `src/rsrc/rsrc.c` fd2_load_chapter_background_layers：
   - a. 第 99 行 `    bg_width = 0x1ce;` → `    bg_width = PARALLAX_BG_WIDTH_CH18_CH28;`
   - b. 第 100 行 `    bg_height = 0xe2;` → `    bg_height = PARALLAX_BG_HEIGHT_CH18;`
   - c. 第 123 行與第 127 行 `            bg_width = 0x198;`（兩處）→ `            bg_width = PARALLAX_BG_WIDTH_CH22_CH23;`
   - d. 第 124 行 `            bg_height = 0x114;` → `            bg_height = PARALLAX_BG_HEIGHT_CH22;`
   - e. 第 128 行 `            bg_height = 0x100;` → `            bg_height = PARALLAX_BG_HEIGHT_CH23;`
   - f. 第 131 行 `            bg_height = 0xf4;` → `            bg_height = PARALLAX_BG_HEIGHT_CH28;`
6. `src/rsrc/rsrc.c` fd2_load_map_sprites_to_cache：
   - a. 第 205 行 `    int32  sprite_offsets[13];` → `    int32  sprite_offsets[MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1];`
   - b. 第 214 行 `    for (i = 0; i < 0xd; i++) {` → `    for (i = 0; i < (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1; i++) {`
   - c. 第 218 行 `    data_size = (uint32)(sprite_offsets[12] - sprite_offsets[0]);` → `    data_size = (uint32)(sprite_offsets[MAP_SPRITE_CACHE_SLOT_FRAME_COUNT] - sprite_offsets[0]);`
   - d. 第 227 行與第 246 行 `        for (i = 0; i < 0xc; i++) {`（兩處）→ `        for (i = 0; i < (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT; i++) {`
   - 第 216、248 行的 `* 0xc`（位移表索引的乘數，不在候選中）不動。
7. `src/rsrc/rsrc.c` fd2_dialog_open_speaker_portrait 第 551 行 `        y_offset = frame_iter * 0xd + 0x70;` → `        y_offset = frame_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW;`
8. `src/rsrc/rsrc.c` fd2_load_chapter_shop_item_ids：
   - a. 第 666 行 `    max_count = 8;` → `    max_count = CHAPTER_SHOP_ITEM_SLOTS;`
   - b. 第 668 行 `        max_count = 0xc;` → `        max_count = CHAPTER_SHOP_WEAPON_SLOTS;`
   - c. 第 680 行 `        if (*(uint8 *)src_byte == 0xff) {` → `        if (*(uint8 *)src_byte == ITEM_ID_EMPTY) {`
9. `src/gfx/palette.c` fd2_play_palette_fade_to_black 第 418 行 `    for (subtract = 0; subtract < 0x40; subtract++) {` → `    for (subtract = 0; subtract < (int)VGA_DAC_LEVEL_COUNT; subtract++) {`
10. 不改的地方：各函式標頭與其中的字面值（見「## 交出的事項」給第 36 張）、fd2_dialog_open_speaker_portrait 的 `frame_iter = 5`、fd2_load_chapter_battle_data 第 370 行的 `* 6`。tests/ 沒有引用這些字面值或新名稱，不需要改。
11. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改別的寫法。

Ghidra：新 enum 由 `ghidra_apply.py` 依 header 建在 `/fd2/gfx`（`parallax_bg_height`）、`/fd2/rsrc`（`battle_party_slot`）與 `/fd2/common`（`item_id_marker`，若 rest_battle_btl_init 已建則沿用）。本單位沒有全域、沒有 Ghidra 標籤，也沒有以 `/* enum X */` 註明的欄位、參數或回傳值。

### 手動

- 無（新增的 enum 由腳本依 header 建立；沒有全域、標籤、參數名、區域變數名或欄位的修改；Ghidra 的區域變數 `bg_width`（EDI）、`bg_height`（ESI）已與 src/ 一致）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_load_chapter_background_layers:bg_height | 0x198 | 2 | PARALLAX_BG_WIDTH_CH22_CH23 | 00010701, 00010718, 00010736, 00010738, 00010767, 00010799 | CH22、CH23 兩層背景的寬與列距 |
| local:fd2_load_map_sprites_to_cache:iVar1 | 0xc | 2 | (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT | 000110e5-000110fd, 00011172-00011196 | 每個快取槽寫 12 個精靈位移，有號 JL |
| local:fd2_dialog_open_speaker_portrait:frame_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 000196b5, 000196b8, 000196bc | 滑入動畫最後停在下方對話框的列 |
| local:fd2_load_and_fade_in_cinematic_image:uVar1 | 0x40 | 1 | (int)VGA_DAC_LEVEL_COUNT | 0001f51d, 0001f51e, 0001f521, 0001f88d | 淡出迴圈減量上界，有號 JL；src/ 在 palette.c fd2_play_palette_fade_to_black |
| local:fd2_load_chapter_background_layers:bg_height | 0x1ce | 1 | PARALLAX_BG_WIDTH_CH18_CH28 | 00010660, 00010736, 00010738, 00010767, 00010799 | CH18、CH28 兩層背景的寬與列距 |
| local:fd2_load_chapter_background_layers:bg_width | 0xe2 | 1 | PARALLAX_BG_HEIGHT_CH18 | 00010665, 00010738, 000107a0-000107ab | CH18 背景的高 |
| local:fd2_load_chapter_background_layers:bg_width | 0xf4 | 1 | PARALLAX_BG_HEIGHT_CH28 | 0001072f, 00010738, 000107a0-000107ab | CH28 背景的高 |
| local:fd2_load_chapter_background_layers:bg_width | 0x100 | 1 | PARALLAX_BG_HEIGHT_CH23 | 0001071d, 00010738, 000107a0-000107ab | CH23 背景的高 |
| local:fd2_load_chapter_background_layers:bg_width | 0x114 | 1 | PARALLAX_BG_HEIGHT_CH22 | 00010706, 00010738, 000107a0-000107ab | CH22 背景的高 |
| local:fd2_load_chapter_battle_data:char_iter | 0x6 | 1 | BATTLE_SLOT_RESERVED_FOR_TINO | 00010ae1, 00010ae8, 00010aeb, 00010aed-00010af4, 00010b06-00010b13 | CH14 之前第 6 格只放鐵諾 |
| local:fd2_load_chapter_battle_data:pField_pos_byte\|ptr:f:char_spawn_pos[] | 0x6 | 1 | sizeof(char_spawn_pos) | 00010a83, 00010a86, 00010a97 | 出場位置游標前進一筆 |
| local:fd2_load_chapter_shop_item_ids:iter | 0x8 | 1 | CHAPTER_SHOP_ITEM_SLOTS | 0002d3a0, 0002d3c3, 0002d3ca, 0002d3e0, 0002d3e2 | 道具與神秘商店清單的長度 |
| local:fd2_load_chapter_shop_item_ids:iter | 0xc | 1 | CHAPTER_SHOP_WEAPON_SLOTS | 0002d3ae, 0002d3b3, 0002d3e0 | 武器商店清單的長度 |
| local:fd2_load_map_sprites_to_cache:iVar1 | 0xd | 1 | (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1 | 0001106a-0001107a, 0001107c, 00011080 | 12 格起點加下一個肖像的起點，有號 JL |
| m:b:ptr:f:chapter_town_metadata_entry.weapon_shop_items+? | 0xff | 1 | ITEM_ID_EMPTY | 0002d3ed, 0002d3f0, 0002d3f6 | 商店清單讀到沒有道具的編號就結束 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000108d4:1 | FDFIELD_SPAWN_POS_TABLE | 章號 ×3 + 2，載入出場位置表 |
| D:000108f0:1 | FDFIELD_BATTLE_SETUP | 章號 ×3 + 1，載入戰場資料區塊 |
| D:00010a6a:1 | offsetof(char_spawn_pos_table, positions) | 跳過表頭 count，指向 positions[出場紀錄數] 的 x |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010660:1 | PARALLAX_BG_WIDTH_CH18_CH28 | CH18、CH28 兩層背景的寬與列距 |
| I:00010665:1 | PARALLAX_BG_HEIGHT_CH18 | CH18 背景的高 |
| I:00010701:1 | PARALLAX_BG_WIDTH_CH22_CH23 | CH22、CH23 兩層背景的寬與列距 |
| I:00010706:1 | PARALLAX_BG_HEIGHT_CH22 | CH22 背景的高 |
| I:00010718:1 | PARALLAX_BG_WIDTH_CH22_CH23 | CH22、CH23 兩層背景的寬與列距 |
| I:0001071d:1 | PARALLAX_BG_HEIGHT_CH23 | CH23 背景的高 |
| I:0001072f:1 | PARALLAX_BG_HEIGHT_CH28 | CH28 背景的高 |
| D:000108d4:1 | FDFIELD_SPAWN_POS_TABLE | 章號 ×3 + 2，載入出場位置表 |
| D:000108f0:1 | FDFIELD_BATTLE_SETUP | 章號 ×3 + 1，載入戰場資料區塊 |
| D:00010a6a:1 | offsetof(char_spawn_pos_table, positions) | 跳過表頭 count，指向 positions[出場紀錄數] 的 x |
| I:00010a97:1 | sizeof(char_spawn_pos) | 出場位置游標前進一筆 |
| I:00010ae8:1 | BATTLE_SLOT_RESERVED_FOR_TINO | CH14 之前第 6 格只放鐵諾 |
| I:00011077:1 | (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1 | 12 格起點加下一個肖像的起點，有號 JL |
| I:000110fa:1 | (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT | 每個快取槽寫 12 個精靈位移，有號 JL |
| I:00011193:1 | (int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT | 每個快取槽寫 12 個精靈位移，有號 JL |
| I:000196b8:1 | DIALOG_FRAME_BOTTOM_ROW | 滑入動畫最後停在下方對話框的列 |
| I:0001f51e:1 | (int)VGA_DAC_LEVEL_COUNT | 淡出迴圈減量上界，有號 JL；src/ 在 palette.c fd2_play_palette_fade_to_black |
| I:0002d3a0:1 | CHAPTER_SHOP_ITEM_SLOTS | 道具與神秘商店清單的長度 |
| I:0002d3ae:1 | CHAPTER_SHOP_WEAPON_SLOTS | 武器商店清單的長度 |
| I:0002d3f0:1 | ITEM_ID_EMPTY | 商店清單讀到沒有道具的編號就結束 |
