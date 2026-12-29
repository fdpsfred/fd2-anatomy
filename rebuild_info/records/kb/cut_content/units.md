# cut_content/units.md

判斷者：agent
commit：87b9b4433

## L3-7 3:b636454e7a7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔收的內容與分類規則的所在；名稱與數值的正本在 `assets/` 的四份文件 | repo GLOSSARY.md；repo assets/characters.md；repo assets/enemies.md；repo assets/jobs.md；repo assets/spells.md | 保留 | |
| 形態編號決定名稱、頭像、地圖小圖與戰鬥圖 | ghidra 0x181CE fd2_render_full_char_stat_panel；repo resource_info/dato.md；repo resource_info/fdicon.md；repo resource_info/figani.md | 保留 | |
| 0x00～0x1F 是角色，0x20～0x43 是轉職後的形態，0x44 以上是其他單位 | ghidra 0x31800-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x10D99-0x10DB1 fd2_init_runtime_char_for_battle | 保留 | |
| 形態的來源只有出場紀錄、入隊、轉職、第 9 章萊汀倒下的事件、第 29 章結尾與結局名單 | ghidra 0x10EFC fd2_init_runtime_char_for_battle；ghidra 0x11343 fd2_init_runtime_char_from_base_growth；ghidra 0x3157A fd2_run_class_promotion_menu_main；ghidra 0x34ADA；ghidra 0x254D4 fd2_chapter_29_end；ghidra 0x2C26C, 0x2C299 fd2_play_game_ending_cinematic | 保留 | |
| 33 份地圖資料共 1,899 筆出場紀錄，含不會放置的 | run 用 python 依 FDFIELD.DAT 的位移表讀第 chapter_id × 3 + 1 筆，從 +0x83 起每 0x1A byte 一筆，共 1,899 筆 | 保留 | |

## L13-18 5:78f7e13508a1

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 會出場的惡魔是形態 0x6D，形態 0x4A 的名稱也是「惡魔」 | data FDTXT.DAT+0x760-0x765；run 同一次出場紀錄統計，形態 0x6D 有 31 筆 | 保留 | |
| 頭像是紅眼、尖耳、有獠牙的青面人物，四個表情都畫了 | data DATO.DAT[74]；run `python tools/media_convert/convert.py DATO.DAT 0x4a 0`～`3`，看圖 | 保留 | |
| 小圖是戴紫帽、穿紫袍、手上拿著長形物的人，只有朝下三格 | data FDICON.B24+0x5911a-0x596b7；run `python tools/media_convert/convert.py FDICON.B24 0x4a 0` 等，看圖 | 修改 | 原寫「拿法杖」，圖上看不出是法杖還是別的東西 |
| 能力資料填成人類的戰士 | ghidra 0x61B35-0x61B3E data_fd2_battle_enemy_data_table | 保留 | |
| 戰鬥圖是空的 | data FIGANI.DAT[222]；data FIGANI.DAT[223]；data FIGANI.DAT[224] | 保留 | |
| 沒有來源讓形態 0x4A 出場 | run 出場紀錄統計，形態 0x4A 是 0 筆；ghidra 0x317EB-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x525DC-0x52603 | 保留 | |
| 對話沒有直接指定這張頭像 | run 以 `tools/decoders/fdtxt_parser.py` 拆解 FDTXT.DAT 的 1,016 頁，以角色編號指定說話者的參數沒有 0x4A；ghidra 0x52659-0x5265D | 保留 | |
| 0x44～0x49 是六種友軍，0x4B 只在序章出現、只有朝下三格、戰鬥圖是空的 | repo assets/enemies.md；repo resource_info/fdicon.md；data FIGANI.DAT[225]；run 出場紀錄統計，形態 0x4B 只有 1 筆 | 保留 | |
| 頭像與紫帽人物原本的用途 | infer 只有編號的位置、名字與畫好的格數可以推測，正文標明推論 | 保留 | |
| 素材的檔名與筆號 | data DATO.DAT[74]；data DATO.DAT[109]；data FDICON.B24+0x5911a；data FDTXT.DAT+0x760 | 保留 | |

## L20-20 1:07f4486e48b1

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態 0x4A 頭像的四個表情，青面惡魔 | run `python tools/cut_content/media.py make units/c003-dato-0x4a.png`，看圖 | 保留 | |

## L22-22 1:b6cc5494f32b

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖小圖是紫帽紫袍的人 | run `python tools/cut_content/media.py make units/c003-fdicon-0x4a.png`，看圖 | 保留 | |

## L24-24 1:415d401db368

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 會出場的惡魔的頭像與地圖小圖 | run `python tools/cut_content/media.py make units/c003-dato-0x6d-0.png`，看圖，同樣看過 c003-fdicon-0x6d-0.png | 保留 | |

## L28-39 9:f54ad44e0b57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每筆出場紀錄在等級之前有一個沒有人讀的 byte | ghidra 0x10D79-0x10D92 fd2_init_runtime_char_for_battle；ghidra 0x10BE4 fd2_place_spawn_group_and_dump_tmp；src src/include/field.h:77-92 char_spawn_record | 保留 | |
| 1,882 筆是 1，10 筆是 2，6 筆是 11，1 筆是 255 | run 用 python 逐筆讀 1,899 筆的 +0x03 | 保留 | |
| 17 筆屬於第 1 章與序章第二個場景的士兵、獸人隊長，以及第 11 章的珊 | data FDFIELD.DAT+0xD73-0xE42；data FDFIELD.DAT+0x3A0B6-0x3A185；data FDFIELD.DAT+0xD8C9-0xD8E2 | 保留 | |
| 值會存進戰場存檔，別的程式不讀它 | ghidra 0x19FE9-0x19FF5 fd2_field_menu_status_save_load_quit_dispatch；repo rebuild_info/records/cut_content/C015.md；run 用 `tools/cut_content/program.py` 列出戰場設定指標 0x53A55 的 39 處引用並逐處閱讀 | 保留 | |
| 士兵與獸人隊長那 16 筆不會出場，珊會出場 | ghidra 0x32610, 0x3269C, 0x3289B, 0x328BB fd2_chapter_01_init；ghidra 0x333B5 fd2_chapter_11_init；ghidra 0x341F2, 0x3425C fd2_chapter_event_handler_00__ch1_hanno_recruit | 保留 | |
| 預設填 1 的設定；等級與這一項填反 | infer 真正沒用的兩個 byte 全是 0，而且 16 筆的等級都是 1，對調後是 2 與 11。正文標明推論 | 保留 | |
| 可能來自一代 | infer 沒有一代的資料可以對照，正文寫明判斷不出來 | 保留 | |

## L43-47 4:cb32301f0ceb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種規則與它們的值；規則 2 的程式是完整的 | ghidra 0x14992-0x149E8 fd2_compute_aoe_targets；ghidra 0x147BC-0x1480B fd2_scan_chars_within_manhattan_range；src src/include/common.h:78-83 | 保留 | |
| 需要選格的法術或道具填 2，我方使用時會照這個規則選 | ghidra 0x11719, 0x11747-0x1175F fd2_wait_for_action_target_input；ghidra 0x1D1B0-0x1D1B4, 0x1D1D5-0x1D1D9 fd2_spell_selection_menu_main；ghidra 0x1BD24-0x1BD28, 0x1BD4F-0x1BD53 fd2_item_command_menu_dispatch | 保留 | |
| 寫死的只有 0、1、3 | ghidra 0x18E13, 0x18F4D fd2_player_inline_action_menu_dispatch；ghidra 0x1BC28, 0x1BEBC fd2_item_command_menu_dispatch；ghidra 0x1D378 fd2_spell_selection_menu_main；ghidra 0x14250, 0x14316-0x1431D fd2_ai_score_physical_attack | 保留 | |
| 法術表 36 筆只有 0、1、3 | ghidra 0x619FD data_fd2_battle_spell_effect_table；repo assets/tables/spell_effect.md | 保留 | |
| 道具表 215 筆只有 0、1、5，5 是沒有使用效果的道具 | ghidra 0x602AD data_fd2_battle_item_effect_table；run 用 python 逐筆讀 +0x11、+0x15 與 +0x0D | 保留 | |
| 敵人行動時反過來，結果只有 0 或 1 | ghidra 0x1509B-0x150B5 fd2_execute_ai_item_use；ghidra 0x15331-0x1534B fd2_execute_ai_offensive_spell | 保留 | |
| 原本的用途、可能來自一代 | infer 沒有文字、資料或程式說明用途，正文標明推論 | 保留 | |

## L51-56 5:2be01c6fd2ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 店員是形態 0x80～0x84，在城鎮說話 | ghidra 0x52659-0x5265E data_fd2_ui_town_menu_speaker_portrait_id_table | 保留 | |
| 前四列相同，每級 HP 500 最高，空魔神 300 第二 | ghidra 0x61D51-0x61D78 data_fd2_battle_enemy_data_table；run 用 python 讀全表 68 筆的每級 HP 並排序，前五高是 500 四筆與 300 | 保留 | |
| 神秘商店老闆和村民差不多弱 | ghidra 0x61D79-0x61D96 data_fd2_battle_enemy_data_table | 保留 | |
| 各列的數值見 `enemies.md` | repo assets/enemies.md | 保留 | |
| 能力表只在單位上戰場之後使用 | ghidra 0x4E50C；ghidra 0x10DA4-0x10DAC fd2_init_runtime_char_for_battle；ghidra 0x1C8A3-0x1C8B4, 0x1EFDB-0x1EFE8, 0x2A212-0x2A21F | 保留 | |
| 沒有來源讓這五個形態出場 | run 出場紀錄統計，形態 0x80～0x84 都是 0 筆；ghidra 0x525DC-0x52603 | 保留 | |
| 城鎮只拿編號取頭像 | ghidra 0x195FC, 0x1964C fd2_dialog_open_speaker_portrait | 保留 | |
| 名稱頁、小圖、戰鬥圖是空的 | data FDTXT.DAT+0x91A-0x923；data FDICON.B24+0x942B5-0x94854；data FIGANI.DAT[384]；data FIGANI.DAT[398] | 保留 | |
| 種族、職業、移動力與經驗值和空魔神相同；神秘商店老闆與女村民只差職業與 DX | ghidra 0x61D3D-0x61D46, 0x61D51-0x61D8C data_fd2_battle_enemy_data_table | 保留 | |
| 數值的用意 | infer 只有數值與編號的位置可以推測，正文標明推論 | 保留 | |
| 素材是五位店員的頭像 | run `python tools/media_convert/convert.py DATO.DAT 0x80 0` 等，看圖 | 保留 | |

## L58-58 1:7ca1538dd822

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五位店員由左到右的順序 | run `python tools/cut_content/media.py make units/c032-dato.png`，看圖；repo rebuild_info/records/cut_content/C032.md | 保留 | |

## L62-67 5:f211f682485b

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 藍髮、綠披肩、藍紅兩色衣服，只有朝下三格，其他透明 | data FDICON.B24+0x51a1b-0x51fc0；run `python tools/media_convert/convert.py FDICON.B24 0x43 0` 等，看圖 | 保留 | |
| 0x43 是米亞斯多德的第二種轉職 | ghidra 0x31823-0x31827 fd2_build_promotion_candidates_with_targets；ghidra 0x61644 | 保留 | |
| 頭像與米亞斯多德的相同，小圖不是龍人 | run 用 python 比對，DATO.DAT 第 0x43 與第 0x11 筆內容相同；run `python tools/media_convert/convert.py FDICON.B24 0x11 0`，看圖 | 保留 | |
| 沒有名稱，戰鬥圖是空的 | data FDTXT.DAT[0]；data FIGANI.DAT[201]；data FIGANI.DAT[202]；data FIGANI.DAT[203] | 保留 | |
| 沒有來源讓形態 0x43 出場，米亞斯多德沒有轉職道具 | run 出場紀錄統計，形態 0x43 是 0 筆；ghidra 0x526B8；ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets | 保留 | |
| 序章的國王與皇后也借用轉職形態的編號，也只有朝下三格 | data FDFIELD.DAT+0x3b11b；data FDFIELD.DAT+0x3b135；repo resource_info/fdicon.md | 保留 | |
| 序章提到皇弟迪恩，他沒有露面 | data FDTXT.DAT[33]；repo rebuild_info/records/dialog_speakers/entry_33.tsv | 保留 | |
| 放在過場、可能是迪恩 | infer 依朝下三格的畫法、相鄰的編號、髮色與序章對話推測，正文標明推論 | 保留 | |
| 素材的檔名與筆號 | data FDICON.B24+0x51a1b；data FDTXT.DAT[33] | 保留 | |
| 那一頁的全文在 endgame_text.md 的 Entry 33 Page 1 | repo assets/text/endgame_text.md；run `python tools/cut_content/media.py check`，把遊戲檔的這一頁與該檔逐字比對 | 保留 | |

## L69-69 1:416596fc1b43

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態 0x43 是藍髮綠披肩的人物 | run `python tools/cut_content/media.py make units/c050-fdicon-0x43.png`，看圖 | 保留 | |

## L71-71 1:68ac711b3c13

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 國王、皇后、米亞斯多德的順序 | run `python tools/cut_content/media.py make units/c050-fdicon-seen.png`，看圖；repo rebuild_info/records/cut_content/C050.md | 保留 | |

## L75-79 4:1058dfc48830

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 盜賊的一列是一種武器、布衣類與皮甲類 | ghidra 0x618BB-0x618C0 data_fd2_battle_job_allowed_items_table；repo assets/tables/job_allowed_items.md | 保留 | |
| 那一種武器沒有任何道具 | run 用 python 統計道具表 215 筆的類型，沒有 0x02；repo rebuild_info/records/cut_content/C068.md | 保留 | |
| 只在我方隊員換裝備與買裝備時查 | ghidra 0x1C1E8 fd2_check_job_can_equip_item；ghidra 0x1C060 fd2_equip_unequip_inventory_menu；ghidra 0x2F120 fd2_run_buy_item_menu | 保留 | |
| 角色加入時與轉職後都不是盜賊 | run 用 python 讀角色基本表 32 筆與轉職表 36 筆的職業，沒有 0x07 | 保留 | |
| 出場的盜賊全部是敵人 | run 用 python 讀 1,899 筆出場紀錄，職業是盜賊的四種形態共 397 筆，陣營都是 0 | 保留 | |
| 敵人的裝備直接算裝備中 | ghidra 0x10F06-0x10F31 fd2_init_runtime_char_for_battle | 保留 | |
| 有填的職業中只有盜賊沒有我方隊員，0x1A、0x1B 整列留空 | ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table；run 用 `tools/cut_content/units.py` 列出我方加入時與轉職後的職業，0x01～0x19 與 0x1C 中只缺 0x07 | 保留 | |
| 原本的打算、可能來自一代 | infer 沒有直接證據，正文標明推論 | 保留 | |

## L83-88 5:87b39df7d1d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個名稱都寫好了 | data FDTXT.DAT+0x97E；data FDTXT.DAT+0xD82；data FDTXT.DAT+0xD9A；data FDTXT.DAT+0xDA0；data FDTXT.DAT+0xFCC | 保留 | |
| 裝備的數值在戰鬥中有作用 | ghidra 0x1B7BE fd2_recalculate_combat_stats；ghidra 0x60BEE, 0x60C33, 0x60C4A, 0x61335 data_fd2_battle_item_effect_table | 保留 | |
| 只有三條龍有這個種族與這四件裝備 | run 用 python 讀 68 筆敵方能力表與 32 筆角色基本表的種族，並搜尋 33 份地圖資料帶這四件道具的出場紀錄；data FDFIELD.DAT+0x2B8DD；data FDFIELD.DAT+0x3445F；data FDFIELD.DAT+0x34479；data FDFIELD.DAT+0x34493 | 保留 | |
| 點選單位、按 F2 或 Home 時，種族是龍就不開狀態畫面 | ghidra 0x118FC-0x1190C, 0x119D2-0x11A17 fd2_game_main_loop | 保留 | |
| 玩家沒有龍族隊員、拿不到這四件，別的畫面不會顯示 | run 用 `tools/cut_content/units.py` 與 `tools/cut_content/survey.py` 查隊員種族與道具來源；repo assets/items.md；ghidra 0x1857B, 0x191DD, 0x19376, 0x1AC88, 0x2DD1B, 0x2F20F, 0x2F7A9, 0x355BB；ghidra 0x30ADE fd2_render_revive_members_grid | 保留 | |
| 三條龍與沼澤怪物的小圖是透明的 | repo resource_info/fdicon.md；run `python tools/media_convert/convert.py FDICON.B24 0x68 0` 等，看圖 | 保留 | |
| 縮圖不標出、人數不計入，沼澤怪物也一起排除 | ghidra 0x20241-0x2024A fd2_open_tactical_overview_zoom；ghidra 0x1B62F-0x1B638 fd2_count_active_chars_for_team_filter；ghidra 0x118FC-0x1190C fd2_game_main_loop | 保留 | |
| 刻意排除、名稱逐項填寫 | infer 多處程式用同樣的條件排除龍與沼澤怪物，兩者的小圖都是空白，正文標明推論 | 保留 | |

## L94-99 5:fae5d54fc076

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 聖戰士形態 0x30 填了職業與成長 | ghidra 0x6161E；ghidra 0x622B1-0x622BB | 保留 | |
| 待機與攻擊的戰鬥圖是空的，第 144～146 筆都是空資源 | data FIGANI.DAT+0x5bc7dc-0x5bc7e4 | 保留 | |
| 頭像與小圖是索爾的父王，只有朝下三格 | data DATO.DAT[48]；data FDFIELD.DAT+0x3b11b；data FDTXT.DAT[33]；data FDICON.B24+0x3cc21-0x3ccf8；run `python tools/media_convert/convert.py FDICON.B24 0x30 0` 等，看圖 | 保留 | |
| 名單會列出 20 級的凱拉斯 | ghidra 0x317DE-0x31808 fd2_build_promotion_candidates_with_targets | 保留 | |
| 動畫遇到空的戰鬥圖時停住，轉職沒有寫入 | ghidra 0x2A396-0x2A3B0, 0x2A4F5-0x2A508 fd2_play_class_promotion_cinematic；ghidra 0x31551, 0x31573, 0x3157A fd2_run_class_promotion_menu_main；run 未修改的原版，`tests/saves/town/ch18-21.sav` 把凱拉斯改成 20 級後在教會轉職，畫面停住 | 保留 | |
| 成因與迴避方法見 `known_bugs.md` | repo program_info/known_bugs.md | 保留 | |
| 和蘭斯洛特一樣以進階職業加入 | ghidra 0x61F21-0x61F23；ghidra 0x61E49-0x61E4B | 保留 | |
| 轉職後 AP、DP、DX 的成長上限比原本低 | ghidra 0x622B1-0x622BB；ghidra 0x62151-0x6215B | 保留 | |
| 遊戲完成時應該不打算讓他轉職 | infer 依上面兩點與編號給了國王推測，正文標明推論 | 保留 | |
| 素材的檔名與筆號 | data FDICON.B24+0x3c69e；data DATO.DAT[48]；data FIGANI.DAT[48] | 保留 | |

## L101-101 1:e8b8ca559aa0

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態 0x30 的頭像與地圖小圖是序章的國王 | run `python tools/cut_content/media.py make units/c013-dato-0x30-0.png`，看圖，同樣看過 c013-fdicon-0x30.png；repo rebuild_info/records/cut_content/C013.md | 保留 | |

## L103-103 1:694aa55bdd6e

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯原本的地圖小圖與戰鬥圖 | run `python tools/cut_content/media.py make units/c013-fdicon-0x10-0.png`，看圖，同樣看過 c013-figani-48-0.png | 保留 | |

## L107-111 4:712dfde1e0f1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個 byte 在 +0x14 與 +0x19，每筆長 26 byte | src src/include/field.h:77-92 char_spawn_record；ghidra 0x10BD4-0x10BE4 fd2_place_spawn_group_and_dump_tmp | 保留 | |
| 1,899 筆全部是 0 | run 用 python 逐筆讀 +0x14 與 +0x19，非 0 的有 0 筆 | 保留 | |
| 沒有程式讀它們 | ghidra 0x10D79-0x10D92, 0x10F7F-0x10F8D, 0x10FA8-0x10FC8 fd2_init_runtime_char_for_battle；run 在 Ghidra 逐一讀戰場設定指標 0x53A55 的 39 個引用 | 保留 | |
| 2 byte 的數值放在奇數位置 | ghidra 0x10FAE fd2_init_runtime_char_for_battle | 保留 | |
| 設計格式時留的空位 | infer 不是對齊，也沒有格式說明可以對照，正文標明推論 | 保留 | |

## L115-120 5:58f02a04f18f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x1F 在音速刃與熾天使之間，名稱頁是空的 | data FDTXT.DAT+0x1482-0x1493；ghidra 0x1CF39-0x1CF4A fd2_draw_spell_selection_list | 保留 | |
| 數值與熾炎刀完全相同 | ghidra 0x61AC8, 0x61AD6 data_fd2_battle_spell_effect_table | 保留 | |
| 當成劍技，播放施法者自己的動作，AP 的 1.8 倍 | ghidra 0x2A7B3-0x2A7FB fd2_play_spell_cast_sequence；ghidra 0x277B5-0x277FA, 0x279CC-0x27A14 fd2_execute_special_attack_skill；run 未修改的原版，`tests/saves/battle/ch28.sav` 讓鐵諾會 0x1F，播放他的劍技動作，傷害符合 1.8 倍 | 保留 | |
| 初始法術、升級、出場單位與道具都沒有它 | run `python tools/cut_content/survey.py refs 法術`，0x1F 是零引用；run 用 python 讀 1,899 筆出場紀錄的第 31 個法術位元，都是 0 | 保留 | |
| 電腦的評分是 0，不會施放 | ghidra 0x15D7E-0x15D98 fd2_score_spell_candidate；ghidra 0x1534F fd2_execute_ai_offensive_spell | 保留 | |
| 第五招劍技或讓召喚從 0x20 開始 | infer 依編號順序與程式的分組推測，正文標明推論 | 保留 | |
| 素材是空白的名稱頁 | data FDTXT.DAT+0x1482-0x1493 | 保留 | |

## L124-128 4:12f46eae9453

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標記陣亡、不能行動、已行動 | src src/include/common.h:71-76 char_flag | 保留 | |
| 三個地方會略過帶旗標的單位 | ghidra 0x11832-0x11836 fd2_game_main_loop；ghidra 0x170E4-0x170E8 fd2_field_command_menu_loop；ghidra 0x13ACA-0x13ACE fd2_enemy_turn_action_dispatcher | 保留 | |
| 沒有程式會加上它 | run 在 Ghidra 搜尋以位移 5 存取單位旗標的指令，改寫的 19 個只寫 0、陣亡、已行動；repo rebuild_info/records/cut_content/C055.md | 保留 | |
| 麻痺在另一個欄位 | ghidra 0x1D910-0x1D916 fd2_enemy_turn_phase_team0；ghidra 0x11917-0x11923 fd2_game_main_loop | 保留 | |
| 游標選單位、判斷全員行動完、畫面顯示都不管它 | ghidra 0x11917-0x11923 fd2_game_main_loop；ghidra 0x13594-0x135A9 fd2_check_all_player_acted_or_incapacitated；ghidra 0x128E7-0x1291C, 0x12945-0x12970 fd2_paint_char_sprite_at_world_pos | 保留 | |
| 行軍沒有檢查麻痺 | repo program_info/known_bugs.md；ghidra 0x170E4-0x170F1 fd2_field_command_menu_loop | 保留 | |
| 沒有做完的狀態 | infer 三個函式檢查它，卻沒有設定的程式，正文標明推論 | 保留 | |

## L132-136 4:418e929ff1db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0～11 只有 6 號沒有對應的行為，各編號見 `battle.md` | ghidra 0x13AEF, 0x13B26, 0x13B46, 0x13B66, 0x13BDC, 0x13C19, 0x13D29, 0x13D97, 0x13DA0, 0x13DE5, 0x13E02-0x13E05 fd2_enemy_turn_action_dispatcher；repo program_info/battle.md | 保留 | |
| 設成 6 號會直接結束行動 | ghidra 0x13E5A-0x13E97 fd2_enemy_turn_action_dispatcher | 保留 | |
| 出場紀錄沒有 6 號 | run 用 python 統計 1,899 筆 +0x11 的低 4 位元，沒有 6 | 保留 | |
| 劇情事件不會改成 6 號 | ghidra 0x3419C-0x341DA fd2_set_combat_aux_block_byte_d_low4_for_char_range；run 逐一讀 20 個呼叫點，值只有 0、3、7、11；repo rebuild_info/records/cut_content/C058.md | 保留 | |
| 8 號讓單位待著不動，而且有單位使用 | ghidra 0x13D97-0x13D9A fd2_enemy_turn_action_dispatcher；run 同一次統計，8 號有 90 筆 | 保留 | |
| 不太可能是刻意的不行動 | infer 依據是 8 號已經負責待著不動，正文標明推論 | 保留 | |

## L140-145 5:b7ed23b59944

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多數能轉職的角色有第二種轉職 | ghidra 0x3180A-0x31827 fd2_build_promotion_candidates_with_targets；run 用 `tools/cut_content/units.py` 列出走得到的轉職，17 名中只有鐵諾、凱拉斯、米亞斯多德沒有第二種；repo assets/jobs.md | 保留 | |
| 魔戰士 0x42 與忍者 0x43，移動力加成與成長都填好 | ghidra 0x61642, 0x61644；ghidra 0x62377, 0x62382 | 保留 | |
| 轉職道具表的值是 0xFF，沒有道具能對上 | ghidra 0x526B7, 0x526B8；ghidra 0x1B8CE-0x1B8E1；run 用 `tools/cut_content/survey.py` 的 `item_ways` 列出各種取得方式的道具，編號都不超過 0xD6 | 保留 | |
| 戰鬥圖是空的 | data FIGANI.DAT[198]；data FIGANI.DAT[199]；data FIGANI.DAT[200]；data FIGANI.DAT[201]；data FIGANI.DAT[202]；data FIGANI.DAT[203] | 保留 | |
| 0x42 的頭像與小圖是皇后，0x43 的頭像同米亞斯多德、小圖是藍髮人物 | data DATO.DAT[66]；data DATO.DAT[67]；data FDFIELD.DAT+0x3b135；run 用 convert.py 轉出兩個形態的頭像與小圖來看 | 保留 | |
| 忍者只出現一次，兩列成長與其他形態不同 | run 用 python 讀轉職表 36 筆與成長表 68 列，逐列比較 | 保留 | |
| 曾經考慮過的路線 | infer 依據是職業只出現一次、成長是專屬的一列，正文標明推論 | 保留 | |

## L147-147 1:2c898574d341

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左是皇后，右與米亞斯多德原本的頭像相同 | run `python tools/cut_content/media.py make units/c059-dato.png`，看圖；repo rebuild_info/records/cut_content/C059.md | 保留 | |

## L149-149 1:a8d5b3ce9263

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左邊凱拉斯的第二種轉職（形態 0x42）是皇后，右邊米亞斯多德的（形態 0x43）是藍髮人物 | run `python tools/cut_content/media.py make units/c059-fdicon-0x42.png`，看圖，同樣看過 c050-fdicon-0x43.png | 保留 | |

## L151-151 1:b69621a99983

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯與米亞斯多德原本的地圖小圖 | run `python tools/cut_content/media.py make units/c059-fdicon-seen.png`，看圖 | 保留 | |

## L155-167 10:baacaf31d47b

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 18 章結尾以聖騎士加入 | ghidra 0x23E23-0x23E25 fd2_chapter_18_end；ghidra 0x61E49-0x61E4B | 保留 | |
| 兩個形態 0x27 與 0x39，職業、移動力加成、成長、飛龍卵都填好 | ghidra 0x6160C, 0x61630；ghidra 0x6224E-0x62258, 0x62314-0x6231E；ghidra 0x526AE | 保留 | |
| 小圖全部透明 | data FDICON.B24+0x32428-0x32547；data FDICON.B24+0x47169-0x47288 | 保留 | |
| 聖騎士的待機圖相同，攻擊圖只多三個像素 | data FIGANI.DAT[117]；data FIGANI.DAT[21]；run 用 python 逐點比對 FIGANI.DAT 第 118 與第 22 筆，差異是三點 | 保留 | |
| 龍騎士的戰鬥圖是空的 | data FIGANI.DAT+0x6f1417-0x6f141f | 保留 | |
| 聖騎士的頭像是第 13 章的老人，龍騎士的只有底色 | ghidra 0x161A2 fd2_display_dialog_scene；ghidra 0x34DFC, 0x34E29；data DATO.DAT[39]；data DATO.DAT[57] | 保留 | |
| 教會明確跳過蘭斯洛特，帶飛龍卵也一樣 | ghidra 0x317DE-0x31827 fd2_build_promotion_candidates_with_targets；src src/ui_menu/promote.c:415-432 fd2_build_promotion_candidates_with_targets | 保留 | |
| 沒有別的程式讓他變成這兩個形態 | run 出場紀錄統計，形態 0x27 與 0x39 都是 0 筆；ghidra 0x3157A fd2_run_class_promotion_menu_main；ghidra 0x34ADA；ghidra 0x254D4 fd2_chapter_29_end | 保留 | |
| 結局的對打用聖騎士形態的戰鬥圖 | ghidra 0x525E4；ghidra 0x2C268-0x2C26C, 0x2C295-0x2C299 fd2_play_game_ending_cinematic | 保留 | |
| 成長上限都比原本低 | ghidra 0x620EE-0x620F8；ghidra 0x6224E-0x62258；ghidra 0x62314-0x6231E | 保留 | |
| 不能轉職是刻意的與排除他的理由；是取消的轉職還是填表 | infer 程式單獨排除他，但沒有文字或程式說明理由，正文標明推論與判斷不出來 | 修改 | 原把「不能轉職是刻意的」寫成事實，改成推論 |
| 素材的檔名與筆號 | data FIGANI.DAT[117]；data FIGANI.DAT[118]；data FIGANI.DAT[21]；data FIGANI.DAT[22]；data DATO.DAT[39]；data DATO.DAT[57]；data FIGANI.DAT[171]；data FIGANI.DAT[173] | 保留 | |

## L169-169 1:9f9cc8c09e57

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 聖騎士形態的待機圖 | run `python tools/cut_content/media.py make units/c090-figani-117-0.png`，看圖 | 保留 | |

## L171-171 1:2908bcda35e9

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 聖騎士形態的攻擊圖共 17 格，和原本的只在第 3、7、10 格各差一個像素 | run `python tools/cut_content/media.py make units/c090-figani-118.png`，看圖，逐格看過，並以 python 與第 22 筆逐點比對 | 保留 | |

## L173-173 1:44bd4f1adab1

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左是老人的頭像，右只有底色 | run `python tools/cut_content/media.py make units/c090-dato.png`，看圖；repo rebuild_info/records/cut_content/C090.md | 保留 | |

## L175-175 1:1bdadbf9e366

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原本造型的待機圖、地圖小圖與攻擊圖 | run `python tools/cut_content/media.py make units/c090-figani-21.png`，看圖，同樣看過 c090-fdicon-0x07-0.png 與 c090-figani-22.png | 保留 | |

## L179-183 4:7bd656aab855

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 80 byte 的資料中，角色編號與道具欄之間的 byte | src src/include/common.h:664-700 runtime_char | 保留 | |
| 出場與入隊時寫成 0 | ghidra 0x10EFF-0x10F02 fd2_init_runtime_char_for_battle；ghidra 0x11346-0x11349 fd2_init_runtime_char_from_base_growth | 保留 | |
| 之後沒有程式改它或讀它 | run 用 capstone 掃過 FD2.LE 全部遊戲函式中位移蓋到 +9 的存取；repo rebuild_info/records/cut_content/C093.md | 保留 | |
| 沒有武器時查武器編號會落在這裡，當成短劍 | ghidra 0x1B89E fd2_find_equipped_item_by_kind；ghidra 0x1B741-0x1B74C fd2_get_inventory_slot_item_id；src src/include/common.h:119 | 保留 | |
| 沒有武器的單位不會攻擊 | ghidra 0x18DD9-0x18DE5 fd2_player_inline_action_menu_dispatch；ghidra 0x14293-0x14296 fd2_ai_score_physical_attack；ghidra 0x1F15B-0x1F15E fd2_check_can_counter_attack；repo program_info/known_bugs.md | 保留 | |
| 不是角色編號的一部分，也不是對齊 | ghidra 0x34ADE；ghidra 0x254D8 fd2_chapter_29_end；ghidra 0x10DF1, 0x10E05 fd2_init_runtime_char_for_battle | 保留 | |
| 預留或停用的欄位 | infer 特地寫成 0 而沒有讀它的程式，正文標明推論 | 保留 | |

## L187-191 4:59e08b52b51e

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 80 byte 的資料中，六種狀態與掉落物之間有連續 9 個 byte 沒有欄位 | src src/include/common.h:664-700 runtime_char | 修改 | 新增的條目；「同一份資料」指的是哪一份寫清楚，連到 C093 |
| 出場與入隊時不寫這一段，也沒有清成 0 | src src/battle/btl_init.c:202-254 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:313-350 fd2_init_runtime_char_from_base_growth；ghidra 0x10D6C-0x10FF9 fd2_init_runtime_char_for_battle；ghidra 0x11337-0x1143A fd2_init_runtime_char_from_base_growth | 修改 | 新增 |
| 裡面是先前的雜物，例如標題畫面圖檔的資料 | data FDOTHER.DAT+0x2cab4-0x2cabc；data FDOTHER.DAT+0x2cb04-0x2cb0c；run 未修改的原版從標題開新遊戲，見 rebuild_info/records/cut_content/C104.md | 修改 | 新增 |
| 之後只隨整份資料複製、存檔與讀檔 | run 用 capstone 掃過 FD2.LE 全部遊戲函式中位移蓋到這 9 byte 的存取，沒有一處是角色資料，見 rebuild_info/records/cut_content/C104.md；ghidra 0x11572-0x11586 fd2_save_runtime_char_to_template | 修改 | 新增 |
| 清除與倒數狀態都固定做六格 | ghidra 0x1A97F-0x1A9A2 fd2_tick_status_effects_and_show_messages；src src/battle/btl_init.c:234 fd2_init_runtime_char_for_battle | 修改 | 新增 |
| 不是為了對齊 | ghidra 0x10DF1, 0x10E05, 0x10FAB fd2_init_runtime_char_for_battle | 修改 | 新增；掉落物與兩個 2 byte 的欄位都從奇數位置開始 |
| 預留或停用的位置；原本的用途與是否來自一代 | infer 夾在使用中的欄位之間、不是對齊，又沒有讀寫它的程式，正文標明推論與判斷不出來 | 修改 | 新增 |

## L195-200 5:743e68b90467

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三條巨龍在第 29 章同時出場 | data FDFIELD.DAT+0x3445f-0x344ac；ghidra 0x35DCC-0x35DCE fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 保留 | |
| 火龍的頭像是一雙眼睛 | data DATO.DAT+0x171fce-0x172728；run `python tools/media_convert/convert.py DATO.DAT 0x68 0` 等，看圖 | 保留 | |
| 雷龍與暗黑龍的四個表情全是對話框的底色 | data DATO.DAT+0x172739-0x172a78；data DATO.DAT+0x1bd1f2-0x1bd531；ghidra 0x1A902, 0x1A9D3 fd2_tick_status_effects_and_show_messages | 保留 | |
| 狀態畫面打不開 | ghidra 0x11905-0x1190C, 0x11A09-0x11A10 fd2_game_main_loop | 保留 | |
| 這兩條龍沒有台詞，火龍有 | repo rebuild_info/records/dialog_speakers/entry_29.tsv；ghidra 0x35E18-0x35E53 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 保留 | |
| 中毒扣 HP 的訊息會用到頭像，看起來沒有頭像 | ghidra 0x1A8F1-0x1A8F6 fd2_tick_status_effects_and_show_messages；ghidra 0x1966A-0x1969A fd2_dialog_open_speaker_portrait；run 未修改的原版，改過的 `tests/saves/battle/ch29.sav`，兩條龍中毒時頭像位置只有底色 | 保留 | |
| 帶毒的武器對牠們有效 | ghidra 0x1EE29-0x1EE5D fd2_execute_attack_damage_calculation | 保留 | |
| 沼澤怪物的頭像與火龍相同，0x39 是同一張空白圖 | run 用 python 比對，DATO.DAT 第 0x68 與 0x79 筆相同，第 0x39、0x69、0x7F 筆相同 | 保留 | |
| 結局悠妮的道別用的是雷龍的頭像 | ghidra 0x2BE79 fd2_play_game_ending_cinematic；data FDTXT.DAT[31] | 修改 | 原寫「刻意借用」；程式只看得出傳入 0x69，看不出是不是刻意 |
| 沒有台詞所以沒有畫 | infer 沼澤怪物是反例，正文標明推論與不能確定 | 保留 | |

## L202-202 1:2724b120f7ac

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 雷龍與暗黑龍各四個表情，全是底色 | run `python tools/cut_content/media.py make units/c097-dato.png`，以 python 讀出整張圖的不透明像素只有一種顏色 | 保留 | |

## L204-204 1:e2e37d7b3bf0

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 火龍的四個表情，最後一格閉上眼睛 | run `python tools/cut_content/media.py make units/c097-dato-0x68.png`，看圖 | 保留 | |

## L208-213 5:bceaa90e40c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最後一個有人使用的職業是 0x1C | run 用 python 讀敵方能力表、角色基本表、轉職表的職業，最大是 0x1C | 保留 | |
| 0x1D、0x1E 的名稱頁是空的 | data FDTXT.DAT+0xA40-0xA43；ghidra 0x18230 fd2_render_full_char_stat_panel | 保留 | |
| 復活費用表替它們各留一格，值是 100，和前三個職業相同 | ghidra 0x5266B-0x526A6 data_fd2_ui_per_job_revive_cost_table；ghidra 0x30EE1 fd2_run_revive_menu_main | 保留 | |
| 可裝備道具與移動消耗的表沒有它們 | ghidra 0x6188A data_fd2_battle_job_allowed_items_table；ghidra 0x61646 data_fd2_battle_movement_cost_table；src src/include/table.h:433-434 | 保留 | |
| 暴擊率表後面多出兩個 0 | ghidra 0x5239B-0x523B8 data_fd2_battle_job_crit_rate_table；ghidra 0x523B9 data_fd2_battle_spell_cast_cinematic_phase_handler_table | 保留 | |
| 編號留到 0x1E | infer 三處都停在同一個編號，沒有說明用意的文字，正文標明推論 | 保留 | |

## L219-223 3:c88978dd58a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 名角色的入隊呼叫，編號 0x00～0x1F 各一次 | run 用 `tools/cut_content/units.py` 的 `joined` 列出入隊函式每個呼叫的角色編號，正好 32 個、沒有重複；ghidra 0x112A5 fd2_init_runtime_char_from_base_growth | 保留 | |
| 呼叫它的函式都走得到 | run 用 `tools/cut_content/survey.py` 的 `reach`（從程式進入點可到達的函式）核對，32 個呼叫所在的函式都在內 | 保留 | |
| 七名有條件，條件見 `characters.md` | repo assets/characters.md | 保留 | |
| 蜜蒂在隊伍中時羅德曼不會加入 | src src/field/chend2.c:545-567 fd2_chapter_23_end；ghidra 0x24929 fd2_chapter_23_end | 保留 | |

## L227-231 3:5e7a8df95016

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 36 個編號中除了 0x1F 都有會上場的單位會 | run 用 `tools/cut_content/units.py` 的 `player_spells` 與 `computer_spells` 逐個法術統計，沒有單位會的只有 0x1F | 保留 | |
| 查過初始法術、升級習得（走得到的轉職與等級）與會放置的出場紀錄 | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x626B3 data_fd2_battle_spell_learning_table；data FDFIELD.DAT[1] | 保留 | |
| 法術只從這三處進入單位資料 | ghidra 0x10F7F-0x10F99 fd2_init_runtime_char_for_battle；ghidra 0x11399-0x113AB fd2_init_runtime_char_from_base_growth；ghidra 0x1E376-0x1E39A fd2_process_xp_and_level_up_for_char | 保留 | |
| 玩家操作的單位會其中 34 個，例外是咒殺術 | run 同一次統計，`player_spells` 有 34 個法術，缺 0x09 與 0x1F | 保留 | |
| 沒有拿得到的道具能放出咒殺術 | run 用 `tools/cut_content/survey.py` 的 `item_spells` 查使用效果，沒有道具的參數是 0x09 | 保留 | |
| 會咒殺術的只有第 25、26 章的龍人法師與第 29 章的暗黑龍 | run 用 python 列出會放置的出場紀錄中有法術 0x09 的，形態 0x6B 在第 25、26 章共 9 筆，形態 0x7F 在第 29 章 1 筆 | 保留 | |
