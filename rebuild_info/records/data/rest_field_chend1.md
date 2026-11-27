# rest_field_chend1
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/field/chend1.c 中沒有其他單位認領的 3 個立即數，沒有資料項目、沒有 struct。三筆各自處理：

1. **fd2_chapter_10_end 的迴圈上限 0xB 寫成表的長度**。0x2360B-0x23614 從 0x52113（`data_fd2_chapter_ch10_end_scene_char_pos_x_table`）以 MOVSD、MOVSD、MOVSW、MOVSB 複製 11 byte 到 `[ESP]`，0x23619-0x23622 從 0x5211E（`..._pos_y_table`）同樣複製 11 byte 到 `[ESP+0xC]`。0x2362D `XOR EAX,EAX` 起的迴圈以 0x23643 `MOV BL,byte ptr [ESP+EAX]`、0x23648 `MOV BL,byte ptr [ESP+EAX+0xC]` 逐項讀兩張表的複本，寫進第 EAX 個角色的 +0x00、+0x01，0x2364F 把 +0x03 設為 2；0x23653 `INC EAX`、0x23654 `CMP EAX,0xb`、0x23657 `JL`。0xB 正好是兩張表的項數，迴圈的意義是「表中每一項放一個角色」，所以上限寫成表的大小，不另訂常數，沿用 src/field/chend2.c fd2_chapter_20_end 已有的寫法 `(int)sizeof(data_fd2_chapter_ch20_end_scene1_char_pos_x_table)`：`(int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table)`。兩張表都宣告成 `const uint8[11]`（src/include/field.h，object2_0005202c 的全域型別），X 表與 Y 表等長，取 X 表。
2. **fd2_chapter_15_end 的頁編號基底 0xC 保留字面**。0x239C7 `PUSH 0xc`、0x239C9 `CALL 0x33499`（fd2_check_party_has_char_id，參數是角色編號 `CHAR_KELLY`）的回傳在 0x239D1 `XOR AL,0x1` 反轉、0x239D3 `ADD AL,0xc` 加上 0xC，0x239EC `MOVZX EAX,AL`、0x239EF `PUSH EAX` 成為 fd2_display_dialog_scene（0x239F6 `CALL 0x15f84`）的第 2 個參數，文字基底是 0x239F0 推入的 `[0x53a79]`（`data_fd2_current_chapter_text_ptr`）。所以 0xC 是第 15 章劇情文字的頁編號（凱麗在隊中時頁 0xC、不在時頁 0xD）。param_fd2_display_dialog_scene_1（已審核通過）把各章 entry（0x53A79）的頁一律保留字面，本筆沿用：寫成 `0xc`。與 0x239C7 的角色編號 0xC 同值是巧合，不共用名稱。
3. **fd2_chapter_16_end 的陣亡部下上限 4 具名，加進 `enum ch16_mitti_recruit_rule`**。0x23A66-0x23A84 對角色 0x42～0x49 逐一呼叫 0x3453E（fd2_check_char_is_dead），陣亡就 0x23A80 `INC byte ptr [ESP+0x20]`；0x23A86 `MOVZX EAX,byte ptr [ESP+0x20]`、0x23A8B `CMP EAX,0x4`、0x23A8E `JLE 0x23a95`，大於 4 才在 0x23A90 把 `[ESP+0x24]` 設為 1；0x23AA3-0x23AAB 這個旗標等於 1 就跳到不招募的 0x23ABD。這是招募蜜蒂的三個條件之一，與已具名的 `CH16_MITTI_RECRUIT_MIN_HP_MAX`（0x23AB6）、`CH16_MITTI_RECRUIT_MAX_TURN`（0x23A9A）屬於同一段判斷，依 consts_ch16_rule（已審核通過）的提議加成員 `CH16_MITTI_RECRUIT_MAX_DEAD = 4`：陣亡的部下人數不得超過它。

## 型別、長度、邊界與依據

- `CH16_MITTI_RECRUIT_MAX_DEAD`：邊界是「大於 4 才不招募」，正好 4 人陣亡仍可招募（0x23A8E `JLE`）。比較是有號的 `JLE`，計數先以 MOVZX 零擴展；Watcom 9.5a 把沒有負值成員的 enum 常數當成無號，所以 src/ 寫成 `dead_count > (int)CH16_MITTI_RECRUIT_MAX_DEAD`，維持有號比較（src_conventions.md「enum 常數用在有號比較時要轉型」）。`dead_count` 是 uint8 計數（0x23A80 以 byte 遞增），不是列舉值，不加 `/* enum */` 註明。
- Ghidra 中 `ch16_mitti_recruit_rule`（/fd2/field）現在是 2 byte，成員 `CH16_MITTI_RECRUIT_MAX_TURN`（0x12）與 `CH16_MITTI_RECRUIT_MIN_HP_MAX`（0x140）；新成員 4 放得下，沒有任何參數、回傳或欄位註明這個 enum，`ghidra_apply.py` 沿用現有大小加成員即可。
- `(int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table)`：`sizeof` 是無號的 `size_t`，迴圈變數 `i` 是 `int`；原版 0x23657 是有號的 `JL`，所以要加 `(int)` 轉型。值是編譯期常數 11，產生的指令與字面值 `0xb` 相同。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：

- rebuild_info/records/data/consts_ch16_rule.md「交出的事項」的 rest_field_chend1 一項（I:00023a8b:1，0x23A86-0x23A90）：讀過 asm，確認是招募蜜蒂的陣亡部下上限，依該項提議命名為 `CH16_MITTI_RECRUIT_MAX_DEAD`，加進 `enum ch16_mitti_recruit_rule`，比較加 `(int)` 轉型（見「設計」第 3 項）。
- rebuild_info/records/data/object2_000521b3.md「交出的事項」的 rest_field_chend1、rest_field_chend2 一項（章末函式開頭的整段內嵌複製，例如 0x23E84-0x23EB9）：讀過本檔 fd2_chapter_10_end（0x2360B-0x23622 MOVSD／MOVSW／MOVSB）與 fd2_chapter_16_end（0x23A1F-0x23A3B `MOV ECX,0x4`／`MOVSD.REP`）確認原版是區塊複製、src/ 寫成逐 byte 迴圈。這是函式本體的寫法，不改資料定義，也不是本單位的候選紀錄；交給第 36 張（逐函式改寫），見「交出的事項」。

## 重大翻案

無。

## 交出的事項

- **第 36 張（逐函式改寫）**：src/field/chend1.c 各章末函式把場景座標表複製到區域陣列時寫成逐 byte 迴圈，原版是整段區塊複製（fd2_chapter_10_end 0x2360B-0x23622、fd2_chapter_16_end 0x23A1F-0x23A3B 等）；改寫時改成整個陣列的複製（長度 `sizeof(表)`），區域陣列長度與複製迴圈的 `i < 11`、`i < 16` 等字面值一併改用 `sizeof`。
- **第 36 張（逐函式改寫）**：fd2_chapter_16_end 的標頭註解「dead_exceeds_4 := (dead_count > 4)」與區域變數名 `dead_exceeds_4` 可改用常數名 `CH16_MITTI_RECRUIT_MAX_DEAD` 的說法（0x23A8B-0x23A90）。

## 套用

只把字面值換成常數名或同值的 `sizeof` 運算式，FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）；FD2.EXE 改變時還原並回報，不自行改寫。

### 1. src/include/field.h，enum ch16_mitti_recruit_rule

以 HEAD 的文字為準，把

```c
    CH16_MITTI_RECRUIT_MAX_TURN   = 0x12   /* 18: data_fd2_battle_turn_counter must not exceed this */
};
```

換成

```c
    CH16_MITTI_RECRUIT_MAX_TURN   = 0x12,  /* 18: data_fd2_battle_turn_counter must not exceed this */
    CH16_MITTI_RECRUIT_MAX_DEAD   = 4      /* number of dead subordinates among runtime chars 0x42-0x49 must not exceed this */
};
```

`CH16_MITTI_RECRUIT_MIN_HP_MAX` 那一行不動。

### 2. src/field/chend1.c，fd2_chapter_16_end

- `    if (dead_count > 4) {` → `    if (dead_count > (int)CH16_MITTI_RECRUIT_MAX_DEAD) {`
- `(int)` 轉型不能省：原版 0x23A8E 是有號的 `JLE`。同函式其他字面值與標頭註解不動。

### 3. src/field/chend1.c，fd2_chapter_10_end

- `    for (i = 0; i < 0xb; i++) {`（`party = data_fd2_battle_runtime_char_array_ptr + i;` 的上一行；同檔 fd2_chapter_02_end 的 `for (i = 5; i < 0xb; i = i + 1) {` 不是這一行，不動）→ `    for (i = 0; i < (int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table); i++) {`
- 同函式的區域陣列 `[11]`、複製迴圈 `i < 11` 與標頭註解不動。

### 4. 其他

- fd2_chapter_15_end 的 `+ 0xc` 保留字面，不改。
- src/field/chend1.c 經 `fd2.h` 帶入 `field.h`，不需新增 include。
- tests/ 不需修改：本設計只新增名稱，沒有改名。

Ghidra 的 enum 成員 `CH16_MITTI_RECRUIT_MAX_DEAD` 由 `ghidra_apply.py` 依 header 加進 `/fd2/field` 的 `ch16_mitti_recruit_rule`（大小沿用現有的 2 byte）。

### 手動

- 無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_chapter_10_end:iVar1 | 0xb | 1 | (int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table) | 0002360b-00023622, 00023643, 00023648, 00023654, 00023657 | 迴圈上限等於第 10 章章末場景座標表的項數 11，寫成表的大小；有號 JL，加 (int) 轉型 |
| local:fd2_chapter_16_end:var_14 | 0x4 | 1 | CH16_MITTI_RECRUIT_MAX_DEAD | 00023a80, 00023a86, 00023a8b, 00023a8e, 00023a90, 00023aa8 | 第 16 章招募蜜蒂的陣亡部下上限：角色 0x42～0x49 陣亡超過 4 人就不招募；有號 JLE，寫成 (int)CH16_MITTI_RECRUIT_MAX_DEAD |
| ret:fd2_check_party_has_char_id | 0xc | 1 | 0xc | 000239d1, 000239d3, 000239ec, 000239ef, 000239f0, 000239f6 | 第 15 章劇情文字（0x53A79）的頁編號基底，依 param_fd2_display_dialog_scene_1 各章 entry 的頁保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00023654:1 | (int)sizeof(data_fd2_chapter_ch10_end_scene_char_pos_x_table) | 迴圈上限等於第 10 章章末場景座標表的項數 11，寫成表的大小；有號 JL，加 (int) 轉型 |
| I:000239d3:1 | 0xc | 第 15 章劇情文字（0x53A79）的頁編號基底，依 param_fd2_display_dialog_scene_1 各章 entry 的頁保留字面 |
| I:00023a8b:1 | CH16_MITTI_RECRUIT_MAX_DEAD | 第 16 章招募蜜蒂的陣亡部下上限：角色 0x42～0x49 陣亡超過 4 人就不招募；有號 JLE，寫成 (int)CH16_MITTI_RECRUIT_MAX_DEAD |
