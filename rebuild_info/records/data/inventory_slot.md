# inventory_slot
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`inventory_slot` 是 `runtime_char.inventory`（+0x0A，8 格）的元素，每格 2 byte。版面與名稱維持 src/include/common.h 現有的宣告，不改：

| 位移 | 大小 | 欄位 | 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 1 | `flags` | `uint8`（`enum inventory_slot_flag`） | 這一格的狀態。程式只寫入三個值：0x80（空格）、0x40（有道具、已裝備）、0（有道具、未裝備），都是整個 byte 以 `MOV` 寫入，沒有以 `OR`／`AND` 改單一位元的指令；讀取都是 `TEST` 單一位元 |
| +0x01 | 1 | `item_id` | `uint8` | 這一格的道具編號。空格時不保證有意義：初始化時空格抄進來源資料的 0xFF（0x10F44-0x10F48、0x1136B-0x1136F），移除道具後最後一格只改旗標、道具編號留著舊值（0x1B92C 只寫 +0x18） |

`enum inventory_slot_flag`（common.h，維持現有的兩個常數）：

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `SLOT_EQUIPPED` | 0x40 | 這一格的道具已裝備。測試：0x1B7B4、0x114AD（已裝備的格才把道具的數值加進合計）、0x1B875、0x1C185、0x2F04D、0x18505（已裝備的格底圖編號加 3）。寫入：0x1C1BB（裝備指定的格，整個 byte 寫成 0x40）、0x10F11、0x10F1B、0x10F27、0x1134D、0x11357（初始化時前兩格標成已裝備） |
| `SLOT_EMPTY` | 0x80 | 這一格沒有道具。測試：0x1BBBF（找第一個空格放道具）、0x1B8DB、0x1BA26、0x186FC、0x2F67B、0x2F90D（跳過空格）。寫入：0x1B92C（移除道具後把最後一格標成空格，整個 byte 寫成 0x80）、0x10F31、0x10F39、0x11365、0x11391、0x11395（初始化時沒有道具的格） |

旗標值 0（有道具、未裝備）不另外命名：0x1BBC4、0x1C1B2、0x10F65、0x1138B 都是整個 byte 寫 0，src/ 寫成字面 0。程式沒有同時設定兩個位元的寫入，也沒有測試其他位元。

### 裝備類別的道具編號分界

新增 `enum equip_class_item_range`（common.h，放在 `enum inventory_slot_flag` 之後；Ghidra category `/fd2/common`）：

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `EQUIP_CLASS_ARMOR_FIRST_ITEM` | 0x80 | 裝備邏輯只看道具編號把已裝備的道具分成兩類：編號小於 0x80 是一類（武器類），大於等於 0x80 是另一類（防具類），每一類最多裝備一件。0x1C18A-0x1C1B5：要裝備的道具與某個已裝備格的道具同在分界的同一邊，就把那一格的旗標清成 0（卸下），最後 0x1C1BB 把指定的格標成已裝備。0x1B87A-0x1B899：第 2 個參數為 0 時回傳第一個「已裝備且道具編號小於 0x80」的格，非 0 時回傳第一個「已裝備且道具編號大於等於 0x80」的格 |

6 處比較（0x1B882、0x1B892、0x1C18A、0x1C196、0x1C19E、0x1C1AA）都是 `CMP r32,0x80` 接有號跳躍（`JL`／`JGE`），被比較的值都是 MOVZX 零擴展後的道具編號（0x1B87E、0x1B88E、0x1C192、0x1C1A6；0x1C171 的 EBX 是 0x1C169 呼叫 0x1B722 `fd2_get_inventory_slot_item_id` 的回傳值）。

名稱的依據是道具表的內容（`data_fd2_battle_item_effect_table`，以 0x4E56C `fd2_get_item_effect_entry` 的算式 0x602AD + 編號 × 0x17 讀每筆的第 1 個 byte，即道具類型；類型值的意義見 rebuild_info/records/data/object3_00060000.md）：

- 編號 0x80–0xBF 的類型全部是 0x15–0x1F（布衣、皮甲、鎖甲、鎧甲、長袍、武道服、裝甲與魔物的外皮），都是防具；0xC0–0xD6 的類型是 0x20–0x22（消耗品、寶石、特殊道具），不是裝備。
- 編號 0x00–0x57、0x61–0x63、0x65、0x67–0x7A、0x7D、0x7E 的類型是 0x01–0x14（武器）；0x58–0x60、0x64、0x66 的類型是 0x20／0x22（不是裝備）。
- 例外：編號 0x7B（類型 0x15）、0x7C（類型 0x18）、0x7F（類型 0x15）是防具類型，編號卻小於 0x80；依 assets/items.md 這三個是巨岩鎧、魔神甲、魔岩鎧。以編號分類的裝備邏輯會把它們當成武器類。（推論：這三件是魔物用的防具，我方正常遊戲拿不到，所以分界在我方的裝備流程中等同「武器／防具」；這一點沒有以 asm 或實跑查證。）

同一個「武器／防具」的區分在別處是以道具類型判斷，不是以編號：0x2F052-0x2F06E（`fd2_compute_equipped_stats_with_item_preview`）以類型有號小於等於 0x14 當武器、大於 0x14 當防具，0x1874A、0x185C3、0x185FD（`fd2_render_inventory_item_grid`）以類型小於 0x15、小於 0x20 分底圖與數值欄。這些類型分界屬於 `item_effect` 的 type 欄，不是本物件的常數。

### 不屬於本物件的候選

- 0x1857B `ADD EAX,0xb5`：道具編號加 0xB5 當 `fd2_display_dialog_scene` 的頁編號（0x18580 推入當第 2 個參數、0x18581 推入 0x53A7D `data_fd2_all_game_text_ptr`、0x18587 呼叫 0x15F84），是遊戲文字中道具名稱頁的基底，退回 consts_fdtxt_page（該單位已定 `enum game_text_page` 與 `GAME_TEXT_<內容>_BASE` 的命名方式）。

## 型別、長度、邊界與依據

- `inventory_slot` 長度 2：格位址 = 角色紀錄 + 格號 × 2 + 0xA（0x1B7AC-0x1B7B1、0x1BBB7-0x1BBBC、0x1C17D-0x1C182；0x1BA26、0x1C1BB 是 `[基底 + 格號*2 + 0xa]`），`item_id` 在格位址 +1（0x1B7B9、0x1BBCB、0x2F03E）或 `[基底 + 格號*2 + 0xb]`（0x1BB5E）。移除時以 memmove 把後面的格往前搬 (7 − 格號) × 2 byte（0x1B908-0x1B924）。
- `flags` 的寬度與號性：全部以 byte 存取（`TEST byte ptr`、`MOV byte ptr`）；0x186F4 以 MOVZX 讀成 32 bit 後存到堆疊，再以 `TEST byte ptr [ESP+0x10]` 測試（0x186FC、0x18505）。沒有大小比較，宣告 `uint8`。
- `item_id` 的寬度與號性：全部以 MOVZX 零擴展讀出（0x1B7B9、0x1B87E、0x1B88E、0x1C192、0x1C1A6、0x2F03E、0x18734、0x1BB5E、0x114B2）或以 byte 搬移（0x2F912、0x2F680），宣告 `uint8`。目前沒有道具編號的列舉，欄位不加 `/* enum */` 註解。
- `EQUIP_CLASS_ARMOR_FIRST_ITEM` 在原版用在有號比較：6 處都是 MOVZX 之後 `CMP r32,imm32`（`81 /7` 加 4 byte 立即數）接 `JL`／`JGE`。src/ 的 enum 常數依 `src_conventions.md`「enum 常數用在有號比較時要轉型」預先寫成 `(int)EQUIP_CLASS_ARMOR_FIRST_ITEM`。目前 src/ 建出來的這幾處還不是原版的形式：BATTLE.OBJ 是 `80 78 0B 80 72`（`CMP byte ptr [EAX+0xb],0x80`／`JB`）與 `80 7C 43 0B 7F 76`（`CMP byte ptr [EBX+EAX*2+0xb],0x7f`／`JBE`），STATUS.OBJ 是 `80 3C 24 80 73`（`JAE`）與 `80 78 0B 80 72`（`JB`），也就是 byte 寬度的無號比較；加上 `(int)` 轉型是同一個 C 運算式（enum 常數本來就是 `int`），套用後這幾處的編碼應與套用前完全相同。運算元寬度與跳躍號性對齊原版是逐函式改寫的事，交給第 36 張（見「交出的事項」）。
- Watcom 9.5a 不會把 `0x7f < x` 正規化成 `x >= 0x80`：BATTLE.OBJ 中 `0x7f < ...item_id` 編成立即數 0x7F 加 `JBE`，而 `< 0x80`、`>= 0x80` 編成立即數 0x80 加 `JB`／`JAE`。所以 fd2_find_equipped_item_by_kind 的 `0x7f < ...` 保留運算元順序，寫成 `(int)EQUIP_CLASS_ARMOR_FIRST_ITEM - 1 < ...`，常數運算式仍摺成 0x7F，編碼不變。
- `SLOT_EQUIPPED`、`SLOT_EMPTY` 只用在 `TEST`（`&` 後與 0 比較）與整個 byte 的指定，常數的號性不影響指令。
- 兩個列舉在 Ghidra 的大小：`inventory_slot_flag` 被 `inventory_slot.flags`（uint8）註明，大小 1（Ghidra 現況已是 1 byte、`flags` 欄位已是這個型別）；`equip_class_item_range` 沒有被任何儲存註明，由腳本取放得下的最小大小。

## 後續事項

本單位的 followups.tsv 沒有項目。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「交出的事項」的「`inventory_slot` 的分工」（依據位址 0x1B7AC-0x1B7B4、0x1BBB7-0x1BBBF、0x10F51-0x10F59）：本單位確認 `struct inventory_slot` 的版面（`flags` +0、`item_id` +1，長度 2）與 `enum inventory_slot_flag`（`SLOT_EQUIPPED` 0x40、`SLOT_EMPTY` 0x80）維持現有的名稱與型別，沒有改名；runtime_char 紀錄以 `inventory_slot.flags`／`inventory_slot.item_id` 認領的 25 筆記憶體存取紀錄的寫法不必改。依據：0x1B7B4（`TEST byte ptr [EAX],0x40`）、0x1B7B9（`MOVZX EAX,byte ptr [EAX+0x1]`）、0x1BBBF、0x1BBC4-0x1BBCB。
- 其他已 commit 的設計紀錄的「交出的事項」沒有點名本單位或本單位候選位址的項目（consts_fdtxt_page.md 提到的「道具名 item_id + 0xB5」是請擁有紀錄的單位退回，本單位照做，見「決定」）。

## 重大翻案

- src/ 的註解說道具編號 0x80 以上是「魔法書／法術類」、0x80 是「物理／魔法」的分界，這是錯的：0x80–0xBF 全部是防具、0xC0 以上是消耗品與特殊道具，遊戲裡沒有魔法書這種裝備。裝備規則其實是「武器類（編號小於 0x80）與防具類（編號 0x80 以上）各只能裝備一件」（0x1C18A-0x1C1BB、0x1B87A-0x1B899；註解在 src/battle/battle.c 的 fd2_find_equipped_item_by_kind 標頭與 src/ui_menu/status.c 的 fd2_equip_item_in_slot 標頭）。
- 「武器或防具」在程式裡有兩套不一致的判斷：裝備與找已裝備武器時看道具編號是否小於 0x80（0x1C18A、0x1B882），預覽裝備後的數值與畫背包格時看道具類型是否不超過 0x14（0x2F052-0x2F06E、0x1874A）。兩套對三件道具的結論不同：巨岩鎧（0x7B）、魔神甲（0x7C）、魔岩鎧（0x7F）的類型是防具，編號卻落在武器那一邊。

## 交出的事項

- **consts_fdtxt_page**：I:0001857b:1（0x1857B `ADD EAX,0xb5`，fd2_render_inventory_item_grid）是道具名稱頁的基底（頁 = 道具編號 + 0xB5，文字基底 0x53A7D，0x18580-0x18587），本單位退回給該單位。
- **rest_ui_menu_status**：I:0001c18a:1、I:0001c19e:1（0x1C18A、0x1C19E 的 `CMP EBX,0x80`，fd2_equip_item_in_slot 中要裝備的道具編號與分界的比較）已由本紀錄認領為 `EQUIP_CLASS_ARMOR_FIRST_ITEM`，該單位設計時以「→ inventory_slot」退回。
- **rest_battle_btl_init**：I:00010f11:1、I:00010f1b:1、I:00010f27:1（0x40）、I:00010f31:1、I:00010f39:1（0x80）（fd2_init_runtime_char_for_battle）與 I:0001134d:1、I:00011357:1（0x40）、I:00011365:1、I:00011391:1、I:00011395:1（0x80）（fd2_init_runtime_char_from_base_growth）都是寫進背包格旗標的值，已由本紀錄認領為 `SLOT_EQUIPPED`／`SLOT_EMPTY`，該單位設計時以「→ inventory_slot」退回。src/battle/btl_init.c 這兩個函式仍以 `pSlot[位移]` 的 raw byte 寫法存取背包格（本紀錄只把字面值換成常數名），改成 `inventory[格號].flags`／`.item_id` 的欄位寫法是逐函式改寫的事。
- **rest_battle_battle**：I:000114ad:1（0x114AD `TEST byte ptr [EAX],0x40`，fd2_recompute_runtime_char_total_stats）已由本紀錄認領為 `SLOT_EQUIPPED`，該單位設計時以「→ inventory_slot」退回。
- **params_battle_battle**：fd2_find_equipped_item_by_kind 第 2 個參數（8 個呼叫者都傳 0：0x14288、0x18DCE、0x1DF1E、0x1E889、0x1E9A1、0x1ED4F、0x1F14D、0x2A026）只被當成是否為 0（0x1B87A、0x1B88A）：0 是找武器類（道具編號小於 `EQUIP_CLASS_ARMOR_FIRST_ITEM`）、非 0 是找防具類。該單位決定這個參數的寫法時沿用「武器類／防具類」的說法，不是「物理／魔法」。
- **item_effect**：道具類型的分界 0x14／0x15（0x2F052、0x2F05C、0x2F061、0x2F06B 的 `CMP ..,0x14`；0x1874A、0x185C3 的 `CMP ..,0x15`）與 0x20（0x184F4、0x185FD、0x18650）是 type 欄的「武器／防具／其他」分界，與本紀錄以道具編號定的 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 是兩套判斷；編號 0x7B、0x7C、0x7F 的類型是防具（0x15、0x18、0x15）而編號小於 0x80。
- **第 36 張（逐函式改寫）**：
  - src/battle/battle.c fd2_find_equipped_item_by_kind 標頭註解的「kind == 0 (physical / weapon / armor): item_id < 0x80」「kind != 0 (magical / spellbook): item_id >= 0x80」「Item id 0x80 is the physical/magical split」改成武器類（編號小於 `EQUIP_CLASS_ARMOR_FIRST_ITEM`）與防具類。
  - src/ui_menu/status.c fd2_equip_item_in_slot 標頭註解的「one weapon + one spellbook」「0x00..0x7F = weapons/armor/items (physical), 0x80..0xD6 = spellbooks/spells (magical)」改成「武器類一件、防具類一件」與正確的編號範圍（0x80–0xBF 防具、0xC0–0xD6 消耗品與特殊道具）。
  - 裝備類別分界的比較對齊原版：原版 fd2_find_equipped_item_by_kind（0x1B87E-0x1B897）與 fd2_equip_item_in_slot（0x1C18A-0x1C1B0）都是 MOVZX 零擴展道具編號後 `CMP r32,0x80` 接 `JL`／`JGE`（32 位元有號比較），目前 src/ 建出 byte 寬度的無號比較（BATTLE.OBJ `80 78 0B 80 72`、`80 7C 43 0B 7F 76`；STATUS.OBJ `80 3C 24 80 73`、`80 78 0B 80 72`）。fd2_find_equipped_item_by_kind 的 `(int)EQUIP_CLASS_ARMOR_FIRST_ITEM - 1 < ...item_id` 是為了保持現有編碼的暫時寫法，對齊原版（0x1B88E-0x1B897 是 `MOVZX`＋`CMP EAX,0x80`＋`JL`）時改成以 `EQUIP_CLASS_ARMOR_FIRST_ITEM` 本身比較。
  - src/ 多個函式標頭註解仍寫舊欄位名 `inventory_slots[i*2]`、`bSlot_flag`、`bItem_id`（例如 src/ui_menu/status.c fd2_add_item_to_inventory、fd2_remove_inventory_slot_at，src/battle/battle.c fd2_find_equipped_item_by_kind），改寫時改成 `inventory[i].flags`／`.item_id`。
- **第 39 張（知識庫翻新）**：assets/items.md 可以補上「裝備分成武器類（編號小於 0x80）與防具類（0x80 以上）各一件」的規則，以及巨岩鎧（0x7B）、魔神甲（0x7C）、魔岩鎧（0x7F）類型是防具而編號在武器類的例外（0x1C18A-0x1C1BB）。

## 套用

只把字面值換成常數名、補註解；FD2.EXE 應逐 byte 不變。行號以本紀錄寫成時的 src/ 為準，已移動時以「函式名加原文」定位。裝備類別分界的幾處比較目前建出來是 byte 寬度的無號比較（`CMP byte ptr ..,0x80`／`0x7f` 接 `JB`／`JAE`／`JBE`），還沒有對齊原版的 `CMP r32,0x80` 接 `JL`／`JGE`；這一點由第 36 張處理，本次套用前後這幾處的編碼必須完全相同。建置後任何一處的指令編碼有變（例如比較的立即數、跳躍條件或 `TEST byte ptr` 的形式改變），回報 blocked，不自行改寫法。

### 1. src/include/common.h

把現有的

```c
/* inventory_slot.flags bits */
enum inventory_slot_flag {
    SLOT_EQUIPPED = 0x40,
    SLOT_EMPTY    = 0x80
};
```

換成（後面留一個空行，接原本的 `enum status_slot` 註解）：

```c
/* inventory_slot.flags bits. The game stores the byte whole: SLOT_EMPTY,
 * SLOT_EQUIPPED, or 0 for a slot that holds an unequipped item. */
enum inventory_slot_flag {
    SLOT_EQUIPPED = 0x40,  /* the item in the slot is equipped */
    SLOT_EMPTY    = 0x80   /* the slot holds no item */
};

/* The equip logic sorts equipped items into two classes by item id alone and
 * keeps at most one equipped item per class. */
enum equip_class_item_range {
    EQUIP_CLASS_ARMOR_FIRST_ITEM = 0x80  /* item ids below it are the weapon class, ids from it on the armor class */
};
```

`struct inventory_slot` 的宣告與斷言不動。

### 2. src/battle/battle.c

- fd2_recompute_runtime_char_total_stats（第 635 行）：`if ((*(uint8 *)(inv_slot_addr + offsetof(runtime_char, inventory)) & 0x40) != 0) {` → `if ((*(uint8 *)(inv_slot_addr + offsetof(runtime_char, inventory)) & SLOT_EQUIPPED) != 0) {`
- fd2_recalculate_combat_stats（第 676 行）：`if ((rc[char_idx].inventory[slot_iter].flags & 0x40) != 0) {` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EQUIPPED) != 0) {`
- fd2_find_equipped_item_by_kind（第 1005、1007、1009 行）：
  - `if ((rc[char_idx].inventory[slot_iter].flags & 0x40) != 0` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EQUIPPED) != 0`
  - `&& rc[char_idx].inventory[slot_iter].item_id < 0x80)` → `&& rc[char_idx].inventory[slot_iter].item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM)`
  - `&& 0x7f < rc[char_idx].inventory[slot_iter].item_id))) {` → `&& (int)EQUIP_CLASS_ARMOR_FIRST_ITEM - 1 < rc[char_idx].inventory[slot_iter].item_id))) {`（保留運算元順序與值，常數運算式摺成 0x7F；不要改成 `>=`，9.5a 會把它編成不同的立即數與跳躍）

### 3. src/battle/btl_init.c

只換等號右邊的字面值，`pSlot[...]` 的寫法不動。

- fd2_init_runtime_char_for_battle（第 175、177、180、182、188 行）：
  - 第 175 行 `pSlot[0xa] = 0x40;` → `pSlot[0xa] = SLOT_EQUIPPED;`
  - 第 177 行 `pSlot[0xc] = 0x80;` → `pSlot[0xc] = SLOT_EMPTY;`
  - 第 180 行 `pSlot[0xa] = 0x40;` → `pSlot[0xa] = SLOT_EQUIPPED;`
  - 第 182 行 `pSlot[0xc] = 0x40;` → `pSlot[0xc] = SLOT_EQUIPPED;`
  - 第 188 行 `pSlot[slot_iter * 2 + 0xe] = 0x80;` → `pSlot[slot_iter * 2 + 0xe] = SLOT_EMPTY;`
- fd2_init_runtime_char_from_base_growth（第 270、272、277、283、284 行）：
  - 第 270 行 `pSlot[0xa] = 0x40;` → `pSlot[0xa] = SLOT_EQUIPPED;`
  - 第 272 行 `pSlot[0xc] = 0x40;` → `pSlot[0xc] = SLOT_EQUIPPED;`
  - 第 277 行 `pSlot[i * 2 + 0xe] = 0x80;` → `pSlot[i * 2 + 0xe] = SLOT_EMPTY;`
  - 第 283 行 `pSlot[0x16] = 0x80;` → `pSlot[0x16] = SLOT_EMPTY;`
  - 第 284 行 `pSlot[0x18] = 0x80;` → `pSlot[0x18] = SLOT_EMPTY;`

同檔其他的 `0x40`（第 107 行圖塊屬性的位元、第 209 與 300 行的 `pSlot + 0x40` 欄位位移）不是背包格旗標，不動。

### 4. src/gfx/rndstat.c

fd2_render_inventory_item_grid（第 469、488 行）：

- `if ((slot_flag & 0x80) != 0) {` → `if ((slot_flag & SLOT_EMPTY) != 0) {`
- `if ((slot_flag & 0x40) != 0) {` → `if ((slot_flag & SLOT_EQUIPPED) != 0) {`

同一函式的 `item_id + 0xb5`（第 498 行）不動（屬於 consts_fdtxt_page）。

### 5. src/ui_menu/shop.c

- fd2_run_sell_item_menu（第 513 行）：`.inventory[slot_iter].flags & 0x80) == 0) {` → `.inventory[slot_iter].flags & SLOT_EMPTY) == 0) {`
- fd2_run_give_item_menu（第 732 行）：`.inventory[slot_iter].flags & 0x80) == 0) {` → `.inventory[slot_iter].flags & SLOT_EMPTY) == 0) {`

### 6. src/ui_menu/status.c

- fd2_compute_equipped_stats_with_item_preview（第 54 行）：`if ((rc[char_idx].inventory[slot_iter].flags & 0x40) != 0` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EQUIPPED) != 0`。同一函式的 `0x14` 不動。
- fd2_count_usable_inventory_slots（第 133 行）：`if ((rc[char_idx].inventory[slot_iter].flags & 0x80) == 0) {` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EMPTY) == 0) {`
- fd2_add_item_to_inventory（第 168 行）：`if ((rc[char_idx].inventory[slot_iter].flags & 0x80) != 0) {` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EMPTY) != 0) {`。下一行的 `.flags = 0;` 不動。
- fd2_remove_inventory_slot_at（第 544 行）：`rc[char_idx].inventory[7].flags = 0x80;` → `rc[char_idx].inventory[7].flags = SLOT_EMPTY;`
- fd2_inventory_grid_input_step（第 871 行）：`if ((rc[char_idx].inventory[slot_iter].flags & 0x80) == 0) {` → `if ((rc[char_idx].inventory[slot_iter].flags & SLOT_EMPTY) == 0) {`
- fd2_equip_item_in_slot（第 1063–1067、1072 行）：
  - `if ((rc[char_idx].inventory[scan_iter].flags & 0x40) != 0` → `if ((rc[char_idx].inventory[scan_iter].flags & SLOT_EQUIPPED) != 0`
  - `&& ((item_id < 0x80` → `&& ((item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM`
  - `&& rc[char_idx].inventory[scan_iter].item_id < 0x80)` → `&& rc[char_idx].inventory[scan_iter].item_id < (int)EQUIP_CLASS_ARMOR_FIRST_ITEM)`
  - `|| (item_id >= 0x80` → `|| (item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM`
  - `&& rc[char_idx].inventory[scan_iter].item_id >= 0x80))) {` → `&& rc[char_idx].inventory[scan_iter].item_id >= (int)EQUIP_CLASS_ARMOR_FIRST_ITEM))) {`
  - `rc[char_idx].inventory[slot_idx].flags = 0x40;` → `rc[char_idx].inventory[slot_idx].flags = SLOT_EQUIPPED;`
  - 第 1068 行的 `.flags = 0;` 不動。

### 7. 其他

- 函式標頭註解不動（錯誤的說法已交給第 36 張，見「交出的事項」）。
- src/ 其他檔案的 `0x80`、`0x40`（`runtime_char.flags` 的位元、圖塊屬性、尋路旗標、座標等）都不是背包格旗標或裝備類別分界，不動。
- tests/ 以 byte 值直接填寫與檢查背包格（例如 tests/testglob.c 註解提到的 `slot[7].flag == 0x80`），不引用被改的寫法，不需修改。

### 手動

無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:inventory_slot.flags | 0x80 | 7 | SLOT_EMPTY | 000186fc,0001b8db,0001b92c,0001ba26,0001bbbf,0002f67b,0002f90d | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| m:f:inventory_slot.flags | 0x40 | 6 | SLOT_EQUIPPED | 00018505,0001b7b4,0001b875,0001c185,0001c1bb,0002f04d | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| m:f:inventory_slot.item_id | 0x80 | 4 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 0001b87e-0001b888,0001b88e-0001b897,0001c192-0001c19c,0001c1a6-0001c1b0 | 裝備類別的道具編號分界：已裝備格的道具編號零擴展後與 0x80 做有號比較，小於是武器類、大於等於是防具類；src/ 寫成 (int) 轉型後比較 |
| m:f:inventory_slot.item_id | 0xb5 | 1 | - | 0001857b,00018580-00018587 | → consts_fdtxt_page 道具編號加 0xB5 當 fd2_display_dialog_scene 的頁編號（文字基底 0x53A7D），是遊戲文字中道具名稱頁的基底，屬於 enum game_text_page |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001c18a:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 要裝備的道具編號（0x1C169 呼叫 fd2_get_inventory_slot_item_id 的回傳值，0x1C171 存進 EBX）與同一個分界的有號比較（0x1C190 JGE）；不在本單位候選中（rest_ui_menu_status 的候選） |
| I:0001c19e:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 同上，第二次比較（0x1C1A4 JL）；不在本單位候選中（rest_ui_menu_status 的候選） |
| I:00010f11:1 | SLOT_EQUIPPED | 0x10F11 `MOV byte ptr [EDX+0xa],0x40`：初始化時第 0 格的旗標標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f1b:1 | SLOT_EQUIPPED | 0x10F1B `MOV byte ptr [EDX+0xc],0x40`：第 1 格的旗標標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f27:1 | SLOT_EQUIPPED | 0x10F27 `MOV byte ptr [EDX+0xa],0x40`：來源第一件裝備是 0xFF 時（0x10F0A-0x10F0F）第 0 格仍標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f31:1 | SLOT_EMPTY | 0x10F31 `MOV byte ptr [EDX+0xc],0x80`：同一條路徑上第 1 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f39:1 | SLOT_EMPTY | 0x10F39 `MOV byte ptr [EBX+0xe],0x80`：第 2～7 格的來源道具編號是 0xFF 時（0x10F5D-0x10F63）標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:0001134d:1 | SLOT_EQUIPPED | 0x1134D `MOV byte ptr [ESI+0xa],0x40`：第 0 格標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011357:1 | SLOT_EQUIPPED | 0x11357 `MOV byte ptr [ESI+0xc],0x40`：第 1 格標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011365:1 | SLOT_EMPTY | 0x11365 `MOV byte ptr [EDX+0xe],0x80`：第 2～5 格的初始道具編號是 0xFF 時（0x11383-0x11389）標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011391:1 | SLOT_EMPTY | 0x11391 `MOV byte ptr [ESI+0x16],0x80`：第 6 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011395:1 | SLOT_EMPTY | 0x11395 `MOV byte ptr [ESI+0x18],0x80`：第 7 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:000114ad:1 | SLOT_EQUIPPED | 0x114AD `TEST byte ptr [EAX],0x40`（EAX = 紀錄 + 格號×2 + 0xA，0x114A5-0x114AA）：已裝備的格才把道具數值加進合計；不在本單位候選中（rest_battle_battle 的候選） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010f11:1 | SLOT_EQUIPPED | 0x10F11 `MOV byte ptr [EDX+0xa],0x40`：初始化時第 0 格的旗標標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f1b:1 | SLOT_EQUIPPED | 0x10F1B `MOV byte ptr [EDX+0xc],0x40`：第 1 格的旗標標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f27:1 | SLOT_EQUIPPED | 0x10F27 `MOV byte ptr [EDX+0xa],0x40`：來源第一件裝備是 0xFF 時（0x10F0A-0x10F0F）第 0 格仍標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f31:1 | SLOT_EMPTY | 0x10F31 `MOV byte ptr [EDX+0xc],0x80`：同一條路徑上第 1 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00010f39:1 | SLOT_EMPTY | 0x10F39 `MOV byte ptr [EBX+0xe],0x80`：第 2～7 格的來源道具編號是 0xFF 時（0x10F5D-0x10F63）標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:0001134d:1 | SLOT_EQUIPPED | 0x1134D `MOV byte ptr [ESI+0xa],0x40`：第 0 格標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011357:1 | SLOT_EQUIPPED | 0x11357 `MOV byte ptr [ESI+0xc],0x40`：第 1 格標成已裝備；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011365:1 | SLOT_EMPTY | 0x11365 `MOV byte ptr [EDX+0xe],0x80`：第 2～5 格的初始道具編號是 0xFF 時（0x11383-0x11389）標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011391:1 | SLOT_EMPTY | 0x11391 `MOV byte ptr [ESI+0x16],0x80`：第 6 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:00011395:1 | SLOT_EMPTY | 0x11395 `MOV byte ptr [ESI+0x18],0x80`：第 7 格標成空格；不在本單位候選中（rest_battle_btl_init 的候選） |
| I:000114ad:1 | SLOT_EQUIPPED | 0x114AD `TEST byte ptr [EAX],0x40`（EAX = 紀錄 + 格號×2 + 0xA，0x114A5-0x114AA）：已裝備的格才把道具數值加進合計；不在本單位候選中（rest_battle_battle 的候選） |
| I:00018505:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0001857b:1 | - | → consts_fdtxt_page 道具編號加 0xB5 當 fd2_display_dialog_scene 的頁編號（文字基底 0x53A7D），是遊戲文字中道具名稱頁的基底，屬於 enum game_text_page |
| I:000186fc:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0001b7b4:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0001b875:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0001b882:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 裝備類別的道具編號分界：已裝備格的道具編號零擴展後與 0x80 做有號比較，小於是武器類、大於等於是防具類；src/ 寫成 (int) 轉型後比較 |
| I:0001b892:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 裝備類別的道具編號分界：已裝備格的道具編號零擴展後與 0x80 做有號比較，小於是武器類、大於等於是防具類；src/ 寫成 (int) 轉型後比較 |
| I:0001b8db:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0001b92c:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0001ba26:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0001bbbf:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0001c185:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0001c18a:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 要裝備的道具編號（0x1C169 呼叫 fd2_get_inventory_slot_item_id 的回傳值，0x1C171 存進 EBX）與同一個分界的有號比較（0x1C190 JGE）；不在本單位候選中（rest_ui_menu_status 的候選） |
| I:0001c196:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 裝備類別的道具編號分界：已裝備格的道具編號零擴展後與 0x80 做有號比較，小於是武器類、大於等於是防具類；src/ 寫成 (int) 轉型後比較 |
| I:0001c19e:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 同上，第二次比較（0x1C1A4 JL）；不在本單位候選中（rest_ui_menu_status 的候選） |
| I:0001c1aa:1 | EQUIP_CLASS_ARMOR_FIRST_ITEM | 裝備類別的道具編號分界：已裝備格的道具編號零擴展後與 0x80 做有號比較，小於是武器類、大於等於是防具類；src/ 寫成 (int) 轉型後比較 |
| I:0001c1bb:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0002f04d:1 | SLOT_EQUIPPED | 背包格旗標的已裝備值；5 處是 TEST 的遮罩，0x1C1BB 是把指定格整個旗標 byte 寫成已裝備 |
| I:0002f67b:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
| I:0002f90d:1 | SLOT_EMPTY | 背包格旗標的空格值；6 處是 TEST 的遮罩，0x1B92C 是把最後一格整個旗標 byte 寫成空格 |
