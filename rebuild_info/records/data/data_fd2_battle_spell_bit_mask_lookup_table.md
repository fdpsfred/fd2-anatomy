# data_fd2_battle_spell_bit_mask_lookup_table
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

- 物件：0x52024 起 8 byte 的唯讀位元遮罩表，值依序是 1、2、4、8、0x10、0x20、0x40、0x80，即第 n 項等於 1<<n。宣告成 `const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8]`，名稱維持現名（Ghidra 與 src/ 已同名，`data_fd2_battle_` 前綴符合戰鬥核心表的規則：唯一讀者 `fd2_grant_spell_to_char` 是戰鬥中升級授予法術的路徑）。
- 元素意義相同、以索引存取，保留成陣列，不拆欄位、不另設 struct。元素是位元遮罩值而不是列舉值，不加 `/* enum */` 註解。
- 現在 src/ 把它定義成 `src/spell/spellsel.c` 的 `static const`，不在任何 header 中，逐筆歸類紀錄的反引號引用（M:0001d7b7:R 等）因此無法通過「識別字存在於 header」的檢查。設計：去掉 `static`、在 `src/include/spell.h` 的 globals 段加 `extern const` 宣告。歸屬 spell 子系統：唯一讀寫它的程式 `fd2_grant_spell_to_char` 在 `src/spell/spellsel.c`，它設定的是 `runtime_char` 的已學法術位元圖。定義的位置不動（仍在 spellsel.c），以免改變已初始化資料的排列。
- 除數 8（0x1D7E4 寫入框架 −0x10、0x1D7F3 IDIV 讀回）的具名方式：保留字面值 8，不設常數。依據：它與同一函式的除以 8（0x1D7D7～0x1D7DF 的 SAR／SHL／SBB／SAR 3，逐筆歸類為 `plain_value` 的移位數 3，src/ 寫成 `/ 8`）是同一個量──每個位元圖 byte 有 8 個位元；`/ 8` 取 byte 索引、`% 8` 取 byte 內的位元索引，兩者成對才能讀懂。只為 `% 8` 取名而 `/ 8` 留字面反而割裂這對運算；這個 8 屬於「公式中的單位換算係數」，原始碼本來就寫成字面。改寫成 `sizeof(data_fd2_battle_spell_bit_mask_lookup_table)` 也不採用：`sizeof` 是無號的 `size_t`，`(int)spell_id % sizeof(...)` 會變成無號取模，與 0x1D7F3 的有號 IDIV 不同。
- `fd2_grant_spell_to_char` 先把整張表以兩個 MOVSD 複製到框架 −0x1C 的區域陣列，再以 `spell_id % 8` 索引副本（0x1D7FF `OR BL,[ESP+EDX]`）。src/ 現有的逐項複製寫法與區域陣列 `bit_mask_table[8]` 不在本設計範圍內，不改。

## 型別、長度、邊界與依據

- 長度 8 byte：0x1D7B2 `MOV ESI,0x52024` 後 0x1D7B7、0x1D7B8 兩個 MOVSD 各搬 4 byte，共 8 byte 到框架 −0x1C～−0x15；索引 0x1D7FF 的 EDX 是 0x1D7F3 IDIV 除以 8 的餘數，有號被除數 spell_id 實際是 0x00～0x23 的非負值，餘數落在 0～7，正好覆蓋 8 項。下一個資料項目 `data_fd2_animation_spell_projectile_y_offset_table` 從 0x5202C 開始，邊界相接、不重疊。
- 元素型別 `uint8`：0x1D7FF 以 byte 運算元 OR 進 BL，0x1D802 以 byte 寫回 `runtime_char` +0x1A `spells_known_bitmap`；沒有符號擴展，值 0x80 也只當位元遮罩用，宣告成無號。
- 唯讀：全程式對 0x52024～0x5202B 的引用只有 0x1D7B2（取位址，有 fixup）與 0x1D7B7／0x1D7B8（MOVSD 讀取），沒有任何寫入，宣告成 `const`。
- 內容：Ghidra `read_memory` 0x52024 讀出 `01 02 04 08 10 20 40 80`，與 src/ 的初值相同。

## 後續事項

- 325：結論是讓表名可被 header 引用、除數保留字面 8。0x1D7B2 取表位址、0x1D7B7／0x1D7B8 整段複製，表名必須能在逐筆歸類紀錄中以反引號引用，所以把 `static` 去掉並在 `src/include/spell.h` 加 `extern const` 宣告；I:0001d7e4:1 的除數 8（0x1D7E4 寫入、0x1D7F3 IDIV）與 0x1D7DF 的除以 8 是同一個每 byte 位元數，保留字面值 8，由本物件認領（理由見「設計」）。依據：0001d7b2, 0001d7b7, 0001d7b8, 0001d7df, 0001d7e4, 0001d7f3, 0001d7ff

## 套用

src/：

1. `src/spell/spellsel.c`：把定義 `static const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8] = {` 改成 `const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8] = {`（只去掉 `static`，初值與位置不變）。定義前的註解改成：
   ```
   /* Single-bit mask per bit index: data_fd2_battle_spell_bit_mask_lookup_table
    * @ 0x52024, eight bytes {1,2,4,8,0x10,0x20,0x40,0x80} = 1 << n. Only
    * fd2_grant_spell_to_char reads it (it copies the table to a local before the
    * indexed read, mirroring the machine code's MOVSD-to-stack). The index is
    * spell_id % 8: the bit position inside one byte of spells_known_bitmap. */
   ```
2. `src/include/spell.h`：在 `/* ---- globals ---- */` 段、`extern const uint32 data_fd2_battle_summon_spell_sfx_bank_index_table;` 那一行之後、空行與 `data_fd2_battle_spell_handler_table` 之前，加一行：
   ```
   extern const uint8 data_fd2_battle_spell_bit_mask_lookup_table[8];     /* 0x52024  = {1,2,4,...,0x80}: 1 << bit index, read by fd2_grant_spell_to_char */
   ```
3. `fd2_grant_spell_to_char` 的 `% 8` 與 `/ 8` 保持字面，不改。`src/table/anitab.c` 第 244～245 行的註解只是提到這張表，不改。tests/ 的原始碼沒有引用這個名稱（`grep -rn` 只命中建置產物 `tests/OUT/obj/SPELLSEL.OBJ`），不改。
4. 這項修改在 header 新增一個識別字，依 `rebuild_info/equivalence/rules.md`「相鄰性不變式」可能使未初始化全域換位；FD2.EXE 預期只有這類差異（`static` 改外部連結不改變已初始化資料的定義順序），以 `tools/data_design/apply.py gate` 判定 identical 或 eqcheck PASS。

Ghidra：

1. 0x52024 的標籤 `data_fd2_battle_spell_bit_mask_lookup_table` 與型別 `byte[8]` 不變（`byte` 即 1 byte 無號，與 `uint8[8]` 相同）。
2. 0x1D7B7→0x52024 與 0x1D7B8→0x52028 兩筆 READ 引用保留：它們是 Ghidra 依 0x1D7B2 載入 ESI 的常數推出的 MOVSD 讀取引用，0x1D7B7 的 MOVSD 確實從 ESI=0x52024 讀 4 byte、0x1D7B8 從 ESI=0x52028 讀 4 byte，目標正確，只是 MOVSD 沒有位址運算元、所以沒有 fixup。
3. 不建立新型別、不改名、不刪標籤。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00052024 | data_fd2_battle_spell_bit_mask_lookup_table | 同名 | data_fd2_battle_spell_bit_mask_lookup_table | 0001d7b2, 0001d7b7, 0001d7b8 |
| 00052024 | ref:0001d7b7 | 保留引用 | | 0001d7b2, 0001d7b7 |
| 00052028 | ref:0001d7b8 | 保留引用 | | 0001d7b7, 0001d7b8 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001d7e4:1 | 8 | 取模的除數：每個 spells_known_bitmap byte 的位元數，與 0x1D7DF 的除以 8 成對，保留字面 |
