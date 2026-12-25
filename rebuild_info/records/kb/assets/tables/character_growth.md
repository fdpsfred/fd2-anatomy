# assets/tables/character_growth.md

判斷者：agent
commit：fcd1267f2

## L3-5 3:50e0c9c4156c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x620A1，68 筆，每筆 11 bytes，共 748 bytes | ghidra 0x620A1-0x6238C data_fd2_battle_character_growth_table；ghidra 0x4E4D7-0x4E4E4 fd2_get_char_growth_entry | 保留 | |
| 這張表是每個形態升級與轉職時的能力成長 | ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x31625-0x3162A fd2_execute_class_promotion_with_dialog | 修改 | 原文沒有說表的用途，也沒有說一筆對應什麼，補上 |
| 型別是 `character_growth[68]`，struct 在 table.h，資料在 btltab3.c | ghidra /fd2/table/character_growth；src src/include/table.h:275-282 character_growth；src src/table/btltab3.c:681-750 data_fd2_battle_character_growth_table | 修改 | 原寫 Ghidra 型別是 `char_growth_entry[68]`，這個型別已改名 |
| 表後緊接 0x6238D 的城鎮資料表，沒有填充 | ghidra 0x6238D data_fd2_chapter_town_metadata_table；ghidra 0x4E4C7 fd2_get_chapter_town_metadata_entry | 修改 | 原文在「entry 數量與邊界」，還解釋了下一張表開頭幾個 byte 的意義；那屬於另一份文件，只留相鄰的事實 |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x55EA1-0x5618C | 保留 | |

## L7-7 1:023f80979377

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各形態的數值見 `assets/characters.md` | repo assets/characters.md | 改成連結 | 原寫「全 68 entries」都在那裡；`characters.md` 的表沒有列 0x27、0x39、0x42、0x43，0x30 只寫在表後的說明，所以不再說是全部 |

## L11-22 10:9a7043867b44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前 10 bytes 是五個 2 bytes 的 `stat_growth_range`，依序是 AP、DP、DX、HP 上限、MP 上限 | src src/include/table.h:275-282 character_growth；ghidra /fd2/table/character_growth；ghidra 0x1E457-0x1E4C7 fd2_process_xp_and_level_up_for_char；ghidra 0x31694-0x316F1 fd2_execute_class_promotion_with_dialog | 修改 | 原表列 `ap_min`、`ap_max` 等 10 個單獨的欄位；現在的 struct 是五組範圍，每組有 `min` 與 `max` |
| hp 與 mp 加到的是上限 | ghidra 0x1E4A9, 0x1E4C3 fd2_process_xp_and_level_up_for_char；src src/battle/btl_turn.c:1169-1172 fd2_process_xp_and_level_up_for_char | 修改 | 原本只寫 HP、MP，補上是上限（runtime_char +0x42、+0x46） |
| +10 是法術學習表的索引，0xFF 表示升級時不學法術 | ghidra 0x1E4D5-0x1E4E5 fd2_process_xp_and_level_up_for_char；src src/include/table.h:281,294；ghidra 0x4E4AF fd2_get_spell_learning_entry | 修改 | 原寫「0xFF = 無」，補上常數名稱；原文另有一節重複說明這個欄位，併到這裡 |
| `min` 與 `max` 都是無號 byte | ghidra 0x1E53F, 0x1E542 fd2_roll_stat_gain_and_show_message；src src/include/table.h:255-258 stat_growth_range | 保留 | |

## L24-27 4:c5e31ecc4ba9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `min` 是一次成長的最小值 | ghidra 0x1E53F, 0x1E558 fd2_roll_stat_gain_and_show_message | 保留 | |
| `max` 是不含的上界，最大成長是 `max − 1` | ghidra 0x1E542-0x1E558 fd2_roll_stat_gain_and_show_message；ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；src src/battle/btl_turn.c:1052-1058 fd2_roll_stat_gain_and_show_message | 保留 | |
| `max` 等於 `min` 時成長固定是 `min` | ghidra 0x1E546-0x1E558 fd2_roll_stat_gain_and_show_message | 保留 | |

## L29-39 9:b647e43d1321

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 筆是索爾，內容是 `06 08 04 06 02 03 08 0C 00 00 FF` | ghidra 0x620A1-0x620AB data_fd2_battle_character_growth_table；src src/include/common.h:413 | 保留 | |
| AP 6～7、DP 4～5、DX 固定 2、HP 8～11、MP 固定 0 | ghidra 0x620A1-0x620AA data_fd2_battle_character_growth_table；ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message | 保留 | |
| 索爾轉職前升級不會學到法術 | ghidra 0x620AB data_fd2_battle_character_growth_table；ghidra 0x1E4D5-0x1E4DE fd2_process_xp_and_level_up_for_char；ghidra 0x6220B data_fd2_battle_character_growth_table | 修改 | 原寫「（無）」；索爾轉職後的第 0x20 筆有法術索引 4，所以寫明是轉職前 |

## L43-51 7:e553d52f6086

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引是形態編號 `form_id` | ghidra 0x1E2F8-0x1E2FD fd2_process_xp_and_level_up_for_char；ghidra 0x31625-0x3162A fd2_execute_class_promotion_with_dialog | 修改 | 原文沒有寫索引是什麼 |
| 0x00～0x1F 是 32 名角色加入時的形態，與角色編號相同 | ghidra 0x112DE-0x112E2, 0x1133F-0x11346 fd2_init_runtime_char_from_base_growth；ghidra 0x10D99-0x10D9E, 0x10E36-0x10E3A, 0x10EF8-0x10EFF fd2_init_runtime_char_for_battle；src src/include/common.h:413-444 | 修改 | 原寫「涵蓋 32 角色的基礎 growth 與轉職後 growth，含少數 reserved slot」，改成逐段寫明編號範圍 |
| 0x20～0x31 是一般轉職，編號加 0x20 | ghidra 0x317EB-0x317EE, 0x31800-0x31808 fd2_build_promotion_candidates_with_targets | 修改 | 同上，原文沒有寫對應方式 |
| 0x32～0x43 是持有專屬道具時的轉職，編號加 0x32 | ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets；src src/ui_menu/promote.c:425-429 fd2_build_promotion_candidates_with_targets | 修改 | 同上 |
| 鐵諾沒有專屬道具，0x34 是悠妮持有精靈契印時的召喚師 | ghidra 0x526A9 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x31829-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x61626 data_fd2_battle_class_promotion_data_table | 修改 | 同上 |
| 蘭斯洛特不能轉職，0x27 與 0x39 用不到 | ghidra 0x317F0-0x317F3 fd2_build_promotion_candidates_with_targets | 修改 | 原文只說有「少數 reserved slot」，沒有指出是哪幾筆；這幾筆都有填數值，不是空的 |
| 0x42 與 0x43 對應的凱拉斯與米亞斯多德沒有專屬道具 | ghidra 0x526B7-0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/table/uitab.c:59-62 data_fd2_ui_per_basic_form_class_change_key_item_id_table | 修改 | 同上 |
| 轉職的條件與結果見 `class_promotion.md` | repo assets/tables/class_promotion.md | 改成連結 | 轉職表的正本在 `class_promotion.md` |

## L55-65 9:370094796fe9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 所有讀取都經過 `fd2_get_char_growth_entry`，以索引乘 11 算位址，不檢查範圍 | ghidra 0x4E4D1-0x4E4E7 fd2_get_char_growth_entry；src src/table/table.c:300-303 fd2_get_char_growth_entry | 修改 | 原文沒有寫取值函式；全程式引用 0x620A1 的只有 0x4E4DE 這一處 |
| 出場與入隊的能力只用 `min` | ghidra 0x10E42-0x10EB9 fd2_init_runtime_char_for_battle；ghidra 0x112F6-0x1131B, 0x113D5-0x11422 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:188-199 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:304-346 fd2_init_runtime_char_from_base_growth | 修改 | 原文用 `fd2_init_runtime_char_*` 帶過，改成寫出兩個函式與各自的用途 |
| 升級時五項能力各成長一次，再依 `spell_learning_idx` 學法術 | ghidra 0x1E457-0x1E4E5 fd2_process_xp_and_level_up_for_char | 保留 | |
| 轉職以新形態的那一筆成長一次，不看 `spell_learning_idx` | ghidra 0x31625-0x3162A, 0x31694-0x316F1 fd2_execute_class_promotion_with_dialog；src src/ui_menu/promote.c:326-346 fd2_execute_class_promotion_with_dialog | 修改 | 原文只說「升級／轉職共用」，補上用的是哪一筆；取法術學習表的函式只有升級呼叫（0x1E4E5） |
| 成長由 `fd2_roll_stat_gain_and_show_message` 決定，讀 `max` 的只有它 | ghidra 0x1E542 fd2_roll_stat_gain_and_show_message；ghidra 0x10E42-0x10EB9 fd2_init_runtime_char_for_battle；ghidra 0x112F6-0x11422 fd2_init_runtime_char_from_base_growth | 保留 | |
| 出場能力與成長的公式見 `program_info/battle.md` | repo program_info/battle.md | 改成連結 | 原文有公式、組語與 C 程式三份同樣的內容；公式的正本在 `program_info/battle.md`，這裡只留欄位的意義 |

## L69-71 3:1658fdfe4bac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有一個以另一個發行版為底、每次升級都得到最大成長的修改版 | ext 修改版 FD2.EXE（檔名標示「升級必最大成長值」，509158 bytes，原版執行檔是 357074 bytes） | 修改 | 原文沒有寫它的底本不是本專案的原版執行檔 |
| 修改版把相當於 0x1E548 的 `JZ` 改成 `JMP`（`74` 改 `EB`） | ghidra 0x1E548 fd2_roll_stat_gain_and_show_message；ext 修改版 FD2.EXE 檔案 offset 0x4455C 的 byte 是 EB，同一發行版的另一份 FD2.EXE 是 74，兩個檔案只差這一個 byte | 修改 | 原寫這是「由實機屬性值反推的推論，尚未反組譯」；這次直接比對了修改版的檔案，確定是這一個 byte 的修改 |
| 修改後每次成長都等於 `max`，比原版的最大成長多 1 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；ext 修改版 FD2.EXE 檔案 offset 0x4455C | 保留 | |
| `min` 與 `max` 相等的能力不受影響 | ghidra 0x1E546-0x1E558 fd2_roll_stat_gain_and_show_message | 修改 | 原寫「每級比原版多 1」，沒有排除成長固定的能力 |
| 轉職同樣受影響 | ghidra 0x31699, 0x316AF, 0x316C5, 0x316DB, 0x316F1 fd2_execute_class_promotion_with_dialog | 修改 | 原文只寫升級 |

## L73-80 6:6e877285ccf8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索爾全程最大成長，原版是 AP 839、DP 559、DX 200 | ghidra 0x61DA1-0x61DB8 data_fd2_battle_character_base_table；ghidra 0x620A1-0x620A6, 0x622C7-0x622CC data_fd2_battle_character_growth_table；run 以 FD2.EXE 的兩筆成長重算（1 級出場、升級 39 次、轉職 1 次、再升級 39 次），得 839、559、200 | 保留 | |
| 修改版是 AP 918、DP 638、DX 279 | ghidra 0x620A1-0x620A6, 0x622C7-0x622CC data_fd2_battle_character_growth_table；run 同一算法每次成長改用 `max`，得 918、638、279 | 保留 | |
| 索爾轉職成英雄用的是第 0x32 筆 | ghidra 0x31823-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x61622 data_fd2_battle_class_promotion_data_table | 保留 | |
| 修改版的數值不能當作原版的數值 | ghidra 0x1E548 fd2_roll_stat_gain_and_show_message；ext 修改版 FD2.EXE 檔案 offset 0x4455C | 修改 | 原文只列影響，補上使用這些數值時該注意什麼 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前 4 個 byte `06 08 04 06` 可當定位用的特徵 | ghidra 0x620A1-0x620A4 data_fd2_battle_character_growth_table | 刪除 | 原在第一段；表已有確定的位址，不需要靠特徵找 |
| 成長均勻落在範圍內 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；ghidra 0x1E551-0x1E554 fd2_roll_stat_gain_and_show_message | 刪除 | 原在公式一節；程式只是把 16 位元亂數取餘數，範圍不能整除 65536 時各值的機會不會完全相等 |
| 成長計算的組語與對應的 C 程式 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；src src/battle/btl_turn.c:1052-1058 fd2_roll_stat_gain_and_show_message | 刪除 | 原在「組語證據」一節；內容沒錯，但與 src/ 的函式重複 |
| `tools/growth_table` 的「全程最大」採用原版的上限 | repo tools/growth_table/gen_growth.py | 刪除 | 原在修改版一節；內容沒錯，但這是工具的說明，寫在 `tools/growth_table/_index.md` |
| 最後一筆 entry 67 的內容是 `08 0C 08 0A 03 03 0A 0F 00 00 FF` | ghidra 0x62382-0x6238C data_fd2_battle_character_growth_table | 刪除 | 原在「entry 數量與邊界」；內容沒錯，但只用來說明表的結尾，表的筆數與下一張表的位址已經足夠 |
