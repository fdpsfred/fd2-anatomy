# cut_content/battle_assets.md

判斷者：agent
commit：87b9b4433

## L3-5 2:6ae9b539504a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔收什麼、各筆從 0 起算、名詞與格式的正本 | repo resource_info/_index.md；repo assets/spells.md；repo assets/proper_nouns.md；repo GLOSSARY.md；repo rebuild_info/records/_index.md | 保留 | |

## L11-16 5:f3214da74c7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C002.md；repo GLOSSARY.md | 保留 | |
| 位置是隨機半徑與隨機角度（0～359 度）算出的一點，再往上移 8 個像素；速度是隨機的 1～8 | ghidra 0x21DC1-0x21EA8 fd2_scatter_sprite_around_origin_with_random_offset；ghidra 0x501F8, 0x50200；src src/spell/spellcin.c:313-344 fd2_scatter_sprite_around_origin_with_random_offset | 保留 | |
| 光點把底下的像素換成換色表 3 的顏色，圖的值是 0 的像素不換 | ghidra 0x21CE3-0x21D0D fd2_animate_radial_scatter_rising_sprites；ghidra 0x4E473-0x4E480 fd2_blit_palette_remap_with_sprite_mask | 保留 | |
| 每格往上移動，縱座標小於 −10 就重新放置 | ghidra 0x21D6C-0x21D9D fd2_animate_radial_scatter_rising_sprites | 保留 | |
| 中心、圖號、半徑、格數、光點數與背景都是參數 | ghidra 0x21BE4-0x21C0E, 0x21C3E, 0x21C53, 0x21C86 fd2_animate_radial_scatter_rising_sprites | 保留 | |
| 能正常播完並返回，換亮的效果看得到 | run 以 unicorn 執行原版第 2 章戰場記憶體快照中的 0x21BD0，做法與觀察值見 C002 紀錄的「實跑」 | 保留 | |
| 沒有呼叫、跳躍或指標通往 0x21BD0；0x21DB2 只有 0x21C72、0x21D9D 呼叫，0x4E445 只有 0x21D0D 呼叫 | ghidra 0x21BD0, 0x21C72, 0x21D9D, 0x21D0D；run 掃描執行檔映像：全部重定位的目標沒有一個落在 0x21BD0～0x21EB0，逐 byte 嘗試的 32 位元相對呼叫與跳躍，也沒有一個從函式外指到 0x21BD0～0x21DAC | 保留 | |
| 前面是回復術的處理函式（法術 0x0E），後面是治療法術的光柱動畫 | ghidra 0x21BB9-0x21BCB；ghidra 0x21EB1 fd2_play_variant_b_slide_pre_effect；src src/spell/spellcin.c:469-480 fd2_play_variant_b_slide_pre_effect | 保留 | |
| 第 0x7D 格是 3×13，內容未壓縮，只有四個角的值是 0 | data FDOTHER.DAT+0x292D2-0x292FC | 保留 | |
| 它是第 0x06 條 230 格裡唯一大小等於寬×高加 4 的一格 | run 以 python 逐格比對 FDOTHER.DAT 第 0x06 條的 offset 表與每格的寬、高 | 保留 | |
| 依圖換亮的函式逐 byte 讀圖，不解壓縮 | ghidra 0x4E457-0x4E486 fd2_blit_palette_remap_with_sprite_mask | 保留 | |
| 其他讀這份圖集的程式都不會選到第 0x7D 格：戰鬥框 0x27～0x30、武器動畫腳本的格號最大 0x26、閃光 0x4A 與 0x4B、傳送門 0x72～0x7C、法術命中動畫的起始格加格數不含它 | ghidra 0x1E64D-0x1E672, 0x1E6CA-0x1E6F0, 0x1EB5B-0x1EBB4, 0x1EA63, 0x1CAD3, 0x1CAFA, 0x1CBD4, 0x222D9-0x222DE, 0x22489-0x2253C, 0x1C67B-0x1C688 | 保留 | |
| 可能是為治療類法術做的，用的圖是第 0x7D 格 | infer 依它在執行檔中的位置，以及唯一沒有壓縮的圖與它只能用沒有壓縮的圖相符，沒有直接證據 | 保留 | |

## L18-18 1:53c605552410

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖是細長的小光柱，深灰色是工具填的底色 | run `python tools/cut_content/media.py make battle_assets/c002-fdother-0x06-0x7d.png`，看圖；repo tools/media_convert/rules.md | 保留 | |

## L22-27 5:b8cb07a2090f

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C004.md；repo GLOSSARY.md | 保留 | |
| 第 38 號背景是 320×100 的草原，第 45 號是 320×100 的城門木橋，都是完整的圖 | data BG.DAT[38]；data BG.DAT[45]；run `python tools/media_convert/convert.py BG.DAT 38` 與 `BG.DAT 45`，轉成 PNG 後看圖 | 保留 | |
| 同編號的平台是 155×42 的草地與 154×42 的木板 | data TAI.DAT[38]；data TAI.DAT[45]；run `python tools/media_convert/convert.py TAI.DAT 38` 與 `TAI.DAT 45`，轉成 PNG 後看圖 | 保留 | |
| BG.DAT 的檔名字串有 16 處引用，分布在 6 個函式；TAI.DAT 的有 6 處引用。每一處都是傳給載入函式的引數 | ghidra 0x52381 data_fd2_string_resource_filename_bg_dat；ghidra 0x52393 data_fd2_string_resource_filename_tai_dat | 保留 | |
| 戰鬥的背景與平台編號來自所站圖磚的屬性、每章預設值，或結局對打指定的值 | ghidra 0x28B61-0x28C4B, 0x28CBD-0x28CCC, 0x28D97-0x28DA2 fd2_play_full_combat_cinematic；src src/anim/anicine.c:400-443 fd2_play_full_combat_cinematic | 保留 | |
| 法術的編號來自施法者或目標所站的圖磚，或每章預設值 | ghidra 0x2A8B0-0x2A93A fd2_play_spell_cast_sequence；ghidra 0x2B5F5-0x2B650 fd2_resolve_terrain_for_aoe_targets | 保留 | |
| 劍技的編號來自施法者的圖磚與目標的地形，召喚與直線範圍道具來自使用者的圖磚 | ghidra 0x27859-0x278C5 fd2_execute_special_attack_skill；ghidra 0x28046-0x28078 fd2_execute_summon_spell_cast；ghidra 0x28822-0x28894 fd2_play_figani_char_intro_animation | 保留 | |
| 其餘的載入都是立即數：背景 0、1、2，平台 3 | ghidra 0x28DAF-0x28DF0 fd2_play_full_combat_cinematic；ghidra 0x278F4-0x27931 fd2_execute_special_attack_skill；ghidra 0x2A30F-0x2A348 fd2_play_class_promotion_cinematic；ghidra 0x28833-0x2883C fd2_play_figani_char_intro_animation；src src/anim/aniend.c:796-797 fd2_play_final_chapter_30_ending | 保留 | |
| 每章預設值只有 0 與 3 | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table；src src/table/chtab2.c:146-149 data_fd2_chapter_combat_cinematic_default_terrain_table | 保留 | |
| 結局的 20 個編號沒有 38 與 45，而且指定編號的變數只有兩處寫入：從這張表取值，或設成 1 | ghidra 0x52604-0x52617；ghidra 0x2C2A0 fd2_play_game_ending_cinematic；ghidra 0x28EF1 fd2_play_full_combat_cinematic | 保留 | |
| 33 組圖磚屬性表的每一筆（包括地圖沒有放的圖磚）都沒有地形編號 38 與 45 | run 用 python 讀 FDSHAP.DAT 第 1、3、…、65 筆，逐筆統計位移 +2 的 byte，38 與 45 都是 0 筆；data FDSHAP.DAT[15] | 保留 | |
| 屬性表的指標只在載入圖磚組的三處寫入；走路範圍與尋路的函式只讀它的內容 | ghidra 0x1026B fd2_load_save_and_init_engine；ghidra 0x1096F fd2_load_chapter_battle_data；ghidra 0x24A87 fd2_chapter_23_end；ghidra 0x4E17B fd2_flood_fill_neighbor_step；ghidra 0x4E33D fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 第 8 章的地圖在城門前有一座跨過水面的木橋，7 格寬、12 格長，共 84 格，地形編號全部是 44；這張地圖沒有其他格子用 44 | data FDFIELD.DAT[21]；data FDSHAP.DAT[15]；run 用 python 依 FDFIELD.DAT 第 21 筆與 FDSHAP.DAT 第 14、15 筆拼出地圖並列出每格的地形編號：x 11～17、y 9～20 都是 44，全圖的 44 也是 84 格 | 保留 | |
| 第 44 號背景是城鎮，另外只有第 5 章的地圖使用 | data BG.DAT[44]；run 同上的屬性表統計，44 只出現在第 5、8 章的圖磚組 | 保留 | |
| 第 45 號原本是給第 8 章的木橋用的 | infer 畫面內容（木橋、水面、城門）與地圖相符，沒有直接證據，正文標明是推論 | 保留 | |
| 第 38 號與第 49 號背景有 19357 點相同（全圖 32000 點），最下面 26 列完全相同 | run 用 python 比對兩張轉出的 PNG；data BG.DAT[38]；data BG.DAT[49] | 保留 | |
| 第 49 號用在第 3、4、7、9、11、12、14、15、19、21 章的地圖 | run 同上的屬性表統計，並以 FDFIELD.DAT 的格子確認這 10 張地圖都有放 | 保留 | |
| 選用背景的規則寫在 bg.md | repo resource_info/bg.md | 保留 | |
| 橋上顯示的是第 44 號的城鎮，見 known_bugs.md | repo program_info/known_bugs.md | 改成連結 | 原在這裡重複成因（84 格都指定第 44 號、可能差了一號）；正本是 known_bugs.md 第 53 項 |

## L29-29 1:fe0882ee9686

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 38 號是無樹的草原與草地平台 | run `python tools/cut_content/media.py make battle_assets/c004-bg-38.png`，看圖，同樣看過 c004-tai-38.png | 保留 | |

## L31-31 1:fe4a1fc9e2cf

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 45 號是城門前的木橋與木板平台 | run `python tools/cut_content/media.py make battle_assets/c004-bg-45.png`，看圖，同樣看過 c004-tai-45.png | 保留 | |

## L33-33 1:6b8605a513cb

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 44 號是城鎮，第 49 號是有樹林的草原 | run `python tools/cut_content/media.py make battle_assets/c004-bg-44.png`，看圖，同樣看過 c004-bg-49.png | 保留 | |

## L37-42 5:87ecb1a73b11

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C012.md；repo GLOSSARY.md | 保留 | |
| 繪字函式在背景色不是 0 時先填 16×16 的背景，接著比較字模編號，等於 0x0A 就跳到結尾，不讀字模也不畫筆畫 | ghidra 0x4EA70-0x4EA9E, 0x4EAE3-0x4EAE5 fd2_blit_glyph_1bpp_with_outline；src src/gfx/blitspr.c:1865 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 這是函式中唯一的字模編號比較，其他編號（包括 B～Z）一律乘 0x20 取字模來畫 | ghidra 0x4EA96-0x4EAE1 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 字模第 0x0A 格是完整的「A」，下一格是「B」 | data FDOTHER.DAT+0xB937-0xB976；run 用 python 把這兩格的位元印成 16×16 的點陣後閱讀，再用 `tools/media_convert/convert.py FDOTHER.DAT 0x04 0x0a` 轉成圖確認 | 保留 | |
| 字模編號 0x0A 在 34 筆 1,016 頁中只出現一次，在第 0 筆第 0 頁；那一頁的內容是編號 0～35 依序各一個 | data FDTXT.DAT+0x5BC-0x605；run 用 python 逐頁讀到結束碼，跳過說話者控制碼的運算元後統計每個字模編號 | 保留 | |
| 繪字函式只有兩個呼叫點，都在顯示文字的函式裡，一個畫數值，一個畫文字頁的字；沒有其他指標或跳躍指到它 | ghidra 0x16119, 0x16477 fd2_display_dialog_scene；ghidra 0x4EA2A | 保留 | |
| 字型的指標只在啟動時設定，並由上述兩個呼叫點讀取，沒有別的程式另外畫這些字 | ghidra 0x25CCD, 0x25CE0 main；ghidra 0x16113, 0x16471 fd2_display_dialog_scene | 保留 | |
| 數值以 %d 轉成十進位字串，每個字元減去 0x30 當編號；數字得到 0～9，負號得到 -3，都不會是 10 | ghidra 0x160AE-0x16119 fd2_display_dialog_scene；ghidra 0x5014C | 保留 | |
| 顯示文字的函式收到的文字只有共用文字與目前地圖的文字兩種來源；共用文字的頁碼沒有一個是 0 | run 用 `tools/cut_content/` 的 `program.py` 與 `rules_text.py` 列出 296 個呼叫點的文字來源與頁碼：立即數沒有 0，算出來的頁碼依規則最小是 1，用到共用文字的有 90 個，其餘 206 個用目前地圖的文字 | 保留 | |
| 嵌在另一頁裡的共用文字，頁碼取自兩個變數；寫入的值都是名稱編號加上至少 1 的固定值，所以也不會是第 0 頁 | ghidra 0x191E3, 0x1AC8E, 0x1E38F, 0x2F215, 0x2F38C, 0x2F6A8, 0x2F7AF, 0x2F938, 0x2FB18, 0x30ED8, 0x314B4, 0x3164F, 0x31E1B, 0x355C0, 0x1937B；src src/ui_menu/promote.c:534 | 保留 | |
| 現在的文字用的空白字是編號 0xB5，圖形全空，出現 2,809 次 | data FDOTHER.DAT+0xCE97-0xCEB6；run 同一次 python 統計 | 保留 | |
| 跳過編號 0x0A 可能是把它當成空白字的約定 | infer 它緊接在 0～9 之後，處理結果等於畫一格空白，而遊戲會用同一個函式畫數值，但沒有任何資料用它當空白，所以無法證實 | 保留 | |
| 清單是 C060，在 story.md | repo rebuild_info/records/cut_content/C060.md；data FDTXT.DAT+0x5BC | 保留 | |
| 可能來自一代，判斷不出來 | infer 沒有一代的資料可以對照 | 保留 | |
| 清單的全文在 C060 | repo cut_content/story.md；data FDTXT.DAT+0x5BC | 保留 | |

## L44-44 1:3f5651a1a276

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖是字母「A」 | run `python tools/cut_content/media.py make battle_assets/c012-fdother-0x04-0x0a.png`，看圖 | 保留 | |

## L48-62 12:f5f85ed9a327

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C021.md；repo GLOSSARY.md | 保留 | |
| 32 格的圖形都完整，與其他格都不相同 | data FDOTHER.DAT+0xB937；data FDOTHER.DAT+0xDA37；data FDOTHER.DAT+0x11CF7；data FDOTHER.DAT+0x11D37；data FDOTHER.DAT+0x12DB7；data FDOTHER.DAT+0x187B7；run 用 python 把 32 格印成 16×16 的點陣圖，逐格看過，並與全部 1,824 格逐 byte 比較 | 保留 | |
| 這 32 個字只出現在這十頁 | data FDTXT.DAT+0x5BC；data FDTXT.DAT+0xDD6；data FDTXT.DAT+0xDDA；data FDTXT.DAT+0x2F46；data FDTXT.DAT+0x3634；data FDTXT.DAT+0x467C；data FDTXT.DAT+0x49DE；data FDTXT.DAT+0x55EC；data FDTXT.DAT+0x62A8；data FDTXT.DAT+0x17A78；run 用 python 逐頁讀完 34 筆 1,016 頁，列出每個字模編號出現的頁 | 保留 | |
| 字型的指標在啟動時設定，之後只有顯示文字的函式用它畫字，一處畫數值，一處畫文字頁的字 | ghidra 0x25CCD, 0x25CE0 main；ghidra 0x16113, 0x16471 fd2_display_dialog_scene；src src/dialog/dialog.c:165 | 保留 | |
| 數值先轉成十進位字串，每個字元減去 0x30 當字模編號，所以只會用到數字的字 | ghidra 0x160AE-0x16119 fd2_display_dialog_scene | 保留 | |
| 顯示文字的函式只收到兩種文字：全遊戲文字與目前地圖的文字 | run 用 `tools/cut_content/program.py` 列出 296 個呼叫點的第一個引數，90 個是前者，206 個是後者 | 保留 | |
| 全遊戲文字的第 0、0x132、0x133 頁沒有以固定頁碼顯示的地方；算出來的頁碼是編號加上至少 1 的固定值，不會是 0 | run 用同一個工具列出全部呼叫點的頁碼與嵌入頁兩個變數的寫入點；ghidra 0x16067, 0x1609D fd2_display_dialog_scene | 保留 | |
| 道具名的頁碼是道具編號加 0xB5，所以第 0x132、0x133 頁是道具 0x7D、0x7E 的名稱 | ghidra 0x1857B-0x18587 fd2_render_inventory_item_grid | 保留 | |
| 沒有人帶著道具 0x7D、0x7E，也沒有取得途徑 | run 用 python 查過每張地圖的全部出場紀錄（攜帶與掉落）、寶箱與埋藏物、商店清單、角色初始道具、事件給予的道具，都沒有這兩個編號 | 保留 | |
| 第 1～6 章的六頁與第 28 章第 1 頁，沒有被該章的開場、事件或結束處理顯示 | run 列出以目前地圖的文字顯示第 0xA、5、8、7、1 頁的每一個呼叫點，與各章會執行的函式對照，沒有一個在對應的章節執行；src src/field/chinit.c:1262-1293 fd2_chapter_28_init | 保留 | |
| 第 28 章開場只顯示第 0 頁，接著放置敵人 | ghidra 0x33D75-0x33DA3 | 保留 | |
| 擊倒單位時顯示的頁碼來自出場紀錄；這七章的出場紀錄沒有一筆指到那七頁 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；run 用 python 列出這七章所有掉落種類是 3 的出場紀錄，頁碼是第 1 章 8、第 2 章 0xB～0x10、第 3 章 9 與 5、第 4 章 6，其餘三章沒有 | 保留 | |
| H、M、P 另外出現在其他文字頁，不在這 32 格裡 | run 逐頁統計，全遊戲文字第 0x1E7、0x1ED、0x1EE 頁用到它們 | 保留 | |
| 字型編號等於字在文字檔中第一次出現的順序 | run 用 python 從第 0 筆第 0 頁依序讀到最後，第一次出現的編號依序是 0～1,823，沒有例外 | 保留 | |
| 這 32 個字是跟著那十頁文字進來的 | infer 編號與第一次出現的順序完全一致，而且這些字沒有別的用處 | 保留 | |
| 表中的字與格號 | repo assets/tables/glyph_id_to_character.csv；data FDOTHER.DAT+0xDA37 | 保留 | |
| 十頁分屬 C060、C017、C081、C025 | repo rebuild_info/records/cut_content/C060.md；repo rebuild_info/records/cut_content/C017.md；repo rebuild_info/records/cut_content/C081.md；repo rebuild_info/records/cut_content/C025.md；data FDTXT.DAT+0x5BC | 保留 | |
| 「A」即使出現在會顯示的文字裡也不會畫 | ghidra 0x4EA96-0x4EA9E fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 可能來自一代，判斷不出來 | infer 沒有一代的資料可以對照 | 保留 | |
| 十頁的全文在 C060、C025、C017、C081 四條 | repo cut_content/story.md；repo cut_content/items.md；run `python tools/cut_content/media.py check`，把遊戲檔的這十頁與四條的文字逐字比對 | 保留 | |

## L64-64 1:c012dc559bf7

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 個字依上表的順序排列 | run `python tools/cut_content/media.py make battle_assets/c021-fdother-0x04.png`，看圖，逐字對過上表；repo assets/tables/glyph_id_to_character.csv | 保留 | |

## L68-73 5:f78b51cc80d8

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C042.md；repo GLOSSARY.md | 保留 | |
| 敵方的效果圖編號表有 10 項，第 8 項（聖光彈）是 0x1E；我方與友軍的表第 8 項是 0x1C | ghidra 0x525C2-0x525CB；ghidra 0x525B9-0x525C1；src src/anim/anispell.c:591-616 fd2_play_spell_cast_sequence | 保留 | |
| 施法者的陣營是 0（敵方）時查敵方的表，其他查另一張，再用查到的編號載入 FDOTHER.DAT | ghidra 0x2AAB2-0x2AAE8 fd2_play_spell_cast_sequence | 保留 | |
| 敵方的表只有這個函式讀取 | ghidra 0x2A79A, 0x2A79F fd2_play_spell_cast_sequence；run 以 Ghidra 列出 0x525C2 的全部引用 | 保留 | |
| 我方第 0x1C 條的四種光束，三種碰到畫面右緣，第四種（第 24、25 格）只碰到下緣；敵方第 0x1E 條的四種都從左緣開始 | data FDOTHER.DAT[0x1C]；data FDOTHER.DAT[0x1E]；run 以 python 讀出各組前兩格的位置與大小 | 修改 | 原把我方的光束都寫成從右邊飛來 |
| 第 0x1E 條有 32 格；光束那兩格（每組第 0、1 格）尖端朝右，第 0x1C 條前三組的尖端朝左、第四組朝上；兩條沒有內容相同的格 | data FDOTHER.DAT[0x1E]；data FDOTHER.DAT[0x1C]；run 用 convert.py 把兩條的 64 格全部轉成 PNG 查看，並用 python 逐格比對 | 保留 | |
| 聖光彈的動畫程式不分陣營，16 個光彈各播一組 8 格，起始格是 0、8、16、24，所以 32 格都會用到；音效是取樣 1（第 0 格）與 2（第 4 格） | ghidra 0x274B0-0x275D5 fd2_tick_cast_anim_holy_bolt；src src/anim/anisummn.c:352-399 fd2_tick_cast_anim_holy_bolt | 保留 | |
| 施法者出手的那一格播放同一個音效庫的取樣 0，不分陣營 | src src/anim/anicine.c:1169-1184 fd2_play_figani_animation_loop | 修改 | 素材原本漏列第 0 個取樣 |
| 音效庫依法術編號決定，不分陣營，聖光彈是 0x59 | ghidra 0x2AA28-0x2AA40 fd2_play_spell_cast_sequence；src src/anim/anispell.c:617-629 fd2_play_spell_cast_sequence | 保留 | |
| 電腦在法術編號小於 0x0A 而且遊戲速度是一般時播放全螢幕演出 | ghidra 0x153DE-0x15400 fd2_execute_ai_offensive_spell | 保留 | |
| 這個演出只有玩家選單與電腦施法兩個呼叫點 | ghidra 0x1D43C fd2_spell_selection_menu_main；ghidra 0x15400 fd2_execute_ai_offensive_spell | 保留 | |
| 33 張地圖的 1887 筆出場紀錄中，會聖光彈的只有第 18 章第 0 筆：約拿，陣營是友軍 | data FDFIELD.DAT+0x1C874；run 用 python 逐筆讀陣營與法術欄（紀錄 +0x0D 起 4 byte）的第 8 個位元 | 保留 | |
| 出場單位的法術直接取自出場紀錄 | src src/battle/btl_init.c:235-237 fd2_init_runtime_char_for_battle | 保留 | |
| 戰鬥中新增法術只有升級這一處；敵方單位攻擊得不到經驗值，因為攻擊的經驗值只在攻擊者是玩家陣營時計算，電腦施法與使用道具後則把待領的經驗值清成 0 | ghidra 0x1E39A fd2_process_xp_and_level_up_for_char；ghidra 0x1EFD2-0x1EFD9 fd2_execute_attack_damage_calculation；ghidra 0x2A209-0x2A210 fd2_calculate_combat_hit_outcome；ghidra 0x1546A fd2_execute_ai_offensive_spell；ghidra 0x152FD fd2_execute_ai_item_use | 保留 | |
| 事件函式中改寫單位陣營的只有第 1 章與第 9 章各一處，都改成友軍 | ghidra 0x343F6 fd2_chapter_event_handler_04__ch1_hawat_berserk；ghidra 0x34AD6 fd2_chapter_event_handler_1e__ch9_laiten_defeat；run 在 Ghidra 搜尋寫入位移 6 的全部 MOV | 保留 | |
| 結局演出也會把單位設成敵方，但那裡不呼叫施法演出 | ghidra 0x2C25E fd2_play_game_ending_cinematic；run 以 Ghidra 列出施法演出的全部呼叫點 | 保留 | |
| 讓敵人會聖光彈後，原版會載入第 0x1E 條並把整段動畫播完，傷害也正常 | run 見 C042 紀錄的「實跑」 | 保留 | |
| 火炎術到聖光彈的 9 個法術，敵我兩張表各有一份圖 | ghidra 0x525B9-0x525CB；src src/include/rsrc.h:55-78 | 保留 | |
| 敵方版本是跟著成對製作、最後沒有分配給敵人 | infer 9 個法術都有成對的圖，而出場紀錄沒有會聖光彈的敵人，但沒有說明文件可以對照 | 保留 | |

## L75-75 1:3f63279e6b3a

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種輪流出現、前後重疊，一共 16 道 | src src/anim/anisummn.c:352-399 fd2_tick_cast_anim_holy_bolt | 保留 | |
| 32 格是四種光束，每種 8 格：光束兩格、光球、爆開、散開四格；光束從左邊來 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x1e.png`，看圖，逐格看過 | 保留 | |

## L77-77 1:8a448b644a69

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 我方施放的 32 格，排法相同；第四種從下方飛來 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x1c.png`，看圖，逐格看過 | 保留 | |

## L79-79 1:0d55192a5b4d

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個取樣各在什麼時候播放 | run `python tools/cut_content/media.py make battle_assets/c042-fdother-0x59-0.wav battle_assets/c042-fdother-0x59-1.wav battle_assets/c042-fdother-0x59-2.wav`，以 python 的 wave 讀出長度 0.60、0.38、0.41 秒；src src/anim/anicine.c:1169-1184 fd2_play_figani_animation_loop；src src/anim/anisummn.c:352-399 fd2_tick_cast_anim_holy_bolt；data FDOTHER.DAT[0x59] | 保留 | |

## L83-88 5:6538a1330548

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C047.md；repo GLOSSARY.md | 保留 | |
| 第 337 筆是形態 0x70（機甲突擊兵）的攻擊圖，共 20 格，沒有另外播放的前段 | data FIGANI.DAT[337]；src src/anim/anicine.c:445-466；repo assets/proper_nouns.md:100 | 保留 | |
| 第 19 格的停留次數、命中標記、音效都是 0 | data FIGANI.DAT+0xc1b3a2-0xc1b3aa | 保留 | |
| 第 0～18 格的停留次數都是 2 | data FIGANI.DAT[337]；run 用 python 讀 20 格的格頭 | 保留 | |
| FIGANI.DAT 全部 2118 格中，停留次數是 0 的只有這一格 | run 用 python 逐筆逐格讀格頭的第 6 個 byte | 保留 | |
| 第 19 格與待機圖只差 6 個像素，位置在 x=299、y=111～129；第 18 格與待機圖差 46 個像素 | data FIGANI.DAT[336]；data FIGANI.DAT[337]；run 用 convert.py 轉成 PNG，依格頭的座標擺好後逐像素比對，並看過 20 格的圖 | 保留 | |
| 戰鬥迴圈先拿停留次數與已畫的次數比較，不大於就跳到下一格；畫圖與等待都在比較之後，每畫一次等 1 個時鐘單位 | ghidra 0x297C8-0x297D0, 0x29A2E-0x29A44, 0x29B27-0x29B2E, 0x29707 fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:938 fd2_execute_combat_hit_cinematic | 保留 | |
| 結局的對打中，機甲突擊兵只在下排的第 9 場；下排攻擊時是第二次呼叫，播到最後一個命中格就返回，最後的命中格是第 16 格 | ghidra 0x525DC-0x52603, 0x29B27-0x29B47；data FIGANI.DAT+0xc156f9-0xc15701；src src/anim/aniend.c:491-498 | 保留 | |
| 讀取 FIGANI.DAT 的函式只有戰鬥、轉職、施法、特技、召喚、電腦使用直線道具與結局的隊員介紹 | ghidra 0x28C67, 0x28C88, 0x28C9F, 0x28D1E, 0x2A385, 0x2A3A3, 0x2A9E9, 0x2AA08, 0x2AA4F, 0x2AA98, 0x279F0, 0x27A0F, 0x27A7C, 0x28858, 0x28871, 0x280EE, 0x28107, 0x2C63A, 0x2C650 | 保留 | |
| 機甲突擊兵的 78 筆出場紀錄全部是敵方，都沒有法術，道具只有光束槍與重裝甲，兩者都沒有使用效果；所以不會施法、召喚或使用直線道具 | data FDFIELD.DAT[67]；data FDFIELD.DAT[76]；data FDFIELD.DAT[79]；data FDFIELD.DAT[82]；data FDFIELD.DAT[85]；ghidra 0x609AF-0x609C5, 0x612D9-0x612EF；run 用 python 讀 33 張地圖的出場紀錄 | 保留 | |
| 轉職與隊員介紹只針對我方的角色，機甲突擊兵不是我方的形態 | src src/anim/aniend.c:805-825；repo assets/enemies.md:71 | 保留 | |
| 戰鬥演完、離開戰鬥畫面之前，會用雙方待機圖的第 0 格重畫一次 | ghidra 0x28F1F-0x28FB9 fd2_play_full_combat_cinematic；src src/anim/anicine.c:538-549 fd2_play_full_combat_cinematic | 保留 | |
| 可能是漏填、填錯或刻意省略，分不出是哪一種 | infer 依 2118 格中唯一的 0，以及這一格與待機圖幾乎相同推測，沒有製作資料可以對照 | 保留 | |

## L90-90 1:d14c75eada40

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 上是第 18 格、下是第 19 格，差別只在最右邊的火光，第 19 格只剩 6 個點 | run `python tools/cut_content/media.py make battle_assets/c047-figani-337.png`，看圖，並以 python 與待機圖逐點比對；repo rebuild_info/records/cut_content/C047.md | 保留 | |

## L92-92 1:9eb6f976ae46

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 機甲突擊兵的待機圖 | run `python tools/cut_content/media.py make battle_assets/c047-figani-336-0.png`，看圖 | 保留 | |

## L96-101 5:08ec00283c63

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C063.md；repo GLOSSARY.md | 保留 | |
| 起點表有 30 項：第 0～3 項是 0x20，第 8 項是 0xC8；第 0x0E～0x11、0x14～0x16、0x19～0x1B 項共 10 項是 0x10；第 4～7、9～0x0D、0x12、0x13、0x17、0x18、0x1C、0x1D 項共 15 項是 0x08 | ghidra 0x52006-0x52023；data FD2.EXE+0x51e06-0x51e23 | 保留 | |
| 法術編號與名稱的對應 | src src/include/common.h:605-635 | 保留 | |
| 函式把整張表複製到堆疊，以法術編號取出 1 byte 當色帶的起點，讀取前沒有檢查編號 | ghidra 0x1CD28-0x1CD3A, 0x1CDE9-0x1CDF9 fd2_animate_spell_overlay_blink | 保留 | |
| 這張表只有這個函式讀取 | ghidra 0x1CD33, 0x1CD38 fd2_animate_spell_overlay_blink；run 在 Ghidra 搜尋運算元落在 0x52000～0x5202F 的全部指令，指到表內的只有 0x1CD33 | 保留 | |
| 播放 10 格，輪替量是 7 減去格號除以 8 的餘數 | ghidra 0x1CD9C, 0x1CDD3-0x1CDE8 fd2_animate_spell_overlay_blink | 保留 | |
| 每個像素的顏色是（原色號＋輪替量）的低 3 位元加上起點 | ghidra 0x4DC46-0x4DC4E, 0x4DC6A-0x4DC71 fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 色帶閃爍只有三個呼叫處：使用道具、攻擊法術的共用處理，以及後者一份沒有呼叫者的複本 | ghidra 0x20F9B, 0x21263, 0x212F5, 0x212B9；run 用 python 從程式區的每個 byte 起試算相對呼叫與跳躍，指到 0x1CD17 的只有這三處，Ghidra 沒有指標引用它，0x212B9 的引用是 0 筆 | 保留 | |
| 攻擊法術的共用處理只收到編號 0、1、2、3、8 | ghidra 0x21218-0x2121E, 0x2135D-0x2135F, 0x21376-0x21378, 0x2138F-0x21391, 0x214A6-0x214A8；run 同一支程式試算，指到 0x21227 的只有 0x2121E，指到 0x2121A 的只有這四個跳躍 | 保留 | |
| 編號小於 9 的法術，玩家施放時一律是全螢幕演出；電腦只有在速度設定不是 0（快速模式）時才查處理函式表、在地圖上演出 | ghidra 0x1D414-0x1D43A, 0x1D479 fd2_spell_selection_menu_main；ghidra 0x153DE-0x153F0, 0x1541F fd2_execute_ai_offensive_spell | 保留 | |
| 道具只有使用效果 0x14、0x18 會播放，法術編號取自道具表的使用參數 | ghidra 0x20CB5-0x20CC0, 0x20F5F-0x20F9B fd2_apply_use_effect_dispatch | 保留 | |
| 215 種道具中使用效果是 0x14、0x18 的只有炎龍劍（參數 2）、魔法杖（0）、龍之杖（2）、光束炮（3） | ghidra 0x602AD-0x615FD；run 用 python 從 FD2.EXE 逐筆讀出道具表；src src/include/common.h:130-130；src src/include/common.h:175-175；src src/include/common.h:179-179；src src/include/common.h:198-198 | 保留 | |
| 第 0x10～0x17 色與第 0x20～0x27、0xC8～0xCF 色都是由淺到深的 8 色；第 0x08～0x0F 色是灰、橘、紅與五個藍 | data FDOTHER.DAT+0x1be-0x1ed；data FDOTHER.DAT+0x206-0x21d；data FDOTHER.DAT+0x3fe-0x415 | 保留 | |
| 照四種起點上色的樣子：0x20 紅、0xC8 淡藍、0x10 灰綠都看得出立體感，0x08 是大片藍色夾雜紅與橘 | run 用 python 依上述算式把 FDICON.B24 形態 0、1、2、5 的第 0 格以四種起點重新上色（輪替量 5），轉成 PNG 觀看 | 保留 | |
| 戰場用的調色盤是 FDOTHER.DAT 第 0x00 筆；地圖上循環變色的只有第 0xE0～0xEF 色 | src src/life/main.c:236-239 fd2_main_menu_dispatcher；src src/life/main.c:259-262 fd2_main_menu_dispatcher；src src/gfx/palette.c:16-22 | 保留 | |
| 灰綠色是特地選的 | infer 0x10 對準一段完整的 8 色深淺變化，沒有直接證據 | 保留 | |
| 兩種施法方式寫在 spell.md | repo program_info/spell.md | 保留 | |

## L105-110 5:b1a2612f38a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C067.md；repo GLOSSARY.md | 保留 | |
| 這一格寬 24、高 20，圖案是彎起的手臂，藍底橘框 | data FDOTHER.DAT+0x1CA68-0x1CC4B；run `python tools/media_convert/convert.py FDOTHER.DAT 5 0x3A`，看輸出的圖 | 保留 | |
| 前三格與後五格的大小相同；藍底的幾格用的是同一組五個顏色 | data FDOTHER.DAT+0x1C4BC-0x1D5BF；run 以 python 統計第 0x37～0x3F 格的像素值，第 0x37～0x3D 格都只有 73、74、77、197、199，第 0x3E、0x3F 格的 74 換成 34（紅底） | 保留 | |
| 同樣的圖在遊戲檔中只有這一份 | run 以 python 在遊戲檔資料夾的每個檔案搜尋這一格的 480 個像素 byte，只有 FDOTHER.DAT 的這一處 | 保留 | |
| 狀態畫面的圖示迴圈只跑 0～2，畫第 0x37～0x39 格，依序對應中毒、麻痺、封咒的剩餘回合 | ghidra 0x18271-0x182AB fd2_render_full_char_stat_panel；src src/gfx/rndstat.c:251-258 fd2_render_full_char_stat_panel | 保留 | |
| 道具類別圖示只會是第 0x3B、0x3C、0x3D 格，道具欄裡裝備中的再加 3；武器用第 0x3B 格 | ghidra 0x184F4-0x18510, 0x1874A-0x18758 fd2_render_inventory_item_grid；ghidra 0x2DC98-0x2DCAA, 0x2DF50-0x2DF5E fd2_render_shop_item_grid | 保留 | |
| 其他使用這份圖集的地方也不會選到第 0x3A 格 | ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；run 以 Ghidra 列出這個指標的所有讀取點，逐一對照 src/ 中的格號：固定的格號都不是 0x3A，會變動的格號是箭頭、血條、數字、倒下動畫、橫幅、浮動數字與加減號，範圍都不含 0x3A | 保留 | |
| 程式中沒有把 0x3A 當格號的指令 | run 以 Ghidra 搜尋運算元含 0x3a 的指令，遊戲程式中當數值用的只有 0x23DE8（過場編號）與 0x2C220（FDOTHER.DAT 的筆號）；ghidra 0x23DE8 fd2_chapter_18_end；ghidra 0x2C220 fd2_play_game_ending_cinematic | 保留 | |
| 角色資料的狀態只有六種，每回合倒數的迴圈也只跑六個 | ghidra 0x1A97A-0x1A9A8 fd2_tick_status_effects_and_show_messages；src src/include/common.h:359-366 status_slot | 保留 | |
| 六種狀態之後的 9 個 byte 沒有用途，沒有第七種狀態的欄位 | src src/include/common.h:680-700 runtime_char；run 在 src/ 搜尋 `reserved_28`，只有定義；run 以 Ghidra 搜尋運算元含「+ 0x28]」的指令，沒有從角色資料讀寫這個位移的 | 保留 | |
| 攻擊、防禦、速度提升時，狀態畫面改用黃色數字（第 0x77 格起） | ghidra 0x180F5-0x1811A, 0x18122-0x18147, 0x1816C-0x181AD fd2_render_full_char_stat_panel | 保留 | |
| 可能是能力提升的狀態圖示，也可能是道具類別的圖示 | infer 依圖案與它在圖集中的位置推測，沒有程式或資料可以佐證 | 保留 | |

## L112-112 1:c52fa74df143

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個圖示的順序與內容 | run `python tools/cut_content/media.py make battle_assets/c067-fdother-0x05.png`，看圖；repo rebuild_info/records/cut_content/C067.md | 保留 | |

## L116-121 5:e0e0afd4df10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C070.md；repo GLOSSARY.md | 保留 | |
| 這個函式是法術動畫處理表的第 7 項，也就是神雷術；沒有別的地方引用它 | ghidra 0x523D5；src src/table/btltab.c:266；run 在 Ghidra 查 0x272B8 的 xref，只有 0x523D5 一筆 | 保留 | |
| 開始時的迴圈跑 4 次，把第 i 道的格數設為 −3 × i、位置編號設為 i；第四道因此是 −9 與 3 | ghidra 0x27310-0x27331 fd2_tick_cast_anim_divine_thunder；src src/anim/anisummn.c:243-248 fd2_tick_cast_anim_divine_thunder | 保留 | |
| 更新與繪製的迴圈只跑 3 次，格數與位置都以迴圈的編號存取 | ghidra 0x273A8, 0x273C9-0x2742F, 0x27434-0x27465, 0x27478 fd2_tick_cast_anim_divine_thunder；src src/anim/anisummn.c:268-300 fd2_tick_cast_anim_divine_thunder | 保留 | |
| 第四道的兩個值（0x540A3、0x540B3）沒有別的指令存取 | run 用 `tools/cut_content/program.py` 讀出 FD2.LE 的 7940 筆重定位，沒有一筆的目標是這兩個位址，而目標是 0x54097 的 9 筆與 0x540A7 的 3 筆全在這個函式，除了開始時的兩筆寫入，都在只跑 3 次的迴圈裡。Ghidra 對這兩個位址的 xref 也是 0 筆 | 保留 | |
| 前面相鄰的陣列屬於轟雷術，索引都小於 5，不會越界碰到這裡 | ghidra 0x26F0E, 0x26F90, 0x2719A, 0x27224 fd2_tick_cast_anim_thunderclap | 保留 | |
| 十個位置的第四個是往右 20 點；敵方施放時每個位置再往右 130 點 | ghidra 0x52511, 0x272F2-0x27305；src src/anim/anisummn.c:234-241 fd2_tick_cast_anim_divine_thunder | 保留 | |
| 迴圈內只對第一、二道播放音效，第三道以後都沒有 | ghidra 0x27486-0x27498, 0x273B4-0x273C1 fd2_tick_cast_anim_divine_thunder | 保留 | |
| 對一個目標施放時，動畫依序有 2、32、16 個畫面，每兩個畫面前進一格 | ghidra 0x27347, 0x27356, 0x2736C, 0x27389-0x273A2, 0x2746D-0x27476 fd2_tick_cast_anim_divine_thunder | 保留 | |
| 迴圈改成 4 次時，第四道從第 19 個畫面開始出現，先後落在往右 20 點與 60 點的位置，各播完五格 | run 用 python 照這個函式的規則逐畫面推算，並以 FDOTHER.DAT 第 0x25、0x26 筆的原圖合成迴圈 3 次與 4 次的畫面比對，圖都落在 320 × 200 之內。這是推算，沒有執行修改過的遊戲 | 保留 | |
| 我方與敵方的落雷圖各有五格 | data FDOTHER.DAT[0x25]；data FDOTHER.DAT[0x26]；src src/include/rsrc.h:73-74 | 保留 | |
| 原本打算畫四道，或迴圈次數寫錯 | infer 依據是兩個迴圈的次數不同，而第四道的起始值延續前三道的規則，沒有直接證據能分辨 | 保留 | |
| 可能來自一代，判斷不出來 | infer 沒有一代的資料可以對照 | 保留 | |

## L123-123 1:e3fd89116ece

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 我方施放的五格落雷，深灰色是工具填的底色 | run `python tools/cut_content/media.py make battle_assets/c070-fdother-0x25.png`，看圖；repo tools/media_convert/rules.md | 保留 | |

## L125-125 1:0159da40e29d

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 敵方施放的五格落雷 | run `python tools/cut_content/media.py make battle_assets/c070-fdother-0x26.png`，看圖 | 保留 | |

## L129-134 5:cd1d084a3739

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C072.md；repo GLOSSARY.md | 保留 | |
| 這一庫有 5 個取樣，長度依序是 4182、11518、4840、973、6563 byte；第 3 個從檔案位移 0x1BCC9F 開始 | data FDOTHER.DAT[51]+0x6-0x1D；data FDOTHER.DAT+0x1BCC9F-0x1BD06B | 保留 | |
| 取樣以 11025 Hz、8-bit 單聲道播放，973 byte 約 0.09 秒 | ghidra 0x411F0, 0x411F7, 0x411FE | 保留 | |
| 第 3 個取樣不是靜音，開頭約 0.005 秒後就到最大聲，之後減弱；值在 96 到 160 之間 | data FDOTHER.DAT+0x1BCC9F-0x1BD06B；run 用 python 每 55 byte 計算平均振幅，依波形判斷，沒有試聽 | 保留 | |
| 其他音效庫沒有相同的取樣 | run 用 python 把它與 26 個音效庫的全部取樣逐一比對，沒有相同的，再以它中間的 40 byte 搜尋遊戲資料夾的每個檔案，只找到它自己 | 保留 | |
| 音效庫編號 1～6 對應 FDOTHER.DAT 第 0x30～0x35 條，編號 4 是第 0x33 條 | ghidra 0x2BCB1-0x2BCD3 fd2_load_figani_sfx_bank；ghidra 0x525D6-0x525DB；src src/audio/audio.c:298-317 fd2_load_figani_sfx_bank | 保留 | |
| 沒有別的地方載入第 0x33 條 | run 以 `tools/cut_content/survey.py` 的規則列出用 FDOTHER.DAT 檔名呼叫載入函式的 57 處與可能的條目編號，會是 0x33 的只有 0x2BCD3，再在 Ghidra 查檔名 0x51A4D 的引用，也沒有載入函式以外的用法 | 保留 | |
| 載入戰鬥圖音效庫的呼叫有四處：電腦使用道具的演出與戰鬥特寫（攻方、守方）用攻擊圖，劍技用施法圖 | ghidra 0x288CF, 0x28E42, 0x28E53, 0x27A24；src src/anim/anicine.c:225-238,510-513；src src/spell/spellcin.c:1110-1113 | 保留 | |
| 載入後的音效庫，除了結束時停止聲音，只以畫格的音效欄位播放，或在沒打中時播放第 0 個 | ghidra 0x28977-0x28982 fd2_play_figani_char_intro_animation；ghidra 0x295DD-0x295EB, 0x296B9-0x296C7, 0x29797-0x297C0 fd2_execute_combat_hit_cinematic；ghidra 0x27CEB-0x27CF1 fd2_execute_special_attack_skill；ghidra 0x2B72A-0x2B730 fd2_play_figani_animation_loop | 保留 | |
| 戰鬥特寫中，攻方與守方各用自己的攻擊圖配自己的音效庫，不會拿別張圖的編號來播這一庫 | ghidra 0x28E3E-0x28E5B, 0x28E7E-0x28E9A, 0x28EC4-0x28EE0, 0x28EFB-0x28F17 fd2_play_full_combat_cinematic | 保留 | |
| 電腦使用道具的演出從哪一格開始，由目標數決定，不會讀到動畫以外的格 | ghidra 0x15114, 0x1511C, 0x15195 fd2_execute_ai_item_use；ghidra 0x28960-0x28982 fd2_play_figani_char_intro_animation | 保留 | |
| 指定編號 4 的戰鬥圖有 11 張，都是攻擊圖：第 40、136、190、217、265、268、334、337、340、343、346 條 | run 用 python 逐一讀出 FIGANI.DAT 全部 408 條檔頭的音效庫編號，並以條目除以 3 的餘數分辨待機、攻擊、施法 | 保留 | |
| 這 11 張圖標了音效的格共 37 格：音效 1 有 20 格、音效 2 有 14 格、音效 4 有 3 格，沒有音效 3 | data FIGANI.DAT[40]；data FIGANI.DAT[136]；data FIGANI.DAT[190]；data FIGANI.DAT[217]；data FIGANI.DAT[265]；data FIGANI.DAT[268]；data FIGANI.DAT[334]；data FIGANI.DAT[337]；data FIGANI.DAT[340]；data FIGANI.DAT[343]；data FIGANI.DAT[346] | 保留 | |
| 11 張圖畫的都是光束或砲擊；其中第 40 條是貝克威、第 268 條是狙擊手、第 334 條是機甲兵 | run 以 `tools/media_convert/convert.py` 把第 40、334、337 條的全部畫格與其他 8 條標了音效的主要畫格轉成 PNG 逐張看，單位由條目除以 3 的商得到，名稱依 `assets/proper_nouns.md` | 保留 | |
| 它原本是給光束或砲擊用的 | infer 同一庫的使用者都是這類攻擊，取樣本身沒有標明用途 | 保留 | |
| 可能來自一代，判斷不出來 | infer 沒有一代的資料可以對照 | 保留 | |
| 音效檔是這個取樣，長度約 0.09 秒 | run `python tools/cut_content/media.py make battle_assets/c072-fdother-0x33-3.wav`，以 python 的 wave 讀出 973 個取樣點、11025 Hz | 保留 | |

## L138-143 5:6d3ed9e80cfa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C087.md；repo GLOSSARY.md | 保留 | |
| 圖集有 111 格（0～0x6E） | data FDOTHER.DAT+0x1C9C05-0x1C9C0C | 保留 | |
| 第 0xA、0xB、0x6D 格的內容；三格的畫格檔頭與第 9～0x6C 格相同，位置都是 (116,39) | data FDOTHER.DAT+0x1D7865-0x1D79FF；data FDOTHER.DAT+0x1D7A00-0x1D8377；data FDOTHER.DAT+0x209B24-0x209DF6；run 用 python 比對第 9～0x6D 格的檔頭，全部相同 | 保留 | |
| 第 9～0x6D 格都是 86×81、輪廓相同、有 3050 個不透明的像素，而且沒有兩格相同 | run 用 `tools/media_convert/convert.py` 轉出全部 111 格，以 python 比對 | 保留 | |
| 第 0xA 格的不透明像素全是白色；第 0xB 格與第 0xC 格差 108 個像素，與第 9 格差 1406 個像素 | run 用 python 比對轉出的圖，並逐張看過 | 保留 | |
| 圖集只有一個地方載入 | ghidra 0x2BD76-0x2BD7F fd2_play_game_ending_cinematic；run `python tools/cut_content/survey.py refs 圖像條目`，第 0x36 條的引用只有 0x2BD76 | 保留 | |
| 結局先畫第 0 格，閃白後畫第 9 格 | ghidra 0x2BD8B-0x2BD96, 0x2BDD6-0x2BE35 fd2_play_game_ending_cinematic | 保留 | |
| 對話之後畫面閃白三次：調色盤加上的亮度從最大降到 0，重複三次，過程中沒有畫圖 | ghidra 0x2BE9C-0x2BED7 fd2_play_game_ending_cinematic；ghidra 0x11E1C-0x11EAB fd2_set_vga_palette_range_with_add | 保留 | |
| 接著畫第 0xC～0x6C 格，每格等 20 毫秒，再把第 0 格的天空複製回畫面 | ghidra 0x2BED9-0x2BF14 fd2_play_game_ending_cinematic；src src/anim/aniend.c:560-565 fd2_play_game_ending_cinematic | 保留 | |
| 之後的繪圖只用第 1～8 格 | ghidra 0x2BFD1-0x2C001, 0x2C038-0x2C056, 0x2C0FC-0x2C12C fd2_play_game_ending_cinematic | 保留 | |
| 兩種結局（第 27 章與第 30 章）都呼叫這個函式，章節只影響對話 | ghidra 0x2545D, 0x25970, 0x2BE44, 0x2BF1C, 0x2C080 | 保留 | |
| 畫圖的位置取自畫格檔頭，透明的像素不改變畫面 | ghidra 0x29366-0x29393 fd2_blit_indexed_sprite；ghidra 0x4E68C-0x4E6F4 | 保留 | |
| 補上三格後的畫面連貫；第 0x6C 格與天空差 487 個像素，第 0x6D 格差 324 個，每個顏色分量最多差 9（滿值 255） | run 用 python 依程式的位置與順序把各格疊在天空上，逐張看並計算差異 | 保留 | |
| 第 0xA 格是為了讓大陸閃白而畫的 | infer 它排在完整的大陸與變淡的第一格之間，輪廓相同而全白，沒有直接證據說明原本的演出 | 保留 | |

## L145-145 1:700f9cef84ba

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六格的順序與內容，畫在同一筆的天空上；最後兩格只剩山峰的淡痕 | run `python tools/cut_content/media.py make battle_assets/c087a-fdother-0x36.png`，看圖，逐格看過；repo rebuild_info/records/cut_content/C087.md | 保留 | |

## L149-154 5:658f34a21aff

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C095.md；repo GLOSSARY.md | 保留 | |
| 平常的圖的格號 | run `python tools/cut_content/media.py make battle_assets/c095-fdother-0x02.png battle_assets/c095-fdother-0x02-seen.png`，看圖，上下兩排的圖案逐一相同 | 保留 | |
| 圖集有 78 格，七張紅底圖都有圖案 | data FDOTHER.DAT+0x2911-0x2af4；data FDOTHER.DAT+0x2ebd-0x30a0；data FDOTHER.DAT+0x3469-0x364c；data FDOTHER.DAT+0x3a15-0x3bf8；data FDOTHER.DAT+0x3fc1-0x41a4；data FDOTHER.DAT+0x4b19-0x4cfc；data FDOTHER.DAT+0x50c5-0x52a8；run 用 convert.py 把 78 格全部轉成圖來看 | 保留 | |
| 紅底圖與平常圖只差底色與陰影的顏色，系統的另有一個像素（第 11 欄第 5 列）不同 | run 用 python 逐點比對第 0x0E、0x11、0x14、0x17、0x1A、0x20、0x23 格與各自編號減 2 的格 | 保留 | |
| 待命、狀態、離開、是、否與設定選單的八個圖示，第三張（第 0x0B、0x26、0x2F、0x32、0x35、0x38、0x3B、0x3E、0x41、0x44、0x47、0x4A、0x4D 格）整格透明 | data FDOTHER.DAT+0x2365-0x2548；run 用 python 檢查這 13 格轉出的圖，不透明的像素都是 0 個 | 保留 | |
| 格號是選項編號乘 3，停用時加 2；選到的選項另加閃爍值 | ghidra 0x174FB-0x1751C fd2_open_cross_menu_with_slide；ghidra 0x17743-0x17764 fd2_close_cross_menu_with_slide；ghidra 0x17A60-0x17A8B fd2_repaint_cross_menu_icons | 保留 | |
| 閃爍值在十字選單只會是 0 或 1，不會讓沒停用的選項畫到第三張；是否詢問會數到 3，但離開時歸零，自己畫圖時先除以 2 | ghidra 0x178D7-0x178E6 fd2_wait_input_with_dialog_repaint；ghidra 0x19B30-0x19B3F, 0x19D1E-0x19D2C, 0x19D99, 0x19DB7 fd2_dialog_yes_no_prompt_loop；run 在 Ghidra 搜尋運算元含 0x53C13 的全部 10 個指令 | 保留 | |
| 讀這份圖集的繪圖位置只有六處：十字選單的展開、收合、重畫，以及是否詢問的三處；後者只畫第 0x30、0x31、0x33、0x34 格 | ghidra 0x17513, 0x1775B, 0x17A2E, 0x198A9, 0x19A9C, 0x19CE4；ghidra 0x51EE5, 0x51EED；run 在 Ghidra 搜尋運算元含 0x53A89 的全部 8 個指令，其餘兩個是 main 的載入 | 保留 | |
| 使用十字選單的只有五個函式：指令、設定、行動、系統、道具選單 | ghidra 0x16F97, 0x17324, 0x18E67, 0x19EB6, 0x1BC77；ghidra 0x16FA9, 0x17334, 0x18EEA, 0x19EC6, 0x1BC89 | 保留 | |
| 指令選單的選項編號是 7（系統）、5（行軍）、6（設定）、4（結束回合），停用旗標的初值是四個 0，函式只把它交給展開、輸入與收合，沒有寫入 | ghidra 0x51E9F, 0x53EF2；ghidra 0x16F6C-0x16FC1 fd2_field_command_menu_loop；src src/ui_menu/menu.c:33-52 fd2_field_command_menu_loop | 保留 | |
| 展開、收合、輸入、重畫與找第一個可選項的函式都只讀停用旗標 | ghidra 0x1750B, 0x17753, 0x17A72-0x17A76, 0x1783A-0x17888, 0x17415；src src/ui_menu/menucfg.c:125-440 | 保留 | |
| 道具選單的選項編號是 8（使用）、9（給予）、10（裝備）、11（丟棄），初值是四個 0，只有旁邊沒有我方單位時把「給予」設成 1 | ghidra 0x51F05, 0x53F32；ghidra 0x1BBFA-0x1BC0F, 0x1BC54-0x1BC58 fd2_item_command_menu_dispatch；src src/ui_menu/status.c:640-680 fd2_item_command_menu_dispatch | 保留 | |
| 行動選單會停用攻擊、道具與法術；系統選單會停用讀檔與存檔；設定選單沒有停用 | ghidra 0x18DE5, 0x18E38, 0x18E83, 0x18EA0, 0x18EC8 fd2_player_inline_action_menu_dispatch；src src/ui_menu/menu.c:446-453 fd2_player_action_menu_loop；ghidra 0x19E71, 0x19EA4 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x172B3-0x17355 fd2_game_options_menu_loop | 保留 | |
| 畫圖時把這七個選項也當成可能停用的選項 | infer 不會停用的待命、狀態、離開沒有畫紅底圖，這七個卻有，但沒有找到留下的停用條件 | 保留 | |

## L156-156 1:928d5c32744e

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 上排平常、下排紅底，七個選項的順序 | run `python tools/cut_content/media.py make battle_assets/c095-fdother-0x02.png`，看圖，逐格看過；repo rebuild_info/records/cut_content/C095.md | 保留 | |

## L158-158 1:f6e6cc213f1a

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左邊攻擊、右邊給予，上排平常、下排紅底 | run `python tools/cut_content/media.py make battle_assets/c095-fdother-0x02-seen.png`，看圖 | 保留 | |

## L164-169 5:469d7b2fb7b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C005.md；repo GLOSSARY.md | 保留 | |
| BG.DAT 與 TAI.DAT 各有 56 筆，這十號在兩個檔裡的內容都是相同的 7 byte：0A 00 03 00 C9 C9 C9 | data BG.DAT+0x1e139-0x1e14d；data BG.DAT+0x221ad；data BG.DAT+0x2c9dd；data BG.DAT+0x34225；data BG.DAT+0x3c0b1；data BG.DAT+0x65601；data BG.DAT+0x796f9；data BG.DAT+0x9505c；data TAI.DAT+0x45aa-0x45be；data TAI.DAT+0x4c1f；data TAI.DAT+0x6bd2；data TAI.DAT+0x7a23；data TAI.DAT+0x853c；data TAI.DAT+0xe8be；data TAI.DAT+0x121b8；data TAI.DAT+0x166ca | 保留 | |
| 這 7 byte 是寬 10、高 3 的圖，每列一個「跳過 10 點」的指令，不寫任何一點 | ghidra 0x4E646-0x4E650, 0x4E693-0x4E698, 0x4E6C7-0x4E6C9, 0x4E6DC-0x4E6E9 fd2_rle_blit_sprite；run 用 `python tools/media_convert/convert.py` 把兩個檔的這十筆（共 20 張）轉成 PNG，用 python 統計，每張的 30 點都是透明 | 保留 | |
| BG.DAT 的透明圖只有這十筆；TAI.DAT 有 16 筆，另外六筆是 0～3、25、48 | run 用 python 逐筆比對兩個檔的 56 筆內容；data TAI.DAT[25]；data TAI.DAT[48] | 保留 | |
| BG.DAT 的檔名字串有 16 處引用，TAI.DAT 的有 6 處，都是傳給載入函式的引數 | ghidra 0x52381 data_fd2_string_resource_filename_bg_dat；ghidra 0x52393 data_fd2_string_resource_filename_tai_dat | 保留 | |
| 戰鬥的編號來自所站圖磚的屬性、每章預設值，或結局對打指定的值 | ghidra 0x28B61-0x28C4B, 0x28CBD-0x28CCC, 0x28D97-0x28DA2 fd2_play_full_combat_cinematic；src src/anim/anicine.c:405-442 fd2_play_full_combat_cinematic | 保留 | |
| 法術的編號來自施法者或目標所站的圖磚，或每章預設值 | ghidra 0x2A8B0-0x2A93A fd2_play_spell_cast_sequence；ghidra 0x2B5F5-0x2B650 fd2_resolve_terrain_for_aoe_targets | 保留 | |
| 劍技的編號來自施法者的圖磚與目標的地形，召喚與直線範圍道具的背景來自使用者的圖磚 | ghidra 0x27859-0x278C5 fd2_execute_special_attack_skill；ghidra 0x28046-0x28078 fd2_execute_summon_spell_cast；ghidra 0x28822-0x28894 fd2_play_figani_char_intro_animation | 保留 | |
| 其餘的載入都是寫死的編號：背景 0、1、2，平台 3 | ghidra 0x28DAF-0x28DF0 fd2_play_full_combat_cinematic；ghidra 0x278F4-0x27931 fd2_execute_special_attack_skill；ghidra 0x2A30D-0x2A348 fd2_play_class_promotion_cinematic；ghidra 0x28833-0x2883C fd2_play_figani_char_intro_animation；ghidra 0x2C584-0x2C58A fd2_play_final_chapter_30_ending | 保留 | |
| 結局對打有三個角色形態的平台改用第 3 號 | ghidra 0x28C27-0x28C3C fd2_play_full_combat_cinematic | 保留 | |
| 每章預設值只有 0 與 3 | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table | 保留 | |
| 結局對打的 20 個編號沒有這十號；指定編號的變數只有兩處寫入，從這張表取值，或設成 1 | ghidra 0x52604-0x52617；ghidra 0x2C2A0 fd2_play_game_ending_cinematic；ghidra 0x28EF1 fd2_play_full_combat_cinematic | 保留 | |
| 33 組圖磚屬性表共 9366 筆，包括地圖沒有放的圖磚，都沒有這十個編號 | run 用 python 讀 FDSHAP.DAT 第 1、3、…、65 筆，逐筆統計位移 +2 的 byte，這十個值都是 0 筆；data FDSHAP.DAT[1] | 保留 | |
| 地圖上放的圖磚都在屬性表的範圍內，不會讀到表外的值 | run 用 python 比對 FDFIELD.DAT 的 33 張地圖，每張最大的圖磚編號加 3 仍小於該組屬性表的筆數；ghidra 0x12E5C-0x12E9C fd2_read_tile_attribute_at_pos | 保留 | |
| 屬性表的指標只在載入圖磚組的三處寫入；走路範圍與尋路的函式只讀它的內容 | ghidra 0x1026B fd2_load_save_and_init_engine；ghidra 0x1096F fd2_load_chapter_battle_data；ghidra 0x24A87 fd2_chapter_23_end；ghidra 0x4E17B fd2_flood_fill_neighbor_step；ghidra 0x4E33D fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |
| 最後的第 55 號有背景與平台的圖，第 8 章的地圖有用到 | data BG.DAT[55]；data TAI.DAT[55]；data FDSHAP.DAT[15]；run 用 python 依 FDFIELD.DAT 第 21 筆的格子查屬性表，有格子的地形編號是 55 | 保留 | |
| 透明圖是刻意放進去填位置的 | infer 平台檔的第 3 號是同一張圖，而且程式固定用它表示不畫平台（0x28833、0x28C3C） | 保留 | |
| 四種來源與 C004 相同 | ghidra 0x28B61-0x28C4B fd2_play_full_combat_cinematic；repo rebuild_info/records/cut_content/C004.md | 保留 | |

## L173-178 5:efdbebdbc320

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C063.md；repo GLOSSARY.md | 保留 | |
| 起點表有 30 項：第 0～3 項是 0x20，第 8 項是 0xC8；第 0x0E～0x11、0x14～0x16、0x19～0x1B 項共 10 項是 0x10；第 4～7、9～0x0D、0x12、0x13、0x17、0x18、0x1C、0x1D 項共 15 項是 0x08 | ghidra 0x52006-0x52023；data FD2.EXE+0x51e06-0x51e23 | 保留 | |
| 法術編號與名稱的對應 | src src/include/common.h:605-635 | 保留 | |
| 函式把整張表複製到堆疊，以法術編號取出 1 byte 當色帶的起點，讀取前沒有檢查編號 | ghidra 0x1CD28-0x1CD3A, 0x1CDE9-0x1CDF9 fd2_animate_spell_overlay_blink | 保留 | |
| 這張表只有這個函式讀取 | ghidra 0x1CD33, 0x1CD38 fd2_animate_spell_overlay_blink；run 在 Ghidra 搜尋運算元落在 0x52000～0x5202F 的全部指令，指到表內的只有 0x1CD33 | 保留 | |
| 播放 10 格，輪替量是 7 減去格號除以 8 的餘數 | ghidra 0x1CD9C, 0x1CDD3-0x1CDE8 fd2_animate_spell_overlay_blink | 保留 | |
| 每個像素的顏色是（原色號＋輪替量）的低 3 位元加上起點 | ghidra 0x4DC46-0x4DC4E, 0x4DC6A-0x4DC71 fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 色帶閃爍只有三個呼叫處：使用道具、攻擊法術的共用處理，以及後者一份沒有呼叫者的複本 | ghidra 0x20F9B, 0x21263, 0x212F5, 0x212B9；run 用 python 從程式區的每個 byte 起試算相對呼叫與跳躍，指到 0x1CD17 的只有這三處，Ghidra 沒有指標引用它，0x212B9 的引用是 0 筆 | 保留 | |
| 攻擊法術的共用處理只收到編號 0、1、2、3、8 | ghidra 0x21218-0x2121E, 0x2135D-0x2135F, 0x21376-0x21378, 0x2138F-0x21391, 0x214A6-0x214A8；run 同一支程式試算，指到 0x21227 的只有 0x2121E，指到 0x2121A 的只有這四個跳躍 | 保留 | |
| 編號小於 9 的法術，玩家施放時一律是全螢幕演出；電腦只有在速度設定不是 0（快速模式）時才查處理函式表、在地圖上演出 | ghidra 0x1D414-0x1D43A, 0x1D479 fd2_spell_selection_menu_main；ghidra 0x153DE-0x153F0, 0x1541F fd2_execute_ai_offensive_spell | 保留 | |
| 道具只有使用效果 0x14、0x18 會播放，法術編號取自道具表的使用參數 | ghidra 0x20CB5-0x20CC0, 0x20F5F-0x20F9B fd2_apply_use_effect_dispatch | 保留 | |
| 215 種道具中使用效果是 0x14、0x18 的只有炎龍劍（參數 2）、魔法杖（0）、龍之杖（2）、光束炮（3） | ghidra 0x602AD-0x615FD；run 用 python 從 FD2.EXE 逐筆讀出道具表；src src/include/common.h:130-130；src src/include/common.h:175-175；src src/include/common.h:179-179；src src/include/common.h:198-198 | 保留 | |
| 第 0x10～0x17 色與第 0x20～0x27、0xC8～0xCF 色都是由淺到深的 8 色；第 0x08～0x0F 色是灰、橘、紅與五個藍 | data FDOTHER.DAT+0x1be-0x1ed；data FDOTHER.DAT+0x206-0x21d；data FDOTHER.DAT+0x3fe-0x415 | 保留 | |
| 照四種起點上色的樣子：0x20 紅、0xC8 淡藍、0x10 灰綠都看得出立體感，0x08 是大片藍色夾雜紅與橘 | run 用 python 依上述算式把 FDICON.B24 形態 0、1、2、5 的第 0 格以四種起點重新上色（輪替量 5），轉成 PNG 觀看 | 保留 | |
| 戰場用的調色盤是 FDOTHER.DAT 第 0x00 筆；地圖上循環變色的只有第 0xE0～0xEF 色 | src src/life/main.c:236-239 fd2_main_menu_dispatcher；src src/life/main.c:259-262 fd2_main_menu_dispatcher；src src/gfx/palette.c:16-22 | 保留 | |
| 0x08 是預設值 | infer 0x08 不對應任何一組可用的顏色，又填在 15 個性質不同的法術上，沒有直接證據 | 保留 | |

## L184-199 14:99601331014c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C027.md；repo GLOSSARY.md | 保留 | |
| 顏色表有 30 項，第 0x11、0x12、0x13、0x16 項是 0x92、0x48、0xD8、0x23，其餘 26 項是 0xC0 | ghidra 0x51F15-0x51F32 | 保留 | |
| 第 0x11、0x12、0x13、0x16 號法術是魔刃術、魔鎧術、風行術、封咒術 | src src/include/common.h:623-628 | 保留 | |
| 剪影閃爍的函式把整張表複製到堆疊，以法術編號取出 1 byte，當成第 4 個參數交給畫剪影的函式；第 3 個參數是列寬 0x1C8 | ghidra 0x1C2EF-0x1C2FD, 0x1C34B-0x1C35C fd2_animate_status_effect_overlay_flicker | 保留 | |
| 這張表只有這個函式讀取 | ghidra 0x1C2F6, 0x1C2FB fd2_animate_status_effect_overlay_flicker；run 以 Ghidra 列出 0x51F15 的全部引用 | 保留 | |
| 畫剪影的函式只讀前三個參數；填色取自第 3 個參數的最低 1 byte，同一個參數也用來換列 | ghidra 0x4DDDD-0x4DDEE, 0x4DE07, 0x4DE1B, 0x4DE33, 0x4DE4B fd2_tile_blit_24x24_solid_color | 保留 | |
| 畫剪影的函式只有兩個呼叫處，兩處都推入 4 個參數並清掉 4 個參數 | ghidra 0x1C34F-0x1C35C fd2_animate_status_effect_overlay_flicker；ghidra 0x1DB4E-0x1DB5D fd2_paint_char_sprite_at_world_with_mode；run 在 Ghidra 搜尋運算元含 4ddd7 的全部指令，只有這兩個 CALL | 保留 | |
| 魔刃術、魔鎧術、風行術、行動術、解除狀態、附加狀態與恢復法術都會播放剪影閃爍，並傳入法術編號；效果相同的道具借用治療術、魔刃術、魔鎧術與風行術的編號 | src src/spell/spelleff.c:80-98 fd2_apply_use_effect_dispatch；src src/spell/spelleff.c:225-226 fd2_apply_item_stat_modifier_with_anim；src src/spell/spelleff.c:445-446 fd2_cast_status_cure_spell；src src/spell/spelleff.c:588-589 fd2_cast_group_hp_heal_spell；src src/spell/spelleff.c:805-807 fd2_cast_ap_boost_spell；src src/spell/spelleff.c:885-887 fd2_cast_dp_boost_spell；src src/spell/spelleff.c:961-962 fd2_cast_speed_boost_spell；src src/spell/spelleff.c:1029-1031 fd2_execute_reactivate_spell_id_25；src src/spell/spelleff.c:1153-1154 fd2_cast_status_inflict_spell；src src/spell/spellcin.c:252-253 fd2_execute_variant_b_heal_cast | 保留 | |
| 待機回復 HP 時指定第 0xFD 色，列寬是 0x1C8 | ghidra 0x14045-0x14060 fd2_ai_pass_turn_with_heal | 保留 | |
| 回合結束的休息回復指定第 0xFD 色，列寬是 0x1C8 | ghidra 0x1A37B-0x1A393 fd2_run_full_turn_cycle | 保留 | |
| 快速模式中被打中時指定第 0xFD 色，列寬是螢幕的 0x140 | ghidra 0x1EA47-0x1EA59 fd2_animate_attack_hit_sequence；src src/battle/btl_ai.c:197-229 fd2_execute_ai_physical_attack；src src/anim/anicombt.c:903 | 保留 | |
| 這個顏色經過 `fd2_paint_char_sprite_at_world_with_mode` 原樣轉交成第 4 個參數；全程式以立即數推入 0xFD 的只有這三處 | ghidra 0x1DB4E-0x1DB58 fd2_paint_char_sprite_at_world_with_mode；run 在 Ghidra 搜尋運算元是 0xfd 的全部 PUSH | 保留 | |
| 戰場用的調色盤是 FDOTHER.DAT 第 0x00 筆，各色號的顏色如素材欄 | src src/life/main.c:236-239 fd2_main_menu_dispatcher；src src/life/main.c:259-262 fd2_main_menu_dispatcher；data FDOTHER.DAT+0x20F；data FDOTHER.DAT+0x266；data FDOTHER.DAT+0x27E；data FDOTHER.DAT+0x35C；data FDOTHER.DAT+0x3E6；data FDOTHER.DAT+0x3FE；data FDOTHER.DAT+0x42E；data FDOTHER.DAT+0x49D | 保留 | |
| 原版實跑：電腦施放魔刃術時，目標的剪影是第 0xC8 色，畫面上沒有第 0x92 色 | run 見 C027 紀錄的「實跑」 | 保留 | |
| 是取錯參數的 bug，不是刻意統一顏色 | infer 顏色表替四個法術準備了不同的值，呼叫處也特地把顏色推成第 4 個參數，但沒有說明文件可以對照 | 保留 | |
| 成因在 known_bugs.md 第 47 項 | repo program_info/known_bugs.md；ghidra 0x4DDEB-0x4DDEE fd2_tile_blit_24x24_solid_color | 保留 | |

## L203-208 5:495798bc9e92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類與名稱 | repo rebuild_info/records/cut_content/C069.md；repo GLOSSARY.md | 保留 | |
| 攻擊圖有 16 格；第 0 格停留 2，與第 1～5 格相同；只有第 6 格有音效 | data FIGANI.DAT[340]；data FIGANI.DAT+0xc1f830；data FIGANI.DAT+0xc2df26 | 保留 | |
| 第 0～5 格砲口的光變大，第 6 格射出光束，之後收尾；第 0 格與待機圖及其他 15 格都不同 | data FIGANI.DAT[339]；data FIGANI.DAT[340]；run 以 convert.py 轉出 FIGANI.DAT 339 的第 0 格與 340 的 16 格，逐張看過並比對內容，17 張都不同 | 保留 | |
| 播放迴圈以 EDI 當格號，進入迴圈前沒有設定它，直接跳到迴圈的測試 | ghidra 0x28784-0x28969 fd2_play_figani_char_intro_animation；src src/anim/anicine.c:206,242-243 fd2_play_figani_char_intro_animation | 保留 | |
| 唯一的呼叫者把目標人數存進 EDI，到呼叫前沒有再改寫它 | ghidra 0x1511C-0x15195 fd2_execute_ai_item_use；src src/battle/btl_ai.c:445,472 fd2_execute_ai_item_use | 保留 | |
| 滑入動畫會用到 EDI，但在開頭保存、結尾還原 | ghidra 0x29170-0x29172, 0x2927A fd2_play_char_intro_slide_in_anim | 保留 | |
| 未修改的原版中，目標 1 人時播放前的 EDI 是 1，目標 8 人時是 8，而且後者沒有播到第 6 格 | run 相關結果 R-10 (e)：第 27 章，由快照的暫存器與堆疊讀出 | 保留 | |
| 直線上沒有目標的方向不會評分，所以發射時至少有一個目標；評分與執行用同一個函式算目標 | ghidra 0x157B5, 0x157EC-0x157EE fd2_ai_score_item_use；ghidra 0x150F1 fd2_execute_ai_item_use | 保留 | |
| 只有使用距離代碼在 16 以上的道具播這段動畫；215 件道具中只有光束炮（0x4F）符合 | ghidra 0x15145-0x1514D fd2_execute_ai_item_use；ghidra 0x609C6；data FD2.LE+0x51f0e | 保留 | |
| 帶著光束炮的出場單位只有光束砲座，全部是敵方，都沒有法術；會放置的在第 27～29 章，第 24 章的一筆是不出場的組別 255 | data FDFIELD.DAT+0x2fe75；data FDFIELD.DAT+0x31d7a；data FDFIELD.DAT+0x344ad；data FDFIELD.DAT+0x2a168；run 以 python 讀出 33 張地圖的全部出場紀錄與寶物 | 保留 | |
| 光束炮的最小與最大攻擊距離都是 0，電腦的一般攻擊只找得到距離 0 的目標，找不到任何對手 | data FD2.LE+0x51f0e；ghidra 0x142B2-0x142BE, 0x14430-0x14466 | 保留 | |
| 反擊要求最小攻擊距離是 1，所以砲座不反擊，不載入攻擊圖 | ghidra 0x1F176-0x1F17D；ghidra 0x28CF7-0x28D23 fd2_play_full_combat_cinematic | 保留 | |
| 結局二十場對打的兩張形態表都沒有光束砲座 | src src/anim/aniend.c:491-499 fd2_play_game_ending_cinematic | 保留 | |
| 其他載入戰鬥圖的地方是施法、召喚、特技、轉職與結局的隊員介紹，用不到沒有法術的敵方砲座的攻擊圖 | ghidra 0x2AA4F, 0x2AA98 fd2_play_spell_cast_sequence；ghidra 0x280EE, 0x28107 fd2_execute_summon_spell_cast；ghidra 0x279F0, 0x27A7C fd2_execute_special_attack_skill；ghidra 0x2A385, 0x2A3A3 fd2_play_class_promotion_cinematic；ghidra 0x2C63A, 0x2C650 fd2_play_final_chapter_30_ending；repo tools/cut_content/reference_rules.md | 保留 | |
| 動畫原本應該從第 0 格播起 | infer 依圖的順序與第 0 格的停留時間推測 | 保留 | |
| 成因在 known_bugs.md 第 44 項 | repo program_info/known_bugs.md；ghidra 0x288FB, 0x28960 fd2_play_figani_char_intro_animation | 保留 | |

## L210-210 1:03edd513e978

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 格依序排列，左上角是第 0 格 | run `python tools/cut_content/media.py make battle_assets/c069-figani-340.png`，看圖，逐格看過 | 保留 | |

## L212-212 1:a080b2fa6632

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 光束砲座的待機圖 | run `python tools/cut_content/media.py make battle_assets/c069-figani-339-0.png`，看圖 | 保留 | |

## L218-234 13:b43808dd9122

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 打開 ANI.DAT 的只有 0x20421 | ghidra 0x20498 fd2_play_ani_file_animation_sequence；run 以 tools/cut_content/program.py 列出 FD2.LE 的重定位，指到檔名字串 0x501C7 的只有 0x20498 | 保留 | |
| 播放函式有 5 個呼叫點，轉接函式有 6 個來源，動畫編號都是立即數，合起來是 0～8 | ghidra 0x1F876 fd2_load_and_fade_in_cinematic_image；ghidra 0x1F9B0, 0x1FD12, 0x1FAE6, 0x1FB47, 0x1FB55, 0x1FB6A, 0x1FB78, 0x1FB8D fd2_title_attract_and_main_menu；ghidra 0x24402 fd2_play_chapter_21_hidden_stage_unlock_cinematic；ghidra 0x2BDCC fd2_play_game_ending_cinematic；run `python tools/cut_content/survey.py refs 片頭與結局動畫`，9 段都是有引用 | 保留 | |
| 編號 3 在公司標誌之後；捲動中依序插播 4 與 5、6 與 7、8、0；最後播 1 | src src/anim/aniend.c:103-121,146-187,241 fd2_title_attract_and_main_menu；ghidra 0x1FADD-0x1FB8F fd2_title_attract_and_main_menu | 保留 | |
| 第 21 章結束後湊齊六件物品、取得天空之鑰時播 0 | src src/field/chend2.c:280-307 fd2_chapter_21_end；src src/anim/aniend.c:413 fd2_play_chapter_21_hidden_stage_unlock_cinematic | 保留 | |
| 結局的開頭播 2，兩種結局都播 | src src/anim/aniend.c:527 fd2_play_game_ending_cinematic；ghidra 0x2545D fd2_chapter_27_end；ghidra 0x25970 fd2_chapter_30_end | 保留 | |
| 按鍵略過片頭；都不按鍵就全部播完 | src src/anim/aniend.c:213-222 fd2_title_attract_and_main_menu；src src/anim/anispell.c:88-90 fd2_play_ani_file_animation_sequence | 保留 | |
| 播放迴圈從第一格跑到檔頭記載的格數 | src src/anim/anispell.c:75-92 fd2_play_ani_file_animation_sequence | 保留 | |
| 九段的格數正好填滿整個檔案 | data ANI.DAT+0x2E-0xD2；run 用 python 依檔頭的格數（96、51、26、28、12、35、12、17、12）逐格前進，每一段的結尾都等於下一段的開頭，最後一段到檔尾 0x2531AB | 保留 | |
| 沒有動畫用到的資料處理方式是 C008，在 code.md | repo rebuild_info/records/cut_content/C008.md | 保留 | |

## L238-260 18:ea8756dbc9f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 26 個音效庫、111 個取樣，各庫的筆號、用途與取樣數 | repo resource_info/fdother.md；src src/include/rsrc.h:68-117；data FDOTHER.DAT[0x1F]；data FDOTHER.DAT[0x33]；data FDOTHER.DAT[0x50]；run `python tools/cut_content/survey.py refs 音效` 列出 111 個取樣，依音效庫加總得到表中的取樣數 | 保留 | |
| 110 個有播放點，只有第 0x33 筆第 3 個取樣沒有 | run `python tools/cut_content/survey.py refs 音效`：110 個有引用、1 個零引用；repo rebuild_info/records/cut_content/C072.md | 保留 | |
| 遊戲只透過兩個函式播放取樣，全部呼叫點都查過 | ghidra 0x25A96 fd2_play_sfx_with_handle；ghidra 0x25B45 fd2_play_sfx_sample_from_bank；run 以 tools/cut_content/program.py 列出 AIL_set_sample_address 與 AIL_start_sample 的呼叫者，遊戲函式只有這兩個，其餘是 AIL 自己的，而兩個函式的呼叫點是 107 與 11 處 | 保留 | |
| 戰鬥動畫的音效取自畫格的音效欄位，沒打中時固定播放第 0 個 | ghidra 0x297A8 fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:879-935 fd2_execute_combat_hit_cinematic；ghidra 0x27CEB-0x27CF1 fd2_execute_special_attack_skill；ghidra 0x2B71D-0x2B730 fd2_play_figani_animation_loop；run 以工具列出會播的攻擊圖與劍技施法圖中標了音效的格，停留次數都不是 0 | 保留 | |
| 快速模式的攻擊取自武器的動畫腳本，沒打中時播放第 4 個 | ghidra 0x1EA18, 0x1EAD4 fd2_animate_attack_hit_sequence；src src/anim/anicombt.c:982-990 fd2_animate_attack_hit_sequence | 保留 | |
| 地圖上的法術動畫取自以法術編號查的表 | ghidra 0x1C647-0x1C655 fd2_animate_spell_impact_per_target；src src/anim/anicombt.c:165-168,218-238 fd2_animate_spell_impact_per_target；run 核對每個在特定格播放的音效，格號都小於該法術的格數 | 保留 | |
| 攻擊法術的全螢幕動畫：第 0 個取樣在施法動作的命中格播放，其餘由各法術的動畫函式播放 | ghidra 0x2B7C9 fd2_play_figani_animation_loop；ghidra 0x26217 fd2_tick_cast_anim_fire；ghidra 0x26516 fd2_tick_cast_anim_blaze；ghidra 0x265B1, 0x26639, 0x26715 fd2_tick_cast_anim_flame_dragon；ghidra 0x26920, 0x26953 fd2_tick_cast_anim_skyfire；ghidra 0x26B49 fd2_tick_cast_anim_shock；ghidra 0x26D0E, 0x26E1A fd2_tick_cast_anim_thunderbolt；ghidra 0x26EBF, 0x26F57, 0x271E6, 0x2729C fd2_tick_cast_anim_thunderclap；ghidra 0x273BA, 0x27490 fd2_tick_cast_anim_divine_thunder；ghidra 0x2757D, 0x27599 fd2_tick_cast_anim_holy_bolt；ghidra 0x276A6, 0x276BC fd2_tick_cast_anim_death_curse；run 用 python 確認電腦操作、會這些法術的單位，施法圖（沒有時是攻擊圖）的前段都有命中格 | 保留 | |
| 召喚的四個音效庫都有播放點 | ghidra 0x282B5, 0x28334, 0x28439 fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1414-1445 fd2_execute_summon_spell_cast | 保留 | |
| 片頭與標題、傳送、單位登場的音效 | ghidra 0x1FBCB, 0x1FD1E, 0x1FE76, 0x1FED5 fd2_title_attract_and_main_menu；ghidra 0x20548 fd2_play_ani_file_animation_sequence；ghidra 0x22326 fd2_animate_warp_teleport_char；src src/spell/spellcin.c:580,599-602 fd2_animate_warp_teleport_char；ghidra 0x32BC9 fd2_animate_party_addition_with_appear_effect | 保留 | |
| 第 25 章開場的地震用第 0x58 筆 | src src/field/chinit.c:1105-1114 fd2_chapter_25_init | 保留 | |
| 咒殺術在地圖上命中的音效只有敵方在快速模式下施放時播放 | ghidra 0x153DE-0x153F0, 0x1541F fd2_execute_ai_offensive_spell；ghidra 0x1C720-0x1C739 fd2_animate_spell_impact_per_target；run 以工具列出會咒殺術的單位：形態 0x6B 與 0x7F，都是敵方，玩家的角色學不到 | 保留 | |
