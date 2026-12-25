# data_fd2_battle_spell_learning_table

`.object3 @ 0x626B3`，20 筆 × 12 bytes = 240 bytes，記錄角色升到哪些等級時學會哪些法術。Ghidra 型別
`spell_learning_entry[20]`，struct 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。
第一筆的前 4 個 byte `05 11 09 01` 在 `FD2.EXE` 中只出現一次，可以用來定位這張表。與檔案 offset
的換算見 [`_index.md`](_index.md)。

表結束於 0x627A3，緊接著是另一個全域 `data_fd2_graphics_glyph_blit_state`，中間沒有填充。

## 索引

索引是成長表的 `character_growth.spell_learning_idx`，不是角色編號或職業編號，見
[`character_growth.md`](character_growth.md)。20 筆都有形態使用；第 8 筆由亞齊梅吉（形態 0x1D）與轉職為大法師的珊
（形態 0x2E）共用，其餘每筆只屬於一個形態。

## 欄位

每筆是 6 組 2 bytes 的 `spell_learning_pair`（`pairs[6]`）：

| offset | size | 欄位 | 內容 |
|---|---|---|---|
| +0 | 1 | `level` | 學會法術的等級；0xFF 表示這一組是空的 |
| +1 | 1 | `spell_id` | 法術編號，名稱見 [`assets/spells.md`](../spells.md)；空的組也填 0xFF |

以第 0 筆（悠妮轉職前，形態 0x09）為例，內容是 `05 11 09 01 0F 1A 15 02 1A 1B FF FF`：

| 組 | 等級 | 法術編號 | 法術 |
|---|---|---|---|
| 0 | 5 | 0x11 | 魔刃術 |
| 1 | 9 | 0x01 | 烈炎術 |
| 2 | 15 | 0x1A | 毒擊術 |
| 3 | 21 | 0x02 | 炎龍術 |
| 4 | 26 | 0x1B | 麻庳術 |
| 5 | 空 | — | — |

## 讀取端

程式只經由 `fd2_get_spell_learning_entry @ 0x4E4A2` 取得這張表的位址：傳入索引，回傳那一筆的指標，不檢查範圍。
唯一的呼叫者是升級處理 `fd2_process_xp_and_level_up_for_char @ 0x1E292`。

每升一級，它就把 6 組全部檢查一遍，學會 `level` 正好等於新等級的每一個法術，並顯示習得訊息。0xFF 沒有特別判斷，
只是角色不會升到 255 級，所以永遠不會符合。因為只比對剛升到的等級，加入時等級已經超過的法術不會補學。

學會法術由 `fd2_grant_spell_to_char @ 0x1D79C` 處理，它把 `runtime_char.spells_known_bitmap` 中對應的位元設為 1；
已經會的法術再學一次沒有變化。

## 數值

各形態升級習得的法術見 [`assets/characters.md`](../characters.md) 的「升級習得的法術」。
