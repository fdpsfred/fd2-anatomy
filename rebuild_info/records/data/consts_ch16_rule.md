# consts_ch16_rule
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

第 16 章結尾招募蜜蒂的規則數值。本單位沒有資料項目，只有一個立即數：`fd2_chapter_16_end`（0x23A0A）在決定要不要招募蜜蒂時，拿 `data_fd2_battle_runtime_char_array_ptr` 指向的陣列第 0 個角色的 `runtime_char` +0x42 `hp_max` 與 0x140（320）比較。寫成一個列舉，放在 `src/include/field.h`（章節處理函式所屬的 src/field/ 子系統 header；唯一的使用處是 `src/field/chend1.c`），Ghidra category `/fd2/field`。

### enum ch16_mitti_recruit_rule：第 16 章結尾招募蜜蒂的條件

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `CH16_MITTI_RECRUIT_MIN_HP_MAX` | 0x140（320） | 陣列第 0 個角色的 `hp_max` 大於等於這個數才招募蜜蒂（0x23AAD `MOV EAX,[0x53a45]`、0x23AB2 `MOVZX EAX,word ptr [EAX+0x42]`、0x23AB6 `CMP EAX,0x140`、0x23ABB `JGE 0x23b21`） |

招募判斷的完整流程（0x23A95-0x23B4F）：

1. 0x23A9A `CMP dword ptr [0x53bef],0x12`、0x23AA1 `JG 0x23abd`：`data_fd2_battle_turn_counter` 有號大於 0x12 就不招募。
2. 0x23AA3-0x23AAB：堆疊上的「陣亡部下超過 4 人」旗標（0x23A86-0x23A90 設定）等於 1 就不招募。
3. 0x23AAD-0x23ABB：第 0 個角色的 `hp_max` 大於等於 0x140 才跳到 0x23B21 的招募分支；否則直接落入 0x23ABD 的不招募分支。
4. 招募分支：0x23B21-0x23B40 顯示章節文字第 4 段，0x23B48 `PUSH 0x12`、0x23B4A `CALL 0x112a5`（`fd2_init_runtime_char_from_base_growth`）加入角色編號 0x12（蜜蒂）。不招募分支：0x23ABD-0x23B1C 顯示第 2 段、觸發過場事件 0x31、顯示第 3 段。

三個條件中只有第 3 個的數值屬於本單位；另外兩個的 key 在別的單位（見「交出的事項」）。

- 名稱：章號依 GLOSSARY.md 寫 `CH16`，角色識別字 `MITTI` 取自 assets/proper_nouns.md（0x12 蜜蒂，consts_char_id 的 `CHAR_MITTI` 同一個識別字），`MIN_HP_MAX` 表示它是 `hp_max` 欄位的下限（大於等於才成立）。
- 列舉名取「招募蜜蒂的規則」而不是「第 16 章的規則」，是為了讓同一段判斷的另外兩個數值（回合門檻、陣亡人數上限）將來要具名時可以放進同一個列舉，而第 16 章其他無關的數值不會混進來。
- 「第 0 個角色是主角索爾」是推論：asm 只顯示它讀陣列起點的那一筆（0x23AAD 讀出指標後不加索引，直接 +0x42），沒有指令指出那一筆是誰；src/ 的註解寫成索爾。
- 這個 0x140 與畫面寬度／列距的 0x140（`SCREEN_WIDTH`、`SCREEN_PITCH`）無關：同函式 0x23ACA、0x23B05、0x23B2E 的 `PUSH 0x140` 才是 `fd2_display_dialog_scene` 的列距引數，由 base_screen_dimensions 處理。

## 型別、長度、邊界與依據

- 整數常數依 src_conventions.md 寫成 enum 常數。沒有任何儲存宣告成這個 enum：`runtime_char.hp_max` 是數值（uint16，0x23AB2 以 `MOVZX` 讀 word），不是列舉值，不加 `/* enum */` 註明，版面不受影響。Ghidra 端的 enum 由腳本取放得下的最小大小。
- 比較的號性：0x23AB2 把 word 零擴展成 32 bit 後，0x23ABB 用的是有號的 `JGE`。src/ 現在的寫法 `hp_max >= 0x140` 中，uint16 提升成 int、字面值是 int，所以產生有號比較。Watcom 9.5a 把沒有負值成員的 enum 的常數當成無號，直接換成常數名會讓 `JGE` 變成 `JAE`（src_conventions.md「enum 常數用在有號比較時要轉型」），所以 src/ 要寫成 `(int)CH16_MITTI_RECRUIT_MIN_HP_MAX`。
- 邊界：條件是「大於等於」，`hp_max` 正好等於 320 時招募（0x23ABB `JGE`）。零擴展後的值域是 0～0xFFFF，有號與無號比較的結果相同，轉型只是為了讓指令與原版一致。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「決定」退回的一組（`m:f:runtime_char.hp_max` 值 0x140 共 1 筆，I:00023ab6:1）：讀過 0x23AAD-0x23ABB，確認是招募蜜蒂的 `hp_max` 門檻，命名為 `CH16_MITTI_RECRUIT_MIN_HP_MAX`。
- rebuild_info/records/data/base_screen_dimensions.md「交出的事項」（consts_ch16_rule 一項，0x23AB6 `CMP EAX,0x140`）與它「套用」第 4 點保留不改的 `src/field/chend1.c` 的 `hp_max >= 0x140`：同一筆，結論同上，由本單位的「套用」改寫。

## 重大翻案

無。

## 交出的事項

- **object2_00053a81**：I:00023a9a:1（0x23A9A `CMP dword ptr [0x53bef],0x12`、0x23AA1 `JG 0x23abd`）是同一段招募判斷的回合門檻：`data_fd2_battle_turn_counter` 有號大於 18 就不招募。本單位沒有認領。該單位要具名時可以在 `enum ch16_mitti_recruit_rule` 加成員（提議 `CH16_MITTI_RECRUIT_MAX_TURN = 0x12`），或把這筆退回本單位。注意 src/chend1.c 現在寫成 `(int32)data_fd2_battle_turn_counter < 0x13`，換成值 0x12 的常數要改寫成 `<= (int)常數` 的形式，FD2.EXE 是否不變要以關卡確認；同值的 0x23B48 `PUSH 0x12` 是角色編號 `CHAR_MITTI`（params_battle_btl_init 的候選 I:00023b48:0），意義不同，不要共用名稱。
- **rest_field_chend1**：I:00023a8b:1（0x23A86 `MOVZX EAX,byte ptr [ESP+0x20]`、0x23A8B `CMP EAX,0x4`、0x23A8E `JLE 0x23a95`、0x23A90 設旗標）是同一段招募判斷的陣亡人數上限：角色槽 0x42～0x49 的 8 名部下陣亡超過 4 人就不招募。本單位沒有認領。該單位要具名時可以在 `enum ch16_mitti_recruit_rule` 加成員（提議 `CH16_MITTI_RECRUIT_MAX_DEAD = 4`），或把這筆退回本單位；這個比較是有號的 `JLE`，換成 enum 常數時同樣要加 `(int)` 轉型並以關卡確認。
- **第 36 張（逐函式改寫）**：`src/field/chend1.c` `fd2_chapter_16_end` 的標頭註解與 `src/field/chinit.c` 第 959 行的註解寫的「hp_max >= 320」可改用常數名 `CH16_MITTI_RECRUIT_MIN_HP_MAX`；標頭註解的「runtime_char[0] (索爾)」沒有 asm 依據指出第 0 筆是誰（0x23AAD-0x23AB2 只讀陣列起點），改寫時查證後再保留或改寫。
- **第 39 張（知識庫翻新）**：program_info/field.md 第 245 行第 16 章的招募條件只列了回合數（`< 19`），沒有列 `hp_max` 大於等於 320（0x23AB6-0x23ABB）與部下陣亡不超過 4 人（0x23A8B-0x23A90）兩個條件，翻新時補上並可加註常數名。

## 套用

只把字面值換成常數名，FD2.EXE 應逐 byte 不變；使 FD2.EXE 改變時還原並回報，不自行改寫。

### 1. src/include/field.h

在 `/* ---- globals ---- */` 那一行之前插入（前後各空一行；它的上一段是 `/* Types, constants, globals and prototypes of the src/field/ subsystem. */`，其他單位若已在這個位置加了型別或常數，就接在它們之後、`/* ---- globals ---- */` 之前）：

```c
/* Conditions fd2_chapter_16_end checks before 蜜蒂 joins the party. */
enum ch16_mitti_recruit_rule {
    CH16_MITTI_RECRUIT_MIN_HP_MAX = 0x140 /* 320: runtime_char.hp_max of the first unit of the runtime char array must be at least this */
};
```

### 2. src/field/chend1.c，fd2_chapter_16_end

- 第 915 行：`data_fd2_battle_runtime_char_array_ptr->hp_max >= 0x140) {` → `data_fd2_battle_runtime_char_array_ptr->hp_max >= (int)CH16_MITTI_RECRUIT_MIN_HP_MAX) {`
- 行號以本紀錄寫成時的 src/ 為準；已移動時以函式名加原文定位。同函式其他字面值（`0x13`、`dead_count > 4`、`i < 8`、`i + 0x42`、`0x12`、對話引數）與標頭註解都不動。
- `(int)` 轉型不能省：原版 0x23ABB 是有號的 `JGE`，不轉型會變成 `JAE`。加了轉型後 FD2.EXE 仍改變時，還原這一行並回報。

### 3. 其他

- `src/field/chend1.c` include `fd2.h`，由它帶入 `field.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 不改的地方：`src/field/chinit.c` 第 959 行與 `src/field/chend1.c` 標頭註解中的 320；同函式傳給 `fd2_display_dialog_scene` 的 `SCREEN_PITCH`。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 的 enum `ch16_mitti_recruit_rule`（`/fd2/field`）由 `ghidra_apply.py` 依 header 建立；本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:runtime_char.hp_max | 0x140 | 1 | CH16_MITTI_RECRUIT_MIN_HP_MAX | 00023aad, 00023ab2, 00023ab6, 00023abb | 第 16 章結尾招募蜜蒂的 hp_max 門檻 320：第 0 個角色的 hp_max 大於等於它才招募 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00023ab6:1 | CH16_MITTI_RECRUIT_MIN_HP_MAX | 第 16 章結尾招募蜜蒂的 hp_max 門檻 320：第 0 個角色的 hp_max 大於等於它才招募 |
