# resource_info/fd2_tmp.md

判斷者：agent
commit：41778919a

## L3-4 2:a7127d21827c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 是地圖小圖快取的完整複本，固定 0x32A00（207,360）bytes | ghidra 0x10C2E-0x10C3B fd2_place_spawn_group_and_dump_tmp；ghidra 0x103BE-0x103CB fd2_load_save_and_init_engine；ghidra 0x110A3-0x110B0 fd2_load_map_sprites_to_cache；data FD2.TMP+0x0-0x329ff | 保留 | |
| 執行時自己產生，每場戰鬥載入時先重寫，之後才讀取，上次留下的內容不會被用到 | ghidra 0x10B3E fd2_load_chapter_battle_data；ghidra 0x103A9-0x103D4 fd2_load_save_and_init_engine；src src/battle/btl_init.c:25-29 fd2_init_battle_state_for_chapter；run 以 Ghidra 列出三個「FD2.TMP」字串（0x5005C、0x500D6、0x5023E）的全部引用，只有 0x103AE、0x10C1E 兩處寫入與 0x29127 一處讀取 | 修改 | 原寫「每次章節 init 都會被重新產生」，漏了讀取戰場存檔時也會重寫 |

## L8-15 6:bc50f24383a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 小圖載入快取之後以 "wb" 開檔，寫入整塊快取，長度固定 | ghidra 0x10C19-0x10C44 fd2_place_spawn_group_and_dump_tmp；ghidra 0x103A9-0x103D4 fd2_load_save_and_init_engine | 修改 | 原文附 C 程式碼與 src 行號，行號已過時；改成文字敘述 |
| 讓出場群組進場之後寫入；戰場載入時以群組 0 呼叫，之後由開場、事件、結束劇情呼叫 | ghidra 0x10BC7-0x10C44 fd2_place_spawn_group_and_dump_tmp；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；run 以 Ghidra 列出 0x10B4E 的全部呼叫者：除載入函式外都是各章的 init、end、事件處理函式與它們共用的演出函式 | 保留 | |
| 讀取戰場存檔並重建快取之後也寫入 | ghidra 0x10330-0x103D4 fd2_load_save_and_init_engine；src src/life/main.c:479-492 fd2_load_save_and_init_engine | 修改 | 補充；原文只寫一個寫入處 |
| 城鎮、轉職、選擇出戰隊員等處重建快取但不寫檔 | src src/field/chtrans.c:352-358 fd2_chapter_transition_menu；src src/save/save.c:558-574 fd2_load_state_from_selected_slot；src src/ui_menu/promote.c:563-581 fd2_run_class_promotion_menu_main；src src/ui_menu/promote.c:776-787 fd2_run_recruitment_or_branch_screen；ghidra 0x322B4-0x322FB fd2_pin_required_char_to_party_slot1；run 列出 0x11019 的全部呼叫者，與「FD2.TMP」字串的引用對照 | 修改 | 補充；原寫檔案「永遠是當前章節工作快取的完整快照」，在這些地方不成立 |

## L19-24 5:3d6ad2c20549

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀回函式重新配置 0x32A00 bytes 並讀入整個檔案 | ghidra 0x29117-0x29163 fd2_restore_map_sprite_cache_from_tmp | 保留 | |
| 三個呼叫者，都在結尾呼叫 | ghidra 0x29098 fd2_play_full_combat_cinematic；ghidra 0x2B59F fd2_play_spell_cast_sequence；ghidra 0x27F87 fd2_execute_special_attack_skill | 保留 | |
| 開始時釋放快取，結束後讀回，不必再從 FDICON.B24 載入 | src src/anim/anicine.c:387-392 fd2_play_full_combat_cinematic；src src/anim/anispell.c:670 fd2_play_spell_cast_sequence；src src/spell/spellcin.c:1042 fd2_execute_special_attack_skill；ghidra 0x29117-0x29163 fd2_restore_map_sprite_cache_from_tmp | 修改 | 原寫「釋放並替換」快取；實際只釋放，沒有換成別的內容 |
| 結局的劇情對戰不釋放也不讀回 | src src/anim/aniend.c:501-504,666-667 fd2_play_game_ending_cinematic；src src/anim/anicine.c:387-392,569-576 fd2_play_full_combat_cinematic | 修改 | 補充；原文讓人以為這個函式每次都讀回 |
| 寫入與讀回都不檢查開檔結果 | ghidra 0x103B3-0x103CB fd2_load_save_and_init_engine；ghidra 0x10C23-0x10C3B fd2_place_spawn_group_and_dump_tmp；ghidra 0x2912C-0x29151 fd2_restore_map_sprite_cache_from_tmp | 修改 | 補充 |

## L28-36 8:284a1a169abc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x000–0x77F 是 40 格 × 12 張 × 4 byte 的位移表，0x780 起是小圖資料，依載入順序緊接 | ghidra 0x110D1-0x1110B fd2_load_map_sprites_to_cache；ghidra 0x1115A-0x1119C fd2_load_map_sprites_to_cache；src src/include/rsrc.h:12-17；run 自寫腳本解 fd2_game_files/FD2.TMP：用到的 8 格資料首尾相接，從 0x780 到 0x9CAE | 保留 | |
| 一格是一個形態的 12 張，4 個面向各 3 張 | ghidra 0x1106A-0x1107A fd2_load_map_sprites_to_cache；src src/gfx/rndscene.c:339-342 fd2_paint_char_sprite_at_world_pos；src src/include/gfx.h:98；src src/include/common.h:49 | 修改 | 原寫「40 形態（form_id）」，補上 12 張的分法 |
| 格號是載入順序，不是 form_id；對照只在記憶體的清單中 | ghidra 0x11117-0x11138 fd2_load_map_sprites_to_cache；ghidra 0x53B17 data_fd2_resource_map_sprite_cache_form_id_list；run 同一腳本：8 格依序是形態 0、9、4、30、96、1、3、97 | 修改 | 原文把第一個索引寫成 form_id，會讓人以為可以用 form_id 直接查表 |
| 位移從開頭算起，第 slot 格第 n 張在 (slot × 12 + n) × 4 | ghidra 0x11172-0x1118F fd2_load_map_sprites_to_cache；src src/gfx/rndscene.c:339-342 fd2_paint_char_sprite_at_world_pos | 保留 | |
| 小圖資料與 FDICON.B24 相同 | ghidra 0x11138-0x11166 fd2_load_map_sprites_to_cache；run 同一腳本：8 格的資料與 FDICON.B24 對應形態逐 byte 相同 | 保留 | |
| 小圖編碼 | repo resource_info/codecs.md | 改成連結 | 原文只寫檔名；改連到講 24×24 圖塊的一節 |
| 沒用到的空間沒有意義，配置時不清為 0 | ghidra 0x110A3-0x110D9 fd2_load_map_sprites_to_cache；ghidra 0x29136-0x29151 fd2_restore_map_sprite_cache_from_tmp | 修改 | 補充 |

## L40-41 2:7362ad5f4fdf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDICON.B24 的格式在 fdicon.md | repo resource_info/fdicon.md | 保留 | |
| 快取的載入流程在 rsrc.md | repo program_info/rsrc.md:110-128 | 修改 | 原寫見 save.md；載入流程的正本是 rsrc.md |
