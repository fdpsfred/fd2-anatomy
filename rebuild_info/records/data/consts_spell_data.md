# consts_spell_data
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

法術資料的數值。本單位沒有資料項目，只有一筆立即數：道具指令選單 fd2_item_command_menu_dispatch（0x1BBDC）在使用傳送法杖前，拿使用者 `runtime_char` +0x46 `mp_max` 比較的 0x14（0x1BDD9）。寫成一個列舉 `enum teleport_staff_rule`，放在 `src/include/table.h`（`spell_effect` 與 `enum item_use_effect` 所在的 header），Ghidra category `/fd2/table`。

### enum teleport_staff_rule

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `TELEPORT_STAFF_MIN_MP_MAX` | 0x14（20） | 使用傳送效果道具（`use_effect` 等於 0x17，0x1BDAD-0x1BDB4）時，使用者的 MP 上限至少要有這個數：0x1BDD5 `MOVZX EAX,word ptr [EAX+0x46]`、0x1BDD9 `CMP EAX,0x14`、0x1BDDC `JGE 0x1bde3`，不成立就落到 0x1BDDE `MOV EDI,0xffffffff` 把目標選取結果改成取消。同一個取消值也是 `char_id` 不等於 0x18 時的結果（0x1BDCC-0x1BDD3 `JNZ 0x1bdde`），所以兩個條件是「而且」：使用者是希爾法，而且 MP 上限大於等於 20 |

裁決與依據：

- **比較的是 MP 上限，不是目前 MP**：0x1BDD5 讀的是 +0x46 `mp_max`（欄位依 rebuild_info/records/data/runtime_char.md），不是 +0x44 `mp_current`。所以常數名寫 `MP_MAX`，不寫成「MP 消耗」。
- **它與傳送術 MP 消耗的關係**：法術效果表中傳送術（法術 0x17）的 `mp_cost` 是 0x14（0x619FD + 0x17 × 7 = 0x61A9E 起的 7 byte 是 `00 00 00 03 00 14 03`，+5 在 0x61AA3）。使用傳送法杖最後會呼叫 fd2_cast_spell_17_teleport（0x2218A），它在 0x221A5-0x221AB 以法術編號 0x17 呼叫 fd2_deduct_caster_mp（0x1CA89），從使用者的 `mp_current` 扣掉表中的 `mp_cost`（0x1CA98 取表項、0x1CAB7 `MOVZX EBX,word ptr [EAX+0x44]`、0x1CABB `MOVZX EDX,byte ptr [EDX+0x5]`、0x1CABF `SUB EBX,EDX`、0x1CAC1 `MOV word ptr [EAX+0x44],BX`）。所以「0x1BDD9 的 0x14 是把傳送術的 MP 消耗寫死成門檻」是合理的推論：兩個數同值、用在同一個動作上；但 asm 中沒有任何指令把這個立即數與表中的 `mp_cost` 連起來，選單也沒有讀表。因此常數依它在 asm 中的行為命名（傳送法杖要求的 MP 上限下限），不叫 `SPELL_TELEPORT_MP_COST`，也不宣稱它等於表值；header 註解只寫「與傳送術的 MP 消耗同值」。
- **名稱**：`TELEPORT_STAFF` 取自 assets/proper_nouns.md 道具 0x65 傳送法杖的識別字；程式比較的是使用效果代碼 0x17（`USE_EFFECT_TELEPORT`，consts_item_use_effect.md），該代碼只有傳送法杖持有（同一份紀錄的結論），所以以道具名稱命名。
- **為什麼自成一個 enum**：這個數不是 `item_use_effect` 的代碼、不是法術編號、也不是 `spell_effect` 的欄位值，沒有既有的 enum 可以放；值 0x14 在 `item_use_effect` 中另有意義（`USE_EFFECT_SPELL_DAMAGE`），放在一起 Ghidra 只會顯示其中一個名稱。
- 以 `CMP` 加立即數 0x14 搜尋整個程式，值正好是 0x14 的有 22 處（另有 0x140、0x14a 的 4 處不相干）；其中 fd2_item_command_menu_dispatch 內只有 0x1BDD9 這一處，它前一條指令讀的是 `mp_max`（0x1BDD5）。其餘 21 處在別的函式（例如 0x15929、0x20F5F 比的是使用效果代碼，0x317E6 是轉職等級），不是本單位的候選，本單位沒有逐筆讀，也不替它們命名。

## 型別、長度、邊界與依據

- `TELEPORT_STAFF_MIN_MP_MAX` 是整數常數，依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成這個 enum：`runtime_char.mp_max` 是數值（uint16，0x1BDD5 以 MOVZX 讀 word），不加 `/* enum */` 註明，版面不受影響。Ghidra 端的 enum 由腳本取放得下的最小大小。
- 號性：0x1BDDC 是有號的 `JGE`（MP 上限零擴展成 32 bit 後比較）。9.5a 把沒有負值成員的 enum 的常數當成無號（src_conventions.md「enum 常數用在有號比較時要轉型」），所以 src/ 寫成 `rc[char_idx].mp_max < (int)TELEPORT_STAFF_MIN_MP_MAX`。
- 邊界：MP 上限等於 20 可以使用（`JGE`），19 以下不行。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項（以單位名稱 `consts_spell_data` 與候選的 key、位址 0x1BDD9 搜尋已有的設計紀錄）：

- rebuild_info/records/data/runtime_char.md「決定」退回的一組（`m:f:runtime_char.mp_max` 值 0x14 共 1 筆，I:0001bdd9:1，說明「屬於法術資料（傳送術 MP 消耗 20）」）：讀過 0x1BDAD-0x1BDFA、0x2218A-0x22252、0x1CA89-0x1CAC6 與表 0x61A9E 後認領，寫成 `(int)TELEPORT_STAFF_MIN_MP_MAX`。「它就是傳送術的 MP 消耗」是推論（同值、同一個動作），asm 只能確定它是 MP 上限的下限，見「設計」。
- 各紀錄的「交出的事項」中沒有點名本單位的項目。

## 重大翻案

無。

## 交出的事項

- **第 39 張（知識庫翻新）**：使用傳送法杖的條件與扣 MP 的方式（知識庫 assets/items.md 只寫「希爾法專用」）：
  - 條件是使用者 `char_id` 等於 0x18（希爾法）而且 `mp_max`（MP 上限）大於等於 20（0x1BDCC-0x1BDDE）；不成立時選完目標也當成取消，回到選道具。
  - 使用後由 fd2_cast_spell_17_teleport 以法術 0x17 呼叫 fd2_deduct_caster_mp，從 `mp_current` 扣掉表中的 20（0x221A5-0x221AB、0x1CAB7-0x1CAC1），扣之前沒有比較目前 MP：整個程式讀 `runtime_char` +0x44 的指令只有 0x159E9（敵方 AI）、0x17FF7、0x18CA4（狀態面板顯示）、0x1CA04、0x1CA58（回復 MP）、0x1CAB7（扣 MP）、0x1D68A（法術選單），道具使用的路徑（0x1BBDC、0x1B932、0x20C6F、0x2218A）上沒有。所以目前 MP 不足 20 而 MP 上限夠時仍然可以使用，0x1CABF 的減法結果為負，0x1CAC1 只存回低 16 bit（目前 MP 變成 65536 減去不足的數）。這是讀 asm 的結論，沒有在原版 runtime 重現過；要不要列進 program_info/known_bugs.md 由該票決定並先以 runtime 驗證。
- **第 36 張（逐函式改寫）**：src/ui_menu/status.c fd2_item_command_menu_dispatch 標頭註解的「require the caster to be job_id 0x18 (Magician) with mp_max >= 0x14」：0x18 比的是 +0x08 `char_id`（希爾法，consts_char_id 的 `CHAR_SYLPHA`），不是職業；0x14 改用 `TELEPORT_STAFF_MIN_MP_MAX`（0x1BDCC-0x1BDDC）。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；使 FD2.EXE 改變時還原並回報，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動或同一行已被其他單位改過時，以「函式名加原文」定位，只換本紀錄指明的那個字面值。

### 1. src/include/table.h

在 `ASSERT_SIZE(spell_effect, 7);` 之後、`enemy_data` 的區塊註解之前插入（前後各空一行）：

```c
/* Requirement that fd2_item_command_menu_dispatch checks before a
 * USE_EFFECT_TELEPORT item (傳送法杖) is used. */
enum teleport_staff_rule {
    TELEPORT_STAFF_MIN_MP_MAX = 0x14 /* 20: the user's runtime_char.mp_max must be at least this; same value as the mp_cost of spell 0x17 (傳送術), which the use then deducts from mp_current */
};
```

### 2. src/ui_menu/status.c，fd2_item_command_menu_dispatch

- 第 740 行：`|| rc[char_idx].mp_max < 0x14) {` → `|| rc[char_idx].mp_max < (int)TELEPORT_STAFF_MIN_MP_MAX) {`
- 不改：第 739 行的 `char_id != 0x18`（consts_char_id 的 `CHAR_SYLPHA`）、第 737 行的 `0x17`（consts_item_use_effect 的 `USE_EFFECT_TELEPORT`）、標頭註解。

### 3. 其他

- src/ui_menu/status.c include `fd2.h`，由它帶入 `table.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）；若不同，先確認 `(int)` 轉型有寫上（0x1BDDC 是有號的 `JGE`），仍不相同就還原第 740 行並回報。

Ghidra 的 enum `teleport_staff_rule`（`/fd2/table`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.mp_max | 0x14 | 1 | (int)TELEPORT_STAFF_MIN_MP_MAX | 0001bdd5, 0001bdd9, 0001bddc, 0001bdde | 使用傳送法杖要求的 MP 上限下限 20；有號比較（JGE），常數要轉型 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001bdd9:1 | (int)TELEPORT_STAFF_MIN_MP_MAX | 使用傳送法杖要求的 MP 上限下限 20；有號比較（JGE），常數要轉型 |
