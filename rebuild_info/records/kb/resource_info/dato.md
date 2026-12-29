# resource_info/dato.md

判斷者：agent
commit：c530ae994

## L3-4 2:4bff2f7dfd65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用在對話框、狀態畫面、城鎮設施與結局的人物介紹 | ghidra 0x161B8, 0x1629D, 0x163CA, 0x16446, 0x17F23, 0x19671, 0x2C7A4, 0x2F8D6, 0x2FFF7；src src/rsrc/rsrc.c:554-587 fd2_dialog_open_speaker_portrait；src src/anim/aniend.c:853-855 fd2_play_final_chapter_30_ending | 修改 | 原寫「對話、選單、status screen」；選單指的是城鎮設施，另補上結局 |
| 檔案大小 1,979,029 bytes、136 筆，每筆 4 個畫格 | data DATO.DAT+0x0-0x22a；run 讀 fd2_game_files/DATO.DAT 的位移表：137 個位移，最後一個等於檔案大小 | 保留 | |

## L8-16 7:1a4a7c53a6da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL 格式 | data DATO.DAT+0x0-0x22a；repo resource_info/overview.md | 保留 | |
| 開頭是 4 個 u32 位移，畫格 0 在 0x10，4 個畫格依序緊接 | data DATO.DAT[0]；run 解開全部 136 筆：第一個位移都是 0x10，每個畫格的編碼正好在下一個畫格的開頭（最後一個在該筆的結尾）結束 | 保留 | |
| 每個畫格的開頭是 u16 的寬與高，全檔都是 80 | ghidra 0x4E8AF fd2_dialog_sprite_blit_normal；run 讀全部 544 個畫格的檔頭，都是 80×80 | 保留 | |
| 像素是 dialog-pixel 編碼 | src src/gfx/blitspr.c:2576-2601 fd2_dialog_sprite_blit_mirrored；run 以這種編碼解開全部 544 個畫格，每個都恰好 6,400 個像素；repo resource_info/codecs.md | 保留 | |
| 像素值是 FDOTHER.DAT[0] 調色盤的顏色編號 | src src/life/main.c:415-418 fd2_load_save_and_init_engine；data FDOTHER.DAT[0]；run 以這張調色盤畫出全部 136 筆，顏色都正常 | 修改 | 原寫「隨章節而不同的調色盤」；地圖與選單用的是同一張基本調色盤 |

## L18-20 3:3fe7b776e02d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x16559 與結局的人物介紹讀整個 u32 | ghidra 0x16579 fd2_paint_portrait_to_dialog_area；src src/anim/aniend.c:875-881 fd2_play_final_chapter_30_ending | 修改 | 原文沒有提到讀法不同，這是補充 |
| 對話、狀態畫面開啟時的第一次繪製與是／否詢問只讀低 byte | ghidra 0x161E9, 0x162CE, 0x17F35, 0x19683, 0x19B9F | 修改 | 原文沒有提到，這是補充 |
| 畫格 0 都在 0x10，兩種讀法結果相同；移到 0x100 以後會讀錯 | run 全部 136 筆的第一個位移都是 0x10；ghidra 0x19B9F, 0x16579 | 修改 | 原文沒有提到，這是補充 |

## L24-29 6:0d99a3997ce3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個畫格是平常、嘴微張、嘴張得更開、閉眼 | run 把全部 136 筆的 4 個畫格畫出來逐一看過，並算出各畫格與畫格 0 不同的像素；src src/dialog/dialog.c:317-333 fd2_portrait_blink_animation_step；src src/input/input.c:679-690 fd2_wait_for_input_dialog_with_blink | 修改 | 原寫「normal／smile／talk／closed-eyes」；第二個畫格不是微笑，是說話時半開的嘴，程式把它和第三個畫格一起當嘴形循環 |

## L31-35 5:7cfe205376e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每顯示一個字推進一次，每 2 次換一個畫格，順序 0、1、2、1 | ghidra 0x164F2-0x1652A fd2_portrait_blink_animation_step；ghidra 0x16139, 0x164A2 | 修改 | 原文沒有說明畫格怎麼使用，這是補充 |
| 按鍵後嘴停住，到下一次等待按鍵或換人說話才恢復 | ghidra 0x16486-0x1649C, 0x1603C, 0x16208, 0x162ED | 修改 | 原文沒有提到，這是補充 |
| 等待按鍵、是／否詢問、城鎮設施選單、結局的人物介紹會眨眼 | src src/input/input.c:679-690 fd2_wait_for_input_dialog_with_blink；src src/input/input.c:391-402 fd2_wait_input_with_town_menu_blink；src src/dialog/dialog.c:994-1016 fd2_dialog_yes_no_prompt_loop；src src/anim/aniend.c:869-883 fd2_play_final_chapter_30_ending | 修改 | 原文沒有提到，這是補充 |
| 教會復活隊員的動畫也用畫格 3 | src src/anim/aniui.c:578-597 fd2_animate_shop_transaction_feedback；src src/ui_menu/promote.c:965-967 fd2_run_revive_menu_main | 修改 | 原文沒有提到，這是補充 |
| 狀態畫面只畫畫格 0 | ghidra 0x17F35-0x17F64 fd2_render_status_screen_static_layout | 修改 | 原文沒有提到，這是補充 |

## L37-41 4:c4449257a7b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格 0、1、2 相同與畫格 0、3 相同的編號 | run 解開 fd2_game_files/DATO.DAT 全部 136 筆，逐像素比較 4 個畫格，並看過這些圖 | 修改 | 原文沒有提到，這是補充 |

## L45-47 3:cc1e83414952

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 筆號就是頭像編號，與 runtime_char 的 form_id 同一套 | ghidra 0x161AD, 0x16292, 0x163B7, 0x16433, 0x17F17；src src/include/common.h:672 | 修改 | 原文稱欄位為 bPortrait_id，現在的名稱是 form_id |
| FIGANI.DAT 使用同一套編號 | repo resource_info/figani.md | 改成連結 | 原有一節重述 FIGANI.DAT 的筆號公式與用途，並把一組三張寫成「3 frame variants」；正本在 figani.md |
| 對話與狀態畫面大多直接用單位的 form_id | ghidra 0x161AD, 0x17F17；src src/battle/btl_turn.c:66,100 fd2_tick_status_effects_and_show_messages | 修改 | 原寫「直接對應」，沒有提到由程式另外指定的編號 |

## L49-58 10:b2b9229dd03c

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x27 是第 13 章給勇者徽章的說話者，只有控制碼 −0x11 直接當頭像編號 | ghidra 0x161A2, 0x1628C-0x16292；ghidra 0x34DCD；src src/field/chevt1.c:478-488 fd2_chapter_event_handler_08__ch13_hero_badge_pickup；data FDTXT.DAT[13]；run 掃過全部 34 筆 FDTXT 的說話者控制碼，運算元 0x27 只出現在第 13 筆第 11 頁 | 修改 | 原文沒有提到這個例外 |
| 0x4B 用在系統對話 | ghidra 0x100BF, 0x171D2, 0x19F1C, 0x1A1AC, 0x1A25D, 0x2CC2B, 0x2D0D3, 0x31D3E, 0x31E0D；src src/ui_menu/menu.c:133-137 fd2_field_command_menu_loop；src src/ui_menu/menufld.c:278-282,361-365,397-401 fd2_field_menu_status_save_load_quit_dispatch；src src/life/main.c:401-405 fd2_load_save_and_init_engine；src src/field/chtrans.c:371-380 fd2_chapter_transition_menu；src src/field/chtrans.c:579-583 fd2_enter_town_facility；src src/ui_menu/promote.c:836-839 fd2_run_recruitment_or_branch_screen；src src/util/misc.c:196-201 fd2_require_char_id_in_active_party | 修改 | 原文沒有提到 |
| 0x69 用在結局的一句對話，圖是空白的 | src src/anim/aniend.c:543-547 fd2_play_game_ending_cinematic；data DATO.DAT[105]；data FDTXT.DAT[31]；repo rebuild_info/records/dialog_speakers/characters.tsv | 修改 | 原文沒有提到 |
| 0x80 到 0x84 是武器店、酒店、道具店、教會、神秘商店的說話者 | ghidra 0x52659 data_fd2_ui_town_menu_speaker_portrait_id_table；src src/table/chtab3.c:15-22；src src/include/ui_menu.h:24-29；src src/save/save.c:438-439 fd2_save_current_state_to_slot；src src/save/save.c:536-537,580-581 fd2_load_state_from_selected_slot | 修改 | 原文沒有提到 |

## L60-61 2:01cf4810e428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮設施的編號來自 0x52659 的表 | ghidra 0x52659 data_fd2_ui_town_menu_speaker_portrait_id_table；src src/ui_menu/chintro.c:143-145 fd2_run_town_shop_menu | 修改 | 原文沒有提到，這是補充 |
| 結局的其他對話也由程式指定編號 | src src/anim/aniend.c:540-547,569-573,602-607 fd2_play_game_ending_cinematic；src src/dialog/dialog.c:1219-1222 fd2_show_portrait_dialog_with_input | 修改 | 原文沒有提到，這是補充 |

## L63-67 4:87cdac708e0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x39、0x69、0x7F 整張都是 0x4A，也就是對話框的底色 | data DATO.DAT[57]；data DATO.DAT[105]；data DATO.DAT[127]；run 解開這三筆，每個像素都是 0x4A；src src/include/dialog.h:177 | 修改 | 原寫「136 筆各為一個頭像」；有三筆是空白的 |
| 內容完全相同的各組編號 | run 逐 byte 比較 fd2_game_files/DATO.DAT 的 136 筆，相同的正好是這些組 | 修改 | 原文沒有提到，這是補充 |

## L71-82 11:d5f9e0a9ceeb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x53C67 記錄目前頭像的位置 | ghidra 0x16569, 0x1657E；ghidra 0x53C67 data_fd2_dialog_active_portrait_blit_offset | 修改 | 原文只提到列距 0x140，這裡改寫成各場合的位置 |
| 上方對話框 (232, 5) 原樣，下方 (87, 115) 左右翻轉 | ghidra 0x16174, 0x16200, 0x1625E, 0x162E5, 0x1657E-0x165A2 | 修改 | 原文沒有提到，這是補充；位移 0x728 與 0x9017 除以 320 得到列與欄 |
| 狀態畫面與結局的人物介紹在 (8, 10) | ghidra 0x17EFA, 0x17F64；src src/anim/aniend.c:767,882-883 fd2_play_final_chapter_30_ending | 修改 | 原文沒有提到，這是補充 |
| 五個城鎮設施的位置與方向 | ghidra 0x19604, 0x19618, 0x1962C, 0x19640, 0x19654；ghidra 0x1657E-0x16591 | 修改 | 原文沒有提到，這是補充；0x10BB、0x6AB、0xF63、0x576、0xE3C 除以 320 得到列與欄 |

## L84-85 2:eaa3a4fdc9b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置依編號設定，其餘編號一律在下方對話框 | ghidra 0x195FC-0x19660 fd2_dialog_open_speaker_portrait | 修改 | 原文沒有提到，這是補充 |
| 重畫時只有下方對話框翻轉 | ghidra 0x1657E-0x165A2 fd2_paint_portrait_to_dialog_area | 修改 | 原文沒有提到，這是補充 |

## L89-90 2:2a732d2180df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 6 個函式載入 DATO.DAT，都經過 fd2_load_dat_resource | ghidra 0x51A70 data_fd2_string_resource_filename_dato_dat；ghidra 0x161BD, 0x162A2, 0x163CF, 0x1644B, 0x17F28, 0x19676；src src/ui_menu/shop.c:654-659 fd2_run_equip_member_menu；src src/ui_menu/status.c:1097-1100 fd2_run_status_screen_member_menu；src src/anim/aniend.c:853-855 fd2_play_final_chapter_30_ending | 保留 | |
| 頭像放在 0x53A85，一次只保留一個 | ghidra 0x161B2, 0x161C5, 0x1966B, 0x1967E；ghidra 0x53A85 data_fd2_portrait_sprite_buf_ptr | 修改 | 原文沒有提到，這是補充；每次載入都把舊的指標傳給載入函式並存回新的 |

## L92-99 8:72d490b825e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話控制碼 −0x11 到 −0x14 指定說話者 | ghidra 0x16140-0x161BD, 0x1622A-0x162A2, 0x16367-0x163CF, 0x163E3-0x1644B | 修改 | 原寫以 char_id 索引單位陣列；−0x13、−0x14 的運算元其實是陣列位置，−0x11、−0x12 才是以角色編號尋找單位 |
| 狀態畫面與選擇法術畫面載入單位的頭像 | ghidra 0x17F17-0x17F28；src src/ui_menu/status.c:216 fd2_open_status_screen_with_slide_in；src src/spell/spellsel.c:354-355 | 保留 | |
| 0x1956B 載入呼叫者指定的編號 | ghidra 0x1966A-0x19676；src src/battle/btl_turn.c:66 fd2_tick_status_effects_and_show_messages；src src/ui_menu/chintro.c:143-145 fd2_run_town_shop_menu；src src/dialog/dialog.c:1222 fd2_show_portrait_dialog_with_input | 修改 | 原寫「對話框講者，52 個呼叫者」；52 是呼叫處的數目，不是函式數，改寫成載入哪些頭像 |
| 結局逐一介紹的隊員 | src src/anim/aniend.c:813-814,853-855 fd2_play_final_chapter_30_ending | 保留 | |
| 裝備選單重新載入目前設施的說話者 | src src/ui_menu/shop.c:650-659 fd2_run_equip_member_menu；ghidra 0x2F8D6 | 修改 | 原寫「menu portraits」；載入的不是隊員，而是被隊員畫面換掉的設施說話者 |
| 狀態選單重新載入酒店的說話者，從教會開啟也一樣 | src src/ui_menu/status.c:1093-1100 fd2_run_status_screen_member_menu；src src/ui_menu/chintro.c:331-332 fd2_run_town_tavern_menu；src src/ui_menu/chintro.c:494-495 fd2_run_town_church_menu；ghidra 0x2FFF7 | 修改 | 原寫「menu portraits」；固定讀表的第 0 格 |

## L103-104 2:4df277d1f7ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具把 4 個畫格並排輸出成 320×80 的灰階 PGM | repo tools/decoders/dato_decoder.py:1-21,81-96 | 修改 | 原寫「8bpp indexed sprite」；PGM 只有灰階，不含調色盤 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 筆範例的大小、位移與顏色數 | data DATO.DAT[0]；run 以自己的腳本重算，8 筆的數值都正確 | 刪除 | 原在「Sample entry stats」；數字沒有錯，但只是解碼時的抽樣，工具隨時可以重新列出 |
| 0x50 是 runtime_char 的大小，不是像素列距，索引鍵是 char_id | ghidra 0x163A1-0x163B7, 0x1641D-0x16433 | 刪除 | 原在「idx 公式」；是對舊誤解的說明，而且索引鍵寫錯，運算元是單位在陣列中的位置 |
