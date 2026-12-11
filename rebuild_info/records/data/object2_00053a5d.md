# object2_00053a5d
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x53A5D～0x53A6C，共 16 byte：四個未初始化的指標全域，依序 0x53A5D、0x53A61、0x53A65、0x53A69，都指向從資源檔載入或 malloc 出來的緩衝區。四個全域保留原名，改成指標型別；為它們所指的版面新增三個 struct（圖塊圖形的檔頭、圖塊屬性記錄、DAC 調色盤項）與兩組列舉。

**1. `data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D）：`void *`。** 這個全域在不同時期指向三種版面不同的緩衝區，所以依 src_conventions「指標全域」宣告成 `void *`，每個使用處依當時的用途轉型：

- 戰場圖塊圖形：FDSHAP.DAT 資源「圖塊組 × 2」（fd2_load_chapter_battle_data 0x10942-0x10955 等）。+0 起是 6 byte 的檔頭（圖塊寬、圖塊高、圖塊數，各 16 位元），+6 起每個圖塊一項 4 byte 的位移，從緩衝區起點算到該圖塊的 RLE 串流（0x121EC-0x121F8 `MOV EAX,[EDX+EAX*4+0x6]`、`ADD EAX,EDX`；0x13A10-0x13A1C）。
- 24 像素展開的圖塊庫：fd2_convert_battle_tiles_to_24px 的回傳值，地震法術與戰術總覽暫時換上（0x2157D-0x2158B、0x20042-0x20050），結束後還原。它的檔頭與上面相同（0x139DE-0x139EC 寫入寬 0x18、高 0x18 與圖塊數），+6 起是每格 0x240 byte 的展開像素，沒有位移表。
- 與工作區同版面的像素緩衝區：章節轉場選單 0x2CD04-0x2CD11 malloc(0x25680) 後存入，0x2CD69-0x2CD6E 以「起點 + 0x8088」、列距 0x1C8 繪製（base_work_area_geometry 已記錄）。

兩種圖塊緩衝區共用的 6 byte 檔頭新增成 `tile_sheet_header`（`src/include/gfx.h`，Ghidra `/fd2/gfx`）：

```c
typedef struct {
    uint16 tile_width;   /* +0 */
    uint16 tile_height;  /* +2 */
    uint16 tile_count;   /* +4 */
} tile_sheet_header;     /* 6 byte */
```

`tile_count` 由 0x139AC-0x139B1 `MOVZX EAX,word ptr [EAX+0x4]` 讀出，當配置大小、新檔頭的圖塊數與迴圈上限（0x139B5-0x139C6、0x139E9-0x139EC、0x13A38）。`tile_width`／`tile_height` 只有 fd2_convert_battle_tiles_to_24px 寫入（0x139DE、0x139E3），讀取方都以固定的 24×24 處理；欄位名依 resource_info/fdshap.md 的檔案格式（FDSHAP 33 張圖塊組的檔頭都是 0x18、0x18）。位移表與展開像素的長度依資源而定，不放進 struct；它們的讀法（`+ 6 + i * 4`、`+ i * 0x240 + 6`）不是本單位的候選，留在使用處（見「交出的事項」）。

**2. `data_fd2_portrait_sprite_cache`（0x53A61）：`uint8 *`。** fd2_load_portrait_to_cache 0x110A3-0x110B0 malloc(0x32A00) 後存入，fd2_restore_portrait_cache_from_tmp 0x29143 從 FD2.TMP 整塊讀回。緩衝區開頭是 0x780 byte 的位移表，每項 4 byte，從起點算到一個精靈的 RLE 串流；第一個快取槽的精靈資料就從 0x780 開始（0x110D1-0x110D8 以「起點 + EDI」當 fread 目的、0x110EB `LEA ECX,[EDX+EDI]` 把各格相對位移加 0x780 寫進表、0x11105-0x1110B 把已用量設為資料長度 + 0x780）。每個快取槽 12 格（0x110FA 與 0x11193 的迴圈上限 0xC、0x11180 `IMUL EDX,[0x53BDF],0xc`）；讀者都以「起點 + 表[槽 × 12 + 格]」取精靈（例如 0x1292C-0x12935、0x2DC17-0x2DC25）。緩衝區其餘部分是逐槽接續的 RLE 精靈資料、長度不固定，所以宣告成 byte 緩衝區，不訂 struct。新增於 `src/include/rsrc.h`：

```c
enum portrait_sprite_cache_layout {
    PORTRAIT_CACHE_SLOT_FRAME_COUNT  = 12,
    PORTRAIT_CACHE_SLOT_CAPACITY     = 40,
    PORTRAIT_CACHE_OFFSET_TABLE_SIZE = PORTRAIT_CACHE_SLOT_CAPACITY * PORTRAIT_CACHE_SLOT_FRAME_COUNT * sizeof(int32)  /* 0x780 */
};
```

- `PORTRAIT_CACHE_SLOT_FRAME_COUNT` 有 asm 依據（上述三處的 0xC）。
- `PORTRAIT_CACHE_SLOT_CAPACITY` 的 40 是推論：asm 沒有任何上限檢查，0x780 / (12 × 4) = 40，與快取編號表 `data_fd2_resource_portrait_cache_id_list_base`（0x53B17，160 byte = 40 個 4 byte 編號）的容量相同。
- 0x780 在 asm 只出現一次（0x1102E `MOV EDI,0x780`），之後 EDI 用了三次；src/ 對應的三處字面值都改成 `PORTRAIT_CACHE_OFFSET_TABLE_SIZE`。

**3. `data_fd2_vga_palette_data_ptr`（0x53A65）：`vga_dac_color *`。** 指向 FDOTHER.DAT 的調色盤資源（main 等處的 fd2_load_dat_resource，例如 0x1012B-0x1013E、0x25EE2-0x25EF5；結局動畫暫時換成別的調色盤再換回，0x2C2B6、0x2C318、0x2C33B）。所有解參考都是「起點 + 索引 × 3 + 分量」讀一個 byte：fd2_set_vga_palette_range（0x11D87-0x11D8D、0x11DAE-0x11DB4、0x11DD6-0x11DDC）、fd2_set_vga_palette_range_with_add（0x11E39-0x11E3F、0x11E64-0x11E6A、0x11E90-0x11E96）、fd2_interpolate_palette_range_toward_color（0x286F2-0x286F7、0x2871E-0x28723、0x28749-0x2874E），三個 byte 依序寫到 DAC 資料埠 0x3C9（R、G、B）。全部符合同一種版面，所以宣告成該記錄的指標。新增於 `src/include/gfx.h`，放在 `#pragma pack(1)` 區內：

```c
typedef struct {
    uint8 r;   /* +0 */
    uint8 g;   /* +1 */
    uint8 b;   /* +2 */
} vga_dac_color;   /* 3 byte */
```

各分量是 6 位元的 DAC 值（`VGA_DAC_COMPONENT_MAX`）；讀取處的 byte 位址寫法不改。

**4. `data_fd2_tile_attribute_flags_buffer_ptr`（0x53A69）：`tile_attribute *`。** 指向 FDSHAP.DAT 資源「圖塊組 × 2 + 1」（0x1095C-0x1096F），每個圖塊編號一筆 4 byte 的屬性記錄，以「起點 + 圖塊編號 × 4」索引（0x12242-0x1224C、0x12B52-0x12B58、0x12E7D-0x12E8E）。路徑搜尋把它當參數收進 0x60060（每個呼叫點推入 `[0x53A69]`，例如 0x14191、0x14C16），讀每筆的 +1（0x4E170-0x4E182）。所有解參考都是這種記錄，所以宣告成記錄的指標。新增於 `src/include/battle.h`（Ghidra `/fd2/battle`）：

| 位移 | 欄位 | 型別 | 依據 |
| --- | --- | --- | --- |
| +0 | `flags` | `uint8`（取值 `enum tile_attribute_flag`，宣告行寫 `/* enum tile_attribute_flag */`；Ghidra 端為 1 byte 的 `tile_attribute_flag`） | 圖塊動畫與事件旗標：fd2_composite_battle_tile_map 依序測 0x08、0x10、0x04 決定圖塊編號的加數（0x12250、0x121CB、0x121E2）；fd2_blit_animated_tile_at_pos 測 0x08 與 0x80（0x12B5C、0x12B6B）；fd2_read_tile_attribute_at_pos 原樣複製到輸出 +4（0x12E8E-0x12E90），呼叫者以 0x60 判斷事件格 |
| +1 | `terrain_class` | `uint8` | 地形類別：複製到輸出 +5（0x12E93-0x12E96），fd2_ai_score_physical_attack 以它索引 `data_fd2_battle_tile_attr_mv_modifier_table`（0x143EC-0x143F1）；路徑搜尋以它索引每種地形的移動消耗（0x4E17B-0x4E188） |
| +2 | `cinematic_terrain` | `uint8` | 戰鬥動畫的地形背景編號：複製到輸出 +6（0x12E99-0x12E9C），fd2_play_spell_cast_sequence 讀回後當 BG.DAT 的資源編號（0x2A8DC、0x2A90B-0x2A91C） |
| +3 | `reserved_03` | `uint8` | 只被複製到輸出 +7（0x12E9F-0x12EA2）；「沒有讀者讀輸出 +7、資料全是 0」取自 resource_info/fdshap.md，本單位沒有逐一確認所有呼叫者，是推論 |

`flags` 的兩個必要候選訂成遮罩常數（`src/include/battle.h`）：

```c
enum tile_attribute_flag {
    TILE_ATTR_ANIM_STEP_1 = 0x04,  /* animated: drawn as tile id + data_fd2_graphics_bg_anim_flip_flag */
    TILE_ATTR_ANIM_STEP_2 = 0x08   /* animated: drawn as tile id + 2 * data_fd2_graphics_bg_anim_flip_flag */
};
```

依據：0x12250 `TEST AL,0x8` 成立時 0x12258-0x1225F 把圖塊編號加上翻轉旗標 × 2（`ADD EAX,EAX`）；0x08、0x10 都不成立時 0x121E2 `TEST AL,0x4` 成立就加上翻轉旗標（0x121E6）。翻轉旗標 `data_fd2_graphics_bg_anim_flip_flag` 是 0 或 1，所以 0x04 的圖塊在「編號、編號 + 1」間交替，0x08 的在「編號、編號 + 2」間交替。`flags` 的其他位元（0x10、0x20／0x40、0x80）不是本單位的候選，已讀過 asm 的意義寫在 header 註解與「交出的事項」，名稱留給持有那些紀錄的單位。

全域名稱不改：`data_fd2_tile_attribute_flags_buffer_ptr` 所指的不只旗標，`data_fd2_portrait_sprite_cache` 存的也不是對話肖像（見「交出的事項」），但改名只換名稱、不改正確性，交命名一致性檢查決定。

## 型別、長度、邊界與依據

- 範圍：0x53A5D～0x53A6C，四個 4 byte 的未初始化全域；前一個全域是 0x53A59（`data_fd2_chapter_char_spawn_pos_table`），後一個是 0x53A6D（`data_fd2_tile_anim_table_base`）。ghidra.tsv 的 142 筆缺陷全部是對這四個位址的 4 byte 直接存取（0x53A5D 47 筆：28 讀 19 寫；0x53A61 36 筆：34 讀 2 寫；0x53A65 39 筆：23 讀 16 寫；0x53A69 20 筆：17 讀 3 寫），沒有從中段開始或超過 4 byte 的存取。
- 0x53A5D 是指標：寫入值來自 fd2_load_dat_resource（0x10955、0x24A6D 等）、malloc（0x2CD04-0x2CD11）、fd2_convert_battle_tiles_to_24px（0x2158B、0x20050），或 0（0x2CB5D、0x2A864 等）；解參考見「設計」1。
- `tile_sheet_header`：+4 以 `MOVZX ... word ptr` 讀（0x139B1），+0、+2、+4 以 `MOV word ptr` 寫（0x139DE、0x139E3、0x139EC），總長 6 等於位移表／展開像素的起點（0x121F4 的 `+0x6`、0x13A2A `ADD EAX,0x6`）。圖塊數只做無號運算（`MOVZX` 後乘 0x240），宣告成 `uint16`。
- `tile_attribute.flags`：0x1224C `MOVZX EAX,byte ptr [EDX+EAX]` 讀出記錄 +0 的 1 byte，0x12250 `TEST AL,0x8` 與 0x121E2 `TEST AL,0x4` 都測這個值，所以欄位的取值是 `enum tile_attribute_flag`。依 src_conventions.md「列舉、旗標與常數」與 ADR 0002，儲存型別是 `uint8`，宣告行以分號後的 `/* enum tile_attribute_flag */` 註明（先例 anim.h `anim_frame.flags`、common.h `/* enum char_flag */`）；Ghidra 端 `/fd2/battle/tile_attribute` 的 +0 欄位型別是 1 byte 的 enum `tile_attribute_flag`，enum 本身也是 1 byte。其他位元（0x10、0x60、0x80）的說明寫在欄位上方的註解。
- 0x53A61 是指標：0x110B0 寫入 malloc 的回傳值、0x29143 寫入 malloc 的回傳值；讀者都把讀出的值當起點加位移。`PORTRAIT_CACHE_OFFSET_TABLE_SIZE` 是 enum 常數，只用在加法，號性不影響指令；0x780 = 40 × 12 × 4。
- 0x53A65 是指標：寫入值來自 fd2_load_dat_resource（0x1013E、0x1F77A 等）或先前保存的指標（0x2C318、0x2C33B 寫 EBP）；`vga_dac_color` 三個欄位都以 `MOVZX ... byte ptr` 讀（0x11D8D、0x11DB4、0x11DDC），總長 3 等於索引的乘數（0x11D80-0x11D87 EAX = EBX × 3）。
- 0x53A69 是指標：寫入值來自 fd2_load_dat_resource（0x1026B、0x1096F、0x24A87）；`tile_attribute` 四個欄位都以 byte 讀（0x12E8E、0x12E93、0x12E99、0x12E9F），總長 4 等於索引的乘數（0x12E80 `SHL EAX,0x2`、0x12244 `SHL EDX,0x2`）。
- `TILE_ATTR_ANIM_STEP_1`、`TILE_ATTR_ANIM_STEP_2` 只用在 `&` 的位元測試，沒有比較，號性不影響指令。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00053a5d | data_fd2_battle_scene_tile_gfx_ptr | void * | 00010942-00010955, 000121ec-000121f8, 000139ac-000139b1, 0002cd04-0002cd11, 0002cd69-0002cd6e, 0002157d-0002158b |
| 00053a61 | data_fd2_portrait_sprite_cache | uint8 * | 000110a3-000110b0, 000110d1-000110d8, 000110eb-000110f6, 0001292c-00012935 |
| 00053a65 | data_fd2_vga_palette_data_ptr | vga_dac_color * | 0001012b-0001013e, 00011d87-00011d8d, 00011dae-00011db4, 00011dd6-00011ddc, 000286f2-000286f7 |
| 00053a69 | data_fd2_tile_attribute_flags_buffer_ptr | tile_attribute * | 0001095c-0001096f, 00012247-0001224c, 00012e86-00012e9f, 0004e17b-0004e182 |

## 後續事項

1. 第 4 則（`src/gfx/blittile.c` fd2_blit_animated_tile_at_pos 的註解把格 +3 稱為 cursor-overlay flag、+6 稱為 animation phase counter）：成立。0x12B3C-0x12B44 的 EDX 是 tile map 第（y × 寬 + x）格的位址（起點 + 4 + 格序 × 4），0x12BD6-0x12BE0 讀的是格 +3，也就是 object2_00053a4d 訂的 `battle_tile.range_mark`（0xFF 時以 fd2_tile_blit_24x24_passthrough 原色繪製，否則以 fd2_tile_blit_24x24_with_tint_offset 換色）；本函式只讀格的 word（0x12B47）與 +3，不讀格 +2。這是函式標頭與區域變數的用詞，交給第 36 張（見「交出的事項」）。本單位相關的部分：同一函式 0x12B52-0x12B58 讀的是 `tile_attribute.flags`。
2. 第 10 則（fd2_read_tile_attribute_at_pos 輸出 +2 是格事件編號，不是 terrain class）：成立。0x12E6D-0x12E79 把格 +2 byte 的低 5 bit 寫到輸出 +2；地形類別是輸出 +5，即本單位的 `tile_attribute.terrain_class`（0x12E93-0x12E96），0x143EC-0x143F1 讀回後索引 `data_fd2_battle_tile_attr_mv_modifier_table`。本單位在 `src/life/main.c` 的定義註解寫出 `tile_attribute` 各 byte 的意義；`src/battle/battle.c` 的區域變數 `terrain_byte`、函式標頭與 Ghidra plate 屬於逐函式改寫，交給第 36 張。
3. 第 16 則（fd2_pathfind_record_destination_xy 註解把格 +2 的 0x40 說成 destination）：成立。這個位元在 tile map 的格 `battle_tile.flags`（object2_00053a4d 的版面），不在本單位的圖塊屬性表。0x146A1 `OR byte ptr [EAX],0x40` 對角色所在格寫入（fd2_paint_threat_overlay_for_team 0x145F4-0x1461B 以 runtime_char +0、+1 為座標呼叫 0x14625）；0x4E3B3-0x4E3C6 在格有 0x40 時把座標寫進 0x60073 指向處並把 0x60078 設 1，作用是讓搜尋結果不等於 0xFF。註解用詞交給第 36 張，位元遮罩交給持有這些紀錄的單位（見「交出的事項」）。
4. 第 46 則（0x80 是「AoE splash」還是「與角色相鄰」）：與角色相鄰的說法成立。fd2_mark_unit_and_adjacent_tiles（0x14625-0x146A6）對中心格的上下左右四格呼叫 0x146A7（0x1463D-0x14686，各自檢查地圖邊界），0x146CD `OR byte ptr [EAX],0x80`；中心格（角色所在）OR 0x40（0x146A1）。路徑搜尋 0x4E397-0x4E3A8 遇到 0x40 的格就拒絕進入（0x4E39A `TEST AL,0x40` 後跳到 0x4E1A4），遇到 0x80 的格把剩餘步數清成 0（0x4E3A2-0x4E3A6 `XOR CL,CL`），即「走進敵方角色相鄰格就停下」。所以 0x40 是「格上有角色」、0x80 是「與角色相鄰、進入後停止移動」，與法術範圍無關。這兩個位元屬於 `battle_tile.flags`，不是本單位的物件；交給持有這些紀錄的單位與第 36 張。
5. object2_000539a0「決定」表（0x121E2 的 0x4、0x12250 的 0x8 退回本單位）：成立，由本單位認領，寫成 `TILE_ATTR_ANIM_STEP_1`、`TILE_ATTR_ANIM_STEP_2`（0x12247-0x1225F、0x121E2-0x121E6）。
6. object3_00060000「交出的事項」（0x60060 `data_fd2_battle_pathfind_tile_cost_table_ptr` 存的是 0x53A69 的值，對方訂出版面後要跟著改）：成立。各呼叫點推入的是 `[0x53A69]`（例如 0x14191、0x14C16、0x18930），路徑搜尋讀的「每筆 4 byte 的 +1」正是 `tile_attribute.terrain_class`（0x4E170-0x4E182），再以它索引每種地形的移動消耗（0x4E188 `SUB CL,byte ptr [ESI+EAX]`）。該全域應改成 `tile_attribute *`；它是已 commit 單位的全域，交給編排者安排 object3_00060000 重看（見「交出的事項」）。
7. object2_00053a4d「交出的事項」（共用型別：「+0 起 6 byte 簽名、+6 起位移表」的資源緩衝區，含 0x53A5D）：對 0x53A5D 不成立。FDSHAP 圖塊組開頭 6 byte 不是簽名，而是圖塊寬、高、圖塊數（0x139B1 讀 +4 當圖塊數，0x139DE-0x139EC 寫回同樣的三個欄位）；本單位為它訂了 `tile_sheet_header`。其他全域（0x53A4D、0x53A6D、0x53AD1、0x53A81）是否也是同一種檔頭，本單位沒有讀它們的 asm，交給編排者（見「交出的事項」）。
8. base_work_area_geometry（0x2CD04 存進 0x53A5D 的緩衝區是工作區版面）：成立（0x2CD04-0x2CD11、0x2CD64-0x2CD6E），這是本單位把 0x53A5D 宣告成 `void *` 的依據之一。

## 重大翻案

- 0x53A5D 所指的 FDSHAP 圖塊組開頭 6 byte 不是「簽名」，而是圖塊寬、高與圖塊數三個 16 位元欄位：fd2_convert_battle_tiles_to_24px 在 0x139B1 讀 +4 當圖塊數，在 0x139DE-0x139EC 為新的圖塊庫寫入寬 24、高 24 與同一個圖塊數（object2_00053a4d 的紀錄把它與「6 byte 簽名 + 位移表」的資源歸成一類）。
- `fd2_mark_unit_and_adjacent_tiles` 與 `fd2_mark_tile_unit_adjacent` 標的不是法術範圍：中心格是角色所在位置、標 0x40（0x146A1），相鄰四格標 0x80（0x146CD）；路徑搜尋不能進入 0x40 的格（0x4E39A），走進 0x80 的格剩餘步數歸 0（0x4E3A2-0x4E3A6），是「敵方角色與其相鄰格」的阻擋標記。
- 0x53A5D 不只指向圖塊圖形：章節轉場選單把它指向 malloc(0x25680) 的工作區版面緩衝區（0x2CD04-0x2CD11、0x2CD69-0x2CD6E），地震法術與戰術總覽把它暫時換成沒有位移表的 24 像素展開圖塊庫（0x2158B、0x20050），所以 src/ 註解說的「同一個緩衝區的兩種索引方式」其實是三種不同的緩衝區。

## 交出的事項

- 給編排者（安排 object3_00060000 重看）：0x60060 `data_fd2_battle_pathfind_tile_cost_table_ptr` 存的是 `data_fd2_tile_attribute_flags_buffer_ptr`，應改成 `tile_attribute *`（本單位在 `src/include/battle.h` 新增的型別），`src/util/pathfnd.c` 以 byte 位移讀 +1 的寫法可改成 `terrain_class`；名稱中的 tile_cost_table 也與內容不符（它是圖塊屬性表，移動消耗另有一張以地形類別索引的表）。依據 0x4E170-0x4E188、0x14191／0x14C16 等呼叫點。
- 給編排者（共用型別）：object2_00053a4d 列的「6 byte 簽名 + 位移表」資源緩衝區中，0x53A5D 的 6 byte 是 `tile_sheet_header`（寬、高、圖塊數，0x139B1、0x139DE-0x139EC）。其他同樣以 `base + *(int32 *)(base + 6 + idx * 4)` 讀的緩衝區（0x53A4D、0x53A6D、0x53AD1、0x53A81 等）開頭 6 byte 是否也是寬、高、數量，本單位沒有核對；若要整批訂型別，`tile_sheet_header` 可以是共用的檔頭。
- 給持有下列紀錄的單位（rest_battle_btl_init、rest_spell_spellcin、rest_ui_menu_menufld 等）：fd2_convert_battle_tiles_to_24px 的配置長度與展開位移中的 6（0x139C2 `ADD EAX,0x6`、0x13A2A `ADD EAX,0x6`）是 `sizeof(tile_sheet_header)`，0x240（0x139BA-0x139BF 以移位算出的 × 0x240）是 `TILE_SIZE * TILE_SIZE`；`src/spell/spellcin.c` 第 96 行與 `src/ui_menu/menufld.c` 第 500 行的 `* 0x240 + 6` 同理。位移表讀法 `+ 6 + i * 4` 的 6 也是 `sizeof(tile_sheet_header)`（0x121F4、0x13A18、0x1ADAF）；fd2_blit_animated_tile_at_pos 的 `+ 10`（0x12B7A）是位移表第「圖塊編號 + 1」項（6 + 4）。
- 給持有下列紀錄的單位（rest_gfx_blittile、rest_gfx_rndscene，與持有 fd2_tick_tile_event_animations、fd2_find_tile_with_attribute_match、fd2_check_tile_event_post_action 紀錄的單位）：`tile_attribute.flags` 的其他位元適合加進本單位的 `enum tile_attribute_flag`（以詞彙補充請求提出）：0x08 在 fd2_blit_animated_tile_at_pos 的同義測試（0x12B5C，可寫 `TILE_ATTR_ANIM_STEP_2`）；0x10（0x121CB，圖塊編號加上 `data_fd2_graphics_chapter_ambient_palette_anim_idx / 2`，0x121CF-0x121DB）；0x80（0x12B6B，fd2_blit_animated_tile_at_pos 只重畫有這個位元的圖塊）；0x60／0x20（事件格的判斷，例如 `src/anim/aniwalk.c` 第 39 行、`src/battle/btl_aitg.c` 第 73 行、`src/battle/btl_turn.c` 第 254 行的 `& 0x60`）。
- 給持有 `battle_tile.flags` 位元紀錄的單位（object2_00053a4d 的交出事項已列出 0x40、0x80；params_battle_btl_aitg、rest_battle_btl_aitg、rest_util_pathfnd、rest_gfx_rndscene 等）：0x40 是「格上有角色」（0x146A1 寫入，0x4E39A 拒絕進入，0x4E3B6 搜尋目的），0x80 是「與角色相鄰，進入後停止移動」（0x146CD 寫入，0x4E3A2-0x4E3A6 清剩餘步數），命名時依此，不用 AoE 的說法。
- 給第 36 張（逐函式改寫）：`src/gfx/blittile.c` fd2_blit_animated_tile_at_pos 的標頭把格 +3 稱為 cursor-overlay flag（是 `battle_tile.range_mark`，0x12BD6-0x12BE0），又說讀了 +6 的 animation phase counter（沒有讀，0x12B47、0x12BD6）；`src/battle/battle.c` fd2_read_tile_attribute_at_pos 的區域變數 `terrain_byte` 與標頭的 terrain class（是格事件編號，0x12E6D-0x12E79；地形類別是輸出 +5 = `tile_attribute.terrain_class`），Ghidra plate 同；`src/util/pathfnd.c` fd2_pathfind_record_destination_xy 標頭的「destination」與「一步到達」（0x4E3B3-0x4E3C6）；`src/battle/btl_aitg.c` fd2_mark_unit_and_adjacent_tiles、fd2_mark_tile_unit_adjacent 與 `src/gfx/rndscene.c` fd2_paint_threat_overlay_for_team 的 AoE 用詞與函式名稱（0x14625-0x146D0、0x145CD-0x14623）；`src/spell/spellcin.c` 0x53A5D 定義旁、`src/ui_menu/menufld.c` 與 `src/anim/anicine.c` 標頭中「snapshot」「tile cache」的說法。fd2_read_tile_attribute_at_pos 的輸出區塊與 `tile_attribute` 同序（輸出 +4～+7 = 記錄 +0～+3），可在改寫時以欄位存取讀記錄。
- 給編排者（全域名稱）：`data_fd2_tile_attribute_flags_buffer_ptr` 指向整筆圖塊屬性記錄（`tile_attribute`），不只旗標；`data_fd2_portrait_sprite_cache` 快取的是 FDICON.B24 的 24×24 戰場角色精靈（每槽 12 格，讀者以「槽 × 12 + 面向 × 3 + 畫格」索引，0x1292C-0x12935），不是對話肖像，同一組的 `data_fd2_resource_portrait_cache_*`（0x539EC、0x53BDF、0x53B17）也一樣。本單位沒有改名，是否改名交命名一致性檢查決定。

## 套用

src/ 的修改是新增三個 struct 與兩組列舉、四個全域改型別、把字面值換成值相同的常數、改寫四段定義註解、一處讀取改成欄位存取。不改任何運算：每個讀取處都轉回 `(uint32)`，運算式的型別與原本相同；FD2.EXE 預期與套用前逐 byte 相同，以 `apply.py gate` 判定。任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。函式標頭註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位（object2_00053a4d 的套用可能已改過同一批檔案的相鄰行）。下文 NAME 指本單位四個全域名稱中的任一個：A = `data_fd2_battle_scene_tile_gfx_ptr`、B = `data_fd2_portrait_sprite_cache`、C = `data_fd2_vga_palette_data_ptr`、D = `data_fd2_tile_attribute_flags_buffer_ptr`。

1. `src/include/gfx.h`：
   - 在 `#pragma pack(1)` 區內、`sprite_scaler_loop_state` 的 `ASSERT_SIZE(sprite_scaler_loop_state, 6);` 之後、`#pragma pack()` 之前加入（前面空一行）：

```c
/* One entry of a VGA DAC palette as loaded from FDOTHER.DAT (pointed to by
 * data_fd2_vga_palette_data_ptr): 6-bit components, 0..VGA_DAC_COMPONENT_MAX,
 * written to the DAC data port in this order. */
typedef struct {
    uint8 r;   /* +0 */
    uint8 g;   /* +1 */
    uint8 b;   /* +2 */
} vga_dac_color;

ASSERT_OFFSET(vga_dac_color, r, 0);
ASSERT_OFFSET(vga_dac_color, g, 1);
ASSERT_OFFSET(vga_dac_color, b, 2);
ASSERT_SIZE(vga_dac_color, 3);

/* Header of a battle tile sheet. In the FDSHAP.DAT tile sheet it is followed
 * by tile_count 4-byte offsets, one per 24x24 RLE tile, counted from the start
 * of the sheet; fd2_convert_battle_tiles_to_24px builds a sheet with the same
 * header followed by tile_count unpacked TILE_SIZE x TILE_SIZE tiles. */
typedef struct {
    uint16 tile_width;    /* +0  TILE_SIZE */
    uint16 tile_height;   /* +2  TILE_SIZE */
    uint16 tile_count;    /* +4  tiles in the sheet */
} tile_sheet_header;

ASSERT_OFFSET(tile_sheet_header, tile_width,  0);
ASSERT_OFFSET(tile_sheet_header, tile_height, 2);
ASSERT_OFFSET(tile_sheet_header, tile_count,  4);
ASSERT_SIZE(tile_sheet_header, 6);
```

   - `extern uint32 data_fd2_battle_scene_tile_gfx_ptr;                                    /* 0x53A5D */` 改成 `extern void *data_fd2_battle_scene_tile_gfx_ptr;                                    /* 0x53A5D  FDSHAP.DAT tile sheet, an unpacked 24px tile sheet, or a work-area sized buffer */`。
   - `extern uint32 data_fd2_vga_palette_data_ptr;                            /* 0x53A65 */` 改成 `extern vga_dac_color *data_fd2_vga_palette_data_ptr;                     /* 0x53A65  base palette, VGA_DAC_ENTRY_COUNT entries */`。
2. `src/include/battle.h`：
   - 在 `/* ---- globals ---- */` 之前加入（前後各空一行；該處若已有其他單位新增的型別，加在它們之後）：

```c
/* Tile attribute record: FDSHAP.DAT resource tile_set_id * 2 + 1 holds one per
 * tile id of the tile sheet, pointed to by
 * data_fd2_tile_attribute_flags_buffer_ptr. fd2_read_tile_attribute_at_pos
 * copies the four bytes to bytes 4..7 of its output. */
#pragma pack(1)

typedef struct {
    /* flags: bit 0x10 advances the tile id by half the ambient palette phase;
     * bit 0x80 marks tiles redrawn by fd2_blit_animated_tile_at_pos; bits 0x60
     * give the event tile class. */
    uint8 flags;              /* +0 */ /* enum tile_attribute_flag */
    uint8 terrain_class;      /* +1  index of the terrain modifier tables and of the per-terrain movement costs */
    uint8 cinematic_terrain;  /* +2  background of the battle cinematics (BG.DAT resource) */
    uint8 reserved_03;        /* +3  only copied by fd2_read_tile_attribute_at_pos */
} tile_attribute;

ASSERT_OFFSET(tile_attribute, flags,             0);
ASSERT_OFFSET(tile_attribute, terrain_class,     1);
ASSERT_OFFSET(tile_attribute, cinematic_terrain, 2);
ASSERT_OFFSET(tile_attribute, reserved_03,       3);
ASSERT_SIZE(tile_attribute, 4);

#pragma pack()

/* Bits of tile_attribute.flags that animate a tile: the tile is drawn as
 * another tile id depending on data_fd2_graphics_bg_anim_flip_flag (0 or 1). */
enum tile_attribute_flag {
    TILE_ATTR_ANIM_STEP_1 = 0x04,  /* drawn as tile id + flip flag */
    TILE_ATTR_ANIM_STEP_2 = 0x08   /* drawn as tile id + 2 * flip flag */
};
```

   - `extern uint32 data_fd2_tile_attribute_flags_buffer_ptr;                 /* 0x53A69 */` 改成 `extern tile_attribute *data_fd2_tile_attribute_flags_buffer_ptr;         /* 0x53A69  indexed by tile id */`。
3. `src/include/rsrc.h`：
   - 在 `/* Types, constants, globals and prototypes of the src/rsrc/ subsystem. */` 之後、`/* ---- globals ---- */` 之前加入（前後各空一行；該處若已有其他單位新增的型別，加在它們之後）：

```c
/* Sprite cache filled by fd2_load_portrait_to_cache: the buffer starts with
 * a table of 4-byte offsets, PORTRAIT_CACHE_SLOT_FRAME_COUNT per cache slot,
 * each counted from the start of the buffer to one RLE sprite; the sprite
 * data of the cached slots follows the table. */
enum portrait_sprite_cache_layout {
    PORTRAIT_CACHE_SLOT_FRAME_COUNT  = 12,  /* sprites per cache slot */
    PORTRAIT_CACHE_SLOT_CAPACITY     = 40,  /* slots the offset table has room for */
    PORTRAIT_CACHE_OFFSET_TABLE_SIZE = PORTRAIT_CACHE_SLOT_CAPACITY * PORTRAIT_CACHE_SLOT_FRAME_COUNT * sizeof(int32)  /* 0x780: also where the sprite data starts */
};
```

   - `extern uint32 data_fd2_portrait_sprite_cache;                                    /* 0x53A61 */` 改成 `extern uint8 *data_fd2_portrait_sprite_cache;                                   /* 0x53A61  offset table, then sprite data */`。
4. 定義與註解：
   - `src/spell/spellcin.c`：從 ` * Battle scene tile-graphics buffer pointer (@ 0x53A5D).` 所在註解的 `/*` 起、到 `uint32 data_fd2_battle_scene_tile_gfx_ptr;` 為止，換成：

```c
/*
 * data_fd2_battle_scene_tile_gfx_ptr @ 0x53A5D  (.object2, pointer)
 *
 * Points, at different times, at one of three buffers:
 *   - the battle tile sheet, FDSHAP.DAT resource tile_set_id * 2: a
 *     tile_sheet_header, then one 4-byte offset per tile from the start of
 *     the sheet to its 24x24 RLE stream, tile = base + *(int32 *)(base + 6 +
 *     tile_id * 4);
 *   - an unpacked sheet returned by fd2_convert_battle_tiles_to_24px (the
 *     earthquake spell and the tactical overview swap it in and restore the
 *     tile sheet afterwards): the same header, then TILE_SIZE * TILE_SIZE
 *     bytes per tile;
 *   - a WORK_AREA_SIZE buffer with the work-area layout, used by the chapter
 *     transition menu.
 * Zero until the first load; freed and cleared by the cinematics and the
 * chapter transition.
 */
void *data_fd2_battle_scene_tile_gfx_ptr;
```

   - `src/rsrc/rsrc.c`：從 ` * data_fd2_portrait_sprite_cache @ 0x53A61 (zero-init BSS)` 所在註解的 `/* ---` 起、到 `uint32 data_fd2_portrait_sprite_cache;` 為止，換成：

```c
/* ----------------------------------------------------------------
 * data_fd2_portrait_sprite_cache @ 0x53A61 (zero-init BSS)
 *
 * Sprite cache of the units' 24x24 FDICON.B24 sprites: malloc(0x32A00) by
 * fd2_load_portrait_to_cache, or reloaded whole from FD2.TMP by
 * fd2_restore_portrait_cache_from_tmp; freed on teardown. The first
 * PORTRAIT_CACHE_OFFSET_TABLE_SIZE bytes are 4-byte offsets, one per sprite,
 * PORTRAIT_CACHE_SLOT_FRAME_COUNT per cache slot, each counted from the start
 * of the buffer; the sprite data of the slots follows:
 *   sprite = base + *(int32 *)(base + (slot * 12 + frame) * 4)
 * ---------------------------------------------------------------- */
uint8 *data_fd2_portrait_sprite_cache;
```

   - `src/life/main.c`：從 ` * data_fd2_vga_palette_data_ptr @ 0x53A65 -- base pointer of the loaded VGA` 所在註解的 `/*` 起、到 `uint32 data_fd2_vga_palette_data_ptr;` 為止，換成：

```c
/*
 * data_fd2_vga_palette_data_ptr @ 0x53A65  (.object2, pointer)
 *
 * Base palette: VGA_DAC_ENTRY_COUNT vga_dac_color entries loaded from
 * FDOTHER.DAT (resource 0 on the new-game, continue and load paths; the
 * cinematics and the ending load other palettes, some of them saving and
 * restoring the previous pointer). The palette routines read entry idx as
 * the source colour of their fade, flash and tint writes to the DAC. Zero
 * until the first load.
 */
vga_dac_color *data_fd2_vga_palette_data_ptr;
```

   - `src/life/main.c`：從 ` * data_fd2_tile_attribute_flags_buffer_ptr @ 0x53A69 -- base pointer of the` 所在註解的 `/*` 起、到 `uint32 data_fd2_tile_attribute_flags_buffer_ptr;` 為止，換成：

```c
/*
 * data_fd2_tile_attribute_flags_buffer_ptr @ 0x53A69  (.object2, pointer)
 *
 * Tile attributes of the current battle: FDSHAP.DAT resource
 * tile_set_id * 2 + 1, one tile_attribute per tile id of the tile sheet
 * (the low 10 bits of battle_tile.tile_word). Read by the tile compositor
 * (flags), fd2_read_tile_attribute_at_pos (all four bytes) and the path
 * search (terrain_class). Zero until the first load; reloaded with the tile
 * sheet.
 */
tile_attribute *data_fd2_tile_attribute_flags_buffer_ptr;
```

5. 指定（NAME 在等號左邊；右邊照下表改，右邊是 `0;` 的列不改）：

| 檔案與行 | NAME | 原文（等號右邊） | 改成 |
| --- | --- | --- | --- |
| `src/anim/anicine.c` 278、571 | A | `fd2_load_dat_resource(`（在下一行） | `(void *)fd2_load_dat_resource(` |
| `src/anim/anicine.c` 231、380 | A | `0;` | 不改 |
| `src/anim/anicine.c` 155、168 | C | `fd2_load_dat_resource(`（在下一行） | `(vga_dac_color *)fd2_load_dat_resource(` |
| `src/anim/aniend.c` 92、105、115、150、164、177、189、208、215、243 | C | `fd2_load_dat_resource(` | `(vga_dac_color *)fd2_load_dat_resource(` |
| `src/anim/aniend.c` 669、696 | C | `saved_palette_ptr;` | `(vga_dac_color *)saved_palette_ptr;` |
| `src/anim/aniend.c` 688 | C | `res_39;` | `(vga_dac_color *)res_39;` |
| `src/anim/anispell.c` 835 | A | `fd2_load_dat_resource(` | `(void *)fd2_load_dat_resource(` |
| `src/anim/anispell.c` 558 | A | `0;` | 不改 |
| `src/field/chend2.c` 463 | A | `fd2_load_dat_resource(` | `(void *)fd2_load_dat_resource(` |
| `src/field/chend2.c` 466 | D | `fd2_load_dat_resource(` | `(tile_attribute *)fd2_load_dat_resource(` |
| `src/field/chtrans.c` 311 | A | `0;` | 不改 |
| `src/field/chtrans.c` 335 | A | `(uint32)malloc(WORK_AREA_SIZE);` | `malloc(WORK_AREA_SIZE);` |
| `src/life/main.c` 395 | A | `fd2_load_dat_resource(`（在下一行） | `(void *)fd2_load_dat_resource(` |
| `src/life/main.c` 399 | D | `fd2_load_dat_resource(`（在下一行） | `(tile_attribute *)fd2_load_dat_resource(` |
| `src/life/main.c` 207、230、355 | C | `fd2_load_dat_resource(`（在下一行） | `(vga_dac_color *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 223、625 | B | `(uint32)malloc(0x32a00);` | `(uint8 *)malloc(0x32a00);` |
| `src/rsrc/rsrc.c` 329 | A | `fd2_load_dat_resource(` | `(void *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 332 | D | `fd2_load_dat_resource(` | `(tile_attribute *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 591 | C | `fd2_load_dat_resource(` | `(vga_dac_color *)fd2_load_dat_resource(` |
| `src/spell/spellcin.c` 74 | A | `(uint32)fd2_convert_battle_tiles_to_24px();` | `fd2_convert_battle_tiles_to_24px();` |
| `src/spell/spellcin.c` 137 | A | `orig_battle_scene_snapshot;` | `(void *)orig_battle_scene_snapshot;` |
| `src/spell/spellcin.c` 1095、1393 | A | `0;` | 不改 |
| `src/spell/spellcin.c` 1277、1524 | A | `fd2_load_dat_resource(` | `(void *)fd2_load_dat_resource(` |
| `src/ui_menu/menufld.c` 479 | A | `(uint32)fd2_convert_battle_tiles_to_24px();` | `fd2_convert_battle_tiles_to_24px();` |
| `src/ui_menu/menufld.c` 571 | A | `saved_tile_cache;` | `(void *)saved_tile_cache;` |
| `tests/include/fieldfix.h` 91 | C | `(uint32)g_ev_palette;` | `(vga_dac_color *)g_ev_palette;` |
| `tests/include/fieldfix.h` 123 | B | `0;` | 不改 |
| `tests/testglob.c` 503 | B | `(uint32)tg_pcache;` | `tg_pcache;` |
| `tests/testglob.c` 526 | D | `(uint32)tg_safe_tile_attr;` | `(tile_attribute *)tg_safe_tile_attr;` |
| `tests/testglob.c` 535 | B | `tg_saved_pcache;` | `(uint8 *)tg_saved_pcache;` |
| `tests/testglob.c` 538 | D | `tg_saved_tile_attr;` | `(tile_attribute *)tg_saved_tile_attr;` |

6. 不改的使用處：緊接在 `(void *)` 之後的 NAME 原樣保留（`free`、`fwrite`、`fread`、`memmove` 的引數）：A 在 `src/anim/anicine.c` 230、379，`src/anim/anispell.c` 557，`src/field/chtrans.c` 309，`src/gfx/rndmenu.c` 183，`src/spell/spellcin.c` 136、1094、1392，`src/ui_menu/menufld.c` 570；B 在 `src/anim/anicine.c` 377，`src/anim/anispell.c` 555，`src/field/chtrans.c` 317，`src/life/main.c` 428、443，`src/rsrc/rsrc.c` 346、471、626，`src/save/save.c` 427，`src/spell/spellcin.c` 1092，`src/ui_menu/promote.c` 625、867，`src/util/misc.c` 398，`tests/include/fieldfix.h` 122。與 0 比較的 `NAME != 0` 也不改：A 在 `src/field/chtrans.c` 308；B 在 `src/field/chtrans.c` 316，`src/life/main.c` 427，`src/rsrc/rsrc.c` 345，`src/save/save.c` 426，`src/ui_menu/promote.c` 624，`tests/include/fieldfix.h` 121。
7. 其餘的讀取：做完第 5、6 項之後，`src/` 與 `tests/` 的 `.c`、`.h` 中（註解、`src/include/` 的宣告、第 4 項的定義以外）剩下的每個 NAME 整字取代成 `(uint32)NAME`（例如 `*(int32 *)(NAME + 6 + i * 4)` 變成 `*(int32 *)((uint32)NAME + 6 + i * 4)`，函式引數 `NAME` 變成 `(uint32)NAME`，`saved = NAME;` 變成 `saved = (uint32)NAME;`）。`src/battle/btl_init.c` 第 469 行另依第 8 項處理，不在此列。每個檔的處數與行：
   - A（20 處）：`src/anim/anicine.c` 2（281、574）、`src/anim/anispell.c` 1（836）、`src/battle/btl_init.c` 2（483、484）、`src/field/chend2.c` 1（465）、`src/field/chtrans.c` 1（347）、`src/gfx/blittile.c` 2（111、112）、`src/gfx/rndscene.c` 2（1560、1562）、`src/gfx/rndstat.c` 2（829、830）、`src/life/main.c` 1（398）、`src/rsrc/rsrc.c` 1（331）、`src/spell/spellcin.c` 4（73、96、1279、1526）、`src/ui_menu/menufld.c` 2（478、499）。
   - B（30 處）：`src/anim/anicombt.c` 4（81、82、373、374）、`src/gfx/rndmenu.c` 14（162、164、203 兩處、422、424、535、537、775、777、887、889、1011、1012）、`src/gfx/rndscene.c` 5（327、548、549、668、669）、`src/gfx/rndstat.c` 2（858、859）、`src/rsrc/rsrc.c` 4（225、228、244、248）、`tests/testglob.c` 1（478）。
   - C（26 處）：`src/anim/anicine.c` 2（158、171）、`src/anim/aniend.c` 11（94、107、117、152、166、179、191、210、217、245、667）、`src/gfx/palette.c` 9（89、94、99、151、156、161、322、327、332）、`src/life/main.c` 3（210、233、358）、`src/rsrc/rsrc.c` 1（593）。
   - D（18 處）：`src/battle/battle.c` 1（590）、`src/battle/btl_aisc.c` 2（283、526）、`src/battle/btl_aitg.c` 7（444、453、461、491、523、589、705）、`src/field/chend2.c` 1（468）、`src/gfx/blittile.c` 1（103）、`src/gfx/rndscene.c` 1（1546）、`src/life/main.c` 1（402）、`src/rsrc/rsrc.c` 1（334）、`src/ui_menu/menu.c` 2（371、391）、`tests/testglob.c` 1（481）。
   做完後每個 NAME 在程式碼中只剩宣告、定義、第 5 項的指定左邊、第 6 項的使用處與第 8 項的一處。
8. 欄位存取與常數（第 7 項之後；只改下面寫的片段）：
   - `src/battle/btl_init.c` 第 469 行：`tile_count = *(uint16 *)(data_fd2_battle_scene_tile_gfx_ptr + 4);` 改成 `tile_count = ((tile_sheet_header *)data_fd2_battle_scene_tile_gfx_ptr)->tile_count;`（gate 若因這一行不是 identical，改成 `tile_count = *(uint16 *)((uint32)data_fd2_battle_scene_tile_gfx_ptr + offsetof(tile_sheet_header, tile_count));` 再試；兩種都不 identical 就還原成 `*(uint16 *)((uint32)data_fd2_battle_scene_tile_gfx_ptr + 4)` 並回報）。
   - `src/gfx/rndscene.c` fd2_composite_battle_tile_map（第 1548 行）：`if ((tile_attr_flags & 8) != 0) {` 改成 `if ((tile_attr_flags & TILE_ATTR_ANIM_STEP_2) != 0) {`；第 1555 行：`} else if ((tile_attr_flags & 4) != 0) {` 改成 `} else if ((tile_attr_flags & TILE_ATTR_ANIM_STEP_1) != 0) {`。同一段的 `& 0x10` 不是本單位的候選，不改。
   - `src/rsrc/rsrc.c` fd2_load_portrait_to_cache：第 225 行 `+ 0x780), 1, data_size,` 改成 `+ PORTRAIT_CACHE_OFFSET_TABLE_SIZE), 1, data_size,`；第 229 行 `+ 0x780;` 改成 `+ PORTRAIT_CACHE_OFFSET_TABLE_SIZE;`；第 231 行 `data_size + 0x780;` 改成 `data_size + PORTRAIT_CACHE_OFFSET_TABLE_SIZE;`。函式標頭中的 0x77F、0x780 不動。
9. Ghidra 資料定義缺陷：ghidra.tsv 的 142 筆 `undef:` 缺陷都是四個位址沒有定義資料、4 byte 存取落在預設 1 byte 單位之外。`ghidra_apply.py` 依「全域型別」表在四個位址定義 4 byte 的指標型別後全部消失；沒有需要寫例外的缺陷。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00053a5d | data_fd2_battle_scene_tile_gfx_ptr | 同名 |  | 00010955, 000121ec |
| 00053a61 | data_fd2_portrait_sprite_cache | 同名 |  | 000110b0, 0001292c |
| 00053a65 | data_fd2_vga_palette_data_ptr | 同名 |  | 0001013e, 00011d87 |
| 00053a69 | data_fd2_tile_attribute_flags_buffer_ptr | 同名 |  | 0001096f, 00012247 |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:m:b:expr:INT_ADD+0x4+? | 0x4 | 1 | TILE_ATTR_ANIM_STEP_1 | 00012247-0001224c, 000121e2-000121e6 | tile_attribute.flags 的位元：圖塊編號加上翻轉旗標 |
| m:b:m:b:expr:INT_ADD+0x4+? | 0x8 | 1 | TILE_ATTR_ANIM_STEP_2 | 00012247-00012252, 00012258-0001225f | tile_attribute.flags 的位元：圖塊編號加上翻轉旗標 × 2 |
| m:g:data_fd2_portrait_sprite_cache | 0x780 | 1 | PORTRAIT_CACHE_OFFSET_TABLE_SIZE | 0001102e, 000110d1-000110d8, 000110eb, 00011105-0001110b | 快取開頭位移表的長度，也是第一筆精靈資料的起點 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:000139b1:R | tile_sheet_header.tile_count | 圖塊組檔頭 +4 的圖塊數，當配置大小與迴圈上限 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001102e:1 | PORTRAIT_CACHE_OFFSET_TABLE_SIZE | 快取開頭位移表的長度，也是第一筆精靈資料的起點 |
| I:000121e2:1 | TILE_ATTR_ANIM_STEP_1 | tile_attribute.flags 的位元：圖塊編號加上翻轉旗標 |
| I:00012250:1 | TILE_ATTR_ANIM_STEP_2 | tile_attribute.flags 的位元：圖塊編號加上翻轉旗標 × 2 |
| M:000139b1:R | tile_sheet_header.tile_count | 圖塊組檔頭 +4 的圖塊數，當配置大小與迴圈上限 |
