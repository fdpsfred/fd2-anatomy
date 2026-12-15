# object2_00053a4d
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是資料區 .object2 的 0x53A4D～0x53A5C，共 16 byte：四個未初始化的指標全域，都指向從 DAT 資源檔載入的緩衝區。四個全域保留原名；後三個改成指標型別，所指的版面在 src/ 還沒有型別，本單位訂出四個 struct（tile map 與它的格、章節戰場設定區塊與它的三種記錄、出場位置表）與兩組列舉。第一個（0x53A4D）維持 `uint32`，理由見第 1 項。

**1. `data_fd2_cursor_highlight_sprite_sheet_ptr`（0x53A4D）：維持 `uint32`。** 指向 FDOTHER.DAT 資源 1（main 0x25C7D-0x25C92 載入後寫回）。這個資源的版面是：+0 uint16 寬 24、+2 uint16 高 24、+4 uint16 sprite 數，+6 起每個 sprite 一個 4 byte 位移，位移從緩衝區起點算到每個 24×24 RLE 圖塊。依據是實檔：fd2_load_dat_resource 以「資源編號 × 4 + 6」定位檔內的位移表項（0x11213-0x1121F），fd2_game_files/FDOTHER.DAT 的第 1 項指到檔內 0x4A6（到第 2 項的 0xD61 為止），那裡開頭是 `18 00 18 00 14 00`（寬 24、高 24、20 個 sprite），+6 起的第 0 項位移是 0x56，正好是 6 + 20 × 4。程式只從 +6 起查表（0x12783 `ADD EDX,[EDX+EAX*4+6]`），沒有任何指令讀開頭這 6 byte。檔案開頭的「LLLLLL」是 DAT 檔本身的簽名，不在這個資源裡。這 6 byte 與 object2_00053a5d 為 FDSHAP 圖塊組訂的 `tile_sheet_header`（寬、高、數量，0x139B1、0x139DE-0x139EC）同形，但本全域維持 `uint32`，不在這裡套用該型別。三個讀者（0x12779-0x12783、0x31F27-0x31F2D、0x3412C）都以「起點 + 位移表第 i 項」取得圖塊來源。依版面它應該是指標，但宣告成任何指標型別後，fd2_blit_24x24_at_window_relative_pos 都無法編出原本的指令：原版與目前的重建版是先讀全域、再讀參數（0x12779 `MOV EDX,[0x53A4D]`、0x1277F `MOV EAX,[ESP+0x14]`、0x12783 `ADD EDX,[EDX+EAX*4+6]`），全域是指標時 Watcom 9.5a 一律把參數的讀取排到全域之前；位址部分以指標運算寫的 22 種寫法（位移寫成 `+ 6 + idx * 4`、`+ (6 + idx * 4)`、`[idx]` 索引、`&...[...]`、加法交換、`int32`／`uint32` 讀取等）都是這兩條指令對調；位址部分以 `(uint32)`／`(int)` 轉回整數的 7 種寫法不再共用同一次讀取、也不再把位移併進定址模式（多出 `ADD EAX,6`、`SHL EDX,2` 與第二次讀全域）；拆成兩個敘述的 2 種寫法改變了暫存器配置與堆疊區域變數。唯一編得回原樣的寫法是把全域當整數重讀（`*(uint32 *)&data_fd2_cursor_highlight_sprite_sheet_ptr`），那是對全域取址的型別雙關，不比整數宣告清楚。這個全域所指的資源型別本來就要交給一個單位整批訂（同樣「6 byte 檔頭 + 位移表」、以 `base + 6 + idx * 4` 查表的緩衝區還有 `data_fd2_tile_anim_table_base`、`data_fd2_battle_scene_tile_gfx_ptr`、`data_fd2_resource_portrait_sheet_ptr` 等，src/gfx/blitspr.c、blittile.c、rndscene.c 都以 `base + 6 + idx * 4` 讀位移表），所以本單位不改它的型別，只改寫定義註解，把上述 codegen 限制交給那個單位（見「交出的事項」）。這些全域開頭 6 byte 是否都是寬、高、數量的檔頭，本單位只核對了 0x53A4D（上述實檔），其餘要由那個單位逐一核對。

**2. `data_fd2_battle_tile_map_ptr`（0x53A51）：`battle_tile_map *`。** 指向 FDFIELD.DAT 資源「章節 × 3」（0x1090C-0x10920）。新增於 `src/include/battle.h`（Ghidra `/fd2/battle`）：

```c
typedef struct {
    uint16 tile_word;   /* +0 */
    uint8  flags;       /* +2 */
    uint8  range_mark;  /* +3 */
} battle_tile;           /* 4 byte */

typedef struct {
    int16 width;         /* +0 */
    int16 height;        /* +2 */
    battle_tile tiles[1];/* +4，實際有 width × height 格 */
} battle_tile_map;       /* sizeof 8（header 加一格）*/
```

- `width`／`height` 是有號 16 位元：載入後兩處都以 `MOVSX` 讀出（0x10925、0x1092E；0x10221、0x1022A）再存進 `data_fd2_battle_map_width_tiles`／`data_fd2_battle_map_height_tiles`。fd2_battle_reset_tile_transient_state 只讀兩者的低 byte（0x4DC07、0x4DC09），與 16 位元的版面不衝突。
- 格陣列從 +4 起、每格 4 byte、逐列存放：fd2_read_tile_attribute_at_pos 以 (y × 寬 + x) × 4 + 起點 + 4 取格（0x12E4E-0x12E64），fd2_battle_reset_tile_transient_state 從 +4 起每格加 4 走 寬 × 高 格（0x4DC0C-0x4DC2D）。
- `tile_word`：0x12E67 以 word 讀出、0x12E6A 只留低 10 bit（`AND BH,0x3`）當圖塊編號，再 ×4 索引圖塊屬性表（0x12E7D-0x12E8B）；bit 10～15 是戰鬥中暫存的資料，0x4DC21-0x4DC27 把它清掉。
- `flags`：低 5 bit 是格事件編號（0x12E6D-0x12E79 取 `AND 0x1F` 交給呼叫者），bit 5～7 是戰鬥中的暫存標記，0x4DC18-0x4DC1E 只保留低 5 bit；0x40 由 0x10CF7 測試（出場時跳過這種格），0x80 由 fd2_mark_tile_unit_adjacent 設定。
- `range_mark`：移動或攻擊範圍標記，0xFF 表示不在範圍內（0x4DC13-0x4DC15 清成 0xFF；0x14B57 等與 0xFF 比較）。
- 格陣列宣告成一個元素的陣列，讓 `tiles` 的位移 4 成為版面的一部分；`ASSERT_SIZE(battle_tile_map, 8)` 斷言的是「header 加一格」，註解寫明實際長度依章節而定。

這個全域另外被當成狀態旗標：章節轉場、招募、確認入隊等畫面在顯示對話前寫入 1、結束後寫回 0（0x2CC67/0x2CC78、0x2D105/0x2D124、0x31D7A/0x31D90、0x31E54/0x31E68）。對話程式以無號比較 `≤ 1` 判斷「沒有戰場可重畫」（0x1981B、0x19A09、0x19B56 跳過戰場重繪；0x19C4B 改成整個畫面複製），以「不是 0」選用戰場中的版面（0x16C7C 選游標位移、0x19BA4／0x19C0A 選鏡像畫法）。所以 1 的意思是「沒有載入 tile map，但對話照戰場中的版面顯示」。新增 `enum battle_tile_map_ptr_mark { BATTLE_TILE_MAP_DIALOG_ONLY = 1 }`；寫入寫成 `(battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY`，比較寫成 `BATTLE_TILE_MAP_DIALOG_ONLY < (uint32)data_fd2_battle_tile_map_ptr` 與 `(uint32)data_fd2_battle_tile_map_ptr > (uint32)BATTLE_TILE_MAP_DIALOG_ONLY`（兩者都是無號的「大於 1」，對應原版的 `CMP dword ptr [0x53A51],1`／`JBE` 跳過：0x1981B、0x19A09、0x19B56、0x19C4B）。所有解參考都是 tile map 的版面，1 只是不會被解參考的記號值，所以型別是 `battle_tile_map *` 而不是 `void *`。

加在格位址上的常數改用版面寫：0x7（起點 + 7 是第 0 格的 `range_mark`）寫成 `offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)`；格指標每次前進 4 寫成 `sizeof(battle_tile)`。以「起點 + 格序 × 4」再加常數取一格時，加 4 是格的起點（`offsetof(battle_tile_map, tiles)`：0x122CA、0x12B44、0x12E64，之後以 [reg] 讀 `tile_word`、[reg+2] 讀 `flags`），加 6 是該格的 `flags`（`offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)`：0x1469E `OR byte ptr [EAX],0x40`、0x146CA `OR byte ptr [EAX],0x80`），加 7 是該格的 `range_mark`（0x1471E，0x14733 寫入）。這些都是編譯期常數，摺成同一個立即數。

**3. `data_fd2_tile_event_data_table_ptr`（0x53A55）：`chapter_battle_setup *`。** 指向 FDFIELD.DAT 資源「章節 × 3 + 1」（0x108F0-0x10907），讀檔時改指向 malloc(0x8A3) 後從存檔複製的同一份資料。新增於 `src/include/field.h`（Ghidra `/fd2/field`）：

| 位移 | 長度 | 欄位 | 型別 | 依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 1 | `tile_set_id` | `uint8` | ×2、×2+1 當 FDSHAP.DAT 資源編號，載入圖塊圖形與圖塊屬性（0x1093C-0x1095B） |
| +0x01 | 1 | `party_slot_count` | `uint8` | 我方出場欄位數：寫進 0x53BE7 與 0x53BEB（0x10987-0x1099A），是 0x10AD9 填我方 runtime_char 迴圈的次數 |
| +0x02 | 1 | `spawn_record_count` | `uint8` | 出場紀錄數：寫進 0x53BE3（0x10991-0x10995），是 0x10BCC 走出場紀錄的上限，也是我方出場位置在出場位置表中的起點（0x10A5B） |
| +0x03 | 0x30 | `turn_events[CHAPTER_TURN_EVENT_COUNT]` | `chapter_turn_event[16]` | 0x1A828-0x1A85A 以 i × 3 + 3 走 16 項 |
| +0x33 | 0x20 | `step_events[CHAPTER_TILE_EVENT_COUNT]` | `tile_step_event[16]` | 0x13A74-0x13A83 以（格事件編號 − 1）× 2 + 0x33 取一項 |
| +0x53 | 0x30 | `pickups[CHAPTER_TILE_EVENT_COUNT]` | `drop_record[16]` | 0x191C4-0x191D0、0x13CBF-0x13CD6 以格事件編號 × 3 + 0x53 取一項 |
| +0x83 | 0x820 | `spawn_records[CHAPTER_SPAWN_RECORD_CAPACITY]` | `char_spawn_record[80]` | 0x10D6C-0x10D79、0x10BD4-0x10BE4 以索引 × 0x1A + 0x83 取一筆 |

總長 0x8A3，等於讀檔時 malloc 與複製的長度（main.c 的 `malloc(0x8A3)`、`memmove(..., 0x8A3)`），也等於最大的章節資源（第 15、21、27 章 2211 byte）。

- `chapter_turn_event`（3 byte）：`turn`（+0，觸發回合，0x1A840 以 `MOVZX` 零擴展後在 0x1A844 與 dword 的 `data_fd2_battle_turn_counter` 比較相等（0x1A84A `JNZ`），asm 沒有任何地方特別處理 0xFF；出貨資料中有些項目是 0xFF，那只是資料中的值，註解照實寫、不寫成程式語意；劇情處理函式改寫它來排定事件，例如 0x34AB4、0x359BB）、`handler_idx`（+1，0x1A854-0x1A85A 以它索引 `data_fd2_chapter_event_handler_table` 呼叫）、`phase`（+2，0x1A84C 與 fd2_fire_chapter_turn_events_for_phase 的參數比較）。
- `tile_step_event`（2 byte）：`handler_idx`（+0，0xFF 為沒有；0x13A87-0x13A95 不是 0xFF 時寫進 `data_fd2_battle_ai_post_action_consequence_idx`）、`trigger`（+1，0x13A8F 與 fd2_check_tile_event_post_action 的第 3 個參數比較；src/ 註解說 0 是走進格子、1 是在格子上行動）。
- `pickups` 的元素用既有的 `drop_record`（common.h）：版面相同（種類 byte + 16 位元參數），種類的意義也相同：0 是道具（0x191D5 為 0 時把參數當道具 ID，0x19237-0x19239 交給 fd2_add_item_to_inventory）、1 是金錢（0x19429、0x194E3-0x194E8 加到金錢）、其他值以參數索引 `data_fd2_battle_ai_post_action_consequence_table`（0x1950E-0x19511），與 `DROP_EVENT` 用同一張表；而且 fd2_enemy_turn_action_dispatcher 把種類小於 2 的撿取項目原樣複製進 `runtime_char.drop`（0x13CDD-0x13CEC）。
- `char_spawn_record`（0x1A byte）的欄位依 fd2_init_runtime_char_for_battle（0x10D6C-0x10FCB）：`team`（+0x00，0x10D92 → runtime_char +0x06）、`char_id`（+0x01，0x10D7F、0x10DA4，≥ 0x44 時減 `UNIT_ID_BASE` 查敵方資料）、`ai_tile_event`（+0x02，0x10FC8 → runtime_char +0x3D `ai_tile_event`）、`reserved_03`（+0x03，沒有讀取）、`level`（+0x04，0x10D8A）、`item_ids[INVENTORY_SLOT_COUNT]`（+0x05～+0x0C：+0x05 不是 0xFF 時第 0、1 格放 +0x05、+0x06，否則第 0 格放 +0x06、第 1 格空，0x10F06-0x10F31；第 2～7 格放 +0x07 + i，0x10F35-0x10F69）、`spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1]`（+0x0D～+0x10，0x10F7F-0x10F8D 以 memmove 4 byte 複製到 runtime_char +0x1A，第 5 個 byte 由 0x10F99 清成 0）、`ai_class`（+0x11 → +0x34）、`ai_param1`（+0x12 → +0x35）、`ai_param2`（+0x13 → +0x36）（0x10FB6-0x10FC5）、`reserved_14`（+0x14，沒有讀取）、`spawn_group`（+0x15，fd2_load_chapter_portraits_and_dump_tmp 只建立這個值等於其參數的紀錄，0x10BE4-0x10BEA）、`drop`（+0x16，`drop_record`，0x10FA8-0x10FB2 原樣複製到 runtime_char +0x31／+0x32）、`reserved_19`（+0x19，沒有讀取）。
- `CHAPTER_TURN_EVENT_COUNT`、`CHAPTER_TILE_EVENT_COUNT` 都是 16：前者是 0x1A828 的迴圈上限；後者由版面決定（+0x33～+0x52 與 +0x53～+0x82 恰好各 16 項）。`CHAPTER_SPAWN_RECORD_CAPACITY` 是 80：（0x8A3 − 0x83）/ 0x1A。
- 名稱：`data_fd2_tile_event_data_table_ptr` 所指的區塊不只格事件，也包含回合事件與出場紀錄，所以型別名取 `chapter_battle_setup`。全域本身不改名：它出現在 src/ 31 個檔與多個工具的資料中，改名只換名稱、不改正確性，留給命名一致性檢查決定（見「交出的事項」）。

**4. `data_fd2_chapter_char_spawn_pos_table`（0x53A59）：`char_spawn_pos_table *`。** 指向 FDFIELD.DAT 資源「章節 × 3 + 2」（0x108CD-0x108EB），角色就位後釋放並清 0（0x10B24-0x10B32、0x10C01-0x10C0F）。程式只以「起點 + 索引 × 6」再讀 +2、+4 的 byte（0x10C85-0x10C9B；0x10A5B-0x10A86 以「出場紀錄數 + k」為索引、每筆加 6）。實際資料（fd2_game_files/FDFIELD.DAT 的 33 份資源全部檢查）的格式是「16 位元筆數 + 筆數 × 6 byte 記錄」，每筆是 16 位元的 x、y 與角色編號：33 份資源的筆數都等於（長度 − 2）/ 6，都等於（+1 我方欄位數 + +2 出場紀錄數）以上，x、y 都小於 256，前「出場紀錄數」筆的第三個 word 全部（1887 筆）等於對應出場紀錄的 `char_id`。所以「起點 + 索引 × 6 + 2」就是第「索引」筆記錄的 x。新增於 `src/include/rsrc.h`（Ghidra `/fd2/rsrc`）：

```c
typedef struct {
    uint16 x;        /* +0  read as its low byte */
    uint16 y;        /* +2  read as its low byte */
    uint16 char_id;  /* +4  never read */
} char_spawn_pos;    /* 6 byte */

typedef struct {
    uint16 count;              /* +0  never read */
    char_spawn_pos positions[1];/* +2，實際有 count 筆 */
} char_spawn_pos_table;        /* sizeof 8 */
```

x、y 宣告成 `uint16` 是依資料檔的版面；程式只讀它們的低 byte（`MOVZX ... byte ptr`），src/ 的 byte 讀法不變。

**5. 不屬於本物件的必要候選**：0x4770／0x47A0 是對話文字區內的游標位移，歸持有 fd2_wait_for_input_dialog_with_blink（src/input/input.c）的 rest_input_input；游標 sprite 表的 sprite 索引 0（0x122EF）是 fd2_blit_24x24_at_window_relative_pos 第 3 個參數的值，歸 param_fd2_blit_24x24_at_window_relative_pos；FDOTHER.DAT 資源編號 1（0x25C7D）是 fd2_load_dat_resource 第 3 個參數的值，歸 param_fd2_load_dat_resource。

## 型別、長度、邊界與依據

- 範圍：0x53A4D～0x53A5C，四個 4 byte 的未初始化全域，依序 0x53A4D、0x53A51、0x53A55、0x53A59；前一個全域在 0x53A49（`data_fd2_large_game_state_buffer_ptr`），後一個在 0x53A5D（`data_fd2_battle_scene_tile_gfx_ptr`）。ghidra.tsv 的 141 筆缺陷全部是對這四個位址的 4 byte 存取（0x53A4D 5 筆、0x53A51 83 筆、0x53A55 39 筆、0x53A59 14 筆），沒有從中段開始或超過 4 byte 的存取。
- 0x53A4D 的 5 筆存取：0x25C7F 讀（舊值當 fd2_load_dat_resource 的第 2 個參數）、0x25C92 寫、0x12779、0x31F27、0x3412C 讀。
- 0x53A51：載入 0x1090D-0x10920、0x10209-0x1021C、chend2 的 FDFIELD 0x45；解參考 0x10925、0x1092E（`MOVSX` word）、0x12E5C-0x12E6D（格的 word 與 byte）、0x10CF2-0x10CF7（`[EDI+EAX+6]` 格旗標）、0x14B2B-0x14B57（+7 起每格加 4）；記號值 1 的寫入 0x2CC67、0x2D105、0x31D7A、0x31E54，比較 0x1981B、0x19A09、0x19B56、0x19C4B（`CMP ...,1` 後 `JBE`）。
- 0x53A55：載入 0x108F4-0x10907、0x1016F-0x10193；解參考 0x1093C、0x10987、0x10991、0x1A831-0x1A854、0x13A77-0x13A83、0x191BE-0x191D0、0x19344-0x19357（寫回撿取參數 word）、0x10D71-0x10D92、0x10BD7-0x10BE4、劇情處理函式的回合欄位寫入（0x34AB4 等 13 處）。
- 0x53A59：載入 0x108D8-0x108EB、0x10157-0x1016A、0x10454-0x10462、0x10BAF-0x10BC2；解參考 0x10C8A-0x10C9B、0x10A62-0x10A86；釋放 0x10B24-0x10B32、0x10C01-0x10C0F。
- 版面的斷言值取自 asm 的存取位移（上一節各欄位的依據），總長取自 0x8A3（`chapter_battle_setup`）與每筆的乘數 0x1A（0x10D6C、0x10BD4）、6（0x10C85、0x10A5B、0x10A97）、4（0x12E59、0x4DC2A）。
- `pickups` 以格事件編號直接索引、`step_events` 以（編號 − 1）索引，asm 都沒有上限檢查（0x13A6B-0x13A7F、0x191C4-0x191D0）。格事件編號是 5 bit（最大 0x1F），超過 16（撿取）或 17（後續處理）就會讀到下一張表；實際資料中 33 張 tile map 的格事件編號最大是 12，所以出貨的資料不會越界。這是資料的性質，不需要常數或例外。
- 記號值 `BATTLE_TILE_MAP_DIALOG_ONLY` 是 enum 常數；它參與的比較在原版都是無號（`JBE`），src/ 的另一邊是轉成 `uint32` 的 `data_fd2_battle_tile_map_ptr`，也是無號比較。

### 改成指標後的讀取寫法（codegen 依據）

全域從 `uint32` 改成指標後，Watcom 9.5a 對讀取的編法依寫法而不同；下列規則是以 build_fd2 的正式設定，在 src/ 的複本上套用本紀錄「套用」一節後建置、逐函式與套用前的建置比對反組譯得到的（比對時把資料位址換成符號名）：

- **整數加法併進記憶體運算元**：原本 `NAME + 變數項` 編成 `ADD reg,[全域]`（例如 0x14B31 一帶）。寫成 `(uint32)NAME + 變數項` 保持這個編法；寫成 `(uint8 *)NAME + 變數項` 會先 `MOV reg,[全域]` 再相加、或改用 `[reg+reg*4+k]` 定址，函式變長或改變指令（試過的建置中 fd2_mark_char_occupant_tiles_for_team、fd2_mark_tile_unit_adjacent、fd2_tick_tile_event_animations 等 13 個函式因此改變）。所以位移以變數項開頭的讀取一律寫 `(uint32)NAME`。
- **常數位移併進定址模式**：原本 `*(T *)(NAME + k)` 編成 `MOV reg,[全域]` 加 `[reg+k]`。寫成 `(uint32)NAME + k` 時，指標轉整數的結果不再併進定址模式（多一條 `ADD reg,k`，套用者回報 fd2_chapter_event_handler_3e 等 11 個劇情處理函式、fd2_load_save_and_init_engine、fd2_load_chapter_battle_data、fd2_render_recruitment_select_screen、fd2_paint_cursor_overlay_pattern 因此改變）；寫成欄位存取或 `(uint8 *)NAME + k` 則與原本相同。所以位移以常數開頭的讀取寫欄位（有對應欄位時）或 `(uint8 *)NAME`。fd2_compute_aoe_targets 的起點加 7（src/battle/btl_aitg.c，0x14870-0x14876，結果存進區域指標 `range_mark`、不直接解參考）也寫成 `(uint8 *)data_fd2_battle_tile_map_ptr + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark))`，編出的 `MOV EBX,[全域]`、`ADD EBX,7` 與原版相同。
- **fd2_fire_chapter_turn_events_for_phase**：原版每一項先 `MOV ECX,[全域]`（0x1A831）、算出 i × 3 後 `ADD EAX,ECX`（0x1A83E），再以 `[EAX+3]`、`[EAX+5]`、`[EAX+4]` 讀該項三個 byte。寫成欄位存取 `data_fd2_tile_event_data_table_ptr->turn_events[i].turn`（`phase`、`handler_idx` 同）編出的指令與原版逐條相同；寫成 `(uint8 *)((uint32)NAME + i * 3)` 是 `ADD EAX,[全域]`，少了 0x1A831 那一條；以區域指標取 `&NAME->turn_events[i]` 則先算 `LEA EAX,[ECX+3]` 再加 i × 3，多一條。
- 與 0 比較（`NAME == 0`、`!= 0`）、整個指標當 `(void *)`／`(uint8 *)`／`(int16 *)` 用、當 `uint32` 參數傳遞（寫 `(uint32)NAME`）都與原本相同。
- 結果：以上寫法建置的 FD2.EXE 與套用前相比，每個函式的長度都相同，指令只差 29 個未初始化全域在各自模組內換位造成的位址（rsrc.c、dialog 一帶、AI 最佳目標、選單游標、尋路等模組的 BSS；包含 fd2_play_dialog_open_animation 中對 `data_fd2_dialog_frame_layer_save_buffer_ptrs` 取址的一個立即數）。換位與 FD2.EXE 是否合格由套用者的 `apply.py gate` 判定。0x53A4D 維持 `uint32` 的原因見「設計」第 1 項。

## 全域型別

| 位址 | 全域 | 型別 | 依據 |
| --- | --- | --- | --- |
| 00053a4d | data_fd2_cursor_highlight_sprite_sheet_ptr | uint32 | 00025c7f-00025c92, 00012779-00012783, 00031f27-00031f2d, 0001277f |
| 00053a51 | data_fd2_battle_tile_map_ptr | battle_tile_map * | 0001090d-0001092e, 00012e5c-00012e6d, 00014b2b-00014b57, 0004dc02-0004dc2d, 00031e54, 0001981b |
| 00053a55 | data_fd2_tile_event_data_table_ptr | chapter_battle_setup * | 000108f4-00010907, 0001093c, 00010987-00010995, 0001a831-0001a85a, 00013a77-00013a83, 000191be-000191d0, 00010d6c-00010d92 |
| 00053a59 | data_fd2_chapter_char_spawn_pos_table | char_spawn_pos_table * | 000108d8-000108eb, 00010c85-00010c9b, 00010a5b-00010a86 |

## 後續事項

1. 第 35 則（fd2_check_tile_event_post_action 的 terrain_class）：成立。0x13A6B 讀的是 fd2_read_tile_attribute_at_pos 輸出區塊 +2 的 word，該函式在 0x12E6D-0x12E79 寫入的是格 `flags` 的低 5 bit（格事件編號），不是地形類別；0x13A70-0x13A83 以（編號 − 1）× 2 + 0x33 取 `step_events` 的一項。本單位改寫 `src/life/main.c` 中 `data_fd2_tile_event_data_table_ptr` 定義的註解（見「套用」），不再出現 terrain_class；`src/battle/btl_turn.c` 的區域變數名 `terrain_class` 與函式標頭屬於逐函式改寫，交給第 36 張（見「交出的事項」）。
2. 第 36 則（+0x33 與 +0x53 兩張表是否重疊、有多少項）：兩張表不重疊，各 16 項。+0x33～+0x52 是 16 項 2 byte 的 `step_events`，+0x53～+0x82 是 16 項 3 byte 的 `pickups`，+0x83 起是 0x1A byte 的出場紀錄（0x10D79 `LEA ESI,[EAX+0x83]`），三者合起來正好填滿 0x83 byte 的開頭。asm 沒有檢查格事件編號的上限（0x13A6B-0x13A7F、0x191C4-0x191D0），但出貨資料的格事件編號最大是 12（33 張 tile map 逐格檢查），不會讀到下一張表。
3. object3_00060000「交出的事項」（給 object2_00053a4d：0x60064 `data_fd2_battle_pathfind_battle_tile_map_ptr` 存的就是 0x53A51 的值）：成立。fd2_init_movement_range_floodfill 把第 5 個參數寫進 0x60064（0x4E065-0x4E068），各呼叫點推入的就是 [0x53A51]（例如 0x14CB4、0x14843）；它解參考的 +0、+2 與「起點 + 格序 × 4 + 7」正是 `battle_tile_map` 的 `width`、`height` 與 `tiles[].range_mark`。本單位訂出 `battle_tile_map` 後，該全域應改成 `battle_tile_map *`；那是已 commit 單位的全域，交給編排者安排 object3_00060000 重看（見「交出的事項」）。`pathfind_step_frame.tile_mark_ptr` 指向某格的 `range_mark` byte，維持 `uint8 *`。
4. runtime_char「交出的事項」（I:00013cdd:1 的 2 寫成 `DROP_EVENT`）：讀過 0x13CBF-0x13CEC，EDX 是本單位 `pickups[]` 的 `kind`，與 `drop_record` 的種類同義，這一點支持本單位以 `drop_record` 當撿取項目的型別；該 key 不是本單位的候選，寫法由 rest_battle_btl_ai 依 runtime_char 的建議處理，本單位不認領。
5. param_fd2_blit_24x24_at_window_relative_pos「交出的事項」（給 object2_00053a4d：`data_fd2_cursor_highlight_sprite_sheet_ptr` 所指資源開頭 6 byte 是寬、高、sprite 數，不是簽名；位址 00025c7d-00025c92、00012779-00012783）：成立。fd2_load_dat_resource 以「資源編號 × 4 + 6」定位檔內位移表項（0x11213-0x1121F），main 以資源編號 1 載入（0x25C7D-0x25C92）；FDOTHER.DAT 第 1 項指到檔內 0x4A6，開頭 `18 00 18 00 14 00` 是寬 24、高 24、sprite 數 20，+6 的第 0 項位移 0x56 = 6 + 20 × 4。0x12783 只從 +6 起查表，程式不讀這 6 byte。本單位已更正「設計」第 1 項、套用第 4 項（gfx.h）與第 5 項（main.c）的註解。
6. object2_00053a5d「交出的事項」（共用型別：0x53A5D 的 6 byte 是 `tile_sheet_header` 寬、高、圖塊數，其他同樣查表的緩衝區含 0x53A4D 是否相同待核對；位址 000139b1、000139de-000139ec）：對 0x53A4D 成立，依據同第 5 則的實檔與 0x12783。0x53A4D 維持 `uint32`（「設計」第 1 項），本單位不套用 `tile_sheet_header`；「交出的事項」的共用型別一則寫明可沿用 `tile_sheet_header` 的只有 0x53A4D 與 0x53A5D；同類的 0x53A6D、0x53A81、0x53AD1 所指的 FDOTHER.DAT 資源 3、5、6（main 0x25CB1、0x25CE5、0x25D19）開頭是簽名 `LMI1` 加 uint16 數量，不是寬、高、數量。

## 重大翻案

- 出場位置表（0x53A59）不是「每筆 6 byte、+0 是圖像參照」：資料檔的格式是開頭 2 byte 筆數、之後每筆 6 byte（x、y、角色編號），程式讀的「起點 + 索引 × 6 + 2」就是第「索引」筆的 x；`src/rsrc/rsrc.c` 與 resource_info/fdfield.md 說的「+0 sprite/portrait reference」其實是筆數或前一筆的角色編號（0x10C85-0x10C9B；FDFIELD.DAT 33 份資源全部符合）。
- 出場紀錄 +0x15 不是種族編號，而是「出場群組」：fd2_load_chapter_portraits_and_dump_tmp 只建立這個值等於呼叫參數的紀錄（0x10BE4-0x10BEA），src/ 與知識庫把參數與欄位叫 race_id，用途不符。
- 出場紀錄 +0x02 不是「初始 AI 目標角色」：它原樣複製到 runtime_char +0x3D `ai_tile_event`（0x10FC8-0x10FCB），是 AI 要去撿取的格事件編號。
- `src/life/main.c` 註解中格事件後續處理表的索引「terrain_class」其實是格事件編號（格 +2 byte 的低 5 bit，0x12E6D-0x12E79）。

## 交出的事項

- 給編排者（安排 object3_00060000 重看）：0x60064 `data_fd2_battle_pathfind_battle_tile_map_ptr` 改成 `battle_tile_map *`（本單位在 `src/include/battle.h` 新增的型別；宣告它的 header 要 include `battle.h` 或改放位置），`src/util/pathfnd.c` 以 byte 位移讀 +0、+2、+7 的寫法可改成欄位存取。依據 0x4E065-0x4E075、0x4E0AE-0x4E0B4、0x4E1EB-0x4E1FB。改型別後的讀取要照本紀錄「改成指標後的讀取寫法」的規則寫並建置比對（變數位移寫 `(uint32)`、常數位移寫欄位或 `(uint8 *)`），否則 FD2.EXE 會改變。
- 給編排者（共用型別）：有多個指標全域（本單位的 0x53A4D，以及 0x53A5D、0x53A6D、0x53A81、0x53AD1 等）指向同一類資源緩衝區，這一類共同的形狀只有「+0 起 6 byte 檔頭、+6 起每項 4 byte 位移表」（0x12779-0x12783、src/gfx/blitspr.c、blittile.c、rndscene.c 都從 +6 起查表）。檔頭的內容依資源而異：檔頭是 uint16 寬、高、數量的只核對到 0x53A4D（FDOTHER.DAT 第 1 項，實檔 `18 00 18 00 14 00`，程式不讀這 6 byte）與 0x53A5D（FDSHAP 圖塊組，object2_00053a5d，0x139B1、0x139DE-0x139EC），這兩個的檔頭可沿用 object2_00053a5d 訂的 `tile_sheet_header`；0x53A6D、0x53A81、0x53AD1 的檔頭是 4 byte 簽名 `LMI1` 加 uint16 數量（main 0x25CB1、0x25CE5、0x25D19 分別以 FDOTHER.DAT 資源 3、5、6 載入，實檔開頭依序是 `4c4d4931 1700`、`4c4d4931 8a00`、`4c4d4931 e600`），不能套 `tile_sheet_header`。位移表項的讀取寬度也不一致，要逐一依讀者核對：0x53A4D 的讀者以 dword 讀（0x12783 `ADD EDX,[EDX+EAX*4+6]`），0x53A81 的 0x1664F／0x16C12 以 `MOVSX word` 只讀位移表項的低 16 位元（object2_00053a81）。若要訂這種資源的 struct，應由一個單位整批訂。本單位讓 0x53A4D 維持 `uint32`：它改成指標後 fd2_blit_24x24_at_window_relative_pos（src/gfx/blittile.c）編不出 0x12779／0x1277F「先讀全域、再讀參數」的順序，試過的 31 種寫法中只有把全域當整數重讀的 `*(uint32 *)&` 能回到原樣（「設計」第 1 項）；同類全域改型別時很可能遇到相同的限制，那個單位要逐一建置比對。
- 給 rest_battle_btl_turn（或持有 I:0001a828:1 的單位）：fd2_fire_chapter_turn_events_for_phase 0x1A828 `CMP EBX,0x10` 的 16 是回合事件的項數，可寫成 `CHAPTER_TURN_EVENT_COUNT`。
- 給持有下列紀錄的單位（param_malloc、param_memmove、rest_life_main、rest_ui_menu_menufld 等）：讀檔路徑 malloc 與複製的長度 0x8A3（main.c 的 `malloc(0x8A3)`、`memmove(..., pBuf, 0x8A3)`；menufld.c 的 `memmove(..., 0x8A3)`；asm 在 fd2_load_save_and_init_engine 0x10178-0x10193 一帶）等於 `sizeof(chapter_battle_setup)`；fd2_init_runtime_char_for_battle 0x10F7F `PUSH 0x4` 的 4 是 `sizeof` 出場紀錄的 `spells_known_bitmap`。
- 給持有格旗標與 tile word 遮罩紀錄的單位：`battle_tile.flags` 的 0x1F（格事件編號，0x12E70、0x4DC1B）、0x40、0x80、0x60，`battle_tile.tile_word` 的 0x3FF／高 byte 0x3（圖塊編號，0x12E6A、0x4DC24）適合訂成遮罩常數；本單位只訂版面，遮罩值不是本單位的候選。
- 給第 36 張（逐函式改寫）：`src/battle/btl_turn.c` fd2_check_tile_event_post_action 的區域變數 `terrain_class` 與函式標頭中的 terrain class 改成格事件編號（0x13A6B、0x12E6D-0x12E79）；fd2_load_chapter_portraits_and_dump_tmp 的參數 `target_race_id`（src/rsrc/rsrc.c，與局部變數 `char_race`）改成出場群組（0x10BE4-0x10BEA）；src/input/input.c 中存 0x4770／0x47A0 的區域變數 `blink_period` 名稱與用途不符（0x16C74-0x16C85）。
- 給編排者（知識庫）：resource_info/fdfield.md 的出場位置表格式（開頭筆數 + 每筆 x、y、角色編號）、出場紀錄 +0x02（`ai_tile_event`）與 +0x15（出場群組），以及 program_info 中把 +0x15 稱為 race 的說法，依本紀錄更正。
- 給編排者（全域名稱）：`data_fd2_tile_event_data_table_ptr` 所指的是整個章節戰場設定區塊（`chapter_battle_setup`），名稱只說了格事件；本單位沒有改名，是否改名交命名一致性檢查決定。
- 給 rest_input_input：I:00016c74:1、I:00016c85:1（0x47A0、0x4770）退回（「設計」第 5 項；這兩筆現已不在本單位的候選中）。
- 給 param_fd2_blit_24x24_at_window_relative_pos：I:000122ef:0（sprite 索引 0）退回。
- 給 param_fd2_load_dat_resource：I:00025c7d:0（FDOTHER.DAT 資源編號 1）退回。
- 給第 36 張（逐函式改寫）：fd2_dialog_yes_no_prompt_loop 0x19C4B 在原版是 `CMP dword ptr [0x53A51],0x1`／`JBE`，重建版的「小於 2」編成 `CMP ...,2`／`JAE`（src/dialog/dialog.c，本單位寫成 `< BATTLE_TILE_MAP_DIALOG_ONLY + 1` 以保持 FD2.EXE 不變）；寫成 `<= BATTLE_TILE_MAP_DIALOG_ONLY` 會編成 `CMP ...,1`／`JA`，比較值與原版相同但分支方向不同，改寫時可參考。

## 套用

src/ 的修改是新增型別與列舉、三個全域改型別、把讀取改成「型別、長度、邊界與依據」一節「改成指標後的讀取寫法」所列的寫法（整數轉型、byte 指標或欄位存取）、把字面值換成值相同的常數運算式、改寫四段定義註解。這些寫法已在 src/ 複本上建置驗證：每個函式的長度與指令都與套用前相同，只有 29 個未初始化全域在各自模組內換位（以 `apply.py gate` 判定）。任何一項使 FD2.EXE 出現名稱與換位以外的差異時，還原那一項並回報，不自行改寫。函式標頭註解一律不動。行號以本紀錄寫成時的 src/ 為準（與本次執行開始時的 HEAD 相同），已移動時以原文定位。下文 BT、EV、SP、CU 分別指 `data_fd2_battle_tile_map_ptr`、`data_fd2_tile_event_data_table_ptr`、`data_fd2_chapter_char_spawn_pos_table`、`data_fd2_cursor_highlight_sprite_sheet_ptr`；表中的寫法一律寫出全名。

1. `src/include/battle.h`：
   - 在 `enum target_candidate_buffer { ... };` 之後、`/* ---- globals ---- */` 之前加入（前後各空一行）：

```c
/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by
 * data_fd2_battle_tile_map_ptr. The header gives the map size in tiles; the
 * tiles follow row by row, tile (x, y) at tiles[y * width + x]. */
#pragma pack(1)

typedef struct {
    uint16 tile_word;   /* +0  low 10 bits: tile id (FDSHAP tile image and attribute record); bits 10-15: battle scratch, cleared by fd2_battle_reset_tile_transient_state */
    uint8  flags;       /* +2  low 5 bits: tile event number (0 = none); bits 5-7: battle marks, cleared by fd2_battle_reset_tile_transient_state */
    uint8  range_mark;  /* +3  movement / target range mark: steps left, 0xFF = not in range */
} battle_tile;

ASSERT_OFFSET(battle_tile, tile_word,  0x00);
ASSERT_OFFSET(battle_tile, flags,      0x02);
ASSERT_OFFSET(battle_tile, range_mark, 0x03);
ASSERT_SIZE(battle_tile, 4);

typedef struct {
    int16 width;            /* +0  map width in tiles */
    int16 height;           /* +2  map height in tiles */
    battle_tile tiles[1];   /* +4  width * height tiles; the real count varies per chapter */
} battle_tile_map;

ASSERT_OFFSET(battle_tile_map, width,  0x00);
ASSERT_OFFSET(battle_tile_map, height, 0x02);
ASSERT_OFFSET(battle_tile_map, tiles,  0x04);
ASSERT_SIZE(battle_tile_map, 8);    /* header plus one tile */

#pragma pack()

/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */
enum battle_tile_map_ptr_mark {
    BATTLE_TILE_MAP_DIALOG_ONLY = 1 /* no tile map loaded; set around a dialog shown outside a battle so it takes the in-battle layout without a battle scene to redraw behind it */
};
```

   - `extern uint32 data_fd2_battle_tile_map_ptr;                             /* 0x53A51 */` 改成 `extern battle_tile_map *data_fd2_battle_tile_map_ptr;                    /* 0x53A51  0, a tile map, or BATTLE_TILE_MAP_DIALOG_ONLY */`。
2. `src/include/field.h`：
   - 在 `enum ch16_mitti_recruit_rule { ... };` 之後、`/* ---- globals ---- */` 之前加入（前後各空一行）：

```c
/* Chapter battle setup: FDFIELD.DAT resource chapter * 3 + 1, pointed to by
 * data_fd2_tile_event_data_table_ptr (a save game restores the same block). */
enum chapter_battle_setup_const {
    CHAPTER_TURN_EVENT_COUNT      = 16,  /* entries of chapter_battle_setup.turn_events */
    CHAPTER_TILE_EVENT_COUNT      = 16,  /* entries of step_events and of pickups */
    CHAPTER_SPAWN_RECORD_CAPACITY = 80   /* entries of spawn_records the block has room for */
};

#pragma pack(1)

typedef struct {
    uint8 turn;          /* +0  turn the event fires on (equal to data_fd2_battle_turn_counter); the shipped data also holds 0xFF here, which the code compares like any other turn */
    uint8 handler_idx;   /* +1  index into data_fd2_battle_ai_post_action_consequence_table */
    uint8 phase;         /* +2  phase argument of fd2_fire_chapter_turn_events_for_phase it fires in */
} chapter_turn_event;

ASSERT_OFFSET(chapter_turn_event, turn,        0x00);
ASSERT_OFFSET(chapter_turn_event, handler_idx, 0x01);
ASSERT_OFFSET(chapter_turn_event, phase,       0x02);
ASSERT_SIZE(chapter_turn_event, 3);

typedef struct {
    uint8 handler_idx;   /* +0  index into data_fd2_battle_ai_post_action_consequence_table, 0xFF = none */
    uint8 trigger;       /* +1  matched against the third argument of fd2_check_tile_event_post_action */
} tile_step_event;

ASSERT_OFFSET(tile_step_event, handler_idx, 0x00);
ASSERT_OFFSET(tile_step_event, trigger,     0x01);
ASSERT_SIZE(tile_step_event, 2);

typedef struct {
    uint8 team;            /* +0x00 */ /* enum team */
    uint8 char_id;         /* +0x01 */ /* enum char_id */
    uint8 ai_tile_event;   /* +0x02  copied to runtime_char.ai_tile_event */
    uint8 reserved_03;     /* +0x03  never read */
    uint8 level;           /* +0x04 */
    uint8 item_ids[INVENTORY_SLOT_COUNT];  /* +0x05  item_id per inventory slot, 0xFF = empty; item_ids[0] = 0xFF moves item_ids[1] into slot 0 */
    uint8 spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE - 1];  /* +0x0D  first bytes of runtime_char.spells_known_bitmap */
    uint8 ai_class;        /* +0x11 */ /* enum ai_class */
    uint8 ai_param1;       /* +0x12 */
    uint8 ai_param2;       /* +0x13 */
    uint8 reserved_14;     /* +0x14  never read */
    uint8 spawn_group;     /* +0x15  fd2_load_chapter_portraits_and_dump_tmp places the records whose group equals its argument */
    drop_record drop;      /* +0x16  copied to runtime_char.drop */
    uint8 reserved_19;     /* +0x19  never read */
} char_spawn_record;

ASSERT_OFFSET(char_spawn_record, team,                0x00);
ASSERT_OFFSET(char_spawn_record, char_id,             0x01);
ASSERT_OFFSET(char_spawn_record, ai_tile_event,       0x02);
ASSERT_OFFSET(char_spawn_record, reserved_03,         0x03);
ASSERT_OFFSET(char_spawn_record, level,               0x04);
ASSERT_OFFSET(char_spawn_record, item_ids,            0x05);
ASSERT_OFFSET(char_spawn_record, spells_known_bitmap, 0x0D);
ASSERT_OFFSET(char_spawn_record, ai_class,            0x11);
ASSERT_OFFSET(char_spawn_record, ai_param1,           0x12);
ASSERT_OFFSET(char_spawn_record, ai_param2,           0x13);
ASSERT_OFFSET(char_spawn_record, reserved_14,         0x14);
ASSERT_OFFSET(char_spawn_record, spawn_group,         0x15);
ASSERT_OFFSET(char_spawn_record, drop,                0x16);
ASSERT_OFFSET(char_spawn_record, reserved_19,         0x19);
ASSERT_SIZE(char_spawn_record, 0x1A);

typedef struct {
    uint8 tile_set_id;          /* +0x00  FDSHAP.DAT resources tile_set_id * 2 (tile images) and * 2 + 1 (tile attributes) */
    uint8 party_slot_count;     /* +0x01  player units placed at the chapter start */
    uint8 spawn_record_count;   /* +0x02  used entries of spawn_records */
    chapter_turn_event turn_events[CHAPTER_TURN_EVENT_COUNT];  /* +0x03 */
    tile_step_event    step_events[CHAPTER_TILE_EVENT_COUNT];  /* +0x33  indexed by tile event number - 1 */
    drop_record        pickups[CHAPTER_TILE_EVENT_COUNT];      /* +0x53  indexed by tile event number; kind other than DROP_ITEM / DROP_GOLD runs param as an event handler */
    char_spawn_record  spawn_records[CHAPTER_SPAWN_RECORD_CAPACITY];  /* +0x83 */
} chapter_battle_setup;

ASSERT_OFFSET(chapter_battle_setup, tile_set_id,        0x00);
ASSERT_OFFSET(chapter_battle_setup, party_slot_count,   0x01);
ASSERT_OFFSET(chapter_battle_setup, spawn_record_count, 0x02);
ASSERT_OFFSET(chapter_battle_setup, turn_events,        0x03);
ASSERT_OFFSET(chapter_battle_setup, step_events,        0x33);
ASSERT_OFFSET(chapter_battle_setup, pickups,            0x53);
ASSERT_OFFSET(chapter_battle_setup, spawn_records,      0x83);
ASSERT_SIZE(chapter_battle_setup, 0x8A3);

#pragma pack()
```

   - `extern uint32 data_fd2_tile_event_data_table_ptr;                       /* 0x53A55 */` 改成 `extern chapter_battle_setup *data_fd2_tile_event_data_table_ptr;          /* 0x53A55 */`。
3. `src/include/rsrc.h`：
   - 在 `/* Types, constants, globals and prototypes of the src/rsrc/ subsystem. */` 之後、`/* ---- globals ---- */` 之前加入（前後各空一行）：

```c
/* Spawn position table: FDFIELD.DAT resource chapter * 3 + 2, pointed to by
 * data_fd2_chapter_char_spawn_pos_table while a chapter places its units.
 * positions[i] is the place of spawn record i; the player units follow at
 * positions[spawn_record_count + k]. */
#pragma pack(1)

typedef struct {
    uint16 x;         /* +0  map tile x; read as its low byte */
    uint16 y;         /* +2  map tile y; read as its low byte */
    uint16 char_id;   /* +4  char_id of the spawn record; never read */
} char_spawn_pos;

ASSERT_OFFSET(char_spawn_pos, x,       0x00);
ASSERT_OFFSET(char_spawn_pos, y,       0x02);
ASSERT_OFFSET(char_spawn_pos, char_id, 0x04);
ASSERT_SIZE(char_spawn_pos, 6);

typedef struct {
    uint16 count;                  /* +0  entries of positions; never read */
    char_spawn_pos positions[1];   /* +2  count entries; the real count varies per chapter */
} char_spawn_pos_table;

ASSERT_OFFSET(char_spawn_pos_table, count,     0x00);
ASSERT_OFFSET(char_spawn_pos_table, positions, 0x02);
ASSERT_SIZE(char_spawn_pos_table, 8);   /* header plus one entry */

#pragma pack()
```

   - `extern uint32 data_fd2_chapter_char_spawn_pos_table;                             /* 0x53A59 */` 改成 `extern char_spawn_pos_table *data_fd2_chapter_char_spawn_pos_table;         /* 0x53A59 */`。
4. `src/include/gfx.h`：`extern uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;                        /* 0x53A4D */` 改成 `extern uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;                        /* 0x53A4D  address of FDOTHER.DAT resource 1: uint16 width 24, height 24, sprite count, then one 4-byte offset per 24x24 sprite */`（型別不變）。
5. 定義與註解：
   - `src/life/main.c`：從 ` * data_fd2_cursor_highlight_sprite_sheet_ptr @ 0x53A4D -- base pointer of the cursor /` 所在註解的 `/*` 起、到 `uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;` 為止，換成：

```c
/*
 * data_fd2_cursor_highlight_sprite_sheet_ptr @ 0x53A4D  (.object2, pointer)
 *
 * Cursor / highlight tiles: FDOTHER.DAT resource 1, loaded once by main. The
 * buffer starts with three uint16 -- sprite width (24), height (24) and
 * sprite count (never read) -- followed at +6 by a table of 4-byte offsets,
 * one per 24x24 RLE tile, counted from the start of the buffer:
 *   tile = base + *(int32 *)(base + 6 + tile_idx * 4)
 * fd2_blit_24x24_at_window_relative_pos draws the tile its caller names;
 * fd2_render_recruitment_select_screen and
 * fd2_render_battle_scene_with_portrait_grid_layout draw tile 0.
 * Declared as an address (uint32): as a pointer, the compiler loads the
 * tile index before this global in fd2_blit_24x24_at_window_relative_pos,
 * where the original loads the global first.
 */
uint32 data_fd2_cursor_highlight_sprite_sheet_ptr;
```

   - `src/life/main.c`：從 ` * data_fd2_tile_event_data_table_ptr @ 0x53A55 -- base pointer of the per-chapter` 所在註解的 `/*` 起、到 `uint32 data_fd2_tile_event_data_table_ptr;` 為止，換成：

```c
/*
 * data_fd2_tile_event_data_table_ptr @ 0x53A55  (.object2, pointer)
 *
 * Battle setup of the current chapter (chapter_battle_setup): FDFIELD.DAT
 * resource chapter * 3 + 1, loaded by fd2_load_chapter_battle_data; loading a
 * game instead allocates sizeof(chapter_battle_setup) bytes and copies the
 * block saved at the start of FD2.SAV. It holds the tile set id, the turn
 * events, the tile events (indexed by the tile event number in
 * battle_tile.flags) and the unit spawn records. Zero until the first load;
 * freed and cleared on a chapter transition.
 */
chapter_battle_setup *data_fd2_tile_event_data_table_ptr;
```

   - `src/field/chtrans.c`：從 ` * Data symbol owned by this module (.object2 @ 0x53A51)` 所在註解的 `/* ---` 起、到 `uint32 data_fd2_battle_tile_map_ptr;` 為止，換成：

```c
/* ----------------------------------------------------------------
 * Data symbol owned by this module (.object2 @ 0x53A51)
 *
 * data_fd2_battle_tile_map_ptr -- tile map of the current battle
 * (battle_tile_map): FDFIELD.DAT resource chapter * 3, loaded on chapter
 * load or save restore; freed and cleared on chapter transition. The
 * dialog code also uses it as a state flag: it is set to
 * BATTLE_TILE_MAP_DIALOG_ONLY around a dialog shown outside a battle, so
 * the dialog takes the in-battle layout (any value but 0) while a value
 * of at most BATTLE_TILE_MAP_DIALOG_ONLY tells it there is no battle
 * scene to redraw.
 * ---------------------------------------------------------------- */
battle_tile_map *data_fd2_battle_tile_map_ptr;
```

   - `src/rsrc/rsrc.c`：從 ` * data_fd2_chapter_char_spawn_pos_table @ 0x53A59 (zero-init BSS)` 所在註解的 `/* ---` 起、到 `uint32 data_fd2_chapter_char_spawn_pos_table;` 為止，換成：

```c
/* ----------------------------------------------------------------
 * data_fd2_chapter_char_spawn_pos_table @ 0x53A59 (zero-init BSS)
 *
 * Spawn positions of the current chapter (char_spawn_pos_table):
 * FDFIELD.DAT resource chapter * 3 + 2. Loaded while the chapter places
 * its units -- fd2_init_runtime_char_for_battle reads positions[i] for
 * spawn record i, fd2_load_chapter_battle_data reads
 * positions[spawn_record_count + k] for the k-th player unit -- then
 * freed and cleared to 0.
 * ---------------------------------------------------------------- */
char_spawn_pos_table *data_fd2_chapter_char_spawn_pos_table;
```

6. 指定。左邊的全域不動，等號右邊照下表改；右邊是 `0` 的列不改：

| 檔案與行 | 原文（等號右邊） | 改成 |
| --- | --- | --- |
| `src/life/main.c` 361 | `fd2_load_dat_resource(`（SP 的指定，上一行是 `data_fd2_chapter_char_spawn_pos_table =`） | `(char_spawn_pos_table *)fd2_load_dat_resource(` |
| `src/life/main.c` 368 | `(uint32)malloc(0x8A3);` | `(chapter_battle_setup *)malloc(0x8A3);` |
| `src/life/main.c` 386 | `fd2_load_dat_resource(`（BT 的指定，上一行是 `data_fd2_battle_tile_map_ptr =`） | `(battle_tile_map *)fd2_load_dat_resource(` |
| `src/life/main.c` 462 | `0;` | 不改 |
| `src/rsrc/rsrc.c` 313、451 | `fd2_load_dat_resource(` | `(char_spawn_pos_table *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 316 | `fd2_load_dat_resource(` | `(chapter_battle_setup *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 319 | `fd2_load_dat_resource(` | `(battle_tile_map *)fd2_load_dat_resource(` |
| `src/rsrc/rsrc.c` 407、468 | `0;` | 不改 |
| `src/field/chend2.c` 460 | `fd2_load_dat_resource(` | `(battle_tile_map *)fd2_load_dat_resource(` |
| `src/field/chtrans.c` 307、315、427、507 | `0;` | 不改 |
| `src/field/chtrans.c` 425、503 | `1;` | `(battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;` |
| `src/ui_menu/promote.c` 958 | `1;` | `(battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;` |
| `src/ui_menu/promote.c` 961 | `0;` | 不改 |
| `src/util/misc.c` 212 | `1;` | `(battle_tile_map *)BATTLE_TILE_MAP_DIALOG_ONLY;` |
| `src/util/misc.c` 214 | `0;` | 不改 |
| `tests/include/battlfix.h` 53 | `(uint32)t_ai_tile_map;` | `(battle_tile_map *)t_ai_tile_map;` |
| `tests/include/fieldfix.h` 119、120 | `0;` | 不改 |
| `tests/testglob.c` 525 | `(uint32)tg_safe_tile_map;` | `(battle_tile_map *)tg_safe_tile_map;` |
| `tests/testglob.c` 537 | `tg_saved_tile_map;` | `(battle_tile_map *)tg_saved_tile_map;` |

   CU（0x53A4D）維持 `uint32`，`src/life/main.c` 77 與 `tests/testglob.c` 516、536 的指定都不改。
7. 當 `uint32` 參數傳遞的讀取（49 處）：下列每一行的那個全域整字改成 `(uint32)` 加全域名（例如 `fd2_battle_reset_tile_transient_state(data_fd2_battle_tile_map_ptr);` 變成 `fd2_battle_reset_tile_transient_state((uint32)data_fd2_battle_tile_map_ptr);`），每行恰好一處：`src/battle/btl_ai.c` 的 `data_fd2_battle_tile_map_ptr`（273、373、435）、`src/battle/btl_aisc.c` 的 `data_fd2_battle_tile_map_ptr`（282、287、303、386、410、525、530、555）、`src/battle/btl_aitg.c` 的 `data_fd2_battle_tile_map_ptr`（443、448、452、456、460、486、490、517、522、525、588、704、706）、`src/battle/btl_init.c` 的 `data_fd2_battle_tile_map_ptr`（120）、`src/field/chend2.c` 的 `data_fd2_battle_tile_map_ptr`（462、469）、`src/life/main.c` 的 `data_fd2_chapter_char_spawn_pos_table`（363）、`src/life/main.c` 的 `data_fd2_battle_tile_map_ptr`（388、404）、`src/rsrc/rsrc.c` 的 `data_fd2_chapter_char_spawn_pos_table`（315、453）、`src/rsrc/rsrc.c` 的 `data_fd2_tile_event_data_table_ptr`（318）、`src/rsrc/rsrc.c` 的 `data_fd2_battle_tile_map_ptr`（321、336）、`src/spell/spellsel.c` 的 `data_fd2_battle_tile_map_ptr`（408、413、451、466）、`src/ui_menu/menu.c` 的 `data_fd2_battle_tile_map_ptr`（370、379、391、392、527、567）、`src/ui_menu/status.c` 的 `data_fd2_battle_tile_map_ptr`（691、728、735、792）。
8. 其餘的讀取與常數（下表 59 行；「原文」是該行中要取代的片段，每行恰好出現一次，同一行的其他文字不動）。寫法依「型別、長度、邊界與依據」一節「改成指標後的讀取寫法」：位移以變數項開頭的寫 `(uint32)`，位移以常數開頭的寫欄位或 `(uint8 *)`，`src/battle/btl_aitg.c` 第 591 行例外地寫 `(uint32)`（寫成 `(uint8 *)` 時 fd2_compute_aoe_targets 的暫存器配置改變、函式多 2 byte），fd2_fire_chapter_turn_events_for_phase 的第 651 行改回整數加法；最後三列是常數改寫。

| 檔案與行 | 原文 | 改成 |
| --- | --- | --- |
| `src/battle/battle.c` 583 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/gfx/blittile.c` 98 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/gfx/rndscene.c` 1541 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_turn.c` 257 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/dialog/dialog.c` 837 | `1 < data_fd2_battle_tile_map_ptr` | `BATTLE_TILE_MAP_DIALOG_ONLY < (uint32)data_fd2_battle_tile_map_ptr` |
| `src/dialog/dialog.c` 959 | `1 < data_fd2_battle_tile_map_ptr` | `BATTLE_TILE_MAP_DIALOG_ONLY < (uint32)data_fd2_battle_tile_map_ptr` |
| `src/dialog/dialog.c` 1011 | `1 < data_fd2_battle_tile_map_ptr` | `BATTLE_TILE_MAP_DIALOG_ONLY < (uint32)data_fd2_battle_tile_map_ptr` |
| `src/dialog/dialog.c` 1051 | `data_fd2_battle_tile_map_ptr < 2` | `(uint32)data_fd2_battle_tile_map_ptr < BATTLE_TILE_MAP_DIALOG_ONLY + 1` |
| `src/battle/btl_aitg.c` 102 | `(uint8 *)(data_fd2_battle_tile_map_ptr + 7)` | `(uint8 *)((uint8 *)data_fd2_battle_tile_map_ptr + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)))` |
| `src/battle/btl_aitg.c` 591 | `(uint8 *)(data_fd2_battle_tile_map_ptr + 7)` | `(uint8 *)((uint32)data_fd2_battle_tile_map_ptr + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)))` |
| `src/gfx/rndscene.c` 194 | `(uint8 *)(data_fd2_battle_tile_map_ptr` | `(uint8 *)((uint8 *)data_fd2_battle_tile_map_ptr` |
| `src/anim/aniwalk.c` 42 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_ai.c` 630 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/battle/btl_aitg.c` 136 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 143 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 304 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 324 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 472 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 612 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 622 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_aitg.c` 638 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_init.c` 89 | `data_fd2_chapter_char_spawn_pos_table` | `(uint32)data_fd2_chapter_char_spawn_pos_table` |
| `src/battle/btl_init.c` 104 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/battle/btl_init.c` 122 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/input/input.c` 635 | `data_fd2_battle_tile_map_ptr` | `(uint32)data_fd2_battle_tile_map_ptr` |
| `src/rsrc/rsrc.c` 370 | `data_fd2_chapter_char_spawn_pos_table` | `(uint32)data_fd2_chapter_char_spawn_pos_table` |
| `src/rsrc/rsrc.c` 459 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/ui_menu/menufld.c` 86 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/ui_menu/menufld.c` 124 | `data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr` |
| `src/battle/btl_turn.c` 651 | `(uint8 *)data_fd2_tile_event_data_table_ptr + i * 3;` | `(uint8 *)((uint32)data_fd2_tile_event_data_table_ptr + i * 3);` |
| `src/life/main.c` 391 | `(int)*(int16 *)data_fd2_battle_tile_map_ptr` | `(int)data_fd2_battle_tile_map_ptr->width` |
| `src/life/main.c` 393 | `(int)*(int16 *)(data_fd2_battle_tile_map_ptr + 2)` | `(int)data_fd2_battle_tile_map_ptr->height` |
| `src/life/main.c` 394 | `*(uint8 *)data_fd2_tile_event_data_table_ptr` | `data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/rsrc/rsrc.c` 324 | `(int)*(int16 *)data_fd2_battle_tile_map_ptr` | `(int)data_fd2_battle_tile_map_ptr->width` |
| `src/rsrc/rsrc.c` 326 | `(int)*(int16 *)(data_fd2_battle_tile_map_ptr + 2)` | `(int)data_fd2_battle_tile_map_ptr->height` |
| `src/rsrc/rsrc.c` 328 | `*(uint8 *)data_fd2_tile_event_data_table_ptr` | `data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/rsrc/rsrc.c` 339 | `((uint8 *)data_fd2_tile_event_data_table_ptr)[1]` | `data_fd2_tile_event_data_table_ptr->party_slot_count` |
| `src/rsrc/rsrc.c` 341 | `((uint8 *)data_fd2_tile_event_data_table_ptr)[2]` | `data_fd2_tile_event_data_table_ptr->spawn_record_count` |
| `src/anim/anicine.c` 282 | `(uint32) * (uint8 *)data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/anim/anicine.c` 575 | `(uint32) * (uint8 *)data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/anim/anispell.c` 837 | `(uint32)*(uint8 *)data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/spell/spellcin.c` 1280 | `(uint32)*(uint8 *)data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/spell/spellcin.c` 1527 | `(uint32)*(uint8 *)data_fd2_tile_event_data_table_ptr` | `(uint32)data_fd2_tile_event_data_table_ptr->tile_set_id` |
| `src/field/chevt1.c` 1315 | `*((uint8 *)data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/field/chevt1.c` 1317 | `*((uint8 *)data_fd2_tile_event_data_table_ptr + 6)` | `data_fd2_tile_event_data_table_ptr->turn_events[1].turn` |
| `src/field/chevt2.c` 722 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/field/chevt2.c` 844 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/field/chevt2.c` 917 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 6)` | `data_fd2_tile_event_data_table_ptr->turn_events[1].turn` |
| `src/field/chevt2.c` 991 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 9)` | `data_fd2_tile_event_data_table_ptr->turn_events[2].turn` |
| `src/field/chevt2.c` 1184 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/field/chevt2.c` 1250 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 6)` | `data_fd2_tile_event_data_table_ptr->turn_events[1].turn` |
| `src/field/chevt2.c` 1253 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/field/chevt2.c` 1302 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 6)` | `data_fd2_tile_event_data_table_ptr->turn_events[1].turn` |
| `src/field/chevt2.c` 1313 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 9)` | `data_fd2_tile_event_data_table_ptr->turn_events[2].turn` |
| `src/field/chevt2.c` 1420 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 9)` | `data_fd2_tile_event_data_table_ptr->turn_events[2].turn` |
| `src/field/chevt2.c` 1490 | `*(uint8 *)(data_fd2_tile_event_data_table_ptr + 3)` | `data_fd2_tile_event_data_table_ptr->turn_events[0].turn` |
| `src/battle/btl_aitg.c` 111 | `tile_ptr += 4;` | `tile_ptr += sizeof(battle_tile);` |
| `src/battle/btl_aitg.c` 602 | `pTile += 4;` | `pTile += sizeof(battle_tile);` |
| `src/battle/btl_aitg.c` 637 | `* 4 + 7;` | `* 4 + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark));` |

9. 不改的使用處：做完第 6～8 項後，程式碼中（註解與 `src/include/` 的宣告以外）BT、EV、SP 只剩下列各行，原樣保留——與 0 比較（`== 0`、`!= 0`）、`(void *)`／`(uint8 *)` 轉型後整個使用、指定的左邊：`src/dialog/dialog.c` 1025、1039；`src/field/chtrans.c` 304、305、307、312、313、315、427、507；`src/input/input.c` 348；`src/life/main.c` 360、366、367、369、378、385、405、461、462；`src/rsrc/rsrc.c` 406、407、467、468；`src/ui_menu/menufld.c` 319；`src/ui_menu/promote.c` 961；`src/util/misc.c` 214。`tests/` 中：`tests/testglob.c` 480 的 `= data_fd2_battle_tile_map_ptr;` 改成 `= (uint32)data_fd2_battle_tile_map_ptr;`，1587 同樣改成 `(uint32)data_fd2_battle_tile_map_ptr`；`tests/play/replay.c` 295 的 `data_fd2_tile_event_data_table_ptr,` 改成 `(uint32)data_fd2_tile_event_data_table_ptr,`；`tests/testglob.c` 1584（`!= 0`）、1585（`(void *)`）與 `tests/play/replay.c` 291（`(uint8 *)`）不改。CU 的讀取一律不改。
10. Ghidra 資料定義缺陷：ghidra.tsv 的 141 筆 `undef:` 缺陷都是四個位址沒有定義資料、4 byte 存取落在預設 1 byte 單位之外。`ghidra_apply.py` 依「全域型別」表在四個位址定義 4 byte 的資料（0x53A4D 為 `uint32`，其餘三個為指標型別）後全部消失；沒有需要寫例外的缺陷。
11. 重看時補認領的 8 筆（I:000122ca:1、I:00012b44:1、I:00012e64:1、I:0001469e:1、I:000146ca:1、I:0001471e:1、I:00010c91:1、I:00010bdf:1）的字面值改寫。第 1～10 項已套用，本項只做下表；行號以重看時的 HEAD 為準，已移動時以原文定位。「原文」是該行中要取代的片段，每行恰好出現一次，同一行的其他文字不動。新寫法都是與原字面值相等的編譯期常數（括號讓它與原本一樣整個當一個常數相加），任何一行使 FD2.EXE 出現名稱與換位以外的差異時，還原那一行並回報，不自行改寫。

| 檔案與行 | 原文 | 改成 | 認領的 key |
| --- | --- | --- | --- |
| `src/anim/aniwalk.c` 43 | `col) * 4 + 4);` | `col) * 4 + offsetof(battle_tile_map, tiles));` | I:000122ca:1 |
| `src/gfx/blittile.c` 101 | `(tile_meta_addr + 4)` | `(tile_meta_addr + offsetof(battle_tile_map, tiles))` | I:00012b44:1 |
| `src/battle/battle.c` 586 | `(tile_meta_addr + 4)` | `(tile_meta_addr + offsetof(battle_tile_map, tiles))` | I:00012e64:1 |
| `src/battle/btl_aitg.c` 306 | `x) * 4 + 6)` | `x) * 4 + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)))` | I:000146ca:1 |
| `src/battle/btl_aitg.c` 326 | `x) * 4 + 6)` | `x) * 4 + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)))` | I:0001469e:1 |
| `src/battle/btl_aitg.c` 140 | `(uint32)pChar[0]) * 4 + 7)` | `(uint32)pChar[0]) * 4 + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)))` | I:0001471e:1 |
| `src/battle/btl_aitg.c` 147 | `(uint32)pChar[0]) * 4 + 7)` | `(uint32)pChar[0]) * 4 + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)))` | I:0001471e:1（另一個分支，同一條 ADD） |
| `src/battle/btl_init.c` 90 | `pField[2]` | `pField[offsetof(char_spawn_pos_table, positions) + offsetof(char_spawn_pos, x)]` | I:00010c91:1 |
| `src/battle/btl_init.c` 91 | `pField[4]` | `pField[offsetof(char_spawn_pos_table, positions) + offsetof(char_spawn_pos, y)]` | I:00010c91:1（同一個 ADD 2 之後的 [EAX+2]） |
| `src/rsrc/rsrc.c` 459 | `iter * 0x1a + 0x98` | `iter * 0x1a + (offsetof(chapter_battle_setup, spawn_records) + offsetof(char_spawn_record, spawn_group))` | I:00010bdf:1 |

   用到的型別都在 `fd2.h` 已 include 的 `battle.h`、`field.h`、`rsrc.h` 中，六個檔都 include `fd2.h`，不必加 include；`offsetof` 由 `common.h` 的 `<stddef.h>` 提供。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00053a4d | data_fd2_cursor_highlight_sprite_sheet_ptr | 同名 |  | 00025c92, 00012779 |
| 00053a51 | data_fd2_battle_tile_map_ptr | 同名 |  | 00010920, 00012e5c |
| 00053a55 | data_fd2_tile_event_data_table_ptr | 同名 |  | 00010907, 0001a831 |
| 00053a59 | data_fd2_chapter_char_spawn_pos_table | 同名 |  | 000108eb, 00010c8a |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_battle_tile_map_ptr | 0x1 | 8 | BATTLE_TILE_MAP_DIALOG_ONLY | 0001981b, 00019a09, 00019b56, 00019c4b, 0002cc67, 0002d105, 00031d7a, 00031e54, 00016c7c | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| m:g:data_fd2_battle_tile_map_ptr | 0x7 | 3 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 00014b31, 00014876, 0001471e-00014733, 00012e64 | header 4 加格內 range_mark 的位移 3 |
| m:g:data_fd2_battle_tile_map_ptr | 0x4 | 3 | offsetof(battle_tile_map, tiles) | 000122c2-000122d0, 00012b3c-00012b47, 00012e5c-00012e6d | 起點 + 格序 × 4 再加 4 是該格的起點，之後以 [reg] 讀 tile_word、[reg+2] 讀 flags |
| m:g:data_fd2_battle_tile_map_ptr | 0x6 | 2 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags) | 00014696-000146a1, 000146c3-000146cd | 起點 + 格序 × 4 再加 6 是該格的 flags，以 OR 設 0x40／0x80 |
| m:g:data_fd2_chapter_char_spawn_pos_table | 0x2 | 1 | offsetof(char_spawn_pos_table, positions) | 00010c85-00010c9b | 起點 + 索引 × 6 再加 2 跳過 count，是第「索引」筆的 x（[EAX]），[EAX+2] 是 y |
| m:g:data_fd2_tile_event_data_table_ptr | 0x83 | 1 | offsetof(chapter_battle_setup, spawn_records) | 00010bd4-00010bea | 區塊 + 索引 × 0x1A 再加 0x83 是第「索引」筆出場紀錄，之後讀 [EAX+0x15] 的 spawn_group |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001488e:1 | sizeof(battle_tile) | 格指標前進一格（0x1488E `ADD EBX,0x4`）；用途已改解析成 battle_tile.range_mark 而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_compute_aoe_targets 的 `range_mark += sizeof(battle_tile)`） |
| I:0001497c:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 起點 + 格序 × 4 + 7 是該格的 range_mark（0x14976-0x14987）；用途現在沒有解析而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_compute_aoe_targets 的 `(uint8 *)data_fd2_battle_tile_map_ptr + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)) + (pos_x + pos_y * data_fd2_battle_map_width_tiles) * sizeof(battle_tile)`） |
| I:00014b4b:1 | sizeof(battle_tile) | 格指標前進一格（0x14B4B `ADD EDX,0x4`）；用途已改解析成 battle_tile.range_mark 而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_collect_unmarked_tile_positions 的 `range_mark += sizeof(battle_tile);`） |
| M:00010221:R | battle_tile_map.width | MOVSX 讀出後存進地圖寬度全域 |
| M:0001022a:R | battle_tile_map.height | MOVSX 讀出後存進地圖高度全域 |
| M:00010238:R | chapter_battle_setup.tile_set_id | ×2、×2+1 當 FDSHAP.DAT 資源編號 |
| M:00010283:R | chapter_battle_setup.party_slot_count | 寫進 0x53BE7 |
| M:0001028d:R | chapter_battle_setup.spawn_record_count | 寫進 0x53BE3 |
| M:00010925:R | battle_tile_map.width | MOVSX 讀出後存進地圖寬度全域 |
| M:0001092e:R | battle_tile_map.height | MOVSX 讀出後存進地圖高度全域 |
| M:0001093c:R | chapter_battle_setup.tile_set_id | ×2、×2+1 當 FDSHAP.DAT 資源編號 |
| M:00010987:R | chapter_battle_setup.party_slot_count | 寫進 0x53BE7 與 0x53BEB，是填我方角色的迴圈次數 |
| M:00010991:R | chapter_battle_setup.spawn_record_count | 寫進 0x53BE3 |
| M:00010be4:R | char_spawn_record.spawn_group | 等於參數時建立這個角色 |
| M:00010c94:R | char_spawn_pos.x | 起點 + 索引 × 6 + 2 是第「索引」筆的 x，讀低 byte |
| M:00010c9b:R | char_spawn_pos.y | 第「索引」筆的 y，讀低 byte |
| M:00010d7f:R | char_spawn_record.char_id | 區塊 + 索引 × 0x1A + 0x84 |
| M:00010d8a:R | char_spawn_record.level |  |
| M:00010d92:R | char_spawn_record.team | 之後寫進 runtime_char.team |
| M:00010da4:R | char_spawn_record.char_id | 減 UNIT_ID_BASE 查敵方資料 |
| M:00010f06:R | char_spawn_record.item_ids[0] | 與 0xFF 比較，決定第 0、1 格放哪兩個道具 |
| M:00010f15:R | char_spawn_record.item_ids[0] | 放進第 0 格 |
| M:00010f1f:R | char_spawn_record.item_ids[1] | 放進第 1 格 |
| M:00010f2b:R | char_spawn_record.item_ids[1] | item_ids[0] 是 0xFF 時放進第 0 格 |
| M:00010fa8:R | char_spawn_record.drop.kind | 複製到 runtime_char.drop.kind |
| M:00010fae:R | char_spawn_record.drop.param | 以 16 bit 複製到 runtime_char.drop.param |
| M:00010fb6:R | char_spawn_record.ai_class | 複製到 runtime_char.ai_class |
| M:00010fbc:R | char_spawn_record.ai_param1 | 複製到 runtime_char.ai_param1 |
| M:00010fc2:R | char_spawn_record.ai_param2 | 複製到 runtime_char.ai_param2 |
| M:00010fc8:R | char_spawn_record.ai_tile_event | 複製到 runtime_char.ai_tile_event |
| M:00027f62:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:000284b1:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:000289eb:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:0002907a:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:0002b581:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:00034ab4:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:00034ac5:W | chapter_battle_setup.turn_events[1].turn | 區塊 +6 |
| M:000358ba:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:000359bb:W | chapter_battle_setup.turn_events[0].turn | 排在目前回合 |
| M:00035a44:W | chapter_battle_setup.turn_events[1].turn | 排在目前回合 |
| M:00035af8:W | chapter_battle_setup.turn_events[2].turn | 區塊 +9，排在目前回合 |
| M:00035c71:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:00035d45:W | chapter_battle_setup.turn_events[1].turn | 排在下一回合 |
| M:00035d5c:W | chapter_battle_setup.turn_events[0].turn | 排在目前回合 |
| M:00035d9d:W | chapter_battle_setup.turn_events[1].turn | 排在下一回合 |
| M:00035df1:W | chapter_battle_setup.turn_events[2].turn | 排在目前回合 |
| M:00035f02:W | chapter_battle_setup.turn_events[2].turn | 排在下一回合 |
| M:00035f8e:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010221:R | battle_tile_map.width | MOVSX 讀出後存進地圖寬度全域 |
| M:0001022a:R | battle_tile_map.height | MOVSX 讀出後存進地圖高度全域 |
| M:00010238:R | chapter_battle_setup.tile_set_id | ×2、×2+1 當 FDSHAP.DAT 資源編號 |
| M:00010283:R | chapter_battle_setup.party_slot_count | 寫進 0x53BE7 |
| M:0001028d:R | chapter_battle_setup.spawn_record_count | 寫進 0x53BE3 |
| M:00010925:R | battle_tile_map.width | MOVSX 讀出後存進地圖寬度全域 |
| M:0001092e:R | battle_tile_map.height | MOVSX 讀出後存進地圖高度全域 |
| M:0001093c:R | chapter_battle_setup.tile_set_id | ×2、×2+1 當 FDSHAP.DAT 資源編號 |
| M:00010987:R | chapter_battle_setup.party_slot_count | 寫進 0x53BE7 與 0x53BEB，是填我方角色的迴圈次數 |
| M:00010991:R | chapter_battle_setup.spawn_record_count | 寫進 0x53BE3 |
| I:00010bdf:1 | offsetof(chapter_battle_setup, spawn_records) | 區塊 + 索引 × 0x1A 再加 0x83 是第「索引」筆出場紀錄，之後讀 [EAX+0x15] 的 spawn_group |
| M:00010be4:R | char_spawn_record.spawn_group | 等於參數時建立這個角色 |
| I:00010c91:1 | offsetof(char_spawn_pos_table, positions) | 起點 + 索引 × 6 再加 2 跳過 count，是第「索引」筆的 x（[EAX]），[EAX+2] 是 y |
| M:00010c94:R | char_spawn_pos.x | 起點 + 索引 × 6 + 2 是第「索引」筆的 x，讀低 byte |
| M:00010c9b:R | char_spawn_pos.y | 第「索引」筆的 y，讀低 byte |
| M:00010d7f:R | char_spawn_record.char_id | 區塊 + 索引 × 0x1A + 0x84 |
| M:00010d8a:R | char_spawn_record.level |  |
| M:00010d92:R | char_spawn_record.team | 之後寫進 runtime_char.team |
| M:00010da4:R | char_spawn_record.char_id | 減 UNIT_ID_BASE 查敵方資料 |
| M:00010f06:R | char_spawn_record.item_ids[0] | 與 0xFF 比較，決定第 0、1 格放哪兩個道具 |
| M:00010f15:R | char_spawn_record.item_ids[0] | 放進第 0 格 |
| M:00010f1f:R | char_spawn_record.item_ids[1] | 放進第 1 格 |
| M:00010f2b:R | char_spawn_record.item_ids[1] | item_ids[0] 是 0xFF 時放進第 0 格 |
| M:00010fa8:R | char_spawn_record.drop.kind | 複製到 runtime_char.drop.kind |
| M:00010fae:R | char_spawn_record.drop.param | 以 16 bit 複製到 runtime_char.drop.param |
| M:00010fb6:R | char_spawn_record.ai_class | 複製到 runtime_char.ai_class |
| M:00010fbc:R | char_spawn_record.ai_param1 | 複製到 runtime_char.ai_param1 |
| M:00010fc2:R | char_spawn_record.ai_param2 | 複製到 runtime_char.ai_param2 |
| M:00010fc8:R | char_spawn_record.ai_tile_event | 複製到 runtime_char.ai_tile_event |
| I:000122ca:1 | offsetof(battle_tile_map, tiles) | 起點 + 格序 × 4 再加 4 是該格的起點，之後以 [reg] 讀 tile_word、[reg+2] 讀 flags |
| I:00012b44:1 | offsetof(battle_tile_map, tiles) | 起點 + 格序 × 4 再加 4 是該格的起點，之後以 [reg] 讀 tile_word、[reg+2] 讀 flags |
| I:00012e64:1 | offsetof(battle_tile_map, tiles) | 起點 + 格序 × 4 再加 4 是該格的起點，之後以 [reg] 讀 tile_word、[reg+2] 讀 flags |
| I:0001469e:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags) | 起點 + 格序 × 4 再加 6 是該格的 flags，以 OR 設 0x40／0x80 |
| I:000146ca:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags) | 起點 + 格序 × 4 再加 6 是該格的 flags，以 OR 設 0x40／0x80 |
| I:0001471e:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | header 4 加格內 range_mark 的位移 3 |
| I:00014876:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | header 4 加格內 range_mark 的位移 3 |
| I:0001488e:1 | sizeof(battle_tile) | 格指標前進一格（0x1488E `ADD EBX,0x4`）；用途已改解析成 battle_tile.range_mark 而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_compute_aoe_targets 的 `range_mark += sizeof(battle_tile)`） |
| I:0001497c:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 起點 + 格序 × 4 + 7 是該格的 range_mark（0x14976-0x14987）；用途現在沒有解析而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_compute_aoe_targets 的 `(uint8 *)data_fd2_battle_tile_map_ptr + (offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)) + (pos_x + pos_y * data_fd2_battle_map_width_tiles) * sizeof(battle_tile)`） |
| I:00014b31:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | header 4 加格內 range_mark 的位移 3 |
| I:00014b4b:1 | sizeof(battle_tile) | 格指標前進一格（0x14B4B `ADD EDX,0x4`）；用途已改解析成 battle_tile.range_mark 而離開本單位的候選，仍是本物件已套用的寫法（src/battle/btl_aitg.c fd2_collect_unmarked_tile_positions 的 `range_mark += sizeof(battle_tile);`） |
| I:0001981b:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:00019a09:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:00019b56:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:00019c4b:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| M:00027f62:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:000284b1:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:000289eb:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:0002907a:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| M:0002b581:R | chapter_battle_setup.tile_set_id | ×2 當 FDSHAP.DAT 資源編號 |
| I:0002cc67:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:0002d105:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:00031d7a:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| I:00031e54:1 | BATTLE_TILE_MAP_DIALOG_ONLY | 沒有載入 tile map、對話照戰場中的版面顯示的記號值；寫入時轉成 (battle_tile_map *) |
| M:00034ab4:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:00034ac5:W | chapter_battle_setup.turn_events[1].turn | 區塊 +6 |
| M:000358ba:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:000359bb:W | chapter_battle_setup.turn_events[0].turn | 排在目前回合 |
| M:00035a44:W | chapter_battle_setup.turn_events[1].turn | 排在目前回合 |
| M:00035af8:W | chapter_battle_setup.turn_events[2].turn | 區塊 +9，排在目前回合 |
| M:00035c71:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
| M:00035d45:W | chapter_battle_setup.turn_events[1].turn | 排在下一回合 |
| M:00035d5c:W | chapter_battle_setup.turn_events[0].turn | 排在目前回合 |
| M:00035d9d:W | chapter_battle_setup.turn_events[1].turn | 排在下一回合 |
| M:00035df1:W | chapter_battle_setup.turn_events[2].turn | 排在目前回合 |
| M:00035f02:W | chapter_battle_setup.turn_events[2].turn | 排在下一回合 |
| M:00035f8e:W | chapter_battle_setup.turn_events[0].turn | 排在下一回合 |
