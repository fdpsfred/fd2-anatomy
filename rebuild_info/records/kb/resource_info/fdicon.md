# resource_info/fdicon.md

判斷者：agent
commit：c530ae994

## L3-5 3:b5d513dd3f93

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用在戰場地圖、城鎮畫面與隊伍清單 | ghidra 0x53A61 data_fd2_map_sprite_cache；run 列出 0x53A61 的全部引用並讀過每一個取圖處；src src/gfx/rndscene.c:339-355 fd2_paint_char_sprite_at_world_pos；src src/gfx/rndmenu.c:220-232 fd2_render_town_screen | 修改 | 補充用途，原文沒有寫 |
| 大小 624,010 bytes，1680 張 24×24 的圖 | data FDICON.B24+0x0-0x5；run 列出 fd2_game_files/ 的檔案大小 | 保留 |  |
| 11 個 .DAT 都是 LLLLLL，這個檔不是 | run 讀出 fd2_game_files/ 全部 11 個 .DAT 與 FDICON.B24 的前 12 bytes；data FDICON.B24+0x0-0x5 | 修改 | 原寫「唯一的非 LLLLLL 資源檔」；音效驅動等檔案也不是 LLLLLL，改成只與 .DAT 相比 |

## L9-21 11:99f18b312488

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭三個 u16 與 1681 項位移，最後一項是檔案大小，資料從 0x1A4A 開始 | data FDICON.B24+0x0-0x1a49 | 保留 |  |
| 位移嚴格遞增 | run 自寫腳本檢查全部 1681 項 | 修改 | 原寫「非遞減」；實際每一項都比前一項大 |
| 每張圖 24 到 509 bytes | run 自寫腳本由相鄰位移相減；run `python tools/decoders/fdicon_decoder.py --info` 結果相同 | 修改 | 補充 |
| 像素是 8-bit 調色盤索引，編碼是沒有檔頭的 24×24 RLE 4-op | run 自寫腳本解開全部 1680 張，每列都恰好在 24 欄結束，每張都恰好用完自己的資料；repo resource_info/codecs.md | 改成連結 | 原寫由 fd2_rle_blit_sprite 解碼並提到 palette_op；那個函式讀有寬高檔頭的圖，不用在這個檔 |
| 由 fd2_tile_blit_24x24_* 畫出 | src src/gfx/rndscene.c:339-355,669-686；src src/anim/anicombt.c:105-112,406-414；src src/gfx/rndmenu.c:157-165,226-232,1007-1022；src src/gfx/rndstat.c:786-794 | 修改 | 同上 |

## L25-46 17:449622be2f4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 140 個形態，每個 12 張，編號是 form_id × 12 起算 | ghidra 0x11066-0x1107A fd2_load_map_sprites_to_cache；data FDICON.B24+0x4 | 保留 |  |
| 12 張是四個方向各三格，方向依序是下、左、上、右 | src src/include/common.h:44-50；src src/include/gfx.h:97-99；src src/gfx/rndscene.c:339-342 fd2_paint_char_sprite_at_world_pos；run 把 1680 張畫出來看過，朝向與順序相符 | 修改 | 原文只寫 frame_idx 0 到 11，沒有說明意義 |
| form_id 的三段範圍，0x88 以上沒有對應 | src src/include/common.h:408-523；run 自寫腳本：30 章出場紀錄的 char_id 最大是 0x87 | 修改 | 補充 |
| 一般依 0、1、2、1 的順序，三個函式在節拍 3 停在第 2 格 | src src/gfx/rndscene.c:322-330 fd2_paint_char_sprite_at_world_pos；src src/gfx/rndscene.c:657-664 fd2_paint_char_sprite_at_world_with_mode；src src/gfx/rndstat.c:783-787；src src/gfx/rndmenu.c:981-985；src src/anim/anicombt.c:99-103 fd2_animate_status_effect_overlay_flicker；src src/anim/anicombt.c:400-404 fd2_animate_spell_overlay_blink；src src/gfx/rndscene.c:560-564 fd2_composite_chars_with_spell_effect_overlay | 修改 | 補充 |
| 15 個形態全部透明，5 個形態只有朝下的三張 | run 自寫腳本解開全部 1680 張，列出沒有任何不透明像素的圖 | 修改 | 補充 |
| 火龍、雷龍、沼澤怪物、暗黑龍有出場紀錄而小圖空白 | run 自寫腳本列出 FDFIELD.DAT 30 章出場紀錄的 char_id，與空白形態取交集；src src/include/common.h:491-492,508,514 | 修改 | 補充 |
| 三個動畫函式一律畫朝下的圖；播放期間節拍不前進 | ghidra 0x1CCE4-0x1CCF2 fd2_composite_chars_with_spell_effect_overlay；ghidra 0x1C40C-0x1C41C fd2_animate_status_effect_overlay_flicker；ghidra 0x1CEA4-0x1CEB4 fd2_animate_spell_overlay_blink；ghidra 0x1297D fd2_tick_map_anim_phases；run 查 0x1297D 的 13 個呼叫點，都不在這三個函式播放期間 | 修改 | 原來只寫在節拍 3 停在第 2 格，補上方向與整段停在同一格 |

## L50-60 9:2bcbe8d41844

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 略過 6 bytes，讀入 0x1A40 bytes，取 13 個位移，兩端相減得到長度 | ghidra 0x11033-0x11083 fd2_load_map_sprites_to_cache | 修改 | 原稱「6-byte magic」；那 6 bytes 是寬、高與張數。刪掉抄錄的程式碼，改用文字說明 |
| 檔頭的寬、高與張數都不使用 | ghidra 0x11033-0x1105E fd2_load_map_sprites_to_cache | 修改 | 補充 |
| 載入到地圖小圖快取，已在快取中的形態不重複載入 | src src/rsrc/rsrc.c:267-271 fd2_load_map_sprites_to_cache；repo program_info/rsrc.md | 改成連結 | 原文在這裡寫了快取的大小、佈局與容量；快取的機制以 program_info/rsrc.md 為正本。原文「命中時不做 I/O」不對：每次呼叫都先讀位移表，再查快取 |
| FD2.TMP 是快取的暫存檔 | repo resource_info/fd2_tmp.md；src src/rsrc/rsrc.c:520-522 fd2_place_spawn_group_and_dump_tmp | 改成連結 | 說法不變 |
| 八個函式直接以 fopen 開檔，不經 fd2_load_dat_resource | run 以 Ghidra 搜尋字串，FDICON.B24 恰好 8 個，逐一查引用，各由一個函式使用；ghidra 0x5004E, 0x5007B, 0x500AC, 0x50249, 0x50290, 0x5029E, 0x502AC, 0x502BA | 保留 |  |
| 出場群組進場時加進現有的快取，其他七個先釋放再重建 | src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp；src src/rsrc/rsrc.c:388-389,404 fd2_load_chapter_battle_data；src src/life/main.c:479-482；src src/field/chtrans.c:353-358；src src/save/save.c:558-562；src src/ui_menu/promote.c:563-567,778-780；src src/util/misc.c:378-380 | 修改 | 原寫八處都重建快取；fd2_place_spawn_group_and_dump_tmp 沒有釋放快取，也沒有把計數歸 0 |
| 最後一個形態的下一個位移沒有讀進來，但沒有角色或單位使用它 | src src/rsrc/rsrc.c:215-226 fd2_load_map_sprites_to_cache；data FDICON.B24+0x0-0x1A4A | 修改 | 補上 |

## L62-71 10:c75feff0650a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章節的戰場初始化，載入上場的隊員 | src src/rsrc/rsrc.c:422-440 fd2_load_chapter_battle_data | 保留 |  |
| 出場群組進場，載入這一群組的單位 | src src/rsrc/rsrc.c:503-516 fd2_place_spawn_group_and_dump_tmp；src src/battle/btl_init.c:204 fd2_init_runtime_char_for_battle | 保留 |  |
| 讀取戰場存檔，載入戰場上的全部單位 | src src/life/main.c:479-488 fd2_load_save_and_init_engine | 修改 | 補充載入的範圍與位址 |
| 進入城鎮選單或出戰準備之前，載入全部隊員 | src src/field/chtrans.c:353-368 fd2_chapter_transition_menu | 修改 | 補充載入的範圍與位址 |
| 在城鎮的酒店讀取存檔，載入全部隊員 | src src/save/save.c:558-574 fd2_load_state_from_selected_slot；src src/ui_menu/chintro.c:337-338 fd2_run_town_tavern_menu | 修改 | 原文與戰場存檔合稱 save/load 還原，改成分開說明 |
| 隊員轉職之後，載入全部隊員 | src src/ui_menu/promote.c:560-577 fd2_run_class_promotion_menu_main | 修改 | 補充載入的範圍與位址 |
| 確認出戰名單之後，載入全部隊員 | src src/ui_menu/promote.c:776-786 fd2_run_recruitment_or_branch_screen | 修改 | 原寫「招募／分歧」；這段程式在玩家確認出戰名單後執行 |
| 必須上場的角色排到第二位之後，載入全部隊員 | src src/util/misc.c:361-391 fd2_pin_required_char_to_party_slot1 | 修改 | 補充時機、載入的範圍與位址 |

## L75-77 3:2a7399f4614b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdicon_decoder.py 列出檔頭與統計，解成灰階圖 | repo tools/decoders/fdicon_decoder.py:42-103；run `python tools/decoders/fdicon_decoder.py --info` | 修改 | 補上功能說明 |
| convert.py 轉成彩色 PNG，例子是形態 0 朝左的第一格 | run `python tools/media_convert/convert.py FDICON.B24 0 3`，輸出 PNG；repo tools/media_convert/_index.md:27 | 修改 | 補充 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 副檔名 .B24 是漢堂自家命名，與 LLLLLL 同源 | run 搜尋執行檔的字串，只有檔名本身，沒有說明命名的由來 | 刪除 | 原在「副檔名」一節；找不到證據。像素不是 24-bit 色彩這一點移到檔案格式一節 |
