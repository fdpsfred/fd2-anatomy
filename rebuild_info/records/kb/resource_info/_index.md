# resource_info/_index.md

判斷者：agent
commit：a8e3b5b55

## L3-4 2:b03f95f30376

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾放資源檔、存檔與暫存檔的格式 | run 列出 resource_info/ 的全部檔案，並逐份讀過 | 修改 | 原寫「各遊戲資源檔的格式解析」，但資料夾裡也有存檔 FD2.SAV 與暫存檔 FD2.TMP |
| 載入與使用見 program_info/，數值、名稱與文字見 assets/ | repo program_info/_index.md；repo assets/_index.md | 修改 | 新增的指引，原文沒有寫 |

## L8-9 2:b09ad3e35d9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| overview.md 是資源檔一覽與共用格式，11 個 .DAT 都是 LLLLLL archive | repo resource_info/overview.md；run 逐檔讀 fd2_game_files/ 的開頭與位移表，11 個 .DAT 都以 LLLLLL 開頭，最後一個位移等於檔案大小 | 修改 | 原寫「11 個 LLLLLL DAT 統一格式 + FDICON.B24 + FD2.SAV 總覽」，改成說明何時該讀它 |
| codecs.md 涵蓋 RLE 4-op、24×24 圖塊、dialog-pixel、raw | repo resource_info/codecs.md；src src/gfx/blitspr.c:867 fd2_rle_blit_sprite；src src/gfx/blittile.c:550 fd2_tile_blit_24x24_passthrough；src src/gfx/blitspr.c:1114 fd2_decode_dialog_pixel_byte；src src/gfx/blitspr.c:1646 fd2_blit_sprite_raw_with_header | 修改 | 補上原本沒提到的 24×24 圖塊；刪掉 opcode 表等內容細節 |

## L13-14 2:e44afdff0a0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdtxt.md 說明各筆用途、控制碼與不會顯示的頁 | repo resource_info/fdtxt.md；data FDTXT.DAT[0]；src src/include/dialog.h:226-237 | 修改 | 原來列出筆數、頁數，並用「bytecode VM」「主角佔位／彩蛋台詞」等舊說法；不會顯示的頁也不只第 1–6 章的 6 頁，現在的文件列了 8 頁 |
| chinese_glyph_encoding.md 是 FDOTHER.DAT 第 4 筆的字模編號、點陣格式與對照表由來 | repo resource_info/chinese_glyph_encoding.md；data FDOTHER.DAT[4]；src src/include/rsrc.h:42 FDOTHER_CHINESE_FONT；src src/gfx/blitspr.c:1976-1984 fd2_blit_glyph_1bpp_with_outline | 修改 | 原寫「渲染管線、ET3 STDFONT.15 lookup」；繪製步驟的正本在 program_info/dialog.md |

## L18-21 4:ed01541b07b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdfield.md 說明地圖格子、戰場設定的四種資料與出場位置 | repo resource_info/fdfield.md；src src/rsrc/rsrc.c:355-364 fd2_load_chapter_battle_data；src src/include/field.h:114-118 | 修改 | 原用舊名 tile_event、char_spawn，改成文件現在的名稱 |
| fdshap.md 說明 33 組圖磚的圖與屬性 | repo resource_info/fdshap.md；src src/rsrc/rsrc.c:371-377 fd2_load_chapter_battle_data；run 讀 FDSHAP.DAT 的位移表，66 筆，每組 2 筆 | 修改 | 原寫「33 章 × 2 idx 對照」；33 組包含結局與序章的地圖，不是 33 章 |
| fdicon.md 是角色與單位的 24×24 地圖小圖 | repo resource_info/fdicon.md；data FDICON.B24+0x0-0x5；src src/rsrc/rsrc.c:226 fd2_load_map_sprites_to_cache | 修改 | 原寫「1680 個 icon，唯一非 LLLLLL 資源」；改寫用途，格式細節留在該文件 |
| fd2_tmp.md 是地圖小圖快取的暫存檔 | repo resource_info/fd2_tmp.md；src src/rsrc/rsrc.c:520 fd2_place_spawn_group_and_dump_tmp；src src/rsrc/rsrc.c:655-658 fd2_restore_map_sprite_cache_from_tmp | 修改 | 意思相同，「runtime swap 檔（dump）」改成白話 |

## L25-28 4:39e52e00d0f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| dato.md 是 80×80 頭像，每個 4 個畫格（嘴形與閉眼） | repo resource_info/dato.md；run 讀 DATO.DAT 136 筆各 4 個畫格的寬高，全部是 80×80；src src/dialog/dialog.c:317-333 fd2_portrait_blink_animation_step；src src/include/dialog.h:239-243 | 修改 | 原寫「portrait sprite × 4 view」；4 個是嘴形與閉眼的畫格，不是 4 種視角 |
| figani.md 是單位的全身姿勢動畫，用在戰鬥、法術、轉職與結局 | repo resource_info/figani.md；src src/include/anim.h:37-42；src src/anim/anicine.c:444-450 fd2_play_full_combat_cinematic；src src/anim/anispell.c:714-724 fd2_play_spell_cast_sequence；src src/anim/anispell.c:337-341 fd2_play_class_promotion_cinematic；src src/anim/aniend.c:819-822 fd2_play_final_chapter_30_ending | 修改 | 原寫「必殺技 / 召喚動畫 byte-stream」；一般攻擊、一般法術、轉職與結局也用它 |
| bg.md 是戰鬥與轉職演出的背景圖 | repo resource_info/bg.md；src src/anim/anicine.c:456 fd2_play_full_combat_cinematic；src src/anim/anispell.c:327-332 fd2_play_class_promotion_cinematic | 修改 | 原寫「320×100 cinematic / battle BG」；有 3 張尺寸不同，另有 10 筆 10×3 的空白圖 |
| tai.md 是右側單位腳下的地形底座圖 | repo resource_info/tai.md；src src/anim/anicine.c:640-656 fd2_play_char_intro_slide_in_anim；ghidra 0x29164 fd2_play_char_intro_slide_in_anim | 修改 | 原寫「前景 sprite 覆蓋層」是錯的；程式先畫底座、後畫單位，底座在單位之下 |

## L32-35 4:247eace637bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdother.md 說明逐筆用途與沒有使用的內容 | repo resource_info/fdother.md；src src/include/rsrc.h:38-121；run `python tools/rsrc_unresolved/verify_dead.py`，0x60、0x61、0x62 沒有任何地方載入 | 修改 | 原寫「3 個 confirmed_dead idx（含 9 個舊誤判回收）」，是流水帳與舊用詞 |
| ani.md 是片頭、標題、第 21 章隱藏關解鎖與結局的全螢幕動畫 | repo resource_info/ani.md；src src/anim/aniend.c:120,153-182,241 fd2_title_attract_and_main_menu；src src/anim/aniend.c:413 fd2_play_chapter_21_hidden_stage_unlock_cinematic；src src/anim/aniend.c:527 fd2_play_game_ending_cinematic | 修改 | 原寫「多 frame RLE delta 動畫序列」，看不出是什麼動畫 |
| title.md 是沒有用到的圖集，與 FDOTHER.DAT 第 0x07 筆相同 | repo resource_info/title.md；data TITLE.DAT[0]；data FDOTHER.DAT[7]；run 比較兩者逐 byte 相同，FD2.LE 中找不到「TITLE」字串；src src/anim/aniend.c:235 fd2_title_attract_and_main_menu | 修改 | 原寫「dead resource」，改用白話並補上與 FDOTHER.DAT 的關係 |
| fdmus.md 說明曲目用途與各章回合音樂 | repo resource_info/fdmus.md；src src/table/audtab.c:19,30；src src/audio/audio.c:34 fd2_set_bgm_track_with_fade | 修改 | 原寫「15 XMI + 5 placeholder」與「dispatcher」；播放流程的正本在 program_info/audio.md，曲目用途則沒提到 |

## L39-39 1:71d61dece7e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| save_format.md 說明戰場存檔、4 個 slot、加擾與 checksum | repo resource_info/save_format.md；src src/include/save.h:16,36,54-55,112-120；src src/save/save.c:146 fd2_save_compute_checksum；src src/save/save.c:231 fd2_save_crypt_buffer | 修改 | 原用舊稱「save header」「4-slot snapshot」；前段是一份完整的戰場存檔，不是檔頭 |

## L43-44 2:8769faf99ffa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩版只有 FDTXT、FDOTHER、FIGANI 三個資源檔不同 | repo resource_info/version_diff.md；run 逐檔比較 95 初版與 fd2_game_files/ 的 11 個 .DAT 與 FDICON.B24，只有這三個不同 | 保留 | |
| 差異是法術改名、字模編號、索爾與哈諾的姿勢圖 | repo resource_info/version_diff.md；run 逐筆比較：FDOTHER.DAT 只有第 4 筆不同，FIGANI.DAT 只有第 0x96–0x99 筆不同，第 0x99 筆是哈諾 | 修改 | 原來漏了哈諾；「字模逐字對照全表」改成文件現有的「新舊字模編號對照」 |

## L48-51 3:a592d74a1d96

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdother_dead 3 張是 FDOTHER.DAT 中沒有使用的圖，由 fdother.md 引用 | run 逐張看圖：小人物與數字、英文標題、密碼輸入錯誤；repo resource_info/fdother.md；run `python tools/rsrc_unresolved/verify_dead.py`，這三筆沒有任何地方載入 | 修改 | 原稱「殘留內容」；這裡只說明圖的來源，分類寫在 cut_content/code.md 的 C001a |
| verdiff_figani 4 張是兩版對照，由 version_diff.md 引用 | run 逐張看圖：索爾 3 張、哈諾 1 張，上排 95 版、下排 98 版；repo resource_info/version_diff.md | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| data inventory 的重生方式見 data_audit 的說明 | repo tools/program_analysis/_index.md:14；repo tools/program_analysis/data_audit/_index.md | 刪除 | 原是最後一節「全程式 data inventory」；它列的是執行檔中的資料，與資源檔格式無關，工具的索引已經有這一項 |
