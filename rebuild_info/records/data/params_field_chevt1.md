# params_field_chevt1
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位只有 1 筆候選：`fd2_chapter_event_handler_08__ch13_hero_badge_pickup`（0x34DCD）在 0x34DD7 `CMP dword ptr [ESP+0x4],0x0` 把唯一的參數與 0 比較，0x34DDC `JNZ 0x34E3A` 不等於 0 就直接跳到 RET。

這個參數是戰場陣列的角色槽索引，不是角色編號（`enum char_id`）：同一個參數在 0x34DDE 原樣推給 `fd2_count_occupied_inventory_slots`（0x1B8A6），在 0x34DFE 推給 `fd2_add_item_to_inventory`（0x1BB8C）；兩個 callee 都把它乘 0x50（0x1B8B7-0x1B8BE、0x1BB9B-0x1BBA2：`EAX = idx*4 + idx`，再左移 4）後加上 `[0x53A45]` `data_fd2_battle_runtime_char_array_ptr`（0x1B8C1-0x1B8C7、0x1BBA5-0x1BBAB），取得那個角色槽的 `runtime_char`，再掃描 +0x0A 起的 8 個背包格。所以 0 是「戰場陣列第 0 個角色槽」。

**決定：保留字面值 0，不新增常數，也不寫成 `CHAR_SOL`。**
- `CHAR_SOL`（`enum char_id`，見已審核通過的 consts_char_id）是 `form_id`／`char_id` 欄位的編號空間；這裡比較的是陣列索引，兩者是不同的空間，不能借用。
- 戰場陣列的角色槽索引沒有封閉的具名集合。已審核通過的 runtime_char 紀錄對劇情程式中的角色槽索引與範圍（例如 0x241B1、0x332A1、0x20A01）一律保留字面，本筆沿用同一做法。
- 推論（沒有 asm 證據）：第 0 個角色槽通常是主角索爾，因為我方角色由名冊依序填入戰場陣列的前幾個槽（0x10AD9 的填入迴圈）；但槽 0 放的是哪個角色由名冊與出場資料決定，asm 只比較索引，不比較角色編號。

## 型別、長度、邊界與依據

- 參數寬度：0x34DD7 以 dword 比較，0x34DDE、0x34DFE 以 dword 轉推，callee 以 dword 讀取後做乘法，維持 src/ 現有的 `uint32`。比較是相等比較（JNZ），號性不影響結果。
- 邊界：本函式與兩個 callee 都沒有範圍檢查。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中沒有指名本單位、本單位候選 key（I:00034dd7:1）或位址 0x34DD7 的項目。

## 重大翻案

- 第 1 階段紀錄說這個 0 是「名冊第 0 個角色槽」，其實是戰場陣列（`data_fd2_battle_runtime_char_array_ptr`，0x53A45）的第 0 個角色槽，不是名冊緩衝區（0x53BF7）：兩個背包 callee 都以索引 ×0x50 加 `[0x53A45]` 定址（0x1B8B7-0x1B8C7、0x1BB9B-0x1BBAB）。

## 交出的事項

- 給第 36 張（逐函式改寫）：src/field/chevt1.c 中 `fd2_chapter_event_handler_08__ch13_hero_badge_pickup` 的標頭註解說「the lord (char 0)」「the count of the lord's used slots」，參數其實是戰場陣列的角色槽索引，0 是第 0 個角色槽（不是角色編號 0）；註解改成以角色槽索引描述。依據 0x34DD7、0x1B8B7-0x1B8C7、0x1BB9B-0x1BBAB。

## 套用

本設計不改 src/：候選維持 src/field/chevt1.c `fd2_chapter_event_handler_08__ch13_hero_badge_pickup` 中 `stepping_char_id == 0` 的字面值 0，不新增 header 宣告。註解改寫見「## 交出的事項」，由第 36 張處理。FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_chapter_event_handler_08__ch13_hero_badge_pickup#0 | 0x0 | 1 | 0 | 00034dd7, 00034ddc, 0001b8b7-0001b8c7, 0001bb9b-0001bbab | 戰場陣列角色槽索引 0，保留字面（不是角色編號，不用 CHAR_SOL） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00034dd7:1 | 0 | 戰場陣列角色槽索引 0，保留字面（不是角色編號，不用 CHAR_SOL） |
