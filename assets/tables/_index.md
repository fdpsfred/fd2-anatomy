# assets/tables/

遊戲執行檔中主要資料表的說明，每張表一份文件：位址、大小、欄位意義、索引方式、讀取它的函式。欄名以
`src/include/table.h` 的 struct 為準。另有一份解碼對話用的字模對照表。

角色、單位、道具、法術、職業的名稱與數值列在 [`assets/`](../_index.md) 的各份文件，這裡只連過去。以本資料夾為準的
數值，在下面的檔案清單中標明「含全表」。

## 檔案清單

### 角色與單位

- [`character_base.md`](character_base.md)：角色的種族、職業、加入時的等級、基礎能力、移動力、已學會的法術，以及裝備與攜帶的道具。
- [`character_growth.md`](character_growth.md)：每個形態升級與轉職時的能力成長範圍，以及升級時學哪一組法術。
- [`enemy_data.md`](enemy_data.md)：敵方與友軍單位的種族、職業、移動力，以及每等級的能力與經驗值係數。

### 道具與法術

- [`item_effect.md`](item_effect.md)：道具的攻防加成、附加屬性、使用效果與價格，含道具類型與使用效果的代碼表。
- [`spell_effect.md`](spell_effect.md)：法術的威力、命中率、施放距離、影響範圍、消耗法力與對象，含範圍代碼的說明。
- [`spell_learning.md`](spell_learning.md)：升到哪些等級時學會哪些法術。

### 職業

- [`job_crit.md`](job_crit.md)：各職業的基礎暴擊率。
- [`job_magic_resist.md`](job_magic_resist.md)：各職業承受魔法傷害的比例。
- [`job_allowed_items.md`](job_allowed_items.md)：各職業可以裝備的道具類型，含全表。
- [`movement_cost.md`](movement_cost.md)：各職業走進每一種地形要花的移動力，含全表。
- [`class_promotion.md`](class_promotion.md)：轉職後的職業與移動力加成，含全表。

### 章節

- [`chapter_town_metadata.md`](chapter_town_metadata.md)：各章出戰前城鎮的外觀、神秘商店的隱藏熱鍵（含全表），以及三家商店道具清單的格式。
- [`chapter_no_town_flag.md`](chapter_no_town_flag.md)：各章出戰前有沒有城鎮，含全表。

### 文字

- [`glyph_id_to_character.csv`](glyph_id_to_character.csv)：字模編號與字元的對照，供 `tools/` 的程式解碼 FDTXT.DAT 的文字。
  欄位是 `glyph_id_hex,character`。給人閱讀的版本是 [`glyph_table.md`](../text/glyph_table.md)，字模的格式與對照的由來見
  [`chinese_glyph_encoding.md`](../../resource_info/chinese_glyph_encoding.md)。

## 位址換算成檔案 offset

各文件寫的位址都是 Ghidra 中的位址。要在檔案中找到同一筆資料，先看表在哪個區段，再減去固定的差：

| 檔案 | `.object2`（0x5xxxx） | `.object3`（0x6xxxx） |
|---|---|---|
| `FD2.EXE` | 減 `0x200` | 減 `0xC200` |
| `FD2.LE` | 減 `0x2AB8` | 減 `0xEAB8` |

例如道具表的位址是 0x602AD，在 `FD2.EXE` 的 offset 是 0x540AD，在 `FD2.LE` 是 0x517F5；暴擊率表的位址是 0x5239B，
在兩個檔案中分別是 0x5219B 與 0x4F8E3。

95 初版的 `FD2.EXE` 中，這些表的內容相同，但位置不同。`.object3` 的表一律是 Ghidra 位址加 `0x19014`，例如道具表在 0x792C1。
`.object2` 的三張表沒有共同的差：魔法傷害比例表在 0x76FAA，暴擊率表在 0x774BC，有沒有城鎮的表在 0x773FB。

## 攻略本縮寫

攻略本以兩個字母的縮寫稱呼欄位。道具表與法術表的縮寫寫在 [`item_effect.md`](item_effect.md#欄位) 與
[`spell_effect.md`](spell_effect.md#欄位)，角色與單位的對照如下：

| 縮寫 | `character_base` | `enemy_data` |
|---|---|---|
| RA | `race_id` | `race_id` |
| CL | `job_id` | `job_id` |
| LV | `level` | — |
| HP | `hp` | `hp_per_level` |
| MP | `mp` | `mp_per_level` |
| MV | `move_range` | `move_range` |
| MG | `initial_spell_bitmap` | — |
| IT | `equipped_items`、`carried_items` | — |
| AP | `ap` | `ap_per_level` |
| DP | `dp` | `dp_per_level` |
| DX | `dx` | `dx_per_level` |
| EX | — | `exp_per_level` |
