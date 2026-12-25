# assets/tables/spell_learning.md

判斷者：agent
commit：f8892cb2c

## L3-6 4:fc4d9c5d0975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 `.object3` 的 0x626B3，20 筆 × 12 bytes = 240 bytes | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；ghidra 0x4E4A8-0x4E4B5 fd2_get_spell_learning_entry | 保留 | |
| 表的內容是升到哪些等級時學會哪些法術 | ghidra 0x1E374-0x1E39A fd2_process_xp_and_level_up_for_char | 修改 | 原文開頭沒有說表的用途，補上 |
| 型別是 `spell_learning_entry[20]`，struct 在 table.h，資料在 btltab3.c | ghidra /fd2/table/spell_learning_entry；src src/include/table.h:340-342 spell_learning_entry；src src/table/btltab3.c:759-781 data_fd2_battle_spell_learning_table | 修改 | 補上定義與資料所在的檔案 |
| 前 4 個 byte `05 11 09 01` 可以用來定位 | data FD2.EXE+0x564B3-0x564B6；run 以 Python 在 FD2.EXE 全檔搜尋這 4 個 byte，只有 0x564B3 一處 | 修改 | 原文只說可當定位用；補上在 FD2.EXE 中只出現一次 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x564B3-0x565A2 | 保留 | |

## L8-8 1:60be89093cd5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表結束於 0x627A3，緊接 `data_fd2_graphics_glyph_blit_state`，沒有填充 | ghidra 0x62797-0x627A2 data_fd2_battle_spell_learning_table；ghidra 0x627A3 data_fd2_graphics_glyph_blit_state | 修改 | 原文只寫型別名並介紹它的用途與大小；那與本表無關，只留相鄰的事實，並改寫成全域的名稱 |

## L12-14 3:dd99c11749db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引是成長表的 `spell_learning_idx`，不是角色或職業編號 | ghidra 0x1E4D1-0x1E4E5 fd2_process_xp_and_level_up_for_char；src src/battle/btl_turn.c:1174-1180 fd2_process_xp_and_level_up_for_char | 保留 | |
| 20 筆都有形態使用；第 8 筆由形態 0x1D 與 0x2E 共用，其餘每筆只屬於一個形態 | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；run 以 Python 讀 FD2.EXE 的成長表 68 筆的 +10，0～19 各出現一次，只有 8 出現兩次（0x1D 與 0x2E） | 修改 | 新增；原文沒有說明索引與形態的對應情形 |
| 形態 0x1D 是亞齊梅吉，0x2E 是轉職為大法師的珊 | src src/include/common.h:442；src src/include/common.h:427；ghidra 0x317EB-0x317EE fd2_build_promotion_candidates_with_targets；ghidra 0x6161A data_fd2_battle_class_promotion_data_table；src src/include/common.h:548 | 修改 | 新增；一般轉職的形態編號是原編號加 0x20，轉職表這一筆的職業是 0x0D |

## L18-23 5:227ec96b54cb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每筆是 6 組 2 bytes 的 `spell_learning_pair`，欄位名 `pairs` | ghidra /fd2/table/spell_learning_entry；ghidra /fd2/table/spell_learning_pair；ghidra 0x1E36F fd2_process_xp_and_level_up_for_char；src src/include/table.h:331-342 | 修改 | 原寫型別名 `spell_learn_pair`，這個型別的名稱是 `spell_learning_pair`；struct 的程式碼改成欄位表 |
| +0 `level` 是學會法術的等級，0xFF 是空的 | ghidra 0x1E376-0x1E380 fd2_process_xp_and_level_up_for_char；src src/include/table.h:331-334 | 修改 | 原寫欄位名 `lv`，現在是 `level` |
| +1 `spell_id` 是法術編號 | ghidra 0x1E384-0x1E39A fd2_process_xp_and_level_up_for_char | 保留 | |
| 空的組的 `spell_id` 也是 0xFF | ghidra 0x626B3-0x627A2 data_fd2_battle_spell_learning_table；run 以 Python 逐組列出 FD2.EXE 中的 120 組，`level` 是 0xFF 的每一組 `spell_id` 都是 0xFF | 修改 | 新增 |
| 法術名稱見 `assets/spells.md` | repo assets/spells.md | 改成連結 | 原寫參照 `spell_effect.md`；那份是欄位說明，名稱的正本在 `assets/spells.md` |

## L25-34 9:9b95ed1d29c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 筆的內容是 `05 11 09 01 0F 1A 15 02 1A 1B FF FF` | ghidra 0x626B3-0x626BE data_fd2_battle_spell_learning_table | 保留 | |
| 第 0 筆屬於轉職前的悠妮，形態 0x09 | ghidra 0x6210E data_fd2_battle_character_growth_table；src src/include/common.h:422 | 修改 | 新增；原文沒有寫這一筆是誰的 |
| 六組的等級、法術編號與名稱 | compare 第0筆 | 修改 | 等級與編號不變，補上法術名稱 |

## L38-45 6:eea698104b25

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只經由 `fd2_get_spell_learning_entry` 取得表的位址，傳入索引、回傳那一筆的指標，不檢查範圍 | ghidra 0x4E4A2-0x4E4B8 fd2_get_spell_learning_entry；run Ghidra 對 0x626B3 的交叉參考只有 0x4E4AF 一處 | 修改 | 新增；原文沒有寫取值函式 |
| 唯一的呼叫者是 `fd2_process_xp_and_level_up_for_char` | ghidra 0x1E4E5 fd2_process_xp_and_level_up_for_char；run Ghidra 對 0x4E4A2 的交叉參考只有 0x1E4E5 一處 | 修改 | 原文只寫「遊戲」，補上是哪個函式 |
| 每升一級檢查全部 6 組，學會等級正好等於新等級的每一個法術，並顯示習得訊息 | ghidra 0x1E440, 0x1E36E-0x1E3DC, 0x1E4D1-0x1E4F1 fd2_process_xp_and_level_up_for_char；src src/battle/btl_turn.c:1174-1196 fd2_process_xp_and_level_up_for_char | 修改 | 原寫「角色升到 `lv` 時」學會；補上每組都檢查、要正好相等 |
| 0xFF 沒有特別判斷，角色不會升到 255 級 | ghidra 0x1E374-0x1E380, 0x1E2E0-0x1E2F2 fd2_process_xp_and_level_up_for_char；src src/include/common.h:744-746 | 修改 | 新增；等級上限是 40，蓋亞與渥德是 99 |
| 加入時等級已經超過的法術不會補學 | ghidra 0x1E37A-0x1E380 fd2_process_xp_and_level_up_for_char；run Ghidra 對 0x4E4A2 的交叉參考只有升級處理的 0x1E4E5 一處，加入隊伍的函式不讀這張表 | 修改 | 新增 |
| `fd2_grant_spell_to_char` 把 `spells_known_bitmap` 中對應的位元設為 1，重複學沒有變化 | ghidra 0x1D7D3-0x1D802 fd2_grant_spell_to_char；src src/spell/spellsel.c:82-99 fd2_grant_spell_to_char；src src/include/common.h:676 | 修改 | 原寫「加進 `spells_known_bitmap`」，補上處理的函式與重複學習的結果 |

## L49-49 1:f597ce40b546

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各形態升級習得的法術見 `assets/characters.md` | repo assets/characters.md | 改成連結 | 原寫「逐職業習得路線」；學習內容依形態決定，不是依職業，例如三名聖者各不相同 |

## 比對 第0筆

```toml
kind = "table"
basis = "表的第 0 筆是 struct spell_learning_entry，6 組（等級、法術編號）依序各佔一列；等級 0xFF 是空的（0x1E36F-0x1E39A）。法術名稱是 FDTXT 第 0 筆第 0x1B9 頁起（0x1E389）。"
heading = "欄位"
table = 2
indexes = 'range(6)'

[columns]
"組" = 'i'
"等級" = '(lambda p: "空" if p.level == 0xFF else p.level)(table("data_fd2_battle_spell_learning_table")[0].pairs[i])'
"法術編號" = '(lambda p: "—" if p.level == 0xFF else f"0x{p.spell_id:02X}")(table("data_fd2_battle_spell_learning_table")[0].pairs[i])'
"法術" = '(lambda p: "—" if p.level == 0xFF else text(0x1B9 + p.spell_id))(table("data_fd2_battle_spell_learning_table")[0].pairs[i])'
```
