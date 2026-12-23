# data_fd2_battle_spell_bit_mask_lookup_table
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

- 物件：0x52024 起 8 byte 的唯讀位元遮罩表，值依序是 1、2、4、8、0x10、0x20、0x40、0x80，即第 n 項等於 1<<n。它是 `fd2_grant_spell_to_char` 的區域陣列 `bit_mask` 的初值：函式開頭以 0x1D7B0 `MOV EDI,ESP`、0x1D7B2 `MOV ESI,0x52024`、0x1D7B7／0x1D7B8 兩個 `MOVSD` 把 8 byte 整段複製到框架 −0x1C，之後只有 0x1D7FF `OR BL,[ESP+EDX]` 以 `spell_id % 8` 讀這份副本。依 `rebuild_info/src_conventions.md`「唯讀資料的 const 與擺放」，src/ 寫成 `uint8 bit_mask[8] = { 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80 };`，沒有對應的全域（依據詞彙補充請求第 10 則）。Ghidra 的標籤 `data_fd2_battle_spell_bit_mask_lookup_table` 保留，指的就是這段初值。
- 元素意義相同、以索引存取，保留成陣列，不拆欄位、不另設 struct。元素是位元遮罩值而不是列舉值，不加 `/* enum */` 註解。
- 除數 8（0x1D7E4 寫入框架 −0x10、0x1D7F3 IDIV 讀回）的具名方式：保留字面值 8，不設常數。依據：它與同一函式的除以 8（0x1D7D7～0x1D7DF 的 SAR／SHL／SBB／SAR 3，逐筆歸類為 `plain_value` 的移位數 3，src/ 寫成 `/ 8`）是同一個量──每個位元圖 byte 有 8 個位元；`/ 8` 取 byte 索引、`% 8` 取 byte 內的位元索引，兩者成對才能讀懂。只為 `% 8` 取名而 `/ 8` 留字面反而割裂這對運算；這個 8 屬於「公式中的單位換算係數」，原始碼本來就寫成字面。改寫成 `sizeof(bit_mask)` 也不採用：`sizeof` 是無號的 `size_t`，`(int)spell_id % sizeof(bit_mask)` 會變成無號取模，與 0x1D7F3 的有號 IDIV 不同。

## 型別、長度、邊界與依據

- 長度 8 byte：0x1D7B2 `MOV ESI,0x52024` 後 0x1D7B7、0x1D7B8 兩個 MOVSD 各搬 4 byte，共 8 byte 到框架 −0x1C～−0x15；索引 0x1D7FF 的 EDX 是 0x1D7F3 IDIV 除以 8 的餘數，有號被除數 spell_id 實際是 0x00～0x23 的非負值，餘數落在 0～7，正好覆蓋 8 項。下一個資料項目（`fd2_animate_spell_projectile_paths` 的區域陣列 `hop_rows` 的初值）從 0x5202C 開始，邊界相接、不重疊。
- 元素型別 `uint8`：0x1D7FF 以 byte 運算元 OR 進 BL，0x1D802 以 byte 寫回 `runtime_char` +0x1A `spells_known_bitmap`；沒有符號擴展，值 0x80 也只當位元遮罩用，宣告成無號。
- 唯讀：全程式對 0x52024～0x5202B 的引用只有 0x1D7B2（取位址，有 fixup）與 0x1D7B7／0x1D7B8（MOVSD 讀取），沒有任何寫入；它是區域陣列的初值，由編譯器放在 `_DATA`，區域陣列本身不宣告 `const`。
- 內容：Ghidra `read_memory` 0x52024 讀出 `01 02 04 08 10 20 40 80`，與 src/ 的 `bit_mask` 初值相同。

## 後續事項

- 325：結論是讓表名可被 header 引用、除數保留字面 8。0x1D7B2 取表位址、0x1D7B7／0x1D7B8 整段複製，表名必須能在逐筆歸類紀錄中以反引號引用，所以把 `static` 去掉並在 `src/include/spell.h` 加 `extern const` 宣告；I:0001d7e4:1 的除數 8（0x1D7E4 寫入、0x1D7F3 IDIV）與 0x1D7DF 的除以 8 是同一個每 byte 位元數，保留字面值 8，由本物件認領（理由見「設計」）。依據：0001d7b2, 0001d7b7, 0001d7b8, 0001d7df, 0001d7e4, 0001d7f3, 0001d7ff。全域的部分由詞彙補充請求第 10 則取代。

## 套用

src/：

1. `src/spell/spellsel.c`：`fd2_grant_spell_to_char` 宣告帶初值的區域陣列 `uint8 bit_mask[8] = { 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80 };`，以 `bit_mask[bit_idx]` 讀；全域定義與它前面的區塊註解刪除。
2. `src/include/spell.h`：沒有這個全域的 `extern` 宣告。
3. `fd2_grant_spell_to_char` 的 `% 8` 與 `/ 8` 保持字面。`src/table/anitab.c` 只說明 0x52006-0x52023 是 `fd2_animate_spell_overlay_blink` 的區域陣列的初值；0x52024 起的初值寫在 `fd2_grant_spell_to_char`。

Ghidra：

1. 0x52024 的標籤 `data_fd2_battle_spell_bit_mask_lookup_table` 與型別 `byte[8]` 不變（`byte` 即 1 byte 無號，與 `uint8[8]` 相同）。
2. 0x1D7B7→0x52024 與 0x1D7B8→0x52028 兩筆 READ 引用保留：它們是 Ghidra 依 0x1D7B2 載入 ESI 的常數推出的 MOVSD 讀取引用，0x1D7B7 的 MOVSD 確實從 ESI=0x52024 讀 4 byte、0x1D7B8 從 ESI=0x52028 讀 4 byte，目標正確，只是 MOVSD 沒有位址運算元、所以沒有 fixup。
3. 不建立新型別、不改名、不刪標籤。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |
| 00052024 | data_fd2_battle_spell_bit_mask_lookup_table | 對應 | `fd2_grant_spell_to_char` 的區域陣列 `bit_mask` 的初值 | 0001d7b2, 0001d7b7, 0001d7b8 |
| 00052024 | ref:0001d7b7 | 保留引用 | | 0001d7b2, 0001d7b7 |
| 00052028 | ref:0001d7b8 | 保留引用 | | 0001d7b7, 0001d7b8 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001d7e4:1 | 8 | 取模的除數：每個 spells_known_bitmap byte 的位元數，與 0x1D7DF 的除以 8 成對，保留字面 |
