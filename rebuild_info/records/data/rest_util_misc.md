# rest_util_misc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/util/misc.c` 中沒有其他單位列為候選的 2 筆必要立即數，加上 `rest_field_chend2`、`rest_field_chinit` 退回的 3 筆呼叫端比較。本單位沒有全域，也沒有 Ghidra 項目。

五筆都在 `fd2_any_char_has_item`（0x24B14）與它的呼叫者，分成兩個值：

1. **fd2_any_char_has_item 的回傳值。** 函式對角色槽 0～15 逐一呼叫 fd2_find_inventory_slot_with_item（0x24B29 `CMP EBX,0x10`、0x24B2E-0x24B30 推道具編號與角色索引後 `CALL 0x31860`）：任一個結果不是 −1 就在 0x24B3D `MOV EAX,0x1` 回傳 1，16 個都找不到就由 0x24B2C `JGE 0x24B45` 跳到 0x24B45 `MOV EAX,0xffffffff` 回傳 −1。三個呼叫者都只與 −1 比較：0x247BE `CALL 0x24B14` 後 0x247C6 `CMP EAX,-0x1`／0x247C9 `JZ 0x247FB`（fd2_chapter_23_end）、0x25186 之後 0x2518E `CMP EAX,-0x1`／0x25191 `JZ 0x25348`（fd2_chapter_27_end）、0x33B3F 之後 0x33B47 `CMP EAX,-0x1`／0x33B4A `JZ 0x33B73`（fd2_chapter_27_init）。所以回傳值是兩值的結果碼，新增 `enum party_item_result`（放在 `src/include/util.h`）：
   - `PARTY_HAS_ITEM = 1`：0x24B3D，角色槽 0～15 中有角色持有該道具。
   - `PARTY_LACKS_ITEM = -1`：0x24B45，16 個角色槽都沒有該道具。
   
   0x24B3D 的 1（I:00024b3d:1，第 1 階段類別 flag_value，不是必要候選）與 −1 成對，是同一個結果碼的另一個值，一起具名，`return 1;` 改寫成 `return PARTY_HAS_ITEM;`。
2. **fd2_find_inventory_slot_with_item 的「找不到」回傳值 −1（0x24B38）。** 0x24B30 `CALL 0x31860` 後 0x24B38 `CMP EAX,-0x1`／0x24B3B `JZ 0x24B28`（相等就換下一個角色槽），比較的是 callee 0x318A3 `MOV EAX,0xffffffff` 寫出的找不到值（非空格數為 0 時 0x31883 `JZ 0x318A3`、前 count 格都不相符時 0x3188C `JGE 0x318A3`）。定義這個值的 `rest_ui_menu_status` 新增 `enum inventory_slot_search { INVENTORY_SLOT_NOT_FOUND = -1 }`（ui_menu.h），但它的套用清單不碰 misc.c，而是在「## 交出的事項」交給本單位改寫。所以這一筆由本單位認領，misc.c 的 `!= -1` 改寫成 `!= INVENTORY_SLOT_NOT_FOUND`，沿用 rest_ui_menu_status 的名稱，本單位不另定義；套用以 rest_ui_menu_status 為前置單位。

名稱用 party 是因為掃描的角色槽 0～15 是戰場陣列的我方角色槽（`runtime_char.md` 對 I:00024b29:1 的結論）；名稱不寫成 `ITEM_` 開頭，以免與 `consts_item_id` 提議的道具編號列舉 `ITEM_<識別字>` 混淆。

## 型別、長度、邊界與依據

- 回傳值是整個 EAX：0x24B3D、0x24B45 都是 32 位元 `MOV EAX,imm32`，三個呼叫者的比較都是 32 位元 `CMP EAX,-0x1`。原型維持 `int`，註明成 `int /* enum party_item_result */ fd2_any_char_has_item(int item_id);`。
- 號性：呼叫者只用 `JZ` 判斷相等，與號性無關，這種用法不必轉型（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。
- Ghidra 中目前沒有名為 `party_item_result` 的型別（search_data_types 查無）；新建時依註明的 `int` 取 4 byte，與現有回傳的 EAX storage 相同，呼叫慣例不變。
- 0x24B38 的比較：fd2_find_inventory_slot_with_item 的原型回傳 `int`（ui_menu.h 第 298 行），`INVENTORY_SLOT_NOT_FOUND` 的值是 −1，`!= INVENTORY_SLOT_NOT_FOUND` 與原本的 `!= -1` 產生相同的 32 位元 `CMP EAX,-0x1`。
- 0x24B29 的上限 0x10 已由 `runtime_char` 單位決定保留字面，本單位不動。
- 本單位沒有 src/ 全域，所以沒有「全域型別」一節。

## 後續事項

本單位的 followups.tsv 是空的。其他紀錄中指名本單位的有四項（rest_field_chend2 兩項、rest_field_chinit 一項、rest_ui_menu_status 一項），逐項核對：

1. `rest_field_chend2` 給 `rest_util_misc`（I:000247c6:1、I:0002518e:1）：屬實。0x247BC `PUSH 0x64`、0x247BE `CALL 0x24B14`、0x247C6 `CMP EAX,-0x1`、0x247C9 `JZ 0x247FB`；0x25184 `PUSH 0x64`、0x25186 `CALL 0x24B14`、0x2518E `CMP EAX,-0x1`、0x25191 `JZ 0x25348`。比較的是 fd2_any_char_has_item 在 0x24B45 寫出的 −1，寫成 `PARTY_LACKS_ITEM`。
2. `rest_field_chinit` 給 `rest_util_misc`（I:00033b47:1）：屬實。0x33B3D `PUSH 0x64`、0x33B3F `CALL 0x24B14`、0x33B47 `CMP EAX,-0x1`、0x33B4A `JZ 0x33B73`，寫成 `PARTY_LACKS_ITEM`。
3. `rest_field_chend2` 給 `rest_ui_menu_status` 那一項順帶列出本單位的 I:00024b38:1：屬實，0x24B30 `CALL 0x31860` 後 0x24B38 `CMP EAX,-0x1`／0x24B3B `JZ 0x24B28`，是 fd2_find_inventory_slot_with_item 在 0x318A3 寫出的找不到值。處理見下一項。
4. `rest_ui_menu_status`「## 交出的事項」給 `rest_util_misc`（fd2_any_char_has_item，misc.c 第 84 行，I:00024b38:1）：成立。0x24B30 `CALL 0x31860`、0x24B38 `CMP EAX,-0x1`、0x24B3B `JZ 0x24B28`，比較對象是 0x318A3 `MOV EAX,0xffffffff`（由 0x31883 `JZ`、0x3188C `JGE` 進入）。本單位接下這一筆，寫成 rest_ui_menu_status 新增的 `INVENTORY_SLOT_NOT_FOUND`，misc.c 第 84 行 `!= -1` 改成 `!= INVENTORY_SLOT_NOT_FOUND`；套用以 rest_ui_menu_status 為前置單位。

## 重大翻案

無

## 交出的事項

無

## 套用

前置單位：`rest_ui_menu_status`（`enum inventory_slot_search` 與 `INVENTORY_SLOT_NOT_FOUND` 由它新增在 `src/include/ui_menu.h`；misc.c 透過 `fd2.h` 第 20 行 `#include "ui_menu.h"` 取得，`fd2_find_inventory_slot_with_item` 的原型也在 ui_menu.h）。rest_ui_menu_status commit 前，套用者回報 blocked。

- `src/include/util.h`：檔中還沒有下面這一段就插在 HEAD 已有的 `#pragma pack(1)` 那一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

  ```c
  /* Value fd2_any_char_has_item returns: whether any of the party character
   * slots 0..15 carries the item. Callers compare against PARTY_LACKS_ITEM. */
  enum party_item_result {
      PARTY_HAS_ITEM   = 1,  /* some character slot 0..15 holds the item */
      PARTY_LACKS_ITEM = -1  /* none of the character slots 0..15 holds it */
  };
  ```

- `src/include/util.h`：`int fd2_any_char_has_item(int item_id);` 改成 `int /* enum party_item_result */ fd2_any_char_has_item(int item_id);`。
- `src/util/misc.c` fd2_any_char_has_item：定義行 `int fd2_any_char_has_item(int item_id)` 改成 `int /* enum party_item_result */ fd2_any_char_has_item(int item_id)`；`return 1;` 改成 `return PARTY_HAS_ITEM;`，函式最後的 `return -1;` 改成 `return PARTY_LACKS_ITEM;`；HEAD 第 84 行 `        if (fd2_find_inventory_slot_with_item(char_idx, item_id) != -1) {` 改成 `        if (fd2_find_inventory_slot_with_item(char_idx, item_id) != INVENTORY_SLOT_NOT_FOUND) {`。函式前註解中的 `else -1.` 改成 `else -1 (PARTY_LACKS_ITEM).`，`it returns 1 at once` 改成 `it returns 1 (PARTY_HAS_ITEM) at once`。
- `src/field/chend2.c`：含 `fd2_any_char_has_item(` 的兩行（HEAD 第 406 行 fd2_chapter_23_end 與第 748 行 fd2_chapter_27_end），只把該行的 `== -1` 換成 `== PARTY_LACKS_ITEM`、`!= -1` 換成 `!= PARTY_LACKS_ITEM`；括號內的道具編號引數不論是 `100` 或其他單位改寫後的名稱都不動。
- `src/field/chinit.c`：含 `fd2_any_char_has_item(` 且有 `!= -1` 的那一行（HEAD 第 1541 行 fd2_chapter_27_init），只把 `!= -1` 換成 `!= PARTY_LACKS_ITEM`；引數不動。
- `tests/testglob.c`：不改（假函式回傳測試設定的值，預設 `-1` 是測試資料）。

### 手動

- 無（新 enum 與回傳型別由 ghidra_apply.py 依 header 建立與套用；Ghidra 端不需參數改名或欄位註解）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_any_char_has_item | 0xffffffff | 4 | PARTY_LACKS_ITEM | 00024b2c, 00024b45, 000247c6-000247c9, 0002518e-00025191, 00033b47-00033b4a | fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1 |
| ret:fd2_find_inventory_slot_with_item | 0xffffffff | 1 | INVENTORY_SLOT_NOT_FOUND | 00024b30, 00024b38-00024b3b, 00031883, 0003188c, 000318a3 | fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1；名稱沿用 rest_ui_menu_status 在 ui_menu.h 新增的 enum inventory_slot_search，該單位把 misc.c 的改寫交給本單位 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00024b3d:1 | PARTY_HAS_ITEM | fd2_any_char_has_item「有角色持有該道具」的回傳值 1（0x24B3D），與 0x24B45 的 −1 成對 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000247c6:1 | PARTY_LACKS_ITEM | fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1 |
| I:00024b38:1 | INVENTORY_SLOT_NOT_FOUND | fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1；名稱沿用 rest_ui_menu_status 在 ui_menu.h 新增的 enum inventory_slot_search，該單位把 misc.c 的改寫交給本單位 |
| I:00024b3d:1 | PARTY_HAS_ITEM | fd2_any_char_has_item「有角色持有該道具」的回傳值 1（0x24B3D），與 0x24B45 的 −1 成對 |
| I:00024b45:1 | PARTY_LACKS_ITEM | fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1 |
| I:0002518e:1 | PARTY_LACKS_ITEM | fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1 |
| I:00033b47:1 | PARTY_LACKS_ITEM | fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1 |
