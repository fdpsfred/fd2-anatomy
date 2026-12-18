# rest_util_pathfnd
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/util/pathfnd.c` 中沒有被其他單位認領的 22 筆必要紀錄：洪水填充（fd2_init_movement_range_floodfill、fd2_flood_fill_movement_range_recursive、fd2_flood_fill_neighbor_step）與方向路徑搜尋（fd2_pathfind_to_destination、fd2_pathfind_recursive_with_direction、fd2_pathfind_neighbor_step_with_tiebreak、fd2_pathfind_record_destination_xy、fd2_pathfind_count_unique_directions）對 tile map 格、格旗標與步驟堆疊的常數。路徑搜尋的全域、`pathfind_step_frame`、`floodfill_step_frame`、`enum pathfind_mode`、`enum pathfind_result` 已由 `object3_00060000` 定義並套用，`battle_tile_map`、`battle_tile`、`enum battle_tile_mask`、`enum battle_tile_flag` 已在 HEAD 的 `src/include/battle.h`。本單位沿用這些定義，只新增兩個名稱。分成七類：

1. **tile map 的寬、高與起點格標記位移：沿用 `battle_tile_map`、`battle_tile`。** 兩個進入函式把 tile map 參數存進 EAX（0x4E065、0x4E1EB），0x4E06D／0x4E1F3 `MOV BL,[EAX]` 讀 +0 byte、0x4E075／0x4E1FB `MOV BL,[EAX+0x2]` 讀 +2 byte，存進 `data_fd2_battle_pathfind_map_width`／`_height`（0x4E06F、0x4E078、0x4E1F5、0x4E1FE），是 `battle_tile_map.width`、`height` 的低 byte，寫 `offsetof(battle_tile_map, width)`、`offsetof(battle_tile_map, height)`。起點格標記的位址是「格序 × 4 + 7 + tile map 起點」（0x4E0AE `SHL EBX,2`、0x4E0B1 `ADD EBX,7`、0x4E0B4 `ADD EBX,[0x60064]`；0x4E234、0x4E237、0x4E23A 同），再以 0x4E0D2／0x4E258 `MOV [EBX],CL` 寫入步數上限，7 = header 長度 4 + 格內 +3 `range_mark`，寫 `offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark)`（HEAD 的 src/ 已是這個寫法）。

2. **格大小 4：`sizeof(battle_tile)`。** 兩個遞迴函式在 x 方向前進或後退一格時對格標記位址加減 4：0x4E0F2 `ADD EBX,4`（右，0x4E0E8 `INC DL`、0x4E0EA 與寬度比較之後）、0x4E111 `SUB EBX,4`（左，0x4E10F `DEC DL` 之後）、0x4E29B `ADD EBX,4`（右，0x4E291、0x4E293）、0x4E2C0 `SUB EBX,4`（左，0x4E2BE）。y 方向則加減 EBP（列距，0x4E134、0x4E152、0x4E2E9、0x4E30D）。四筆都是一格 `battle_tile` 的大小。

3. **圖塊編號遮罩：沿用 `BATTLE_TILE_ID_MASK`。** 兩個鄰格步驟在 0x4E170／0x4E332 `MOV AX,[EBX-3]` 讀格的 `tile_word`（EBX 指向 +3，−3 是 +0），0x4E174／0x4E336 `AND AH,0x3` 等於 `tile_word & 0x3FF`，再 0x4E177／0x4E339 `SHL AX,2` 當 `tile_attribute` 的索引，寫 `BATTLE_TILE_ID_MASK`（與 fd2_read_tile_attribute_at_pos、rest_battle_battle 的交出事項同義）。

4. **路徑方向變化權重：在 `enum battle_tile_mask` 新增 `BATTLE_TILE_PATH_WEIGHT_MASK = 0xFC00`。** fd2_pathfind_count_unique_directions 數步驟堆疊中方向碼的段數，回傳「段數 << 2」（0x4E3E4-0x4E3F4、0x4E3FB `SHL AL,2`）。fd2_pathfind_neighbor_step_with_tiebreak 在 0x4E37A-0x4E382 把它 OR 進格 +1 byte（`tile_word` 的高 byte），同時以 0x4E37D `AND AH,0x3` 保留圖塊編號的 bit 8～9；同分時以 0x4E369 讀回 +1 byte、0x4E36C `AND AH,0xFC` 取出舊權重，新權重較大才更新（0x4E36F-0x4E371 `CMP`／`JBE`）。所以 `tile_word` 的 bit 10～15 是路徑搜尋保存的方向段數，遮罩 0xFC00；fd2_battle_reset_tile_transient_state 以 `AND 0x3` 清除這幾個 bit（0x4DC21-0x4DC27）。0x4E36C 的 0xFC 寫 `BATTLE_TILE_PATH_WEIGHT_MASK >> 8`，0x4E37D 的 0x3 寫 `BATTLE_TILE_ID_MASK >> 8`（與 rest_save_save 對 0x4DC24 的寫法相同）。取名 PATH_WEIGHT 而不是 TURNS：數的是方向「段數」（第一段也算一次，0x4E3E2 的哨兵使第一個框架必定計數），不是轉彎數。`battle_tile.tile_word` 註解中的「battle scratch」補上這個用途。

5. **格旗標：沿用 `BATTLE_TILE_FLAG_UNIT`、`BATTLE_TILE_FLAG_UNIT_ADJACENT`。** 格 +2 byte 以 `[EBX-1]` 讀取（0x4E193、0x4E397、0x4E3B3）。0x40：0x4E196、0x4E39A `TEST AL,0x40`／`JNZ` 拒絕進入，0x4E3B6 `TEST AL,0x40`／`JZ` 不成立時記下該格座標（模式 `PATHFIND_MODE_LOCATE` 找角色所在格）；寫入端是 fd2_mark_unit_and_adjacent_tiles 0x146A1 `OR byte ptr [EAX],0x40`（角色所在格）。0x80：0x4E19A、0x4E3A2 `TEST AL,0x80`／`JZ` 不成立時 `XOR CL,CL`（0x4E19E、0x4E3A6），可進入但不再擴展；寫入端是 0x146CD `OR byte ptr [EAX],0x80`（角色的四個鄰格）。意義與 `enum battle_tile_flag` 的定義一致（object2_00053a5d、params_battle_btl_aitg、rest_battle_btl_aitg 的結論）。

6. **方向碼哨兵：在 `src/include/util.h` 新增 `enum pathfind_direction_mark { PATHFIND_DIRECTION_NONE = 0xFF }`。** fd2_pathfind_count_unique_directions 0x4E3E2 `MOV BH,0xff` 是「前一個方向碼」的初值，0x4E3E4 讀框架 `direction`、0x4E3E7 `CMP AL,BH`、0x4E3E9 `JZ`：方向碼只有 `enum facing` 的 0～3（0x4E27C、0x4E2B5、0x4E2DA、0x4E302），0xFF 不等於任何方向，第一個框架必定計數。這是一個哨兵值，不是 `enum facing` 的成員（facing 欄位不會存它），所以另立一個只有一個成員的 enum 放在路徑搜尋所屬的 util.h，與 `enum pathfind_result` 並列。

7. **洪水填充的框架大小 7：`sizeof(floodfill_step_frame)`。** fd2_flood_fill_movement_range_recursive 每層在步驟堆疊推入 7 byte 的框架（0x4E0DC 寫 +0 word、0x4E0DF 寫 +2 byte、0x4E0E2 寫 +3 dword、0x4E0E5 `ADD EDI,7`），退出時 0x4E160 `SUB DI,7` 彈出、0x4E164-0x4E16A 讀回剛彈出的那個框架。這個框架是 `object3_00060000` 定義的 struct `floodfill_step_frame`（`src/include/util.h`，7 byte），兩筆立即數都是它的大小，寫 `sizeof(floodfill_step_frame)`；src/ 以 `floodfill_step_frame *` 加 1 推入，大小隱含在指標型別裡。

## 型別、長度、邊界與依據

- `battle_tile` 4 byte（`ASSERT_SIZE(battle_tile, 4)`），`offsetof(battle_tile_map, tiles)` 4、`offsetof(battle_tile, range_mark)` 3，合計 7；`offsetof(battle_tile_map, width)` 0、`height` 2。
- 鄰格位址寫成 `tile_mark + sizeof(battle_tile)`、`tile_mark - sizeof(battle_tile)`（0x4E29B、0x4E2C0 的 `ADD EBX,4`、`SUB EBX,4`）：`tile_mark` 是 `uint8 *`，加上無號的 4 與加上 int 的 4 產生相同的位址運算，不涉及比較與號性。
- `tile->tile_word & BATTLE_TILE_ID_MASK`：`tile_word` 是 `uint16`，結果乘 `sizeof(tile_attribute)` 後轉成 `uint16`（0x4E336-0x4E339 的 `AND AH,3`、`SHL AX,2`），與字面 0x3FF 的值與運算相同。
- `(uint8)(*weight_byte & (BATTLE_TILE_PATH_WEIGHT_MASK >> 8))`（`weight_byte` 指向 `tile_word` 的高 byte，0x4E369、0x4E37A）：常數運算式 0xFC00 >> 8 = 0xFC，`(BATTLE_TILE_ID_MASK >> 8)` = 3；兩者都在 `(uint8)` 轉型內，0x4E36F-0x4E371 的比較是無號（`JBE`）。
- `flags & BATTLE_TILE_FLAG_UNIT` 等只與 0 做相等比較，不涉及號性。
- `prev_direction = PATHFIND_DIRECTION_NONE`：`prev_direction` 是 `uint8`，存入 0xFF；之後只與框架 `direction` 做相等比較（0x4E3E7、0x4E3E9）。
- `enum battle_tile_mask` 新增 0xFC00 後，成員值都在 0～0xFFFF，Watcom 與 ghidra_apply.py 的最小大小都是 2 byte；Ghidra 中這個 enum 現在是 2 byte（`get_enum_values` 查過），放得下 0xFC00，大小不變。`enum pathfind_direction_mark` 沒有被 `/* enum X */` 註明在任何整數上，以最小大小 1 byte 建立。
- 本單位沒有全域（路徑搜尋的全域屬於 `object3_00060000`，已定型），「## 全域型別」一節省略。

## 後續事項

- followups.tsv 沒有任何一則。
- object3_00060000.md「## 交出的事項」給本單位的一項（方向碼 I:0004e27c:1、I:0004e2b5:1、I:0004e302:1 與框架大小 I:0004e288:1、I:0004e31b:1、I:0004e3ef:1、I:0004e43b:1 由該單位認領；0x4E3E2 的 0xFF 等其餘候選仍屬本單位）：成立。這七筆已不在本單位的候選中（已被該單位 commit 的紀錄認領），本單位不列；0x4E3E2 的 0xFF 寫 `PATHFIND_DIRECTION_NONE`（設計第 6 類）。依據：0004e27c, 0004e288, 0004e2b5, 0004e302, 0004e31b, 0004e3e2, 0004e3ef, 0004e43b。
- object2_00053a5d.md「## 交出的事項」給持有 `battle_tile.flags` 位元紀錄的單位那一項（0x40 是格上有角色、0x80 是與角色相鄰）：成立。讀取端 0x4E196、0x4E39A、0x4E3B6 寫 `BATTLE_TILE_FLAG_UNIT`，0x4E19A、0x4E3A2 寫 `BATTLE_TILE_FLAG_UNIT_ADJACENT`（設計第 5 類）。依據：0004e193, 0004e196, 0004e19a, 0004e19e, 0004e397, 0004e39a, 0004e3a2, 0004e3a6, 0004e3b3, 0004e3b6。
- rest_battle_btl_aitg.md「## 交出的事項」給本單位的共用定義一項（`enum battle_tile_flag`、`enum battle_tile_range_mark` 的整段與錨點）：兩段都已在 HEAD 的 `src/include/battle.h`，本單位只沿用 `BATTLE_TILE_FLAG_UNIT`、`BATTLE_TILE_FLAG_UNIT_ADJACENT`，不插入任何一段。該項提到的 `fd2_battle_reset_tile_transient_state` 0x4DC13 的 0xFF 在 `src/save/save.c`，不是本單位（`rest:util/pathfnd.c`）的候選，由 rest_save_save 寫成 `BATTLE_TILE_NOT_IN_RANGE`。依據：0004dc13, 0004dc15, 0004e39a, 0004e3a2, 0004e3b6。
- rest_battle_battle.md「## 交出的事項」給本單位的一項（`attr_word & 0x3FF` 若是圖塊編號遮罩就沿用 `BATTLE_TILE_ID_MASK`）：成立。0x4E170／0x4E332 讀格 +0 word，0x4E174／0x4E336 `AND AH,0x3` 取低 10 bit 當 `tile_attribute` 的索引（0x4E177-0x4E182、0x4E339-0x4E344），寫 `BATTLE_TILE_ID_MASK`（設計第 3 類）。依據：0004e170, 0004e174, 0004e177, 0004e332, 0004e336, 0004e339。
- params_battle_btl_aitg.md「## 後續事項」提到讀取端 0x4E39A、0x4E3A2 由本單位命名：與上面 object2_00053a5d 那一項同一結論。
- 其他已 commit 的設計紀錄的「## 交出的事項」中，沒有其他項目指名本單位、本單位的候選 key 或位址。

## 重大翻案

- src/util/pathfnd.c 的函式標頭把格旗標 0x40 說成「不可通行（impassable）」或「目的地旗標」、把 0x80 說成「移動陷阱（movement sink）」，其實 0x40 標的是角色所在的格、0x80 標的是角色的四個鄰格（0x146A1、0x146CD 寫入，0x4E196、0x4E39A、0x4E3B6、0x4E19A、0x4E3A2 讀取）；路徑不能進入有角色的格，走進角色旁邊的格就停下。
- `battle_tile.tile_word` 的 bit 10～15 不只是戰鬥中的暫存位元：路徑搜尋把到達該格的路徑的方向段數存在那裡，同分時段數較多的路徑勝出（0x4E369-0x4E382、0x4E3FB）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`src/util/pathfnd.c` 中 fd2_flood_fill_neighbor_step、fd2_pathfind_recursive_with_direction、fd2_pathfind_neighbor_step_with_tiebreak、fd2_pathfind_record_destination_xy 的函式標頭與行內註解仍以「impassable」「movement sink」「destination-flagged tile」「ignore-obstacles」描述 0x40／0x80 與模式 2（HEAD 第 73、152、159-160、238、345、353、359-360、426、429、442-445、671、933-936 行），改寫時改成「a tile a marked unit stands on」「a tile next to a marked unit」；Ghidra plate 同步。本單位的套用只替換常數本身，不改這些說明。依據 0x146A1、0x146CD、0x4E196、0x4E19A、0x4E39A、0x4E3A2、0x4E3B6。

## 套用

**前置單位**：無。用到的既有名稱 `battle_tile_map`、`battle_tile`、`BATTLE_TILE_ID_MASK`、`BATTLE_TILE_FLAG_UNIT`、`BATTLE_TILE_FLAG_UNIT_ADJACENT`（battle.h）都已在 HEAD。新增的 `BATTLE_TILE_PATH_WEIGHT_MASK` 與 `enum pathfind_direction_mark` 只有本單位使用。檔案都維持 CRLF；`pathfnd.c` 的行號以 HEAD 為準。

1. `src/include/battle.h`，`enum battle_tile_mask` 一段（HEAD 第 127-132 行）：
   - 第 127-128 行
     ```
     /* Masks of the battle_tile fields that fd2_read_tile_attribute_at_pos
      * extracts. */
     ```
     換成
     ```
     /* Masks of the battle_tile fields: the tile id and the tile event number
      * that fd2_read_tile_attribute_at_pos extracts, and the path weight that
      * fd2_pathfind_neighbor_step_with_tiebreak keeps in the tile word. */
     ```
   - 第 131 行 `    BATTLE_TILE_EVENT_MASK = 0x1F   /* battle_tile.flags: tile event number (0 = none) */` 換成下面兩行：
     ```
         BATTLE_TILE_EVENT_MASK = 0x1F,  /* battle_tile.flags: tile event number (0 = none) */
         BATTLE_TILE_PATH_WEIGHT_MASK = 0xFC00 /* battle_tile.tile_word: direction-run count << 2 of the path that last marked the tile; on an equal residual in PATHFIND_MODE_PATH_TIEBREAK the larger count wins */
     ```
     檔中若這一段已被別的單位改過（第 131 行不是上面的原文），停下回報 blocked。
2. `src/include/battle.h` 第 104 行（`battle_tile.tile_word` 的註解）：把其中的 `bits 10-15: battle scratch, cleared by fd2_battle_reset_tile_transient_state` 換成 `bits 10-15: path weight (BATTLE_TILE_PATH_WEIGHT_MASK), cleared by fd2_battle_reset_tile_transient_state`，該行其餘文字不動。
3. `src/include/util.h`：在 `enum pathfind_result` 那一段的結尾 `};`（`    PATHFIND_UNREACHABLE = 0xFF` 的下一行）之後空一行，插入下面這一段（段後空一行，接原本的 `#pragma pack(1)`）：
   ```
   /* Previous direction before the first frame when
    * fd2_pathfind_count_unique_directions counts the direction runs of the step
    * stack: no direction code (enum facing) equals it, so the first frame always
    * starts a run. */
   enum pathfind_direction_mark {
       PATHFIND_DIRECTION_NONE = 0xFF
   };
   ```
4. `src/util/pathfnd.c`（HEAD 行號）：
   - 第 16 行 ` * 0xFF prev-dir sentinel makes the first frame always count). No params (state via` → ` * PATHFIND_DIRECTION_NONE prev-dir sentinel makes the first frame always count). No params (state via`。
   - 第 30 行 `    prev_dir = 0xFF;` → `    prev_dir = PATHFIND_DIRECTION_NONE;`。
   - 第 93、95、271、273 行中的 `btm_ptr + 4` 各換成 `btm_ptr + sizeof(battle_tile)`；第 102、104、282、284 行中的 `btm_ptr - 4` 各換成 `btm_ptr - sizeof(battle_tile)`（每行只有這一處，行內其餘文字不動）。
   - 第 176、382 行 `        + (uint16)((attr_word & 0x3FF) << 2)))->terrain_class;` → `        + (uint16)((attr_word & BATTLE_TILE_ID_MASK) << 2)))->terrain_class;`。
   - 第 186 行 `        && (flags & 0x40) == 0) {` → `        && (flags & BATTLE_TILE_FLAG_UNIT) == 0) {`。
   - 第 187 行與第 428 行 `if ((flags & 0x80) != 0) {` 中的 `0x80` → `BATTLE_TILE_FLAG_UNIT_ADJACENT`（縮排不動）。
   - 第 425 行 `    if ((flags & 0x40) != 0) {` → `    if ((flags & BATTLE_TILE_FLAG_UNIT) != 0) {`。
   - 第 406 行 `        if (dir_code <= (uint8)(*(btm_attr_ptr - 2) & 0xFC)) {` → `        if (dir_code <= (uint8)(*(btm_attr_ptr - 2) & (BATTLE_TILE_PATH_WEIGHT_MASK >> 8))) {`。
   - 第 413 行 `    *(btm_attr_ptr - 2) = (uint8)(dir_code | (*(btm_attr_ptr - 2) & 0x03));` → `    *(btm_attr_ptr - 2) = (uint8)(dir_code | (*(btm_attr_ptr - 2) & (BATTLE_TILE_ID_MASK >> 8)));`。
   - 第 469 行 `    if ((*(btm_attr_ptr - 1) & 0x40) != 0) {` → `    if ((*(btm_attr_ptr - 1) & BATTLE_TILE_FLAG_UNIT) != 0) {`。
   - `pathfnd.c` 只 include `fd2.h`，`fd2.h` 已 include `battle.h` 與 `util.h`，不必加 include。
5. tests/：沒有測試引用被替換的字面值或新名稱，不必修改。
6. 預期 FD2.EXE 逐 byte 相同：所有替換都是值相同的常數運算式，比較的號性不變（見「型別、長度、邊界與依據」）。

### 手動

- 無。`enum battle_tile_mask` 的新成員與 `enum pathfind_direction_mark`（`/fd2/util`）由 `ghidra_apply.py` 依 header 套用；`battle_tile_mask` 維持 2 byte（新值 0xFC00 放得下）。成員值只用整數，沒有函式型巨集。本單位沒有以 `/* enum X */` 註明任何欄位、參數、回傳或全域，也沒有參數改名。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0x7 | 1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 0004e234, 0004e237, 0004e23a, 0004e258 | 起點格的 range_mark 位址 = 格序 × 4 + header 4 + 格內 +3 |
| local:fd2_pathfind_recursive_with_direction:carry_check_a | 0x4 | 1 | sizeof(battle_tile) | 0004e291, 0004e29b, 0004e29e | 右鄰格 |
| m:b:local:fd2_flood_fill_movement_range_recursive:pState+0x3 | 0x4 | 1 | sizeof(battle_tile) | 0004e10f, 0004e111, 0004e114 | 左鄰格 |
| m:b:local:fd2_flood_fill_neighbor_step:btm_attr_ptr+0x0 | 0x3 | 1 | BATTLE_TILE_ID_MASK | 0004e170, 0004e174, 0004e177 | AND AH,3 即 tile_word & 0x3FF |
| m:b:local:fd2_flood_fill_neighbor_step:btm_attr_ptr+0x0 | 0x40 | 1 | BATTLE_TILE_FLAG_UNIT | 0004e193, 0004e196, 0004e198 | 有角色的格不能進入 |
| m:b:local:fd2_flood_fill_neighbor_step:btm_attr_ptr+0x0 | 0x80 | 1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 0004e19a, 0004e19c, 0004e19e | 角色鄰格：殘餘步數歸 0 |
| m:b:local:fd2_pathfind_neighbor_step_with_tiebreak:btm_attr_ptr+0x0 | 0x3 | 1 | BATTLE_TILE_ID_MASK | 0004e332, 0004e336, 0004e339 | AND AH,3 即 tile_word & 0x3FF |
| m:b:local:fd2_pathfind_neighbor_step_with_tiebreak:btm_attr_ptr+0x0 | 0x40 | 1 | BATTLE_TILE_FLAG_UNIT | 0004e397, 0004e39a, 0004e39c | 有角色的格不能進入 |
| m:b:local:fd2_pathfind_neighbor_step_with_tiebreak:btm_attr_ptr+0x0 | 0x80 | 1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 0004e3a2, 0004e3a4, 0004e3a6 | 角色鄰格：殘餘步數歸 0 |
| m:b:local:fd2_pathfind_record_destination_xy:btm_attr_ptr+0x0 | 0x40 | 1 | BATTLE_TILE_FLAG_UNIT | 0004e3b3, 0004e3b6, 0004e3b8, 0004e3c1 | 模式 2 記下角色所在格的座標 |
| m:b:local:fd2_pathfind_recursive_with_direction:pState+0x4 | 0x4 | 1 | sizeof(battle_tile) | 0004e2be, 0004e2c0, 0004e2c3 | 左鄰格 |
| m:b:ptr:g:data_fd2_battle_pathfind_step_stack+0x3 | 0xff | 1 | PATHFIND_DIRECTION_NONE | 0004e3e2, 0004e3e4, 0004e3e7, 0004e3e9 | 前一個方向碼的初值，第一個框架必定計數 |
| ret:fd2_pathfind_count_unique_directions | 0x3 | 1 | BATTLE_TILE_ID_MASK >> 8 | 0004e37a, 0004e37d, 0004e380, 0004e382 | tile_word 高 byte 中圖塊編號的 bit 8～9 |
| ret:fd2_pathfind_count_unique_directions | 0xfc | 1 | BATTLE_TILE_PATH_WEIGHT_MASK >> 8 | 0004e369, 0004e36c, 0004e36f, 0004e371, 0004e3fb | tile_word 高 byte 中的方向段數權重 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0004e06d:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte |
| M:0004e075:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte |
| I:0004e0b1:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 起點格的 range_mark 位址 = 格序 × 4 + header 4 + 格內 +3 |
| I:0004e0e5:1 | sizeof(floodfill_step_frame) | ADD EDI,7 推入一個框架；src/ 是 floodfill_step_frame 指標加 1 |
| I:0004e0f2:1 | sizeof(battle_tile) | 右鄰格 |
| I:0004e160:1 | sizeof(floodfill_step_frame) | SUB DI,7 彈出一個框架；src/ 的遞迴返回後沿用自己的框架指標，沒有對應的字面值 |
| M:0004e1f3:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte |
| M:0004e1fb:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0004e06d:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte |
| M:0004e075:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte |
| I:0004e0b1:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 起點格的 range_mark 位址 = 格序 × 4 + header 4 + 格內 +3 |
| I:0004e0e5:1 | sizeof(floodfill_step_frame) | ADD EDI,7 推入一個框架；src/ 是 floodfill_step_frame 指標加 1 |
| I:0004e0f2:1 | sizeof(battle_tile) | 右鄰格 |
| I:0004e111:1 | sizeof(battle_tile) | 左鄰格 |
| I:0004e160:1 | sizeof(floodfill_step_frame) | SUB DI,7 彈出一個框架；src/ 的遞迴返回後沿用自己的框架指標，沒有對應的字面值 |
| I:0004e174:1 | BATTLE_TILE_ID_MASK | AND AH,3 即 tile_word & 0x3FF |
| I:0004e196:1 | BATTLE_TILE_FLAG_UNIT | 有角色的格不能進入 |
| I:0004e19a:1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 角色鄰格：殘餘步數歸 0 |
| M:0004e1f3:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte |
| M:0004e1fb:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte |
| I:0004e237:1 | offsetof(battle_tile_map, tiles) + offsetof(battle_tile, range_mark) | 起點格的 range_mark 位址 = 格序 × 4 + header 4 + 格內 +3 |
| I:0004e29b:1 | sizeof(battle_tile) | 右鄰格 |
| I:0004e2c0:1 | sizeof(battle_tile) | 左鄰格 |
| I:0004e336:1 | BATTLE_TILE_ID_MASK | AND AH,3 即 tile_word & 0x3FF |
| I:0004e36c:1 | BATTLE_TILE_PATH_WEIGHT_MASK >> 8 | tile_word 高 byte 中的方向段數權重 |
| I:0004e37d:1 | BATTLE_TILE_ID_MASK >> 8 | tile_word 高 byte 中圖塊編號的 bit 8～9 |
| I:0004e39a:1 | BATTLE_TILE_FLAG_UNIT | 有角色的格不能進入 |
| I:0004e3a2:1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 角色鄰格：殘餘步數歸 0 |
| I:0004e3b6:1 | BATTLE_TILE_FLAG_UNIT | 模式 2 記下角色所在格的座標 |
| I:0004e3e2:1 | PATHFIND_DIRECTION_NONE | 前一個方向碼的初值，第一個框架必定計數 |
