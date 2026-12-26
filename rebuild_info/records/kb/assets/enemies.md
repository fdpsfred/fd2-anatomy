# assets/enemies.md

判斷者：agent
commit：2dc76483a

## L3-4 2:5e4420b1453e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 68 個單位 0x44～0x87 的種族、職業與能力係數在 0x61AF9，每個 10 bytes，依單位編號排列 | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x4E502-0x4E512 fd2_get_enemy_data_entry；ghidra 0x10DA4-0x10DAC fd2_init_runtime_char_for_battle | 保留 | |
| 欄位的定義、索引與讀取的函式見 `tables/enemy_data.md` | repo assets/tables/enemy_data.md | 改成連結 | 原文在這裡重複列出 struct 每一欄（職業欄還用舊名 `class_id`）、`fd2_get_enemy_data_entry` 的分支程式碼與編號換算；正本是 `enemy_data.md` |

## L6-8 3:941e831e839f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| HP、MP、AP、DP、DX、經驗值是每等級的係數，移動力不隨等級改變 | ghidra 0x10DB4-0x10E20 fd2_init_runtime_char_for_battle；ghidra 0x1C8BC-0x1C8C4 fd2_apply_damage_and_award_xp；src src/include/table.h:179-189 enemy_data | 保留 | 原文重複說了三次，合併成一句 |
| 出場數值與經驗值的算法見 `battle.md` | repo program_info/battle.md | 改成連結 | 原文重複寫出場公式與兩條經驗值算法；正本是 `battle.md`「出場數值的計算」，兩者都有 |
| 等級由 FDFIELD.DAT 的出場紀錄決定 | ghidra 0x10D8A-0x10D8E fd2_init_runtime_char_for_battle；src src/include/field.h:77-92 char_spawn_record | 保留 | |

## L10-11 2:8015134ed561

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱是名稱表的寫法，「（空白）」與只有編號的職業表示名稱頁沒有文字 | data FDTXT.DAT[0]；src src/include/dialog.h:16-17 | 修改 | 原文沒有說明名稱的出處，補上。單位名稱在第「單位編號 + 1」頁 |
| 士兵、傭兵、騎兵、惡魔各有兩個同名的單位，數值不同 | data FDTXT.DAT[0]；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table | 修改 | 補上；原文把友軍的騎兵寫成別的名稱，又沒有列 0x4A，看不出同名 |

## L15-24 10:b9bb8223ac80

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個單位的位址、名稱、編號、種族、職業與數值 | compare 友軍 | 修改 | 「王國正規軍」改為名稱表的「騎兵」，「龍劍士」改為「龍人」；補上漏列的 0x4A（惡魔）與 0x4B（名稱空白）；加上單位編號欄，種族與職業加上名稱。原有的數值都正確 |

## L26-29 4:be8af49b7d7b

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x44～0x49 在第 1～30 章的出場紀錄都是友軍 | data FDFIELD.DAT[1]；data FDFIELD.DAT[13]；data FDFIELD.DAT[16]；data FDFIELD.DAT[28]；data FDFIELD.DAT[37]；data FDFIELD.DAT[43]；data FDFIELD.DAT[46]；data FDFIELD.DAT[49]；data FDFIELD.DAT[58]；data FDFIELD.DAT[61]；data FDFIELD.DAT[73] | 修改 | 原文只有標題「友軍」，沒有說明依據。解出 33 份戰場設定的全部出場紀錄，這幾份含有這六個編號，隊伍欄都是 1 |
| 序章第一個場景的士兵與騎兵用 0x44、0x45，隊伍欄是敵方，只演過場 | data FDFIELD.DAT[97]；src src/field/chinit.c:52-99 fd2_chapter_01_init | 修改 | 補上這個例外 |
| 0x4A 沒有任何出場紀錄 | data FDFIELD.DAT+0x0-0x3B5E0；src src/include/common.h:461 | 修改 | 補上；看過 33 份戰場設定的全部出場紀錄。原文說它是「hidden entry」 |
| 0x4B 只有序章第二個場景的一筆出場紀錄 | data FDFIELD.DAT[94]；src src/field/chinit.c:119 fd2_chapter_01_init | 修改 | 補上；這一筆屬於出場群組 3，`fd2_chapter_01_init` 會放置它 |
| 0x4B 的頭像用作系統對話的說話者，見 `dato.md` | repo resource_info/dato.md；src src/ui_menu/menufld.c:279,362,397 | 改成連結 | 補上用途；細節的正本是 `dato.md` |
| 0x4A 的內容見 C003 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L33-86 54:e7434bc4b6a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 52 個單位的位址、名稱、編號、種族、職業與數值 | compare 敵人 | 修改 | 0x70 與 0x72 的名稱寫反了：0x70 是機甲突擊兵、0x72 是機甲射手；「光束炮座」改為「光束砲座」；加上單位編號欄，種族與職業加上名稱。原有的數值都正確 |
| 五個單位名稱中的「魔神」與職業、種族名稱無關 | data FDTXT.DAT[0]；src src/include/common.h:509-513 | 保留 | 專有名詞清單把它比對成種族 0x07 的舊寫法；這裡是名稱表的單位名（地魔神等），種族欄已寫名稱表的「元素」與「其他」 |

## L88-91 4:cbc986f0ea20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄都是敵方，只有第 25 章的火龍是友軍；第 29 章的火龍是敵方 | data FDFIELD.DAT[73]；data FDFIELD.DAT[85]；data FDFIELD.DAT+0x0-0x3B5E0 | 修改 | 補上；看過 33 份戰場設定的全部出場紀錄 |
| 萊汀與我方角色 0x06 同名 | data FDTXT.DAT[0]；src src/include/common.h:419-425,505 | 修改 | 補上 |
| 第 9 章打倒萊汀時改成友軍，兩個編號都改成 0x06、目前 HP 設成 1 | ghidra 0x34AC8-0x34AEA fd2_chapter_event_handler_1e__ch9_laiten_defeat；data FDFIELD.DAT[25]+0x83；src src/field/chevt1.c:1302-1308 | 修改 | 原文只泛稱「char[N] 變身」時改寫 `bPortrait_id` 與 `bChar_id`；改寫成實際的例子。出場紀錄的掉落欄是事件 0x1E，所以打倒時觸發 |
| 其他能力沿用敵方版本的數值，不改讀角色的資料表 | ghidra 0x34A7A-0x34B5C fd2_chapter_event_handler_1e__ch9_laiten_defeat | 修改 | 補上；整個函式沒有重算能力，也沒有讀角色基本資料表 |

## L95-104 10:cadced966a95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個單位的位址、名稱、編號、種族、職業與數值 | compare 其他 | 修改 | 0x85、0x86 的名稱寫反了：0x61D83 是女村民、0x61D8D 是男村民；補上漏列的 0x80～0x84 與 0x87（卡納恩三世）。原有的數值都正確 |

## L106-108 3:f108e469b2f3

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x80～0x84 沒有任何出場紀錄 | data FDFIELD.DAT+0x0-0x3B5E0 | 修改 | 補上；看過 33 份戰場設定的全部出場紀錄 |
| 這五個編號是城鎮設施說話者的頭像編號，見 `dato.md` | repo resource_info/dato.md；src src/table/chtab3.c:15-22 data_fd2_ui_town_menu_speaker_portrait_id_table | 改成連結 | 補上用途；細節的正本是 `dato.md` |
| 女村民、男村民（第 2 章）與卡納恩三世（第 10 章）的出場紀錄是友軍 | data FDFIELD.DAT[4]；data FDFIELD.DAT[28] | 修改 | 原本列在「敵人」表中，隊伍欄其實是友軍 |
| 0x80～0x84 用不到的戰鬥能力見 C032 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方士兵 3 級出場是 42 HP 的例子 | ghidra 0x61B49-0x61B52 data_fd2_battle_enemy_data_table | 刪除 | 原在說明係數的段落；算法沒錯，但 `enemy_data.md` 已有範例 |
| 編號 6、7 是不在表中列出的 hidden entry | ghidra 0x61B35-0x61B48 data_fd2_battle_enemy_data_table | 刪除 | 原在「char_id ↔ enemy_id 對應」；兩筆已列入表中 |
| 各個編號換算的範例，以及「address-based numbering 是正確 mapping」 | ghidra 0x4E502-0x4E512 fd2_get_enemy_data_entry | 刪除 | 原在同一節；表中已有單位編號與位址，不需要另外換算 |
| 空魔神是第 30 章的最終 boss | data FDFIELD.DAT[88] | 刪除 | 原在同一節的範例；屬於章節內容，見第 30 章的文件 |
| 頭像編號等於 char_id，改寫兩個編號就能切換地圖小圖與身分 | ghidra 0x34AC8-0x34AEA fd2_chapter_event_handler_1e__ch9_laiten_defeat；src src/gfx/rndscene.c:291 | 刪除 | 原在文末；不正確：地圖小圖依 `sprite_slot` 繪製，只改 `form_id` 與 `char_id` 不會換掉它。編號與頭像的關係由 `dato.md` 說明 |

## 比對 友軍

```toml
kind = "table"
basis = "table.h 的 struct enemy_data，由 fd2_init_runtime_char_for_battle 讀取；第 i 筆是單位 0x44 + i；單位名稱是 FDTXT.DAT 第 0 筆第「單位編號 + 1」頁，種族與職業名稱從第 0x8C、0x96 頁起算（dialog.h 的 GAME_TEXT_RACE_NAME_BASE、GAME_TEXT_JOB_NAME_BASE）；三張表按單位編號分段，合起來是全部 68 筆"
heading = "友軍（0x44～0x4B）"
index = 'int(cell["單位編號"], 16) - 0x44'
indexes = '[*range(8)]'

[source]
symbol = "data_fd2_battle_enemy_data_table"

[columns]
"位址" = 'f"{0x61AF9 + i * 10:05X}"'
"名稱" = 'text(0x45 + i).strip() or "（空白）"'
"單位編號" = 'f"0x{0x44 + i:02X}"'
"種族" = 'f"0x{e.race_id:02X} {text(0x8C + e.race_id)}".strip()'
"職業" = 'f"0x{e.job_id:02X} {text(0x96 + e.job_id)}".strip()'
"HP" = 'e.hp_per_level'
"MP" = 'e.mp_per_level'
"AP" = 'e.ap_per_level'
"DP" = 'e.dp_per_level'
"DX" = 'e.dx_per_level'
"移動力" = 'e.move_range'
"經驗值" = 'e.exp_per_level'
```

## 比對 敵人

```toml
kind = "table"
basis = "table.h 的 struct enemy_data，由 fd2_init_runtime_char_for_battle 讀取；第 i 筆是單位 0x44 + i；單位名稱是 FDTXT.DAT 第 0 筆第「單位編號 + 1」頁，種族與職業名稱從第 0x8C、0x96 頁起算（dialog.h 的 GAME_TEXT_RACE_NAME_BASE、GAME_TEXT_JOB_NAME_BASE）；三張表按單位編號分段，合起來是全部 68 筆"
heading = "敵人（0x4C～0x7F）"
index = 'int(cell["單位編號"], 16) - 0x44'
indexes = '[*range(8, 0x3C)]'

[source]
symbol = "data_fd2_battle_enemy_data_table"

[columns]
"位址" = 'f"{0x61AF9 + i * 10:05X}"'
"名稱" = 'text(0x45 + i).strip() or "（空白）"'
"單位編號" = 'f"0x{0x44 + i:02X}"'
"種族" = 'f"0x{e.race_id:02X} {text(0x8C + e.race_id)}".strip()'
"職業" = 'f"0x{e.job_id:02X} {text(0x96 + e.job_id)}".strip()'
"HP" = 'e.hp_per_level'
"MP" = 'e.mp_per_level'
"AP" = 'e.ap_per_level'
"DP" = 'e.dp_per_level'
"DX" = 'e.dx_per_level'
"移動力" = 'e.move_range'
"經驗值" = 'e.exp_per_level'
```

## 比對 其他

```toml
kind = "table"
basis = "table.h 的 struct enemy_data，由 fd2_init_runtime_char_for_battle 讀取；第 i 筆是單位 0x44 + i；單位名稱是 FDTXT.DAT 第 0 筆第「單位編號 + 1」頁，種族與職業名稱從第 0x8C、0x96 頁起算（dialog.h 的 GAME_TEXT_RACE_NAME_BASE、GAME_TEXT_JOB_NAME_BASE）；三張表按單位編號分段，合起來是全部 68 筆"
heading = "城鎮設施的說話者與村民（0x80～0x87）"
index = 'int(cell["單位編號"], 16) - 0x44'
indexes = '[*range(0x3C, 0x44)]'

[source]
symbol = "data_fd2_battle_enemy_data_table"

[columns]
"位址" = 'f"{0x61AF9 + i * 10:05X}"'
"名稱" = 'text(0x45 + i).strip() or "（空白）"'
"單位編號" = 'f"0x{0x44 + i:02X}"'
"種族" = 'f"0x{e.race_id:02X} {text(0x8C + e.race_id)}".strip()'
"職業" = 'f"0x{e.job_id:02X} {text(0x96 + e.job_id)}".strip()'
"HP" = 'e.hp_per_level'
"MP" = 'e.mp_per_level'
"AP" = 'e.ap_per_level'
"DP" = 'e.dp_per_level'
"DX" = 'e.dx_per_level'
"移動力" = 'e.move_range'
"經驗值" = 'e.exp_per_level'
```
