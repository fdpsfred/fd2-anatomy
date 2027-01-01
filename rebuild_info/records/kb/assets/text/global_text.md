# assets/text/global_text.md

判斷者：agent
commit：c530ae994

## L3-4 2:c75614c6ecff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 筆共 661 頁 | data FDTXT.DAT[0]；run 以自己的腳本解開第 0 筆，第一個 u16 是 0x52A，除以 2 得 661 | 保留 |  |
| `main` 在啟動時載入，指標在 0x53A7D | src src/life/main.c:109-112 main；ghidra 0x25D01-0x25D14 main；ghidra 0x53A7D data_fd2_all_game_text_ptr | 保留 |  |
| 格式、控制碼、載入時機在 `fdtxt.md` | repo resource_info/fdtxt.md | 改成連結 | 原來重述這一筆的檔案位置 0x92–0x1E66、大小 7636 bytes 與控制碼的寫法，正本在 fdtxt.md |
| 字模對照在 `glyph_table.md` | repo assets/text/glyph_table.md | 改成連結 | 原來重述數字與英文字母的字模編號，正本是對照表 |

## L8-11 4:95461cbe0441

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| offset 從第 0 筆開頭算起，span 含 `[END]` | run 解開第 0 筆，與各頁文字逐頁對照；data FDTXT.DAT[0]+0x574-0x579 | 修改 | 原文沒有說明這兩個數字的意義；補上 |
| 三個 `[EMBED_…]` 寫在文字中，`[PAGE_BREAK]` 與 `[END]` 各占一行 | src src/dialog/dialog.c:149-160 fd2_display_dialog_scene；repo tools/decoders/fdtxt_dialog_decoder.py:39-55 | 修改 | 原來代入的名稱各占一行，和畫面不同 |
| 文字之間的換行就是 LINE_ADVANCE | src src/dialog/dialog.c:120-160 fd2_display_dialog_scene；run `python tools/kb_rollcall/text_compare/text_compare.py assets/text/global_text.md`，零差異 | 修改 | 新增；原來每個換行都另寫一行 `[LINE_ADVANCE]` |
| 第 628 頁寫「密蒂」，名稱表寫「蜜蒂」 | data FDTXT.DAT[0]+0x1B76；run 以自己的腳本印出字模編號：第 628 頁是 0x223、0x49，第 19 頁是 0x48、0x49；repo assets/tables/glyph_id_to_character.csv:74,549 | 修改 | 原文沒有寫；補上，避免被當成抄錯 |

## L15-15 1:9a1ef93dc529

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「顯示的函式」不表示玩家看得到 | repo rebuild_info/records/shown_text/entry_00.tsv；repo rebuild_info/records/shown_text/_index.md | 修改 | 新增；437 頁有函式使用，但是條件不會成立 |

## L17-17 1:c93d53f98232

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頁碼有兩種決定方式，常數在 `enum game_text_page` | src src/include/dialog.h:15-97；run 讀 0x53A7D 的全部 92 筆參照所在的函式，逐個看傳入的頁碼 | 修改 | 原文寫「前半是名稱表、後半是 caller 寫死」，用語混雜；改寫成白話，並指出常數的位置 |

## L21-33 13:f5c2f4753616

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色名與單位名是 char_id + 1 | src src/gfx/rndstat.c:232-234 fd2_render_full_char_stat_panel；src src/gfx/rndstat.c:660-663 fd2_render_mini_char_status_panel；src src/gfx/rndmenu.c:458-462 fd2_render_party_roster_grid；src src/gfx/rndmenu.c:569-573 fd2_render_party_roster_with_item_stat_preview；src src/gfx/rndmenu.c:781-785 fd2_render_revive_members_grid；src src/gfx/rndmenu.c:895-900 fd2_render_promote_candidates_grid；src src/anim/aniend.c:890-892 fd2_play_final_chapter_30_ending；src src/include/common.h:413-522 | 修改 | 「可加入角色」改成「角色」；消費端原寫檔案與行號，改寫函式名與位址，並補上原來漏掉的函式 |
| 種族名是 race_id + 0x8C | ghidra 0x181FB-0x1820B fd2_render_full_char_stat_panel；src src/gfx/rndstat.c:235-238 fd2_render_full_char_stat_panel；src src/gfx/rndmenu.c:786-790 fd2_render_revive_members_grid；src src/include/common.h:584-595 | 修改 | 原寫「種族/原型名」與 archetype_flag；這個欄位是 `race_id` |
| 職業名是 job_id + 0x96，到第 178 頁 | src src/gfx/rndstat.c:239-241 fd2_render_full_char_stat_panel；src src/gfx/rndmenu.c:791-795 fd2_render_revive_members_grid；src src/gfx/rndmenu.c:901-918 fd2_render_promote_candidates_grid；src src/anim/aniend.c:896-899 fd2_play_final_chapter_30_ending；src src/include/common.h:534-564；data FDTXT.DAT[0] | 修改 | 原寫到第 176 頁（職業 0x1A）；職業 0x1B（兩個全形空白）與 0x1C（？？？）也有名稱頁 |
| 道具名是 item_id + 0xB5 | src src/gfx/rndstat.c:412-415 fd2_render_inventory_item_grid；src src/gfx/rndmenu.c:320-324 fd2_render_shop_item_grid | 修改 | 原來把直接顯示名稱的函式與把名稱嵌進訊息的函式混在一起；後者移到「內嵌的名稱」 |
| 法術名是 spell_id + 0x1B9 | src src/spell/spellsel.c:163-166 fd2_draw_spell_selection_list | 修改 | 同上，只留直接顯示名稱的函式 |
| 狀態結束的訊息是索引 + 0x1E1，共六頁 | src src/battle/btl_turn.c:81-109 fd2_tick_status_effects_and_show_messages；src src/include/common.h:359-367；data FDTXT.DAT[0] | 修改 | 原寫在「固定 page」中，而且把「道具滿了」與「毒性發作」一起算成狀態解除；這六頁的頁碼是算出來的 |
| 招牌是城鎮選單的游標 + 0x1EF | src src/gfx/rndmenu.c:212-218 fd2_render_town_screen；src src/include/ui_menu.h:23-31 | 修改 | 原寫在「固定 page」中；頁碼是算出來的 |
| 章號標題是 chapter_id + 0x202，副標是 chapter_id + 0x226 | ghidra 0x30515, 0x30545 fd2_render_save_slot_grid；src src/gfx/rndmenu.c:682-692 fd2_render_save_slot_grid | 修改 | 標題的範圍原寫從第 514 頁起；那一頁是空存檔格的文字，標題從第 515 頁起 |
| 勝利條件是 chapter_id × 2 + 0x255，失敗條件是下一頁 | ghidra 0x1B578-0x1B5E5 fd2_render_party_status_overview_content；src src/gfx/rndstat.c:904-919 fd2_render_party_status_overview_content | 保留 |  |
| 各範圍的頭尾文字 | run 解開第 0 筆，與各頁文字逐頁對照 | 保留 |  |

## L35-37 3:fa87f314a51d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 150 頁同時是種族 0x0A 與職業 0x00 | src src/include/dialog.h:16-17；src src/include/common.h:535,594；run 解開第 0 筆，與各頁文字逐頁對照 | 修改 | 原表兩列都列了這一頁，沒有說明；補上 |
| chapter_id 0 對到空存檔格的文字 | ghidra 0x304B5, 0x30515 fd2_render_save_slot_grid；src src/include/dialog.h:73-74；run 解開第 0 筆，與各頁文字逐頁對照 | 修改 | 原寫「兼作哨符」；改成白話 |
| 第 17 章蜜蒂不在隊伍中時改用第 628 頁 | ghidra 0x1B5AC-0x1B5C3 fd2_render_party_status_overview_content；src src/gfx/rndstat.c:911-915 fd2_render_party_status_overview_content；src src/field/chinit.c:837-839 fd2_chapter_17_init；src src/field/chpost.c:250-257 fd2_chapter_17_post_action | 修改 | 原寫「部分章 title 另有 −2 平移」；只有第 17 章、只有失敗條件，而且有條件 |
| 第 17 章的蜜蒂是我方單位，不在隊伍名單中 | data FDFIELD.DAT[49]；src src/field/chpost.c:236-251 fd2_chapter_17_post_action | 修改 | 原寫友軍；第 36 筆出場紀錄的 `team` 是 2 |

## L41-84 44:3e3164e3ac01

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 410–416 記錄、讀取、離開戰場，412 是取消的回應 | src src/ui_menu/menufld.c:278-426 fd2_field_menu_status_save_load_quit_dispatch；src src/field/chtrans.c:378-381 fd2_chapter_transition_menu；src src/ui_menu/chintro.c:342-352 fd2_run_town_tavern_menu；src src/ui_menu/menu.c:116-120 fd2_field_command_menu_loop；src src/ui_menu/menufld.c:186-188 fd2_handle_tile_event_interaction | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 417–420 行軍與結束回合 | src src/ui_menu/menu.c:66-81,133-148 fd2_field_command_menu_loop | 修改 | 原文與寶箱、存讀檔並成一句 |
| 421–431 寶箱與寶藏 | src src/ui_menu/menufld.c:68-172 fd2_handle_tile_event_interaction；src src/field/chevt2.c:527-529 fd2_chapter_event_handler_3a__ch26_pickup | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 432–435 敵人掉落 | src src/battle/btl_turn.c:911-997 fd2_process_battle_drop_entries | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 436 戰況記錄損壞 | src src/life/main.c:400-406 fd2_load_save_and_init_engine | 修改 | 原文沒有單獨列出 |
| 437–439 是購買訊息，440 是招呼 | src src/ui_menu/shop.c:265-296 fd2_run_buy_item_menu；src src/ui_menu/chintro.c:162-168,198-205 fd2_run_town_shop_menu | 修改 | 原文把 437–440 算成「戰場、存讀檔、寶箱、行軍」的訊息；它們是商店的訊息 |
| 478–479 在酒店讀取記錄 | src src/save/save.c:533-538,578-582 fd2_load_state_from_selected_slot；src src/ui_menu/chintro.c:337-338 fd2_run_town_tavern_menu | 修改 | 原文沒有列出這兩頁 |
| 480 是第 26 章寶箱在道具滿了時的訊息 | src src/field/chevt2.c:514-520 fd2_chapter_event_handler_3a__ch26_pickup | 修改 | 原文算成狀態解除訊息；它與狀態無關 |
| 487 毒性發作 | src src/battle/btl_turn.c:42-74 fd2_tick_status_effects_and_show_messages | 修改 | 原文算成狀態解除訊息；它是每回合扣 HP 的訊息 |
| 488–489 經驗與升級 | src src/battle/btl_turn.c:1151-1162 fd2_process_xp_and_level_up_for_char | 保留 |  |
| 490–494 五項能力上升，升級與轉職共用 | src src/battle/btl_turn.c:1067-1072 fd2_roll_stat_gain_and_show_message；src src/battle/btl_turn.c:1163-1172 fd2_process_xp_and_level_up_for_char；src src/ui_menu/promote.c:337-346 fd2_execute_class_promotion_with_dialog | 修改 | 原文只提升級；轉職也用同樣的五頁 |
| 501、503 是武器店的招呼 | src src/ui_menu/chintro.c:162-168,198-205 fd2_run_town_shop_menu | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 502、504–507 購買；504 也用於復活 | src src/ui_menu/shop.c:265-296,350-354,368-372,385-389,424-429,442-446 fd2_run_buy_item_menu；src src/ui_menu/promote.c:942-949 fd2_run_revive_menu_main；src src/table/dlgtab.c:41-48 | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 506 也用於交付 | src src/ui_menu/shop.c:794-805 fd2_run_give_item_menu | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 508–509、659 賣出 | src src/ui_menu/shop.c:557-560,590-593 fd2_run_sell_item_menu；src src/table/dlgtab.c:59-78 | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 510–512 交付 | src src/ui_menu/shop.c:721-723,758-760,782-784 fd2_run_give_item_menu | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 513 城鎮的出口 | src src/field/chtrans.c:580-590 fd2_enter_town_facility | 修改 | 原文算成買賣與教會的對白；它是離開城鎮時的詢問 |
| 514、549 存檔格 | src src/gfx/rndmenu.c:657-681 fd2_render_save_slot_grid；src src/include/save.h:36；ghidra 0x30482, 0x304B5 fd2_render_save_slot_grid | 修改 | 原寫「Slot N 標頭」；顯示的是「1）」到「4）」，沒有 Slot 這個字 |
| 585–586 酒店與教會的招呼 | src src/ui_menu/chintro.c:315-317,361-363 fd2_run_town_tavern_menu；src src/ui_menu/chintro.c:478-480,505-507 fd2_run_town_church_menu | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 587 學會法術 | src src/battle/btl_turn.c:1187-1193 fd2_process_xp_and_level_up_for_char | 修改 | 原文算成教會的對白；它是升級時的訊息 |
| 588–590 復活 | src src/ui_menu/promote.c:902-935 fd2_run_revive_menu_main | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 591、592、594 轉職選單；593 畫在兩個職業名之間 | src src/ui_menu/promote.c:501-535 fd2_run_class_promotion_menu_main；src src/gfx/rndmenu.c:901-918 fd2_render_promote_candidates_grid | 修改 | 原文用一句話帶過一大段頁碼，或寫行號；改成逐段列出頁碼、內容與函式 |
| 595–596 轉職結果 | src src/ui_menu/promote.c:329-355 fd2_execute_class_promotion_with_dialog | 修改 | 原文只寫了第 596 頁 |
| 657 必須出場、658 確認進入戰場 | src src/util/misc.c:196-201 fd2_require_char_id_in_active_party；src src/ui_menu/promote.c:834-841 fd2_run_recruitment_or_branch_screen | 修改 | 原文把 657–660 都算成商店與教會的對白；這兩頁屬於選擇出場隊員的畫面 |
| 660 儲存完畢，只在有城鎮的章節顯示 | src src/save/save.c:434-442 fd2_save_current_state_to_slot | 修改 | 原文算成商店與教會的對白；它是存檔的訊息 |
| 內容欄與各頁文字相符 | run 解開第 0 筆，與各頁文字逐頁對照 | 保留 |  |
| 第 427、431、437 頁不會顯示，第 436 頁在檔案損壞時才會出現 | repo rebuild_info/records/shown_text/entry_00.tsv；repo rebuild_info/records/cut_content/C049.md；repo rebuild_info/records/cut_content/C105.md；repo rebuild_info/records/cut_content/C106.md | 修改 | 新增；連到本文件的「不會顯示的頁」 |

## L86-93 7:3ae620bdbbc5

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種商店各訊息的頁 | ghidra 0x526FA-0x52741；ghidra 0x2F0C5-0x2F0F4 fd2_run_buy_item_menu；src src/ui_menu/shop.c:265-296 fd2_run_buy_item_menu；src src/table/dlgtab.c:59-66；src src/include/ui_menu.h:23-31 | 修改 | 原寫「由 7 張 `data_fd2_dialog_shop_*` 表選出，位址 0x5265F–0x52736」並只列出值的集合；其中 4 組不是全域表，是 `fd2_run_buy_item_menu` 區域陣列的初值。改成直接列出每種商店用哪一頁；三種商店用同一頁的訊息不列 |
| 第 437 頁不會顯示 | repo rebuild_info/records/shown_text/entry_00.tsv；repo rebuild_info/records/cut_content/C105.md | 修改 | 新增 |

## L97-104 7:50e2ef22b4d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個控制碼插入第 0 筆的一頁 | src src/dialog/dialog.c:149-160 fd2_display_dialog_scene | 保留 |  |
| 各訊息插入哪一種名稱 | run 讀 0x53AD9 的全部 14 筆寫入所在的函式；src src/ui_menu/menufld.c:87 fd2_handle_tile_event_interaction；src src/battle/btl_turn.c:915-916 fd2_process_battle_drop_entries；src src/battle/btl_turn.c:1187 fd2_process_xp_and_level_up_for_char；src src/field/chevt2.c:525-526 fd2_chapter_event_handler_3a__ch26_pickup；src src/ui_menu/shop.c:321-323,418-420 fd2_run_buy_item_menu；src src/ui_menu/shop.c:552-553,582 fd2_run_sell_item_menu；src src/ui_menu/shop.c:753-754,795-797 fd2_run_give_item_menu；src src/ui_menu/promote.c:329-330 fd2_execute_class_promotion_with_dialog；src src/ui_menu/promote.c:532 fd2_run_class_promotion_menu_main；src src/ui_menu/promote.c:929 fd2_run_revive_menu_main；src src/util/misc.c:198 fd2_require_char_id_in_active_party；run 解開第 0 筆，與各頁文字逐頁對照 | 修改 | 原寫道具名與法術名是「寶箱、商店、狀態面板」內嵌名稱的來源；狀態面板直接顯示名稱，沒有經過內嵌，而且角色名與職業名也會內嵌 |

## L106-107 2:112cf722d2ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 425 頁的兩個道具 | src src/ui_menu/menufld.c:87,119-130 fd2_handle_tile_event_interaction；run 解開第 0 筆，與各頁文字逐頁對照 | 修改 | 原文沒有寫；補上 |
| 購買的 506 與賣出的 509 用 `form_id` + 1，已轉職的隊員不會顯示名字 | ghidra 0x2F36D-0x2F38C fd2_run_buy_item_menu；ghidra 0x2F69C-0x2F6A8 fd2_run_sell_item_menu；src src/ui_menu/promote.c:561 fd2_run_class_promotion_menu_main；src src/include/common.h:763-772；data FDTXT.DAT[0]+0x662-0x6A9 | 修改 | 原文沒有寫；這是原版的小錯，由程式與資料得出，沒有實機跑過 |
| 交付時的 506、511 用 `char_id` | src src/ui_menu/shop.c:753-754,795-797 fd2_run_give_item_menu | 修改 | 原文沒有寫；補上作對照 |

## L111-120 8:537d45e83544

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 89 頁只有 `[END]`，以及各段的範圍 | run 以自己的腳本解開 661 頁並列出只有 0xFFFF 的頁；run 解開第 0 筆，與各頁文字逐頁對照 | 修改 | 原寫「大量只含 `[END]` 的空頁是預留槽，不逐一分類」；改列出範圍，哪些編號因此沒有名稱也寫明 |
| 對應的 form_id、單位、道具、法術編號 | src src/include/dialog.h:16-18,50；src src/include/common.h:763-772；run 頁碼減去各名稱表的起始頁：33–68 減 1、76 與 129–133 減 1、289–303 減 0xB5、472 減 0x1B9 | 修改 | 原文沒有寫；補上 |

## L124-136 12:a941d590a4ef

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有文字而看不到的是這 18 頁 | repo rebuild_info/records/shown_text/entry_00.tsv；run `python tools/shown_text/rollcall.py --group 00`，逐頁都有判定，另一名沒看過結論的判斷者逐頁重新判斷，與這 18 頁相同 | 修改 | 新增；原只寫第 0 頁 |
| 第 0 頁沒有任何地方顯示 | data FDTXT.DAT[0]+0x52A-0x573；repo cut_content/story.md | 改成連結 | 正本是 C060 |
| 第 75 頁沒有單位用 | repo cut_content/units.md | 改成連結 | 正本是 C003 |
| 第 150、284、287、288、365 頁只屬於三條巨龍 | repo cut_content/units.md | 改成連結 | 正本是 C102 |
| 第 193、263、344、366 頁的裝備沒有人帶也拿不到 | repo cut_content/items.md | 改成連結 | 正本是 C048 |
| 第 306、307 頁的道具沒有人帶也拿不到 | repo cut_content/items.md | 改成連結 | 正本是 C025 |
| 第 427、431 頁要 0 元的寶物 | repo cut_content/items.md | 改成連結 | 正本是 C049 |
| 第 436 頁要檔案損壞才會出現 | repo cut_content/_index.md | 改成連結 | 在排除清單 |
| 第 437 頁的裝備一定有人能用 | repo cut_content/items.md | 改成連結 | 正本是 C105 |
| 第 550 頁要第 1 章存進存檔格 | repo cut_content/story.md | 改成連結 | 正本是 C084 |

## L138-138 1:3c31410bacd9

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐頁的判定與證據在 shown_text/ | repo rebuild_info/records/shown_text/_index.md | 改成連結 | 新增 |

## L144-4715 3251:3ff9c7c8f249

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 661 頁的文字、控制碼、offset 與 span 與遊戲檔相同 | compare 全文 | 保留 |  |
| 與名稱表正名不同的字是原版的用字 | compare 全文；run 逐一看過專有名詞清單中落在這一段的 15 處，全部是遊戲字模的原文，不改 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `[OPCODE=0xNNNN]` 的寫法 | run 統計第 0 筆的控制碼，只有 END、LINE_ADVANCE、PAGE_BREAK、兩個 EMBED 與 EMBED_NUMBER | 刪除 | 原在「Notation」；帶運算元的說話者控制碼不出現在這一筆 |
| `〈NNNN〉` 是沒有對照時的寫法 | compare 全文；run 在這一筆中沒有找到沒有對照的字模 | 刪除 | 原在「Notation」；這一筆用不到，留著反而會與第 514 頁的「〈<無儲存記錄〉>」混淆 |
| 空頁是「預留槽」 | infer 遊戲檔只看得出是空頁，看不出製作時的用意 | 刪除 | 原在「Page 語意分區」；沒有證據 |

## 比對 全文

```toml
kind = "text"
basis = "main 載入 FDTXT 第 FDTXT_ALL_GAME_TEXT（0）筆"
file = "FDTXT.DAT"
entry = 0
heading = "Pages"
block = 'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'
pages = "all"
```
