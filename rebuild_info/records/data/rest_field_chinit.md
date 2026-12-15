# rest_field_chinit
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/field/chinit.c`（各章的開場處理函式）中沒有其他單位列為候選的 1 筆立即數。本單位沒有全域，也沒有 Ghidra 項目。

這 1 筆是 fd2_chapter_27_init 在 0x33B47 的 `CMP EAX,-0x1`。它比較的是 0x33B3F `CALL 0x24B14`（fd2_any_char_has_item，參數是 0x33B3D 推入的道具編號 0x64 天空之鑰）的回傳值，0x33B4A `JZ 0x33B73` 在回傳 −1 時略過第 3 段對話。fd2_any_char_has_item 對角色槽 0～15 逐一呼叫 fd2_find_inventory_slot_with_item（0x24B29-0x24B30），任一個找到就回傳 1（0x24B3D），全部找不到就在 0x24B45 `MOV EAX,0xffffffff` 回傳 −1。所以 −1 是「沒有任何角色持有該道具」的回傳值，由 fd2_any_char_has_item 定義。

依 `rest_field_chend2`（已審核通過）對同一個比較（0x247C6、0x2518E）的做法，呼叫端的比較退回定義該回傳值的函式所在的單位 `rest_util_misc`，由它與 0x24B45 一起統一命名，本單位不另取名稱。

## 型別、長度、邊界與依據

- fd2_any_char_has_item 回傳 `int /* enum party_item_result */`（src/include/util.h 第 100 行；0x24B3D `MOV EAX,0x1` 回傳 `PARTY_HAS_ITEM`、0x24B45 `MOV EAX,0xffffffff` 回傳 `PARTY_LACKS_ITEM`），0x33B47 是 32 位元的 `CMP EAX,-0x1`，比較的是整個 dword。
- 本單位不改 src/，沒有新的型別或常數。
- 本單位沒有 src/ 全域，所以沒有「全域型別」一節。

## 後續事項

本單位的 followups.tsv 是空的。已 commit 與同批的設計紀錄的「## 交出的事項」中指名本單位的只有 `rest_field_chend2` 給 `rest_util_misc` 的那一項順帶提到「同樣的比較還在 `rest_field_chinit`（I:00033b47:1）」：屬實。0x33B3D `PUSH 0x64`、0x33B3F `CALL 0x24B14`、0x33B47 `CMP EAX,-0x1`、0x33B4A `JZ 0x33B73`，與第 23、27 章章末的比較同義，本單位同樣退回 `rest_util_misc`。依據：00033b3d, 00033b3f, 00033b47, 00033b4a, 00024b45

## 重大翻案

無

## 交出的事項

- 給 `rest_util_misc`：本單位退回 I:00033b47:1（fd2_chapter_27_init 0x33B47 `CMP EAX,-0x1`／0x33B4A JZ），是 fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，與該單位的候選 I:00024b45:1（0x24B45）及 `rest_field_chend2` 退回的 I:000247c6:1、I:0002518e:1 是同一個值，請一起命名。src/ 的位置是 `src/field/chinit.c` 第 1541 行 fd2_chapter_27_init 的 `fd2_any_char_has_item(100) != -1`（其中的 100 由 `params_util_misc` 退給 `consts_item_id`，不在此項）。

## 套用

- 本單位不改 src/：唯一一筆退回 `rest_util_misc`。

### 手動

- 無（沒有全域、標籤、參數或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_any_char_has_item | 0xffffffff | 1 | - | 00033b3f, 00033b47-00033b4a, 00024b45 | → rest_util_misc：fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，由定義這個回傳值（0x24B45）的函式所在單位命名 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00033b47:1 | - | → rest_util_misc：fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，由定義這個回傳值（0x24B45）的函式所在單位命名 |
