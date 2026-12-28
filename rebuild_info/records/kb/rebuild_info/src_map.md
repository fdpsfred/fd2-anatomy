# rebuild_info/src_map.md

判斷者：agent
commit：93a3aa607

## L3-5 3:4577befb738a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 個模組資料夾，另有 `src/include/` 放 header | run 列出 src/ 的全部資料夾與檔案：16 個模組加 include，include 有 16 份同名 header 加 common.h、fd2.h | 修改 | 補上原來沒有提的 include 資料夾 |
| `fd2.h` 引入全部 header，`common.h` 是共用的 | src src/include/fd2.h:4-6,23-39；src src/include/common.h:4-5 | 修改 | 同上 |
| 本文列出檔案、Ghidra 名稱與說明文件 | repo rebuild_info/src_map.md | 修改 | 原寫「是新 session 的導航件，也是 program_info 各文件的骨幹依據」；程式行為以 src/ 與 Ghidra 為依據，不以本文為依據 |

## L7-8 2:1d98ad370e18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位址是原版 `FD2.LE` 的位址，不是重建版的 | ghidra 0x25BF4 main；run 讀重建版 fd2.map，區段的排列與大小和原版不同（`_DATA` 在 0002:00001974，原版在 0x51A0C） | 修改 | 原寫「會隨 Ghidra 重分析穩定不變，但若要引用具體數值請即時查、不從本表抄」；位址由執行檔決定，不會變，正確性由點名檢查 |
| 查詢指令比對一段文字，不是正規表示式 | run `mcp__ghidra__search_functions(name_pattern="main")` 列出名稱中間含 main 的函式；run `mcp__ghidra__list_globals(name_substring="_effect_table")` 列出兩張表 | 修改 | 原寫用 `search_functions_enhanced` 查；只給名稱時實跑得到 0 筆，要另外給 `has_custom_name=true` 才有結果，所以改用 `search_functions` |

## L10-13 4:f420d3a2f41c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個查詢指令 | run `mcp__ghidra__search_functions(name_pattern="cursor_move")`，列出 `fd2_cursor_move_*`；run `mcp__ghidra__list_globals(name_substring="_effect_table")`，列出法術與道具的效果表 | 修改 | 原來沒有寫完整的指令 |

## L17-19 3:aeda7cf68905

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 主檔名最多 8 字元、副檔名最多 3 字元 | run 對 `git ls-files src` 的每個檔名計算長度，沒有超過的 | 保留 | |
| 原因見 toolchain_quirks.md | repo rebuild_info/build_test/toolchain_quirks.md | 改成連結 | 原寫「Watcom 9.5a 不支援長檔名」；限制來自正式建置的 DOSBox-X 沒有開長檔名支援，正本有逐項的結果 |
| 目的檔的命名與 `lifemain` 例外 | repo tools/fd2_build/build_fd2.py:172-201 | 修改 | 原來只寫「leaf stem 去底線取 8」並指到工具說明；補上重複時加數字與唯一的例外 |

## L20-20 1:b5714d8bdf9a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式一律 `fd2_` 開頭，只有 `main` 例外 | run 列出 src/ 除 `ail/dllload.c` 與 `crt/crt.c` 以外每個 .c 檔最外層的定義：函式只有 `main` 不是 `fd2_` 開頭 | 保留 | |
| `__CMain` 呼叫 `main` | ghidra 0x45D8C __CMain；ghidra 0x25BF4 main；src src/life/main.c:55 main | 修改 | 原寫「CRT `cmain386` 契約」；`cmain386` 是程式庫的模組名稱，呼叫者是其中的 `__CMain` |

## L21-21 1:ded0523b47b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲的全域資料一律 `data_fd2_` 開頭，兩邊同名 | run 列出 src/ 每個 .c 檔最外層的定義與 Ghidra 遊戲資料範圍內的全部標籤 | 修改 | 原寫「Ghidra 與 C 端 byte-identical」，指的是名稱相同，這個詞在本專案是指位元組相同，會誤解 |
| 戰鬥的資料用 `data_fd2_battle_` | ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr | 修改 | 原寫只有「核心表」，還說「同檔同類表命名一致」；戰場的指標、游標等變數也用這個前綴，後半句沒有可以查證的內容 |
| 只在一個檔案內使用的 `static` 變數不一定有前綴 | src src/table/chtab3.c:101 cutscene_event_script_data；src src/anim/anidec.c:42 g_ani_cursor；repo rebuild_info/src_conventions.md:161-163 | 修改 | 原來沒有寫這種例外 |

## L22-22 1:cccf036c698a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `AIL_` 是音效程式庫，`MEM_`、`VMM_`、`DLL_`、`FILE_` 是 `DLLLOAD.C` 模組 | repo tools/program_analysis/build_call_graph.py:77-85；ghidra 0x36107-0x36AE6；src src/ail/dllload.c:177,296,425,635 | 保留 | |
| 三個全域與參數、區域變數用原廠名稱 | src src/ail/dllload.c:52-55；ghidra 0x52754 disk_err；ghidra 0x52758 MEM_alloc；ghidra 0x5275C MEM_free；src src/ail/dllload.c:4-14 | 修改 | 原來沒有寫含大寫的區域變數改成小寫 |
| CRT 用 Watcom 原名或 `crt_` | repo rebuild_info/crt/symbol_inventory.md；ghidra 0x45D4B __CMain；ghidra 0x465C5 crt_dointr_invoke | 改成連結 | 原寫 `crt_`／`crt_equivalent_` 就是 CRT 層；CRT 大部分的函式用 Watcom 原名，沒有這兩個前綴 |

## L23-23 1:777c3f87724b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他識別字見 src_conventions.md | repo rebuild_info/src_conventions.md | 改成連結 | 原來只寫檔名，加上連結 |

## L25-25 1:c1ab63a80614

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式依名稱歸入四類 | repo rebuild_info/equivalence/pool_classification.md | 改成連結 | 原寫「每個 symbol」，又說那份文件有 NOP 與填充的事實；分類的對象只有函式，內容以正本為準 |

## L29-32 3:dc4abb02bf03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 代表只挑幾個 | repo rebuild_info/src_map.md | 修改 | 原來沒有說明；欄名「對應 program_info」改成「說明文件」，因為有的列指到別的資料夾 |

## L33-33 1:5dd291b9aa82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案與代表的函式、全域 | src src/ail/dllload.c:177 MEM_alloc_DOS；src src/ail/dllload.c:296 VMM_lock；src src/ail/dllload.c:425 DLL_load；src src/ail/dllload.c:635 FILE_read；ghidra 0x361CC MEM_alloc_DOS；ghidra 0x36316 VMM_lock；ghidra 0x3647B DLL_load；ghidra 0x36955 FILE_read；ghidra 0x52758 MEM_alloc | 保留 | |
| 說明文件 | repo program_info/ail.md:3-14；repo rebuild_info/ail/_index.md；repo rebuild_info/original_compiler.md:372-374 | 保留 | |

## L34-34 1:1b454bbc6d33

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個檔案與三個代表函式 | src src/anim/aniwalk.c:447 fd2_walk_path_animation_loop；src src/anim/anicombt.c:610 fd2_animate_floating_damage_queue；src src/anim/anispell.c:144 fd2_animate_bg_scroll_right_transition；ghidra 0x13488 fd2_walk_path_animation_loop；ghidra 0x1DF58 fd2_animate_floating_damage_queue；ghidra 0x29C90 fd2_animate_bg_scroll_right_transition；run 列出 src/anim/ | 保留 | |
| 說明文件 | repo program_info/anim.md:1-20 | 保留 | |

## L35-35 1:433975c62401

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案與兩個代表函式 | src src/audio/audio.c:34 fd2_set_bgm_track_with_fade；src src/audio/audio.c:181 fd2_play_sfx_with_handle；ghidra 0x25977 fd2_set_bgm_track_with_fade；ghidra 0x25A96 fd2_play_sfx_with_handle | 保留 | |
| 說明文件 | repo program_info/audio.md:1-15；repo rebuild_info/ail/_index.md | 保留 | |

## L36-36 1:0835b7765766

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個檔案、代表函式與說明文件 | run 列出 src/battle/；src src/battle/battle.c:493 fd2_calculate_combat_hit_outcome；ghidra 0x29F72 fd2_calculate_combat_hit_outcome；repo program_info/battle.md:1-20 | 保留 | |

## L37-37 1:0448b445b106

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個 `crt_equivalent_*` 在 crt.c | src src/crt/crt.c:41,71,102,174；ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x3D26E crt_equivalent_fpe_default_handler；ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero | 保留 | |
| 說明在 symbol_inventory.md，沒有 program_info 文件 | repo rebuild_info/crt/symbol_inventory.md；run 列出 program_info/ | 改成連結 | 原來另外列出「atexit／fpe／matherr 的預設處理函式」，用途的正本在那份文件 |

## L38-38 1:d70508ad1af0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、代表函式與說明文件 | src src/dialog/dialog.c:95 fd2_display_dialog_scene；ghidra 0x15F84 fd2_display_dialog_scene；repo program_info/dialog.md:1-20 | 保留 | |

## L39-39 1:f64d0424d40b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個檔案與五類函式的代表 | src src/field/chinit.c:331 fd2_chapter_04_init；src src/field/chend1.c:192 fd2_chapter_04_end；src src/field/chpost.c:24 fd2_chapter_02_post_action；src src/field/chevt1.c:399 fd2_chapter_event_handler_06__ch2_reinforcement；src src/field/chtrans.c:50 fd2_cutscene_event_trigger；ghidra 0x32FB2 fd2_chapter_04_init；ghidra 0x231BC fd2_chapter_04_end；ghidra 0x206C5 fd2_chapter_02_post_action；ghidra 0x34422 fd2_chapter_event_handler_06__ch2_reinforcement；ghidra 0x1366A fd2_cutscene_event_trigger | 修改 | 原寫各章都有 `fd2_chapter_NN_post_action`；第 1、3～9、11、14、24 章沒有自己的，第 22、27、28 章共用一個。原來也沒有列劇情事件與過場走位 |
| 說明文件 | repo program_info/field.md:1-18；repo chapters/_index.md；repo program_info/town_menu.md:10-15；src src/field/chtrans.c:1-60 | 修改 | 補上 `chtrans.c` 的選單在 town_menu.md |

## L40-40 1:cec3af73b7aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個檔案、三個代表函式與說明文件 | run 列出 src/gfx/；src src/gfx/rndscene.c:92 fd2_composite_battle_frame；src src/gfx/blitspr.c:560 fd2_rle_blit_sprite；src src/gfx/palette.c:385 fd2_apply_palette_remap_run；ghidra 0x11CAC fd2_composite_battle_frame；ghidra 0x4E63D fd2_rle_blit_sprite；ghidra 0x4DB9C fd2_apply_palette_remap_run；repo program_info/gfx.md:1-16 | 保留 | |

## L41-41 1:3210f4122709

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、代表函式與說明文件 | src src/input/input.c:817 fd2_wait_for_input_with_idle；ghidra 0x11AA8 fd2_wait_for_input_with_idle；repo program_info/input.md:1-18 | 保留 | |

## L42-42 1:3929dbb26f20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、代表函式與說明文件 | src src/life/main.c:55 main；src src/life/main.c:218 fd2_main_menu_dispatcher；ghidra 0x25BF4 main；ghidra 0x25EBB fd2_main_menu_dispatcher；repo program_info/overview.md:23-58 | 修改 | 原來沒有寫位址，只列 `main`；補上標題選單的函式 |

## L43-43 1:974d39499999

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、代表函式與說明文件 | src src/rsrc/rsrc.c:33 fd2_load_dat_resource；ghidra 0x111BA fd2_load_dat_resource；repo program_info/rsrc.md:1-18 | 保留 | |

## L44-44 1:b03d3cd6959b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案、三個代表函式與說明文件 | src src/save/save.c:379 fd2_save_current_state_to_slot；src src/save/save.c:193 fd2_save_crypt_buffer；src src/save/save.c:106 fd2_save_compute_checksum；ghidra 0x30012 fd2_save_current_state_to_slot；ghidra 0x4DBD8 fd2_save_crypt_buffer；ghidra 0x4DBB9 fd2_save_compute_checksum；repo program_info/save.md:1-18 | 保留 | |

## L45-45 1:481503b69aaf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個檔案與代表函式 | run 列出 src/spell/，並列出 Ghidra 的 `fd2_cast_*` 各在哪個檔：全部在這個模組；src src/spell/spelleff.c:1140 fd2_cast_status_inflict_spell；src src/spell/spellcin.c:879 fd2_cast_screen_wide_spell_with_fade；ghidra 0x22D1B fd2_cast_status_inflict_spell；ghidra 0x24618 fd2_cast_screen_wide_spell_with_fade | 保留 | |
| 說明文件 | repo program_info/spell.md:1-16；repo program_info/anim.md:3-8；repo program_info/battle.md:1-10 | 修改 | 原寫 spell.md 有「dispatch/cinematic/effect 三層」；那份文件還有選法術與選目標，改成只指出另外兩份各寫什麼 |

## L46-46 1:7e866a045d7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 14 個檔案、兩個存取函式與兩張表 | run 列出 src/table/；src src/table/table.c:40 fd2_get_item_effect_entry；src src/table/table.c:105 fd2_get_spell_effect_entry；src src/table/btltab3.c:90 data_fd2_battle_item_effect_table；src src/table/btltab3.c:514 data_fd2_battle_spell_effect_table；ghidra 0x4E56C fd2_get_item_effect_entry；ghidra 0x4E516 fd2_get_spell_effect_entry；ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x619FD data_fd2_battle_spell_effect_table | 保留 | |
| 說明文件 | repo program_info/table.md；repo assets/tables/_index.md | 改成連結 | 原來另有「資料表落點」一節重複說明，刪除的內容見下方 |

## L47-47 1:a5b5369c26df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八個檔案與三個代表函式 | run 列出 src/ui_menu/；src src/ui_menu/menu.c:201 fd2_game_main_loop；src src/ui_menu/menu.c:384 fd2_player_action_menu_loop；src src/ui_menu/cursor.c:36 fd2_cursor_move_up；ghidra 0x117E7 fd2_game_main_loop；ghidra 0x18890 fd2_player_action_menu_loop；ghidra 0x11B48 fd2_cursor_move_up | 保留 | |
| 哪個檔案在哪份文件 | repo program_info/ui_menu.md:3-14；repo program_info/town_menu.md:3-36 | 修改 | 原來把 status 全部歸在 town_menu.md；單位的道具選單與隊伍狀態總覽在 ui_menu.md |

## L48-48 1:b5bd14ce7864

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個檔案、代表函式與說明文件 | run 列出 src/util/；src src/util/misc.c:411 fd2_delay_400ms；src src/util/misc.c:125 fd2_check_party_has_char_id；src src/util/pathfnd.c:662 fd2_pathfind_to_destination；ghidra 0x353CC fd2_delay_400ms；ghidra 0x33499 fd2_check_party_has_char_id；ghidra 0x4E1A6 fd2_pathfind_to_destination；repo program_info/util.md:1-18；repo program_info/pathfind.md:1-20 | 保留 | |

## L50-50 1:9b98d91f55fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各段位址的內容見 le_layout.md | repo rebuild_info/link/le_layout.md | 改成連結 | 原來在「資料表落點」一節概述，正本有完整的範圍表 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料表分布在 DGROUP 與 `.object3`（FAR_DATA） | run 讀重建版 fd2.map，遊戲資料的區段全部屬於 DGROUP；repo rebuild_info/link/le_layout.md:108-138；repo program_info/table.md:27-29 | 刪除 | 原在「資料表落點」；執行檔中沒有留下 `FAR_DATA` 這個區段名稱，重建版也沒有把資料放在 DGROUP 之外。每張表的位置見 table.md |
| 存取函式落在 `.object1` 的 `_TEXT` 末端 | ghidra 0x4DB84 fd2_get_password_answer_entry；ghidra 0x4E48D fd2_get_class_promotion_data_entry；ghidra 0x4E7F8 fd2_get_cutscene_event_script；repo program_info/table.md:39-90 | 刪除 | 原在「資料表落點」；每個存取函式的位址在 table.md，這裡不重複 |
| pool 分類是命名規則的一條，正本是 `categorise()` | repo rebuild_info/equivalence/pool_classification.md:1-20 | 刪除 | 原在命名規則表；它是分類方法，不是命名規則，改成表後的一句話與連結 |
