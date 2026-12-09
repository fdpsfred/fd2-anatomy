# params_field_chtrans
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的候選都是傳給 `fd2_setup_chars_and_camera_for_intro`（0x233C6）的參數常數，以及該函式內與面向值個數比較的 4。callee 的 asm（0x233D0-0x233D3 推入 4 個暫存器後，`[ESP+0x14]` 是第 1 個參數）：

- 第 3 個參數（`[ESP+0x1C]`）：0x23412 `CMP dword ptr [ESP+0x1C],0x4`、0x23417 `JNC 0x23422`。無號小於 4 時 0x23419 取它的低 byte、0x2341D `MOV byte ptr [EAX+0x3],BL` 寫進每個擺放角色的 `runtime_char.facing`；否則 0x23422-0x23426 把它當成每角色面向 byte 陣列的位址取第 idx 個 byte。
- 第 6 個參數（`[ESP+0x28]`）：0x2342B `CMP dword ptr [ESP+0x28],0x0`、0x23430 `JZ 0x2345B`。等於 0 時整段略過額外角色；不等於 0 時 0x23432-0x23445 以它乘 0x50 加 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）定址。
- 第 9 個參數（`[ESP+0x34]`）：0x23454 取低 byte、0x23458 `MOV byte ptr [EAX+0x3],DL` 寫進額外角色的 `runtime_char.facing`。

決定：

1. **面向值寫成 `enum facing` 的成員**。第 3 個參數（小於 4 時）與第 9 個參數都原樣成為 `runtime_char.facing`，`enum facing`（`FACING_DOWN` 0、`FACING_LEFT` 1、`FACING_UP` 2、`FACING_RIGHT` 3、`FACING_COUNT` 4）已由已審核通過並 commit 的 runtime_char 紀錄定義在 `src/include/common.h`，沿用，不另訂。runtime_char 紀錄的「## 交出的事項」已逐筆指定本單位每筆面向候選的寫法，本紀錄逐筆讀過呼叫點的 asm 後照它寫：值 0 寫 `FACING_DOWN`、1 寫 `FACING_LEFT`、2 寫 `FACING_UP`。
2. **0x23412 的 4 寫 `FACING_COUNT`**：它是面向值的個數，同時是「面向值」與「面向表位址」的分界（照 runtime_char 紀錄的指定）。
3. **第 6 個參數的 0 寫成新常數 `INTRO_NO_EXTRA_CHAR`**。0x2342B-0x23430 只把 0 當成「沒有額外角色」：傳 0 時 callee 不碰第 7～9 個參數，也不定址角色槽 0，所以這個 0 是哨兵，不是「戰場陣列第 0 個角色槽」。戰場角色槽索引一般保留字面（runtime_char 紀錄的做法），但這個值的意義是「不擺」，與角色槽 0 不同，寫成字面 0 會讓 `0, 0, 0, 0` 一串參數讀起來像是把角色 0 擺到 (0,0)。新常數放在 `src/include/field.h`，以單一成員的 `enum intro_extra_char` 定義（同檔 `enum chapter_end_flash` 也是單一成員的先例）。參數本身仍是角色槽索引，所以原型的 `extra_char_idx` 不註明 `/* enum intro_extra_char */`。callee 0x2342B 的比較也改用這個名稱。
4. **同一位置、不在候選中的同義值一併改寫**，讓同一個參數位置在所有呼叫點寫法一致：
   - 第 9 個參數在沒有額外角色的呼叫中也是 0：fd2_chapter_14_end 的 0x23927、fd2_chapter_26_end 的 0x24EF6、fd2_chapter_27_end 的 0x25129（第 1 階段歸為 plain_value，不是任何單位的候選）。它們與本單位的 I:00025799:0（fd2_chapter_30_end，同樣沒有額外角色，runtime_char 紀錄指定寫 `FACING_DOWN`）是同一種值：callee 不讀，但位置是面向參數。四筆一律寫 `FACING_DOWN`，三筆 plain_value 寫在「## 個別決定」。
   - 以暫存器推入、沒有立即數紀錄的同義值，只在「## 套用」改 src/ 寫法：fd2_chapter_03_end 第 6、9 個參數（0x23168-0x2316B 的 `PUSH EAX`，此路徑 EAX 為 0，見 classify 的 I:00023166:0），寫 `INTRO_NO_EXTRA_CHAR`、`FACING_DOWN`；fd2_chapter_17_end 第 3 個參數（0x23BF9 `PUSH EAX`，與 0x23BF8 推入的第 4 個參數同一個 EAX，src/ 寫 0），寫 `FACING_DOWN`。
5. **原型不在參數上註明 enum**：第 9 個參數 `extra_facing` 維持 `int extra_facing`、不加 `/* enum facing */`。`enum facing` 在 Ghidra（/fd2/common/facing）是 1 byte，大小由 `runtime_char.facing`（+0x03，`uint8`，callee 0x23458 `MOV byte ptr [EAX+0x3],DL` 以 byte 寫入）決定；這個參數卻是 dword：呼叫端以 4 byte 的 `PUSH imm`（例如 0x2333E `PUSH 0x2`）推入，Ghidra 現有 storage 是 `Stack[0x24]:4`、型別 `int`，callee 0x23454 `MOV DL,byte ptr [ESP+0x34]` 只取低 byte。註明 enum 會要 ghidra_apply.py 把 1 byte 的 enum 套到 4 byte 的參數上（腳本不做、套用受阻）；另建 4 byte 的面向型別則讓同一個 enum 有兩套。所以比照 params_battle_btl_aisc 對 4 byte 隊伍參數 `uint32 team` 的做法：src/ 寫 `int extra_facing`，值的意義由呼叫端的 `FACING_*` 常數表達；Ghidra 的參數型別保持 `int` 不動。第 3 個參數 `sprite_facing_fixed_or_array` 兼作面向值與陣列位址，同樣不註明 enum。

推論（沒有 asm 證據）：沒有額外角色的呼叫中第 7～9 個參數寫 0 只是原作者填的佔位值，與面向「向下」無關；本紀錄仍以參數位置的意義寫成 `FACING_DOWN`，與 runtime_char 紀錄對 I:00025799:0 的指定一致。

## 型別、長度、邊界與依據

- 參數寬度：每個參數都是 4 byte 的 `PUSH imm`／`PUSH reg`，callee 以 dword 比較（0x23412、0x2342B）或只取低 byte（0x23419、0x23454）。src/ 的參數型別不變：第 3 個 `uint32`（0x23417 `JNC` 是無號比較；與 `FACING_COUNT` 比較的另一邊是 `uint32`，所以是無號比較）、第 6 個 `uint32`（相等比較，號性不影響）、第 9 個 `int`（只取低 byte；不註明 `/* enum facing */`，因為 Ghidra 的 `facing` 是 1 byte 而參數是 4 byte，見「## 設計」第 5 點）。
- 值域：面向值 0～3；本單位出現的是 0、1、2。`INTRO_NO_EXTRA_CHAR` 是 0。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。
- FD2.EXE 不變：只是把整數常數換成同值的 enum 常數，比較的號性不變。

## 後續事項

followups.tsv 沒有任何一則。

已 commit 的設計紀錄中交給本單位的事項：

- rebuild_info/records/data/runtime_char.md「## 交出的事項」的「`enum facing` 的值在其他單位的使用處」，指名 params_field_chtrans 的三組：
  1. 第 9 個參數的 11 筆（0x23231、0x2333E、0x234E6、0x23810、0x23A46、0x23BEE、0x23D1E、0x24141、0x244F7、0x24799、0x25799）：逐筆以 get_assembly_context 核對，每筆 `PUSH imm` 之後到 `CALL 0x233C6` 之間正好還有 8 個 PUSH，所以都是第 9 個參數；值與指定的寫法相符，照寫。0x25799 這次呼叫的第 6 個參數是 0x2579F 推入的 0，callee 0x2342B-0x23430 略過額外角色，核對成立。
  2. 第 3 個參數的 3 筆（0x234F2、0x23A52、0x25135）：每筆之後到 CALL 之間正好還有 2 個 PUSH（兩個 `LEA`／`PUSH EAX`），是第 3 個參數；值 2、0、2 照寫 `FACING_UP`、`FACING_DOWN`、`FACING_UP`。
  3. I:00023412:1 寫 `FACING_COUNT`：0x23412 `CMP dword ptr [ESP+0x1C],0x4`／0x23417 `JNC`，核對成立，照寫。
- 其他已 commit 紀錄的「## 交出的事項」中沒有指名本單位、本單位候選 key 或位址 0x233C6-0x234B6 的項目（object2_0005202c 與 object2_000521b3 引用 0x23412-0x23429 的段落在它們的「設計」與「後續事項」，與本單位的寫法相容）。

## 重大翻案

無

## 交出的事項

無

## 套用

FD2.EXE 不變。全部改動都是把字面值換成同值的 enum 常數。

1. `src/include/field.h`：在 HEAD 中已有的這一行之前

   ```
   /* ---- globals ---- */
   ```

   插入以下一段（前後各留一個空行）：

   ```c
   /* fd2_setup_chars_and_camera_for_intro extra_char_idx value that places no
    * extra char; char slot 0 therefore can never be the extra char. */
   enum intro_extra_char {
       INTRO_NO_EXTRA_CHAR = 0
   };
   ```

2. `src/include/field.h` 的 `fd2_setup_chars_and_camera_for_intro` 原型不改（`int extra_facing` 保持原樣，不加 enum 註明）。
3. `src/field/chtrans.c` 的 `fd2_setup_chars_and_camera_for_intro`：
   - 函式定義的參數行不改（`int extra_facing` 保持原樣）。
   - `if (sprite_facing_fixed_or_array < 4) {` 換成 `if (sprite_facing_fixed_or_array < FACING_COUNT) {`。
   - `if (extra_char_idx != 0) {` 換成 `if (extra_char_idx != INTRO_NO_EXTRA_CHAR) {`。
   - 標頭註解：` *       value < 4  -> use that value as a fixed facing for every char` 換成 ` *       value < FACING_COUNT  -> use that value as a fixed facing for every char`；` *       value >= 4 -> treat as base of a per-char facing byte table` 換成 ` *       value >= FACING_COUNT -> treat as base of a per-char facing byte table`；` *   extra_char_idx = one additional runtime_char index, or 0 to skip` 換成 ` *   extra_char_idx = one additional runtime_char index, or INTRO_NO_EXTRA_CHAR to skip`。
4. `src/field/chend1.c`（每個舊字串在檔中都只出現一次）：
   - fd2_chapter_03_end：`(uint32)recruit_block_c, 0, 6, 0, 0, 0, 0, 2, char6_dead);` 換成 `(uint32)recruit_block_c, 0, 6, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 2, char6_dead);`
   - fd2_chapter_05_end：`(uint32)recruit_block_c, 0, 6, 0x29, 0xc, 8, 0, 6, 4);` 換成 `(uint32)recruit_block_c, 0, 6, 0x29, 0xc, 8, FACING_DOWN, 6, 4);`
   - fd2_chapter_07_end：`(uint32)recruit_block_c, 0, 8, 0x2b, 0xc, 7, 2, 6, 2);` 換成 `(uint32)recruit_block_c, 0, 8, 0x2b, 0xc, 7, FACING_UP, 6, 2);`
   - fd2_chapter_08_end：`(uint32)scene_block_x, (uint32)scene_block_y, 2, 0, 9, 0x1c, 0xe, 0x10,` 換成 `(uint32)scene_block_x, (uint32)scene_block_y, FACING_UP, 0, 9, 0x1c, 0xe, 0x10,`；下一行 `        0, 8, 0xe);` 換成 `        FACING_DOWN, 8, 0xe);`
   - fd2_chapter_12_end：`0, 0xd, 0xe, 0xa, 2, 0, 4, 0);` 換成 `0, 0xd, 0xe, 0xa, 2, FACING_DOWN, 4, 0);`
   - fd2_chapter_14_end：`0, 0xf, 0, 0, 0, 0, 0xc, 10);` 換成 `0, 0xf, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 0xc, 10);`
   - fd2_chapter_17_end：`(uint32)scene_block_x, (uint32)scene_block_y, 0, 0, 0xf, 0x34, 0x17,` 換成 `(uint32)scene_block_x, (uint32)scene_block_y, FACING_DOWN, 0, 0xf, 0x34, 0x17,`；下一行 `            0x17, 2, 0x11, 0x11);` 換成 `            0x17, FACING_UP, 0x11, 0x11);`
   - fd2_chapter_18_end：`0, 0x10, 0x11, 0x19, 8, 1, 0x12, 4);` 換成 `0, 0x10, 0x11, 0x19, 8, FACING_LEFT, 0x12, 4);`
   - fd2_chapter_16_end：`(uint32)scene_block_x, (uint32)scene_block_y, 0, 0, 0xf, 0x41, 0x1c, 0x1e,` 換成 `(uint32)scene_block_x, (uint32)scene_block_y, FACING_DOWN, 0, 0xf, 0x41, 0x1c, 0x1e,`；下一行 `        2, 0x16, 0x19);` 換成 `        FACING_UP, 0x16, 0x19);`
5. `src/field/chend2.c`（每個舊字串在檔中都只出現一次）：
   - fd2_chapter_21_end：`0x17, 0xE, 1, 0xE, 10);` 換成 `0x17, 0xE, FACING_LEFT, 0xE, 10);`
   - fd2_chapter_22_end：`0x19, 2, 0x10, 0x12);` 換成 `0x19, FACING_UP, 0x10, 0x12);`
   - fd2_chapter_23_end：`0x15, 2, 0xE, 0xE);` 換成 `0x15, FACING_UP, 0xE, 0xE);`
   - fd2_chapter_26_end：`(uint32)facing, 0, 0xF, 0, 0, 0, 0,` 換成 `(uint32)facing, 0, 0xF, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN,`
   - fd2_chapter_27_end：`(uint32)pos_x, (uint32)pos_y, 2, 0,` 換成 `(uint32)pos_x, (uint32)pos_y, FACING_UP, 0,`；`0xF, 0, 0, 0, 0, 9, 8);` 換成 `0xF, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN, 9, 8);`
   - fd2_chapter_30_end：`(uint32)facing, 0, 0x13, 0, 0, 0, 0,` 換成 `(uint32)facing, 0, 0x13, INTRO_NO_EXTRA_CHAR, 0, 0, FACING_DOWN,`
6. tests/ 不改：tests/testglob.c 的 `fd2_setup_chars_and_camera_for_intro` 假函式只記錄參數，與 header 的原型只差參數名稱與註解。

Ghidra 的 `enum intro_extra_char`（/fd2/field）由 ghidra_apply.py 依 header 建立。`fd2_setup_chars_and_camera_for_intro` 的原型不變，所以腳本不改它的簽章；第 9 個參數在 Ghidra 維持 `int`（Stack[0x24]:4），不套 1 byte 的 /fd2/common/facing。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_setup_chars_and_camera_for_intro#8 | 0x2 | 5 | FACING_UP | 0002333e, 00023a46, 00023bee, 000244f7, 00024799, 00023454-00023458 | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x0 | 4 | INTRO_NO_EXTRA_CHAR | 0002392d, 00024efc, 0002512f, 0002579f, 0002342b-00023430 | 額外角色索引的「不擺額外角色」哨兵 0，callee 0x2342B-0x23430 等於 0 就略過，不是角色槽 0 |
| param:fd2_setup_chars_and_camera_for_intro#8 | 0x0 | 4 | FACING_DOWN | 00023231, 000234e6, 00023810, 00025799, 00023454-00023458 | 額外角色的面向值 0（向下）；0x25799 的呼叫沒有額外角色、callee 不讀，仍依參數位置寫面向值 |
| param:fd2_setup_chars_and_camera_for_intro#2 | 0x2 | 2 | FACING_UP | 000234f2, 00025135, 00023412-0002341d | 全部擺放角色共用的面向值 2（向上），callee 無號小於 FACING_COUNT 時寫進 runtime_char.facing |
| param:fd2_setup_chars_and_camera_for_intro#8 | 0x1 | 2 | FACING_LEFT | 00023d1e, 00024141, 00023454-00023458 | 額外角色的面向值 1（向左） |
| param:fd2_setup_chars_and_camera_for_intro#2 | 0x0 | 1 | FACING_DOWN | 00023a52, 00023412-0002341d | 全部擺放角色共用的面向值 0（向下） |
| param:fd2_setup_chars_and_camera_for_intro#2 | 0x4 | 1 | FACING_COUNT | 00023412, 00023417, 00023419, 00023422 | 面向值的個數 4：第 3 個參數無號小於它是面向值，否則是每角色面向表的位址 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00023927:0 | FACING_DOWN | fd2_chapter_14_end 第 9 個參數（0x23927 PUSH 0x0，之後 8 個 PUSH 到 CALL 0x23942）；本次沒有額外角色（0x2392D 推入 0），與 I:00025799:0 同義，依參數位置寫面向值 |
| I:00024ef6:0 | FACING_DOWN | fd2_chapter_26_end 第 9 個參數（0x24EF6 PUSH 0x0，CALL 0x24F11）；本次沒有額外角色（0x24EFC 推入 0），與 I:00025799:0 同義 |
| I:00025129:0 | FACING_DOWN | fd2_chapter_27_end 第 9 個參數（0x25129 PUSH 0x0，CALL 0x25141）；本次沒有額外角色（0x2512F 推入 0），與 I:00025799:0 同義 |
| I:0002342b:1 | INTRO_NO_EXTRA_CHAR | fd2_setup_chars_and_camera_for_intro 0x2342B CMP dword ptr [ESP+0x28],0x0／0x23430 JZ：與「不擺額外角色」哨兵比較 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00023231:0 | FACING_DOWN | 額外角色的面向值 0（向下）；0x25799 的呼叫沒有額外角色、callee 不讀，仍依參數位置寫面向值 |
| I:0002333e:0 | FACING_UP | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| I:00023412:1 | FACING_COUNT | 面向值的個數 4：第 3 個參數無號小於它是面向值，否則是每角色面向表的位址 |
| I:0002342b:1 | INTRO_NO_EXTRA_CHAR | fd2_setup_chars_and_camera_for_intro 0x2342B CMP dword ptr [ESP+0x28],0x0／0x23430 JZ：與「不擺額外角色」哨兵比較 |
| I:000234e6:0 | FACING_DOWN | 額外角色的面向值 0（向下）；0x25799 的呼叫沒有額外角色、callee 不讀，仍依參數位置寫面向值 |
| I:000234f2:0 | FACING_UP | 全部擺放角色共用的面向值 2（向上），callee 無號小於 FACING_COUNT 時寫進 runtime_char.facing |
| I:00023810:0 | FACING_DOWN | 額外角色的面向值 0（向下）；0x25799 的呼叫沒有額外角色、callee 不讀，仍依參數位置寫面向值 |
| I:00023927:0 | FACING_DOWN | fd2_chapter_14_end 第 9 個參數（0x23927 PUSH 0x0，之後 8 個 PUSH 到 CALL 0x23942）；本次沒有額外角色（0x2392D 推入 0），與 I:00025799:0 同義，依參數位置寫面向值 |
| I:0002392d:0 | INTRO_NO_EXTRA_CHAR | 額外角色索引的「不擺額外角色」哨兵 0，callee 0x2342B-0x23430 等於 0 就略過，不是角色槽 0 |
| I:00023a46:0 | FACING_UP | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| I:00023a52:0 | FACING_DOWN | 全部擺放角色共用的面向值 0（向下） |
| I:00023bee:0 | FACING_UP | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| I:00023d1e:0 | FACING_LEFT | 額外角色的面向值 1（向左） |
| I:00024141:0 | FACING_LEFT | 額外角色的面向值 1（向左） |
| I:000244f7:0 | FACING_UP | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| I:00024799:0 | FACING_UP | 額外角色的面向值 2（向上），callee 0x23454-0x23458 寫進 runtime_char.facing；沿用 runtime_char 紀錄的 enum facing |
| I:00024ef6:0 | FACING_DOWN | fd2_chapter_26_end 第 9 個參數（0x24EF6 PUSH 0x0，CALL 0x24F11）；本次沒有額外角色（0x24EFC 推入 0），與 I:00025799:0 同義 |
| I:00024efc:0 | INTRO_NO_EXTRA_CHAR | 額外角色索引的「不擺額外角色」哨兵 0，callee 0x2342B-0x23430 等於 0 就略過，不是角色槽 0 |
| I:00025129:0 | FACING_DOWN | fd2_chapter_27_end 第 9 個參數（0x25129 PUSH 0x0，CALL 0x25141）；本次沒有額外角色（0x2512F 推入 0），與 I:00025799:0 同義 |
| I:0002512f:0 | INTRO_NO_EXTRA_CHAR | 額外角色索引的「不擺額外角色」哨兵 0，callee 0x2342B-0x23430 等於 0 就略過，不是角色槽 0 |
| I:00025135:0 | FACING_UP | 全部擺放角色共用的面向值 2（向上），callee 無號小於 FACING_COUNT 時寫進 runtime_char.facing |
| I:00025799:0 | FACING_DOWN | 額外角色的面向值 0（向下）；0x25799 的呼叫沒有額外角色、callee 不讀，仍依參數位置寫面向值 |
| I:0002579f:0 | INTRO_NO_EXTRA_CHAR | 額外角色索引的「不擺額外角色」哨兵 0，callee 0x2342B-0x23430 等於 0 就略過，不是角色槽 0 |
