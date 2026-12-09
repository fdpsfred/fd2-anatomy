# rest_battle_btl_init
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/battle/btl_init.c 三個函式中沒有其他單位認領的 18 筆必要候選：fd2_convert_battle_tiles_to_24px（0x1399C）的 6 筆、fd2_init_runtime_char_for_battle（0x10C50）的 9 筆、fd2_init_runtime_char_from_base_growth（0x112A5）的 3 筆。它們不構成一個新的 struct，而是分屬既有型別的欄位、位移與長度，加上三組新的常數。每筆都讀過 asm。

### 1. 24×24 圖塊庫的檔頭（fd2_convert_battle_tiles_to_24px）

函式 malloc 一塊「6 byte 檔頭 + 圖塊數 × 0x240」的緩衝區（0x139B1-0x139C6：圖塊數 ×9 再 ×64 = ×0x240，0x139C2 `ADD EAX,0x6`），在 +0、+2、+4 以 word 寫入寬 0x18、高 0x18 與來源的圖塊數（0x139DE、0x139E3、0x139EC），把 +6 起的圖塊區清 0（0x13A00 `LEA EAX,[EDI+0x6]` 當 memset 目的、長度 ×0x240），再把第 i 個圖塊展開到 `緩衝區 + i × 0x240 + 6`（0x13A20-0x13A2D，fd2_tile_blit_24x24_passthrough 第 2 個參數）。檔頭就是 src/include/gfx.h 已有的 `tile_sheet_header`（寬、高、圖塊數各 uint16，大小 6）；它的註解已寫明本函式建出「同一個檔頭後接 tile_count 個 TILE_SIZE × TILE_SIZE 圖塊」。所以：

- M:000139de:W、M:000139e3:W、M:000139ec:W 是 `tile_sheet_header.tile_width`、`.tile_height`、`.tile_count`。
- I:000139c2:1、D:00013a00:1、I:00013a2a:1 的 6 都是 `sizeof(tile_sheet_header)`：配置長度加上檔頭長度、圖塊區的起點、第 i 個圖塊位址中跳過檔頭。
- 0x240 不是立即數（由移位組成，沒有紀錄），等於 `TILE_SIZE * TILE_SIZE`（每個展開圖塊 24 列 × 24 byte，0x13A1E 的列距 0x18 就是 `TILE_SIZE`）；套用時一併把 src/ 的三處 `0x240` 改成 `(TILE_SIZE * TILE_SIZE)`（object2_00053a5d 交出的事項）。

不另外為「檔頭 + 圖塊陣列」建 struct：圖塊數由執行時決定，函式只以「檔頭之後的位移」存取，`tile_sheet_header` 加 `sizeof` 已能完整表達。

### 2. 出場紀錄的位移（fd2_init_runtime_char_for_battle）

- D:00010d79:1（0x10D79 `LEA ESI,[EAX+0x83]`，EAX = 索引 × 0x1A + [0x53A55]，0x10D6C-0x10D77）：0x83 是 `chapter_battle_setup.spawn_records` 的位移（field.h 已有 `ASSERT_OFFSET(chapter_battle_setup, spawn_records, 0x83)`），ESI 是第 char_field_idx 筆 `char_spawn_record`；0x10D7F 以 `[EAX+0x84]` 讀同一筆的 +1 `char_id`。寫 `offsetof(chapter_battle_setup, spawn_records)`。
- D:00010f81:1（0x10F81 `LEA EAX,[ESI+0xd]`，memmove 的來源，長度 4，目的 runtime_char +0x1A，0x10F7F-0x10F8D）：`offsetof(char_spawn_record, spells_known_bitmap)`。

### 3. 道具編號的空值 `ITEM_ID_EMPTY`（新常數）

三處比較都是「道具編號 byte 零擴展後與 0xFF 比較」。`item_ids[2..7]` 與 `carried_items` 的項目是 0xFF 時，由它建出的那一格標成空格；`item_ids[0]` 是 0xFF 時則是 `item_ids[1]` 移到第 0 格、第 1 格成為空格，被標空的不是 `item_ids[0]` 對應的那一格。`item_ids[1]` 從不和 0xFF 比較：0x10F11-0x10F22 這條路徑不管它的值都把第 1 格的旗標寫成 0x40（0x10F1B）。

- 0x10F06 `MOVZX EAX,byte ptr [ESI+0x5]`／0x10F0A `CMP EAX,0xff`／0x10F0F `JZ`：出場紀錄 `item_ids[0]` 不是 0xFF 時，第 0、1 格放 `item_ids[0]`、`item_ids[1]`，旗標都是 0x40（0x10F11-0x10F22）；是 0xFF 時，第 0 格放 `item_ids[1]`、旗標 0x40（0x10F27-0x10F2E），第 1 格標 `SLOT_EMPTY`（0x10F31）。
- 0x10F51 `MOVZX EDI,byte ptr [ESI+EAX*1+0x7]`／0x10F5D `CMP EDI,0xff`／0x10F63 `JZ`：`item_ids[2+i]` 是 0xFF 時第 2+i 格標 `SLOT_EMPTY`（0x10F39）。
- 0x11379 `MOVZX EBX,byte ptr [EDI+EAX*1+0xe]`／0x11383 `CMP EBX,0xff`／0x11389 `JZ`：`character_base.carried_items[i]` 是 0xFF 時第 2+i 格標 `SLOT_EMPTY`（0x11365）。

0xFF 是「這一項沒有道具」的道具編號，不是任何道具（道具編號 0x00–0xD6）。新增 `enum item_id_marker { ITEM_ID_EMPTY = 0xFF }`，放在 common.h `enum inventory_slot_flag` 之後（道具編號是跨子系統的值，`inventory_slot.item_id` 也在 common.h）。這一段已由 rest_rsrc_rsrc 照本紀錄的文字插進 HEAD 的 common.h 第 111～118 行，與「套用」第 1 項逐字相同。

三處比較的 src/ 寫法：FD2.LE 在 0x10F06（`0F B6 46 05` MOVZX／`3D FF 00 00 00` CMP EAX,0xFF）、0x10F51／0x10F5D（`0F B6 7C 06 07`／`81 FF FF 00 00 00`）與 0x11379／0x11383（`0F B6 5C 07 0E`／`81 FB FF 00 00 00`）都是零擴展後與 0xFF 比較；HEAD 的 `(int8)x == -1` 在重建版編成 movsx 後 `cmp eax,-1`，兩者對同一個 byte 都在它等於 0xFF 時成立，行為相同。第 2 階段要求 FD2.EXE 不變，所以保留 HEAD 的「先轉 int8、與 int 的 −1 比較」形式，只把 −1 換成常數：寫 `(int8)x == (int)(int8)ITEM_ID_EMPTY`。`(int)(int8)ITEM_ID_EMPTY` 是 int 常數 −1，運算式與 HEAD 的 `(int8)x == -1` 型別與值都相同，Watcom 仍編成 movsx／`cmp eax,-1`；同一種寫法已在 src/gfx/rndscene.c 第 1569 行、src/gfx/blittile.c 第 118 行以 `(int)(int8)BATTLE_TILE_NOT_IN_RANGE` 使用並維持 FD2.EXE 不變。不用 `x == ITEM_ID_EMPTY` 與 `(int8)x == (int8)ITEM_ID_EMPTY`：套用者實際建置過，兩者都被 Watcom 編成 `cmp byte ptr [...],0xff`，使 fd2_init_runtime_char_for_battle 長 3 byte、FD2.EXE 改變。

### 4. 隊伍編號 `TEAM_PLAYER` 與掉落種類 `DROP_NONE`（沿用）

- I:00010fd2:1（0x10FCE `MOVZX EAX,byte ptr [EDX+0x6]`／0x10FD2 `CMP EAX,0x2`／0x10FD5 `JNZ`）：剛寫入的 `runtime_char.team`（0x10EF5）等於 2 時 `exp` 清 0，否則寫 0xFF。`TEAM_PLAYER`。
- I:0001133b:1（0x1133B `MOV byte ptr [ESI+0x6],0x2`）：名冊角色的 `team` 一律寫 2。`TEAM_PLAYER`。
- I:000113d1:1（0x113D1 `MOV byte ptr [ESI+0x31],0xff`）：名冊角色的 `drop.kind` 寫「沒有掉落」。沿用 runtime_char 紀錄指定的 `DROP_NONE`。

### 5. 非我方單位的經驗值 `EXP_NON_PLAYER_UNIT`（新常數）

I:00010fdd:1（0x10FDD `MOV byte ptr [EDX+0x3C],0xff`）：team 不是 `TEAM_PLAYER`（敵方、友軍 NPC）的單位出場時 `runtime_char.exp` 寫 0xFF，我方寫 0（0x10FD7）。依 runtime_char 紀錄對 +0x3C 全部 9 筆引用的整理，沒有任何指令拿 `exp` 與 0xFF 比較；這個值是寫進遊戲狀態、與我方的 0 區分的固定記號（狀態面板 0x180BF 以 MOVZX 讀出 `exp` 直接交給 0x187D6 畫數字），不是一般的計數。為了讓寫入處說出「這是非我方的記號」，新增 `enum exp_marker { EXP_NON_PLAYER_UNIT = 0xFF }`，放在 common.h `enum exp_rule` 之前。

### 6. 戰場格旗標：沿用 rest_battle_btl_aitg 的 `enum battle_tile_flag`

I:00010cf7:1（0x10CF7 `TEST byte ptr [EDI+EAX*1+0x6],0x40`／0x10CFC `JNZ`）：EDI =（row × 寬 + col）× 4，EAX = [0x53A51]（0x10CE4-0x10CF2），所以 +6 是 `battle_tile_map.tiles[row × 寬 + col].flags`（檔頭 4 byte + 格 +2）。設了 0x40 的格不當出場位置。這個位元由同一個函式前面的 fd2_paint_threat_overlay_for_team(0)、(1)（0x10CA3 `PUSH 0x0`／0x10CA5 `CALL 0x145CD`、0x10CAD `PUSH 0x1`／0x10CAF `CALL 0x145CD`）經 0x14625 以 0x146A1 `OR byte ptr [EAX],0x40` 標在兩隊角色所在的格；尋路讀取端 0x4E39A `TEST AL,0x40`／`JNZ 0x4E1A4` 拒絕進入、0x4E3B6 `TEST AL,0x40` 把它當搜尋目的。同一組旗標的 0x80 由 0x146CD `OR byte ptr [EAX],0x80` 標在角色的四個鄰格，0x4E3A2 `TEST AL,0x80`／0x4E3A6 `XOR CL,CL` 使進入後剩餘步數歸 0。

這與 rest_battle_btl_aitg 設計第 2 項對 0x40、0x80 的解讀相同（「格上有被標出的角色」、「與這種角色相鄰，進入後停止移動」）。rest_battle_btl_aitg 的交出事項請本單位讀 asm 確認誰在 0x10CF7 之前標了 0x40 再決定是否沿用：上面的 0x10CA3-0x10CAF 證實是 fd2_paint_threat_overlay_for_team 對兩隊各標一次，所以 0x10CF7 跳過的是任何一隊角色所在的格，意義正是 `BATTLE_TILE_FLAG_UNIT`。本單位沿用它的名稱，不另取一套；`enum battle_tile_flag` 由 rest_battle_btl_aitg 定義，rest_util_pathfnd 也用（0x4E39A、0x4E3A2、0x4E3B6）；rest_gfx_blittile（0x12BDA）與 rest_input_input（0x1173F）只用 `enum battle_tile_range_mark`。本單位在「套用」第 3 項逐字照抄 rest_battle_btl_aitg「## 套用」第 2 步那一段（區塊註解加 `enum battle_tile_flag`，段後空一行）與它的插入條件、錨點。rest_battle_btl_aitg 第 3 步另外插入的 `enum battle_tile_range_mark` 本單位用不到，不照抄（它由用到它的單位以「還沒有 `enum battle_tile_range_mark`」為條件各自插入，與本段的先後互不影響）：

```c
/* Bits of battle_tile.flags set by fd2_paint_threat_overlay_for_team for
 * every living unit of the side it is given, and read by the path search
 * (fd2_pathfind_neighbor_step_with_tiebreak; PATHFIND_MODE_LOCATE reports
 * a reached BATTLE_TILE_FLAG_UNIT tile in fd2_pathfind_record_destination_xy).
 * Cleared with the other battle marks by
 * fd2_battle_reset_tile_transient_state. */
enum battle_tile_flag {
    BATTLE_TILE_FLAG_UNIT          = 0x40,  /* a marked unit stands here: the path cannot enter */
    BATTLE_TILE_FLAG_UNIT_ADJACENT = 0x80   /* next to a marked unit: entering ends the move */
};

```

本單位只用 `BATTLE_TILE_FLAG_UNIT`（0x10CF7）。0x80 的寫入 I:000146cd:1 是 rest_battle_btl_aitg 的候選，讀取端 0x4E39A、0x4E3A2、0x4E3B6 是 rest_util_pathfnd 的候選，它們也用這組名稱。

### 7. 保留字面的兩筆

- I:00010c61:1（0x10C61 `MOV dword ptr [ESP+0x30],0xff`）：搜尋最近空格的「目前最小距離」初值；0x10D24 `CMP EAX,[ESP+0x30]`／0x10D28 `JG` 只接受距離 ≤ 它的格，接受後 0x10D40 寫回新距離。這是函式內一個區域變數的起始上限，沒有其他程式共用，也不是遊戲狀態；保留字面 `0xff`。
- I:00010f4c:1（0x10F4C `CMP EAX,0x6`／0x10F4F `JGE`）：出場紀錄 `item_ids[2..7]` 複製到背包第 2～7 格的迴圈次數，是背包格數 8 減掉前面個別處理的 2 格（0x10F06-0x10F31）。src/ 寫成 `(int)INVENTORY_SLOT_COUNT - 2`：有號比較（JGE），這個 `(int)` 不影響指令（src_conventions.md「enum 常數在兩種用法要寫成 `(int)常數`」）；「2」是前兩格，出場紀錄沒有像 `CHARACTER_BASE_EQUIPPED_SLOTS` 那樣的具名欄位長度（`item_ids` 是一個 8 格陣列，前兩格的特別處理在程式碼中），保留字面。

## 型別、長度、邊界與依據

- `tile_sheet_header`：大小 6，欄位 uint16 ×3（0x139DE、0x139E3、0x139EC 都是 word 寫入；0x139B1 以 `MOVZX EAX,word ptr` 讀圖塊數）。圖塊大小 `TILE_SIZE * TILE_SIZE` = 0x240（0x139B8-0x139BF、0x139F0-0x139FA、0x13A20-0x13A25 的 SHL 3／ADD／SHL 6）。
- `offsetof(chapter_battle_setup, spawn_records)` = 0x83（0x10D79），`sizeof(char_spawn_record)` = 0x1A（0x10D6C 的 IMUL 0x1A，本單位不改這個乘數的寫法）。`offsetof(char_spawn_record, spells_known_bitmap)` = 0x0D（0x10F81）。
- `ITEM_ID_EMPTY` = 0xFF：三處都是 `MOVZX` 後 `CMP r32,0xff`／`JZ`（0x10F06-0x10F0F、0x10F51-0x10F63、0x11379-0x11389），相等比較，號性無關；src/ 寫 `(int8)x == (int)(int8)ITEM_ID_EMPTY`，與 HEAD 的 `(int8)x == -1` 是同一個運算式（理由見設計第 3 部分）。
- `TEAM_PLAYER` = 2：0x10FD2 相等比較（JNZ），0x1133B byte 寫入。`DROP_NONE` = 0xFF：0x113D1 byte 寫入。`EXP_NON_PLAYER_UNIT` = 0xFF：0x10FDD byte 寫入。
- `BATTLE_TILE_FLAG_UNIT` = 0x40：0x10CF7 `TEST byte ptr`，src/ 的 `(*pTile & BATTLE_TILE_FLAG_UNIT) == 0` 是 uint8 的位元測試。
- 迴圈上限 6：0x10F4C `CMP EAX,0x6`／0x10F4F `JGE`（有號）。
- 新增的 `item_id_marker`、`exp_marker` 與照抄的 `battle_tile_flag` 都只當常數使用，沒有任何欄位、全域、參數以 `/* enum ... */` 註明它們，所以 Ghidra 端不涉及 enum 大小的調整。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. character_base.md「交出的事項」給 rest_battle_btl_init（1）（I:00011374:1，0x11374 `CMP EAX,0x4`）：成立，已由 character_base 認領為 `CHARACTER_BASE_CARRIED_SLOTS`，src/ 第 275 行已是 `(int)CHARACTER_BASE_CARRIED_SLOTS`，本單位不處理（該 key 也不在本單位候選中）。
2. 同一則（2）（0x11383 的 0xFF、0x11365／0x1138B 的旗標、0x1134D／0x11357 的 0x40）：0x11383 的 0xFF 現在是本單位的候選 I:00011383:1，本單位認領為 `ITEM_ID_EMPTY`（設計第 3 部分）；旗標值已由 inventory_slot 認領為 `SLOT_EMPTY`／`SLOT_EQUIPPED` 並套用（src/ 第 270-283 行）。
3. 同一則（3）（兩個函式中 `pSlot[...]` 的位移寫法）：成立，本單位也不動，留給逐函式改寫改成 `runtime_char` 的欄位名；本單位只換本單位候選的常數與位移。
4. 同一則（4）（替代寫法（a）留下的有號讀取）：不適用。src/battle/btl_init.c 第 133-136 行與第 257-260 行已是 `pBase->hp`、`pBase->mp` 的無號讀取，與 0x10E4E、0x10E5F、0x11301、0x11315 的 `MOVZX r32,word ptr` 一致，character_base 套用時沒有用（a）。
5. character_growth.md「交出的事項」給 rest_battle_btl_init（`pBase`、`pSlot` 仍是 `uint8 *` 加位移）：`pBase` 已是 `const character_base *`（第 64、240 行）；`pSlot` 與 `pRec` 的 raw byte 寫法屬於 `runtime_char`、`char_spawn_record` 的欄位改寫，本單位不動，同第 3 則。
6. inventory_slot.md「交出的事項」給 rest_battle_btl_init（0x10F11、0x10F1B、0x10F27、0x10F31、0x10F39、0x1134D、0x11357、0x11365、0x11391、0x11395 的背包格旗標）：成立，已由 inventory_slot 認領並套用；這些 key 不在本單位候選中。改成 `inventory[格號].flags` 的欄位寫法是逐函式改寫的事。
7. object2_00053a5d.md「交出的事項」給持有 fd2_convert_battle_tiles_to_24px 紀錄的單位（0x139C2、0x13A2A 的 6 是 `sizeof(tile_sheet_header)`，0x240 是 `TILE_SIZE * TILE_SIZE`）：成立。0x139C2 `ADD EAX,0x6` 是配置長度中的檔頭，0x13A2A `ADD EAX,0x6` 是跳過檔頭，0x13A00 `LEA EAX,[EDI+0x6]` 同理；0x240 由 0x139BA-0x139BF 的 SHL 3／ADD／SHL 6 組成。本單位採用（設計第 1 部分、「套用」第 4 項 l–o）。同一則提到的 0x13A18 `+ 6 + i * 4`（來源位移表）是 M:00013a18:R（array_elem，object2_00053a5d 的候選），src/spell/spellcin.c、src/ui_menu/menufld.c 的 `* 0x240 + 6` 不在本單位範圍，本單位不動。
8. object2_00053a4d.md「交出的事項」給持有格旗標紀錄的單位（`battle_tile.flags` 的 0x40、0x80）與 object2_00053a5d.md 同類的一則（0x40 是「格上有角色」、0x80 是「與角色相鄰，進入後停止移動」）：成立，依據 0x146A1、0x146CD、0x4E39A、0x4E3A2-0x4E3A6、0x4E3B6、0x10CF7。本單位沿用 rest_battle_btl_aitg 定義的 `enum battle_tile_flag`（設計第 6 部分），0x10CF7 寫 `BATTLE_TILE_FLAG_UNIT`。
9. rest_battle_btl_aitg.md「交出的事項」給 rest_battle_btl_init（I:00010cf7:1，請本單位確認誰在 0x10CF7 之前標了 0x40 再決定是否沿用 `BATTLE_TILE_FLAG_UNIT`）：成立。0x10CA3 `PUSH 0x0`／0x10CA5 `CALL 0x145CD` 與 0x10CAD `PUSH 0x1`／0x10CAF `CALL 0x145CD` 在同一個函式中先對兩隊呼叫 fd2_paint_threat_overlay_for_team，後者經 0x14625 在角色所在格 0x146A1 `OR byte ptr [EAX],0x40`；0x10CF7 跳過的正是這些格。沿用 `BATTLE_TILE_FLAG_UNIT`，「套用」第 3 項逐字照抄該紀錄「## 套用」第 2 步那一段（只有 `enum battle_tile_flag`）與錨點。
10. param_memmove.md「交出的事項」給 rest_battle_btl_init（D:00010f81:1，0x10F81 `LEA EAX,[ESI+0xd]`）：成立，寫 `offsetof(char_spawn_record, spells_known_bitmap)`。
11. runtime_char.md「交出的事項」中派給本單位的 I:000113d1:1（0x113D1 `MOV byte ptr [ESI+0x31],0xFF`）：成立，沿用 `DROP_NONE`，不另取一套。

## 重大翻案

無。

## 交出的事項

- 給編排者（共用定義）：本單位沿用 rest_battle_btl_aitg 新增的 `enum battle_tile_flag`，它已在 HEAD 的 src/include/battle.h 第 158～167 行，與本紀錄「## 套用」第 3 項的段落逐字相同，0x10CF7 寫 `BATTLE_TILE_FLAG_UNIT`。
- 給編排者（記錄用，不需動作）：FD2.LE 的三處道具編號比較（0x10F06／0x10F0A、0x10F51／0x10F5D、0x11379／0x11383）是 MOVZX 後 `CMP r32,0xFF`，重建版由 `(int8)x == -1` 編成 movsx 後 `cmp eax,-1`，行為相同、編碼不同。本單位保留重建版的編碼；日後若要讓這三處的編碼貼近原版，屬於會改變 FD2.EXE 的工作，不在第 2 階段。
- 給第 36 張（逐函式改寫）：src/battle/btl_init.c fd2_init_runtime_char_for_battle 的函式標頭第 48-52 行說「walkable+unoccupied tile (attr byte 6 bit 0x40 == 0)」與「tile_event_data_table at (char_field_idx*0x1A + 0x83)」：+6 是 `battle_tile_map.tiles[...].flags`（0x10CE4-0x10CF7），0x40 是 `BATTLE_TILE_FLAG_UNIT`（只標 fd2_paint_threat_overlay_for_team 標過的隊伍，不檢查地形能否通行），0x83 起是 `chapter_battle_setup.spawn_records`（0x10D6C-0x10D79）。標頭要與 Ghidra plate 一起改，本單位不動。

## 套用

**前置單位**：無。src/ 修改只新增 enum、把字面值與位移換成常數、`offsetof`、`sizeof` 與欄位寫入，FD2.EXE 應逐 byte 不變。第 1、2 項的 `item_id_marker`、`exp_marker` 只有本單位定義；第 3 項的 `enum battle_tile_flag` 是 rest_battle_btl_aitg 定義、與其他用到它的單位照抄的共用段，可能已由其中任一單位先插入；同檔的 `enum battle_tile_range_mark` 由其他單位各自插入，本單位不插入、也不檢查它，它排在本段之前或之後都不影響第 3 項的判斷。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/common.h`：HEAD 已有下面這一段（第 111～118 行，由 rest_rsrc_rsrc 插入）。確認逐字相同後跳過，不同就停下回報 blocked（萬一檔中沒有，就插在 `/* The equip logic sorts equipped items into two classes by item id alone and` 這一行之前，前面留一個空行、後面留一個空行）：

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

2. `src/include/common.h`：檔中還沒有下面這一段就插在 `/* EXP formula values. */` 這一行之前（後面留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* runtime_char.exp written when a unit that is not TEAM_PLAYER is placed;
 * player units start at 0. No code compares exp with it. */
enum exp_marker {
    EXP_NON_PLAYER_UNIT = 0xFF
};
```

3. （與 rest_battle_btl_aitg 等單位共用的定義）`src/include/battle.h`：檔中還沒有 `enum battle_tile_flag` 時，在 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Bits of battle_tile.flags set by fd2_paint_threat_overlay_for_team for
 * every living unit of the side it is given, and read by the path search
 * (fd2_pathfind_neighbor_step_with_tiebreak; PATHFIND_MODE_LOCATE reports
 * a reached BATTLE_TILE_FLAG_UNIT tile in fd2_pathfind_record_destination_xy).
 * Cleared with the other battle marks by
 * fd2_battle_reset_tile_transient_state. */
enum battle_tile_flag {
    BATTLE_TILE_FLAG_UNIT          = 0x40,  /* a marked unit stands here: the path cannot enter */
    BATTLE_TILE_FLAG_UNIT_ADJACENT = 0x80   /* next to a marked unit: entering ends the move */
};

```

4. `src/battle/btl_init.c`：
   - a. 第 107 行 `if ((*pTile & 0x40) == 0) {` → `if ((*pTile & BATTLE_TILE_FLAG_UNIT) == 0) {`
   - b. 第 123 行 `         + char_field_idx * 0x1a + 0x83);` → `         + char_field_idx * 0x1a + offsetof(chapter_battle_setup, spawn_records));`（`0x1a` 不動）
   - c. 第 174 行 `if ((int8)pRec[5] == -1) {` → `if ((int8)pRec[5] == (int)(int8)ITEM_ID_EMPTY) {`
   - d. 第 186 行 `for (slot_iter = 0; slot_iter < 6; slot_iter = slot_iter + 1) {` → `for (slot_iter = 0; slot_iter < (int)INVENTORY_SLOT_COUNT - 2; slot_iter = slot_iter + 1) {`
   - e. 第 187 行 `if ((int8)pRec[7 + slot_iter] == -1)` → `if ((int8)pRec[7 + slot_iter] == (int)(int8)ITEM_ID_EMPTY)`
   - f. 第 195 行 `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pRec + 0xd, SPELLS_KNOWN_BITMAP_SIZE - 1);` → `memmove(pSlot + offsetof(runtime_char, spells_known_bitmap), pRec + offsetof(char_spawn_record, spells_known_bitmap), SPELLS_KNOWN_BITMAP_SIZE - 1);`
   - g. 第 204 行 `if (pSlot[6] == 2)` → `if (pSlot[6] == TEAM_PLAYER)`
   - h. 第 207 行 `pSlot[0x3c] = 0xff;` → `pSlot[0x3c] = EXP_NON_PLAYER_UNIT;`
   - i. 第 266 行 `pSlot[6] = 2;` → `pSlot[6] = TEAM_PLAYER;`
   - j. 第 276 行 `if ((int8)pBase->carried_items[i] == -1)` → `if ((int8)pBase->carried_items[i] == (int)(int8)ITEM_ID_EMPTY)`
   - k. 第 291 行 `pSlot[0x31] = 0xff;` → `pSlot[0x31] = DROP_NONE;`
   - l. 第 470 行 `bank = (uint8 *)malloc(tile_count * 0x240 + 6);` → `bank = (uint8 *)malloc(tile_count * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header));`
   - m. 第 476-478 行三行 `*(uint16 *)(bank + 0) = TILE_SIZE;`、`*(uint16 *)(bank + 2) = TILE_SIZE;`、`*(uint16 *)(bank + 4) = tile_count;` → `((tile_sheet_header *)bank)->tile_width = TILE_SIZE;`、`((tile_sheet_header *)bank)->tile_height = TILE_SIZE;`、`((tile_sheet_header *)bank)->tile_count = tile_count;`
   - n. 第 479 行 `memset(bank + 6, 0, tile_count * 0x240);` → `memset(bank + sizeof(tile_sheet_header), 0, tile_count * (TILE_SIZE * TILE_SIZE));`
   - o. 第 485 行 `(uint32)(bank + i * 0x240 + 6),` → `(uint32)(bank + i * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header)),`
5. 不改的地方：兩個初始化函式中 `pSlot[...]`、`pRec[...]` 的其他位移、第 122-123 行的 `0x1a`、各函式標頭（見「交出的事項」）、第 483 行來源位移表的 `i * 4 + 6`。tests/ 沒有引用這三個函式的原始碼寫法（tests/include/fieldfix.h 只在註解提到 fd2_init_runtime_char_for_battle），不需要改。
6. 關卡：`apply.py gate` 預期為 identical。第 4 項 c、e、j 保留 HEAD 的 `(int8)運算元` 與 int 的 −1 比較（只把 −1 寫成 `(int)(int8)ITEM_ID_EMPTY`），仍編成 movsx／`cmp eax,-1`；其餘各項只換常數、`offsetof`、`sizeof` 與等值的欄位寫入。判定 `changed` 就照 workflow 的規定回報，不要自行改別的寫法。

Ghidra：新 enum 由 `ghidra_apply.py` 依 header 建在 `/fd2/common`（`item_id_marker`、`exp_marker`）與 `/fd2/battle`（`battle_tile_flag`）。本單位沒有全域、沒有 Ghidra 標籤，也沒有以 `/* enum X */` 註明的欄位或參數。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_convert_battle_tiles_to_24px:tile_iter | 0x6 | 1 | sizeof(tile_sheet_header) | 00013a20-00013a2f | 第 i 個展開圖塊的位址跳過 6 byte 檔頭 |
| local:fd2_init_runtime_char_for_battle:best_taxi_dist | 0xff | 1 | 0xff | 00010c61, 00010d24, 00010d28, 00010d40 | 保留字面：最近空格搜尋的距離初值（只接受 ≤ 它的距離），函式內區域變數的起始上限 |
| local:fd2_init_runtime_char_for_battle:iVar7 | 0x6 | 1 | (int)INVENTORY_SLOT_COUNT - 2 | 00010f35, 00010f4c, 00010f4f, 00010f51 | 背包第 2～7 格的迴圈次數：8 格減前面個別處理的 2 格；有號比較（JGE） |
| m:b:expr:INT_ADD+0x31 | 0xff | 1 | DROP_NONE | 000113d1 | 名冊角色的 runtime_char.drop.kind 寫「沒有掉落」 |
| m:b:expr:INT_ADD+0x6 | 0x2 | 1 | TEAM_PLAYER | 0001133b | 名冊角色的 runtime_char.team 一律是我方 |
| m:b:m:g:data_fd2_battle_scene_tile_gfx_ptr+0x4 | 0x6 | 1 | sizeof(tile_sheet_header) | 000139b1-000139c6 | 配置長度 = 圖塊數 × 0x240 + 檔頭 |
| m:b:ptr:f:runtime_char[]+0x3c | 0xff | 1 | EXP_NON_PLAYER_UNIT | 00010fce-00010fdd | 非我方單位出場時的 runtime_char.exp |
| m:b:ptr:f:runtime_char[]+0x6 | 0x2 | 1 | TEAM_PLAYER | 00010fce, 00010fd2, 00010fd5 | runtime_char.team 等於我方時 exp 清 0 |
| m:b:ret:fd2_get_char_base_entry+? | 0xff | 1 | (int)(int8)ITEM_ID_EMPTY | 00011379, 00011383, 00011389, 00011365 | character_base.carried_items[i] 沒有道具時該背包格標成空格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |
| m:f:battle_tile.flags | 0x40 | 1 | BATTLE_TILE_FLAG_UNIT | 00010ce4-00010cfc, 000146a1, 0004e39a | 格上有被標記的角色，不當出場位置 |
| m:f:char_spawn_record.item_ids | 0xff | 1 | (int)(int8)ITEM_ID_EMPTY | 00010f06, 00010f0a, 00010f0f, 00010f27-00010f31 | item_ids[0] 沒有道具時 item_ids[1] 移到第 0 格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |
| m:f:char_spawn_record.item_ids[] | 0xff | 1 | (int)(int8)ITEM_ID_EMPTY | 00010f51, 00010f5d, 00010f63, 00010f39 | item_ids[2+i] 沒有道具時該背包格標成空格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00010d79:1 | offsetof(chapter_battle_setup, spawn_records) | 區塊起點 + 索引 × 0x1A + 0x83 是第 char_field_idx 筆出場紀錄 |
| D:00010f81:1 | offsetof(char_spawn_record, spells_known_bitmap) | memmove 的來源：出場紀錄 +0x0D 的法術位元圖 |
| M:000139de:W | tile_sheet_header.tile_width | 新圖塊庫檔頭 +0 寫 TILE_SIZE |
| M:000139e3:W | tile_sheet_header.tile_height | 新圖塊庫檔頭 +2 寫 TILE_SIZE |
| M:000139ec:W | tile_sheet_header.tile_count | 新圖塊庫檔頭 +4 寫來源的圖塊數 |
| D:00013a00:1 | sizeof(tile_sheet_header) | memset 的目的：檔頭之後的圖塊區起點 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010c61:1 | 0xff | 保留字面：最近空格搜尋的距離初值（只接受 ≤ 它的距離），函式內區域變數的起始上限 |
| I:00010cf7:1 | BATTLE_TILE_FLAG_UNIT | 格上有被標記的角色，不當出場位置 |
| D:00010d79:1 | offsetof(chapter_battle_setup, spawn_records) | 區塊起點 + 索引 × 0x1A + 0x83 是第 char_field_idx 筆出場紀錄 |
| I:00010f0a:1 | (int)(int8)ITEM_ID_EMPTY | item_ids[0] 沒有道具時 item_ids[1] 移到第 0 格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |
| I:00010f4c:1 | (int)INVENTORY_SLOT_COUNT - 2 | 背包第 2～7 格的迴圈次數：8 格減前面個別處理的 2 格；有號比較（JGE） |
| I:00010f5d:1 | (int)(int8)ITEM_ID_EMPTY | item_ids[2+i] 沒有道具時該背包格標成空格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |
| D:00010f81:1 | offsetof(char_spawn_record, spells_known_bitmap) | memmove 的來源：出場紀錄 +0x0D 的法術位元圖 |
| I:00010fd2:1 | TEAM_PLAYER | runtime_char.team 等於我方時 exp 清 0 |
| I:00010fdd:1 | EXP_NON_PLAYER_UNIT | 非我方單位出場時的 runtime_char.exp |
| I:0001133b:1 | TEAM_PLAYER | 名冊角色的 runtime_char.team 一律是我方 |
| I:00011383:1 | (int)(int8)ITEM_ID_EMPTY | character_base.carried_items[i] 沒有道具時該背包格標成空格；與 (int8) 轉型後的運算元比較，保留 HEAD 的 movsx 編碼 |
| I:000113d1:1 | DROP_NONE | 名冊角色的 runtime_char.drop.kind 寫「沒有掉落」 |
| I:000139c2:1 | sizeof(tile_sheet_header) | 配置長度 = 圖塊數 × 0x240 + 檔頭 |
| M:000139de:W | tile_sheet_header.tile_width | 新圖塊庫檔頭 +0 寫 TILE_SIZE |
| M:000139e3:W | tile_sheet_header.tile_height | 新圖塊庫檔頭 +2 寫 TILE_SIZE |
| M:000139ec:W | tile_sheet_header.tile_count | 新圖塊庫檔頭 +4 寫來源的圖塊數 |
| D:00013a00:1 | sizeof(tile_sheet_header) | memset 的目的：檔頭之後的圖塊區起點 |
| I:00013a2a:1 | sizeof(tile_sheet_header) | 第 i 個展開圖塊的位址跳過 6 byte 檔頭 |
