# params_util_misc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 18 筆候選都是推給 src/util/misc.c 四個查詢函式的立即數，分成兩種：

**角色編號（15 筆），沿用 src/include/common.h 既有的 `enum char_id`。** 四個接收位置的 callee 都拿這個參數和名冊中每筆 `runtime_char` +0x08 `char_id` 的 byte 比較：

- `fd2_check_party_has_char_id`（0x33499）：0x334A4 取第 1 個參數到 ECX，0x334C5 `MOVZX EAX,byte ptr [EBX+EAX+0x8]`、0x334CA `CMP EAX,ECX`，找到回傳 1（0x334CE），否則 0（0x334D5）。
- `fd2_require_char_id_in_active_party`（0x31DBE）：0x31DEF `MOVZX EBX,byte ptr [EBX+EAX+0x8]` 與 0x31DF4 讀出的第 2 個參數 `[ESP+0x10]`（零擴展）在 0x31DF9 比較；沒找到時 0x31E0B-0x31E72 顯示提示並回傳 0。
- `fd2_pin_required_char_to_party_slot1`（0x321C8）：0x321D7 取第 1 個參數的低 byte 到 CL，0x32204 `MOVZX EDX,byte ptr [EDX+EAX+0x8]`、0x3220C `CMP EDX,EAX`，記下找到的格子後整份名冊重排。

所以這 15 個值都是角色編號，依 assets/proper_nouns.md 寫成 `CHAR_KELLY`（0x0C）、`CHAR_MITTI`（0x12）、`CHAR_YUNI`（0x09）、`CHAR_KAILAS`（0x10）、`CHAR_JONAH`（0x15）、`CHAR_AZIMEGI`（0x1D）。這些名稱已在 `enum char_id`（consts_char_id 定案、已審核通過），本單位不另定任何常數。

**道具編號（3 筆），退給新單位。** `fd2_any_char_has_item`（0x24B14）把第 1 個參數放進 ESI（0x24B20），在 0x24B2E-0x24B30 當第 2 個參數推給 `fd2_find_inventory_slot_with_item`（0x31860，查背包中某道具的格子），對角色槽 0～15 逐一查（0x24B29），任一個不是 -1 就回傳 1（0x24B3D），全部沒有回傳 -1（0x24B45）。三個呼叫者（0x247BC、0x25184、0x33B3D）推的 0x64 是道具編號 100 天空之鑰（assets/proper_nouns.md 的 `SKY_KEY`），常數名依 src_conventions.md 應是 `ITEM_SKY_KEY`。專案目前沒有道具編號的列舉（inventory_slot.md 已註明），單位清單也沒有收集道具編號的單位；其他地方也有道具編號立即數（例如 consts_promotion.md 提到的 0x5A 精靈契印、object2_00052539 的道具編號表），為了全專案只有一套道具編號常數，本單位不在這裡單獨定一個成員的 enum，把三筆退給提議新增的 `consts_item_id`。

## 型別、長度、邊界與依據

- 呼叫端都是 `PUSH imm8`（dword 推入），呼叫後以 `ADD ESP,0x4`（0x239CE、0x334F0、0x335C0、0x247C3、0x31D2F、0x31D39）或兩個參數的 `ADD ESP,0x8`（0x31CBE、0x31CCF）清除，每個參數在堆疊上佔 4 byte。src/ 的參數型別依 callee 讀取的寬度決定：
  - `fd2_check_party_has_char_id(uint32 char_id)`：0x334C5 以整個 32 位元與零擴展的 byte 比較，大於 0xFF 的值不會相等，維持 uint32、不加 `/* enum char_id */`（Ghidra 的 `enum char_id` 依 `runtime_char.char_id` 是 1 byte，4 byte 的參數無法對應）。
  - `fd2_pin_required_char_to_party_slot1(uint8 /* enum char_id */ char_id)`：0x321D7 `MOV CL,byte ptr [ESP+0x14]` 只讀參數的低 byte，宣告成 uint8，1 byte 的寬度與 `enum char_id` 相同，加上列舉註解。
  - `fd2_require_char_id_in_active_party(uint32 max_chars, uint32 req_char_id)`：req_char_id 只以 byte 讀取（0x31DF4、0x31E15 `MOVZX EAX,byte ptr [ESP+0x10]`）；改成 `uint8 /* enum char_id */` 的寫法已由詞彙補充請求 30 授權單位 fd2_require_char_id_in_active_party 在它的 worktree 中連同 src/ 一起改。
  - `fd2_any_char_has_item(int item_id)`：維持。
- callee 內的比較都先零擴展 byte（0x334C5、0x31DEF／0x31DF4、0x32204／0x32209），值域 0x00～0xFF，號性不影響。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中指名本單位的有兩項，都在 rebuild_info/records/data/consts_char_id.md「## 交出的事項」：

1. 「params_battle_btl_init、params_util_misc」一項：I:00031ca9:0 與 I:00031d1b:0（0x31CA9、0x31D1B `PUSH 0x18`）已由 consts_char_id 認領為 `CHAR_SYLPHA`。核對：0x31CA9 `PUSH 0x18` 後 0x31CAB `JMP 0x31cc9` 推 EBP、0x31CCA 呼叫 0x31DBE；0x31D1B `PUSH 0x18` 後 0x31D1D `JMP 0x31d34` 呼叫 0x321C8，都是角色編號 0x18 希爾法。結論：成立；這兩筆已不在本單位候選中，src/ 的 promote.c 第 912、946 行已是 `CHAR_SYLPHA`，本單位不處理。
2. 「其他單位候選中的角色編號」一項：fd2_run_recruitment_or_branch_screen 的 0x31C93、0x31D05（PUSH 0x15，`CHAR_JONAH`）、0x31CB6、0x31D28（PUSH 0x9，`CHAR_YUNI`）、0x31CC7、0x31D32（PUSH 0x1D，`CHAR_AZIMEGI`）請沿用 `enum char_id`。核對 0x31C93→0x31C95 JMP 0x31CC9→0x31CCA CALL 0x31DBE、0x31D05→0x31D07 JMP 0x31D34 CALL 0x321C8、0x31CB6→0x31CB9 CALL 0x31DBE、0x31D28→0x31D2A CALL 0x321C8、0x31CC7→0x31CCA CALL 0x31DBE、0x31D32→0x31D34 CALL 0x321C8，callee 都和名冊 +0x08 `char_id` 比較。結論：成立，本單位寫成所提的名稱（見「## 決定」）。

## 重大翻案

無

## 交出的事項

- 給編排者（提議新單位 `consts_item_id`）：`fd2_any_char_has_item` 第 1 個參數的 3 筆道具編號 0x64 天空之鑰（I:000247bc:0 fd2_chapter_23_end 0x247BC、I:00025184:0 fd2_chapter_27_end 0x25184、I:00033b3d:0 fd2_chapter_27_init 0x33B3D；callee 0x24B20、0x24B2E-0x24B30 把它當道具編號傳給 fd2_find_inventory_slot_with_item）本單位退回。單位清單沒有道具編號列舉的單位，提議新增 `consts_item_id`，定義 `enum item_id`（`ITEM_` 前綴加 assets/proper_nouns.md 識別字，這三筆是 `ITEM_SKY_KEY`）。其他已知的道具編號立即數也可由它收集：consts_promotion.md 提到的 0x5A（0x3182E、0x31516，`SPIRIT_PACT_SEAL`）。src/ 中 src/field/chinit.c 第 1496 行、src/util/misc.c 第 76 行註解中的「item 100」到時可一併改寫。

## 套用

本單位不依賴其他未 commit 單位，`CHAR_*` 都是 HEAD 中 src/include/common.h `enum char_id` 已有的成員；各 .c 都已 include "fd2.h"。只把字面角色編號換成值相同的 enum 常數，FD2.EXE 不變。

1. src/field/chend1.c `fd2_chapter_15_end`（第 694 行）：`page = (uint8)(((uint8)fd2_check_party_has_char_id(0xc) ^ 1) + 0xc);` → `page = (uint8)(((uint8)fd2_check_party_has_char_id(CHAR_KELLY) ^ 1) + 0xc);`（只換括號內的參數；行尾的 `+ 0xc` 不是角色編號，不動）。0x239C7。
2. src/field/chinit.c `fd2_chapter_15_init`（第 909 行）：`fd2_check_party_has_char_id(0xc)` → `fd2_check_party_has_char_id(CHAR_KELLY)`（該行其餘文字不動）。0x334E9。
3. src/field/chinit.c `fd2_chapter_17_init`（第 1015 行）：`if (fd2_check_party_has_char_id(0x12) == 0) {` → `if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {`。0x335B9。
4. src/gfx/rndstat.c `fd2_render_party_status_overview_content`（第 999 行）：`if (fd2_check_party_has_char_id(0x12) == 0) {` → `if (fd2_check_party_has_char_id(CHAR_MITTI) == 0) {`。0x1B5B5。
5. src/ui_menu/promote.c `fd2_run_recruitment_or_branch_screen`（以 HEAD 的行號，各行只換該行的值）：
   - 第 884 行：`fd2_check_party_has_char_id(0x12) != 0) {` → `fd2_check_party_has_char_id(CHAR_MITTI) != 0) {`（0x31C49）
   - 第 885 行：`required_id = 0x12;` → `required_id = CHAR_MITTI;`（0x31C57）
   - 第 893 行：`required_id = 9;` → `required_id = CHAR_YUNI;`（0x31C79）
   - 第 899 行：`required_id = 0x10;` → `required_id = CHAR_KAILAS;`（0x31C86）
   - 第 905 行：`required_id = 0x15;` → `required_id = CHAR_JONAH;`（0x31C93）
   - 第 918 行：`found = fd2_require_char_id_in_active_party((uint32)max_chars, 9);` → `found = fd2_require_char_id_in_active_party((uint32)max_chars, CHAR_YUNI);`（0x31CB6）
   - 第 921 行：`required_id = 0x1d;` → `required_id = CHAR_AZIMEGI;`（0x31CC7）
   - 第 939 行：`required_id = 9;` → `required_id = CHAR_YUNI;`（0x31CF8）
   - 第 942 行：`required_id = 0x15;` → `required_id = CHAR_JONAH;`（0x31D05）
   - 第 952 行：`fd2_pin_required_char_to_party_slot1(9);` → `fd2_pin_required_char_to_party_slot1(CHAR_YUNI);`（0x31D28）
   - 第 953 行：`required_id = 0x1d;` → `required_id = CHAR_AZIMEGI;`（0x31D32）
   這個檔中 `required_id = 9;`、`required_id = 0x15;`、`required_id = 0x1d;` 各出現兩次，兩處都要換；`required_id = 0;`（第 882 行）與 `CHAR_SYLPHA` 的兩行不動。
6. 不改：src/field/chend2.c 第 406、748 行與 src/field/chinit.c 第 1541 行的 `fd2_any_char_has_item(100)`（退給 consts_item_id）；各函式說明註解中的字面值（chend1.c 第 671、710 行，chinit.c 第 984 行，promote.c 第 703-715 行）不動；src/include/util.h 與 src/util/misc.c 的宣告不動；tests/ 沒有這些呼叫，不用改。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_any_char_has_item#0 | 0x64 | 3 | - | 000247bc, 00025184, 00033b3d, 00024b20, 00024b2e-00024b30 | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），callee 把它當道具編號傳給 fd2_find_inventory_slot_with_item；單位清單沒有道具編號列舉的單位 |
| param:fd2_check_party_has_char_id#0 | 0x12 | 3 | CHAR_MITTI | 0001b5b5, 00031c49, 000335b9, 000334c5-000334cc | 角色編號 0x12 蜜蒂；callee 與名冊每筆 +0x08 char_id 比較 |
| param:fd2_check_party_has_char_id#0 | 0xc | 2 | CHAR_KELLY | 000239c7, 000334e9, 000334c5-000334cc | 角色編號 0x0C 凱麗；callee 與名冊每筆 +0x08 char_id 比較 |
| param:fd2_pin_required_char_to_party_slot1#0 | 0x9 | 2 | CHAR_YUNI | 00031cf8, 00031d28, 00032204-0003220c | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| param:fd2_require_char_id_in_active_party#1 | 0x9 | 2 | CHAR_YUNI | 00031c79, 00031cb6, 00031def-00031df9 | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| param:fd2_pin_required_char_to_party_slot1#0 | 0x15 | 1 | CHAR_JONAH | 00031d05, 00032204-0003220c | 角色編號 0x15 約拿 |
| param:fd2_pin_required_char_to_party_slot1#0 | 0x1d | 1 | CHAR_AZIMEGI | 00031d32, 00032204-0003220c | 角色編號 0x1D 亞齊梅吉 |
| param:fd2_require_char_id_in_active_party#1 | 0x10 | 1 | CHAR_KAILAS | 00031c86, 00031def-00031df9 | 角色編號 0x10 凱拉斯 |
| param:fd2_require_char_id_in_active_party#1 | 0x12 | 1 | CHAR_MITTI | 00031c57, 00031def-00031df9 | 角色編號 0x12 蜜蒂 |
| param:fd2_require_char_id_in_active_party#1 | 0x15 | 1 | CHAR_JONAH | 00031c93, 00031def-00031df9 | 角色編號 0x15 約拿 |
| param:fd2_require_char_id_in_active_party#1 | 0x1d | 1 | CHAR_AZIMEGI | 00031cc7, 00031def-00031df9 | 角色編號 0x1D 亞齊梅吉 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001b5b5:0 | CHAR_MITTI | 角色編號 0x12 蜜蒂；callee 與名冊每筆 +0x08 char_id 比較 |
| I:000239c7:0 | CHAR_KELLY | 角色編號 0x0C 凱麗；callee 與名冊每筆 +0x08 char_id 比較 |
| I:000247bc:0 | - | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），callee 把它當道具編號傳給 fd2_find_inventory_slot_with_item；單位清單沒有道具編號列舉的單位 |
| I:00025184:0 | - | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），callee 把它當道具編號傳給 fd2_find_inventory_slot_with_item；單位清單沒有道具編號列舉的單位 |
| I:00031c49:0 | CHAR_MITTI | 角色編號 0x12 蜜蒂；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00031c57:0 | CHAR_MITTI | 角色編號 0x12 蜜蒂 |
| I:00031c79:0 | CHAR_YUNI | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00031c86:0 | CHAR_KAILAS | 角色編號 0x10 凱拉斯 |
| I:00031c93:0 | CHAR_JONAH | 角色編號 0x15 約拿 |
| I:00031cb6:0 | CHAR_YUNI | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00031cc7:0 | CHAR_AZIMEGI | 角色編號 0x1D 亞齊梅吉 |
| I:00031cf8:0 | CHAR_YUNI | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00031d05:0 | CHAR_JONAH | 角色編號 0x15 約拿 |
| I:00031d28:0 | CHAR_YUNI | 角色編號 9 悠妮；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00031d32:0 | CHAR_AZIMEGI | 角色編號 0x1D 亞齊梅吉 |
| I:000334e9:0 | CHAR_KELLY | 角色編號 0x0C 凱麗；callee 與名冊每筆 +0x08 char_id 比較 |
| I:000335b9:0 | CHAR_MITTI | 角色編號 0x12 蜜蒂；callee 與名冊每筆 +0x08 char_id 比較 |
| I:00033b3d:0 | - | → new:consts_item_id：道具編號 0x64 天空之鑰（SKY_KEY），callee 把它當道具編號傳給 fd2_find_inventory_slot_with_item；單位清單沒有道具編號列舉的單位 |
