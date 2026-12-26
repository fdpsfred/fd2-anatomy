# assets/tables/class_promotion.md

判斷者：agent
commit：c530ae994

## L3-5 3:7056684c1abb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位於 0x615FE，36 筆，每筆 2 bytes，共 72 bytes | ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table；ghidra 0x4E493-0x4E49E fd2_get_class_promotion_data_entry | 保留 | |
| 每筆是一個轉職後形態的職業與移動力加成 | ghidra 0x31571-0x3157A fd2_run_class_promotion_menu_main；ghidra 0x31708-0x3175E fd2_execute_class_promotion_with_dialog | 修改 | 原寫「每筆描述一個轉職目標的結果」，改成直接寫明內容 |
| 型別是 `class_promotion_data_entry[36]`，struct 在 table.h，資料在 btltab3.c | ghidra /fd2/table/class_promotion_data_entry；src src/include/table.h:302-305 class_promotion_data_entry；src src/table/btltab3.c:326-364 data_fd2_battle_class_promotion_data_table | 修改 | 原本只寫 Ghidra 型別，補上 src/ 的定義位置 |
| 表後緊接 0x61646 的移動力消耗表 | ghidra 0x61646 data_fd2_battle_movement_cost_table | 保留 | |
| 檔案 offset 的換算見 `_index.md` | repo assets/tables/_index.md；data FD2.EXE+0x553FE-0x55445 | 保留 | |

## L9-15 6:3a4fb0091a80

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0 是轉職後的職業 | ghidra 0x31571-0x31573 fd2_run_class_promotion_menu_main；src src/include/table.h:303 | 修改 | 原欄名寫 `post_promotion_job_id`，實際欄名是 `job_id`；原寫範圍到 0x1A，職業編號其實到 0x1C，這張表用到的是 0x09～0x18，所以不再寫範圍 |
| +1 是轉職時增加的移動力，0 表示不增加 | ghidra 0x31708-0x3170E, 0x31759-0x3175E fd2_execute_class_promotion_with_dialog；src src/include/table.h:304 | 修改 | 原欄名寫 `promotion_mv_bonus`，實際欄名是 `mv_bonus` |
| 不是 0 時顯示第 0x254 頁「移動力增加N點！」，按鍵後加到 +0x3B `move_range` | ghidra 0x3173C-0x3175E fd2_execute_class_promotion_with_dialog；data FDTXT.DAT[0]；src src/ui_menu/promote.c:348-358 fd2_execute_class_promotion_with_dialog；src src/include/common.h:688 | 保留 | |

## L19-28 8:9b4b040cf428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引是轉職後的形態編號減 0x20，對應形態 0x20～0x43 | ghidra 0x4E490-0x4E49E fd2_get_class_promotion_data_entry；src src/table/table.c:458-461 fd2_get_class_promotion_data_entry；ghidra 0x31495-0x31499, 0x31565-0x31569 fd2_run_class_promotion_menu_main | 修改 | 原寫回傳 `&table[(class_id − 0x20) × 2]`，並把索引稱為 class、portrait id；傳入的是形態編號 `form_id`，乘 2 是每筆的大小，不是索引的一部分 |
| 取得一筆的函式不檢查範圍 | ghidra 0x4E48D-0x4E4A1 fd2_get_class_promotion_data_entry | 修改 | 原文沒有寫，補上 |
| 候選人要 20 級以上、形態 0x00～0x11、不是蘭斯洛特 | ghidra 0x317DE-0x317F3 fd2_build_promotion_candidates_with_targets；src src/ui_menu/promote.c:414-422 fd2_build_promotion_candidates_with_targets | 修改 | 原文散在兩段而且沒有寫等級，合併成完整的條件 |
| 一般轉職加 0x20，對應第 0～17 筆 | ghidra 0x31800-0x31808 fd2_build_promotion_candidates_with_targets | 保留 | |
| 持有轉職道具時加 0x32，對應第 18～35 筆 | ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets | 修改 | 原文只列出 0x32，沒有說要持有道具 |
| 悠妮持有精靈契印時固定是 0x34，優先於前兩項 | ghidra 0x31829-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x61626 data_fd2_battle_class_promotion_data_table；src src/include/common.h:209 | 修改 | 原本已寫 0x34 只給悠妮，補上它寫在最後、會蓋掉前兩項的結果 |
| 照加 0x32 計算這個位置屬於鐵諾，鐵諾沒有轉職道具 | ghidra 0x526A9 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/include/common.h:415 | 修改 | 原文沒有寫，補上 |

## L30-30 1:b91dbe5375a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各道具對應的轉職見 `assets/jobs.md` | repo assets/jobs.md；ghidra 0x526A7-0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table | 改成連結 | 道具與轉職的對照在 `assets/jobs.md`「轉職物品」 |

## L32-37 5:13a1eff58578

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 7 與第 25 筆是蘭斯洛特的位置，他不會成為候選人 | ghidra 0x317F0-0x317F3 fd2_build_promotion_candidates_with_targets | 修改 | 原文沒有指出這兩筆用不到 |
| 第 34 與第 35 筆是凱拉斯與米亞斯多德持有道具時的位置，兩人在道具表中的值是 0xFF | ghidra 0x526B7-0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；src src/table/uitab.c:59-62 data_fd2_ui_per_basic_form_class_change_key_item_id_table | 修改 | 原寫「最後兩筆是 alt-path 專用的轉職」，會讓人以為拿得到；這兩人沒有對應的轉職道具 |
| 程式仍會拿 0xFF 去比對道具欄 | ghidra 0x3180A-0x31821 fd2_build_promotion_candidates_with_targets | 修改 | 原文沒有寫，補上 |
| 比對只看前面有道具的格子，而沒有編號 0xFF 的道具，所以不會相符 | ghidra 0x31876-0x3189A fd2_find_inventory_slot_with_item；ghidra 0x1B8A6-0x1B8E6 fd2_count_occupied_inventory_slots；ghidra 0x1B8E7-0x1B92C fd2_remove_inventory_slot_at；src src/battle/btl_init.c:318-333 fd2_init_runtime_char_from_base_growth；src src/ui_menu/status.c:166-180 fd2_add_item_to_inventory；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；run 逐筆列出玩家取得道具的全部來源，編號都不超過 0xD6 | 修改 | 加入時道具從前面排起、移除時後面的往前補、取得時放進第一個空格。原本標明是推論，因為沒有追蹤全部來源；C059 的驗證查完了初始道具、出場紀錄、商店、寶物、掉落與事件，改寫成結論 |
| 用不到的四筆是形態 0x27、0x39、0x42、0x43 | ghidra 0x31565-0x31569 fd2_run_class_promotion_menu_main | 修改 | 補上；第 7、25、34、35 筆各加 0x20 |
| 蘭斯洛特的兩種轉職形態見 C090 | repo cut_content/units.md | 改成連結 | 新增的連結 |
| 凱拉斯與米亞斯多德的第二種轉職見 C059 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L39-41 3:02738ac2446f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 16 筆是凱拉斯的一般轉職，職業是聖戰士，他原本是龍劍士 | ghidra 0x6161E data_fd2_battle_class_promotion_data_table；ghidra 0x61F22 data_fd2_battle_character_base_table；src src/include/common.h:429 | 修改 | 原文稱為「幽靈轉職槽」並說是「誤觸」，改成直接寫明內容；原文的「龍劍士」是職業名稱，寫法正確 |
| 只排除蘭斯洛特，沒有排除同樣一開始就是進階職業的凱拉斯 | ghidra 0x317EB-0x317F3 fd2_build_promotion_candidates_with_targets；ghidra 0x61E4A, 0x61F22 data_fd2_battle_character_base_table；src src/include/common.h:566-570 | 保留 | |
| 確認轉職的後果見 `known_bugs.md` | repo program_info/known_bugs.md | 改成連結 | 原文在這裡重複寫「會使原版遊戲 crash」；正本是 `known_bugs.md` 第 1 項 |

## L45-84 39:7e4ecf1c9741

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 36 筆的形態、角色、職業與移動力加成 | compare 全部內容 | 修改 | 原本只列三筆，其餘寫「見 `assets/jobs.md`」，但那份文件沒有逐筆的轉職路線，所以在這裡列出全部 |
| 「角色」是會轉職成這個形態的角色，0x34 是悠妮 | ghidra 0x31800-0x31846 fd2_build_promotion_candidates_with_targets；src src/include/common.h:413-430 | 修改 | 新增的欄位，補上說明 |

## L88-96 7:04e72cae4d3a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有三個函式經存取函式讀這張表，都傳入轉職後的形態 | ghidra 0x31103-0x31107 fd2_render_promote_candidates_grid；ghidra 0x31565-0x31569 fd2_run_class_promotion_menu_main；ghidra 0x316FB-0x31700 fd2_execute_class_promotion_with_dialog；ghidra 0x4E498 fd2_get_class_promotion_data_entry | 保留 | |
| 候選人選單顯示轉職後的職業名稱 | ghidra 0x31128-0x31137 fd2_render_promote_candidates_grid；src src/gfx/rndmenu.c:912-918 fd2_render_promote_candidates_grid | 修改 | 原寫「候選轉職後 class」，改稱職業名稱 |
| 玩家確認後把 `job_id` 寫進 `runtime_char` | ghidra 0x314F9-0x31509, 0x31571-0x31573 fd2_run_class_promotion_menu_main | 修改 | 原寫「查新 job」，補上寫到哪裡 |
| 結算函式在能力成長之後套用 `mv_bonus` | ghidra 0x31699-0x3175E fd2_execute_class_promotion_with_dialog | 修改 | 原寫它也讀新職業；它的職業名稱取自 `runtime_char` +0x20（0x31646），不是這張表 |
| 轉職的完整流程見 `town_menu.md` | repo program_info/town_menu.md | 改成連結 | 流程的正本在 `program_info/town_menu.md`「轉職」 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前一個 byte 0x615FD 是道具表最後一筆的最後 1 byte | ghidra 0x615FD data_fd2_battle_item_effect_table | 刪除 | 原在第二段；內容沒錯，但表的位址與長度已經確定，不需要再說明前一個 byte |
| `byte[1]` 不是 learned-spell | ghidra 0x31708-0x3175E fd2_execute_class_promotion_with_dialog | 刪除 | 原在 struct 一節；這是澄清舊的誤解，現在直接寫欄位的意義 |

## 比對 全部內容

```toml
kind = "table"
basis = "table.h 的 struct class_promotion_data_entry。索引是形態 − 0x20（0x4E493）；形態是原形態加 0x20 或 0x32（0x31802、0x31825），所以第 i 筆的角色是 i % 18，第 20 筆固定是悠妮（0x31829-0x31846）。角色名稱是 FDTXT 第 0 筆第 1 頁起，職業名稱是第 0x96 頁起。"
heading = "全部內容"

[source]
symbol = "data_fd2_battle_class_promotion_data_table"

[columns]
"索引" = 'i'
"形態" = 'f"0x{0x20 + i:02X}"'
"角色" = 'text(1 + (9 if i == 20 else i % 18))'
"`job_id`" = 'f"0x{e.job_id:02X}"'
"職業" = 'text(0x96 + e.job_id)'
"`mv_bonus`" = 'e.mv_bonus'
```
