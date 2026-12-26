# resource_info/bg.md

判斷者：agent
commit：c530ae994

## L1-4 3:06e31c075288

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用於物理攻擊、法術、劍技、召喚的全螢幕演出，以及轉職演出 | ghidra 0x28CC7 fd2_play_full_combat_cinematic；ghidra 0x2A917 fd2_play_spell_cast_sequence；ghidra 0x27886 fd2_execute_special_attack_skill；ghidra 0x28073 fd2_execute_summon_spell_cast；ghidra 0x2A30F fd2_play_class_promotion_cinematic | 修改 | 原來只籠統寫「戰鬥 / cinematic 用的背景圖」；改成列出實際用在哪些演出 |
| AI 使用直線範圍的道具時也用 | ghidra 0x15145-0x1514D, 0x15194-0x15195 fd2_execute_ai_item_use；src src/battle/btl_ai.c:440-469 fd2_execute_ai_item_use；ghidra 0x2888F fd2_play_figani_char_intro_animation | 修改 | 原來沒有寫；只有距離代碼 0x10 以上（直線）的道具才播這段演出 |
| 圖的內容有草原、森林、城牆、雪地、熔岩等 | data BG.DAT[38]；data BG.DAT[5]；data BG.DAT[21]；data BG.DAT[41]；data BG.DAT[48]；run 以 FDOTHER.DAT 第 0 筆的調色盤解出全部 56 筆逐張看過 | 修改 | 原來沒有寫圖的內容；補上 |
| 檔案大小 624,564 bytes，56 筆，編號 0–55 | data BG.DAT+0x6-0xE9；run 讀位移表：57 個位移、最後一個等於檔案大小 624564 | 保留 | |

## L8-18 9:519b155f3371

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL archive，每筆是 RLE 4-op 圖 | repo resource_info/overview.md；repo resource_info/codecs.md；data BG.DAT+0x0-0x5；ghidra 0x111BA fd2_load_dat_resource；ghidra 0x4E63D fd2_rle_blit_sprite；run 逐筆解碼，56 筆每一列都恰好在寬度處結束，也剛好用完全部 bytes | 改成連結 | 原來畫出檔頭的位移並列舉共用同一編碼的資源；正本在 codecs.md，這裡只留寬高與連結 |
| 0–2 是藍黑相間的橫條紋圖，三張條紋位置不同 | data BG.DAT[0]；data BG.DAT[1]；data BG.DAT[2]；run 解碼後逐張看過 | 修改 | 原來稱「通用基礎 BG」與 3 層 parallax 背景；三張其實是輪流顯示的條紋，不是疊在一起的圖層 |
| 輪流顯示就像高速移動 | ghidra 0x29CB4-0x29CC9 fd2_animate_bg_scroll_right_transition；ghidra 0x2A61F-0x2A64A fd2_cycle_sprite_anim_with_bg_frames；run 看過三張圖 | 修改 | 原來稱 parallax；每次只畫其中一張，每格換下一張 |
| 場景圖 43 筆，尺寸 320×100；34 是 318×100，36、37 是 320×101，最後一列全部透明 | data BG.DAT[34]；data BG.DAT[36]；data BG.DAT[37]；run 逐筆解碼：其餘 40 張都是 320×100，而 36、37 的第 100 列（從 0 算）有 320 個透明像素 | 修改 | 原來寫每張都是 320×100；有三張例外 |
| 空白圖 10 筆，編號 11–13、15、20、23、26、39、46、54，內容 `0A 00 03 00 C9 C9 C9` | data BG.DAT[11]；data BG.DAT[12]；data BG.DAT[13]；data BG.DAT[15]；data BG.DAT[20]；data BG.DAT[23]；data BG.DAT[26]；data BG.DAT[39]；data BG.DAT[46]；data BG.DAT[54]；run 逐筆比對內容 | 修改 | 原來只列出前五個編號，其餘用「...」帶過；補齊 |
| 空白圖寬 10、高 3，全部透明 | data BG.DAT[11]；run 解碼後 30 個像素全部透明 | 修改 | 原來稱 placeholder，沒有說畫出來是什麼 |
| 與 TAI.DAT 的空白圖內容相同 | data TAI.DAT[3]；data BG.DAT[11] | 保留 | |

## L22-37 14:2c67087f646a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 處載入，分布在 6 個函式，檔名字串在 0x52381 | ghidra 0x52381 data_fd2_string_resource_filename_bg_dat；run 查 0x52381 的參照，恰好 16 筆，分屬 6 個函式，每一筆之後都呼叫 0x111BA | 保留 | |
| 物理攻擊的主背景：攻擊者是敵方時用攻擊者的地形，否則用防守者的 | ghidra 0x28B51-0x28BB2, 0x28CBD-0x28CCC fd2_play_full_combat_cinematic；src src/anim/anicine.c:395-413,453-458 fd2_play_full_combat_cinematic | 修改 | 原來寫「spotlight terrain」，看不出是哪一方 |
| 分成兩幕時另外載入另一方的地形 | ghidra 0x28BB6-0x28C11, 0x28D2F-0x28D34, 0x28D97-0x28DA2 fd2_play_full_combat_cinematic；src src/anim/anicine.c:415-430,476-498 fd2_play_full_combat_cinematic | 修改 | 原來寫「defender split terrain」；不一定是防守者，是主背景以外的那一方 |
| 物理攻擊載入 0、1、2 的位置 | ghidra 0x28DAF-0x28DF0 fd2_play_full_combat_cinematic | 保留 | |
| 法術：施法者是敵方時用施法者的地形，否則用目標的 | ghidra 0x2A8E4-0x2A91C fd2_play_spell_cast_sequence；src src/anim/anispell.c:690-698 fd2_play_spell_cast_sequence | 修改 | 原來寫「team-swap 後的 terrain BG」，看不懂是哪一方 |
| 劍技：施法者的地形與目標的地形各一張 | ghidra 0x2783D-0x2788B, 0x278B8-0x278C5 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1067-1078 fd2_execute_special_attack_skill | 保留 | |
| 劍技載入 0、1、2 的位置 | ghidra 0x278F4-0x27931 fd2_execute_special_attack_skill | 保留 | |
| 召喚：施法者的地形 | ghidra 0x2803A-0x28078 fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1337-1346 fd2_execute_summon_spell_cast | 保留 | |
| 使用道具的單位的地形 | ghidra 0x28816-0x2882F, 0x28885-0x28894 fd2_play_figani_char_intro_animation；src src/anim/anicine.c:218-232 fd2_play_figani_char_intro_animation；ghidra 0x15194-0x15195 fd2_execute_ai_item_use | 修改 | 原來只寫「腳下 tile attribute terrain」；補上是哪個單位 |
| 轉職只載入 0、1、2，沒有場景圖 | ghidra 0x2A30D-0x2A348 fd2_play_class_promotion_cinematic | 保留 | |
| 地形取自格子的地形屬性 +2 byte，直接當編號 | ghidra 0x12E67-0x12E9C fd2_read_tile_attribute_at_pos；src src/include/battle.h:59 | 修改 | 原來寫由 `tile_attribute_flags_buffer` 查表得到；程式沒有這個名稱，讀出的 byte 就是編號，不必再查表 |

## L39-49 9:c8e1fd828fb1

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 物理攻擊的飛行單位用該章預設值，預設值 0 時用格子的地形 | ghidra 0x28B61-0x28BB2, 0x28BCA-0x28C11 fd2_play_full_combat_cinematic；src src/anim/anicine.c:405-430 fd2_play_full_combat_cinematic | 修改 | 原來完全沒有寫飛行單位的規則；補上 |
| 法術的施法者與目標、劍技的目標同樣處理 | ghidra 0x2A8B8-0x2A8F2 fd2_play_spell_cast_sequence；ghidra 0x2B5F5-0x2B650 fd2_resolve_terrain_for_aoe_targets；ghidra 0x27866-0x27879 fd2_execute_special_attack_skill；ghidra 0x1F183 fd2_check_char_is_flying | 修改 | 同上；補上 |
| 第 25、26、27、29、30 章是 0，其他各章是 3 | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table；src src/table/chtab2.c:146-149 data_fd2_chapter_combat_cinematic_default_terrain_table | 修改 | 同上；補上 |
| 3 是天空與遠山的圖 | data BG.DAT[3]；run 解碼後看過 | 修改 | 同上；補上 |
| 劍技的施法者、召喚、使用道具一律用格子的地形 | ghidra 0x2783D-0x2788B fd2_execute_special_attack_skill；ghidra 0x2803A-0x28078 fd2_execute_summon_spell_cast；ghidra 0x28816-0x28894 fd2_play_figani_char_intro_animation | 修改 | 同上；這幾處不看是否飛行 |
| 飛行單位的定義見 races.md，多目標的決定方式見 tai.md | repo assets/races.md；repo resource_info/tai.md | 改成連結 | 定義的正本在 races.md，多目標的規則在 tai.md |
| 片尾 20 組對打的編號 | ghidra 0x525DC-0x52617；ghidra 0x2C2A0 fd2_play_game_ending_cinematic；ghidra 0x28C15-0x28C23 fd2_play_full_combat_cinematic；src src/anim/aniend.c:501-504,666-667 fd2_play_game_ending_cinematic | 修改 | 原來沒有寫；補上 |
| 屬性表都沒有用到 10 筆空白圖與場景圖 3、24、38、45 | data FDSHAP.DAT[1]；run 列出 33 組屬性表每一筆的 +2 byte：出現的值沒有 1、2、3、11–13、15、20、23、24、26、38、39、45、46、54 | 修改 | 原來稱 43 筆都是由地形選用；其中 3、24、38、45 不是 |
| 3 由飛行單位與片尾使用，24 只在片尾，38、45 沒有地方載入 | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table；ghidra 0x525DC-0x52617；run 編號的來源只有固定的 0–2、屬性表、預設值表與片尾清單四種，逐一比對 | 修改 | 同上 |
| 空白圖見 C005，38 與 45 見 C004 | repo cut_content/battle_assets.md；run 逐筆比對 BG.DAT 的 56 筆，10 筆是同一張 7 bytes 的透明圖：11、12、13、15、20、23、26、39、46、54 | 改成連結 | 補充；沒有用到的場景收在 cut_content/battle_assets.md |

## L53-64 10:89873b79ad5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用 fd2_rle_blit_sprite 畫在 (0, 0x32)，畫之前清成顏色 0 | ghidra 0x28B41-0x28B49, 0x28D36-0x28D48 fd2_play_full_combat_cinematic；ghidra 0x2A96E-0x2A976, 0x2A9A2-0x2A9AF fd2_play_spell_cast_sequence；ghidra 0x27968-0x279B0 fd2_execute_special_attack_skill；ghidra 0x280A6-0x280C6 fd2_execute_summon_spell_cast；ghidra 0x28803-0x2880E, 0x288B1-0x288C6 fd2_play_figani_char_intro_animation；ghidra 0x2A3ED-0x2A400, 0x2A45D-0x2A465 fd2_play_class_promotion_cinematic | 修改 | 原來只寫用哪個函式畫；補上位置 |
| 施法或召喚時用換色表重畫，時機見 tai.md | repo resource_info/tai.md；ghidra 0x2B766-0x2B79D fd2_play_figani_animation_loop；ghidra 0x2B33D-0x2B371 fd2_play_spell_cast_sequence | 改成連結 | 原來沒有寫；背景與底座一起換色，正本在 tai.md |
| 三張橫條紋圖載入到 0x5410B，每格換下一張 | ghidra 0x5410B data_fd2_battle_special_cinematic_bg_layers；ghidra 0x29CB4-0x29CC9, 0x29D9D-0x29DB3 fd2_animate_bg_scroll_right_transition；ghidra 0x29E12-0x29E27, 0x29F1D-0x29F35 fd2_animate_bg_scroll_left_transition；ghidra 0x2A61F-0x2A64A fd2_cycle_sprite_anim_with_bg_frames | 修改 | 原來稱「3 層 parallax 背景」；三張不會同時出現 |
| 兩幕之間捲動，往左側單位用 right、往右側單位用 left | ghidra 0x29536-0x29542, 0x295F8-0x2961A, 0x296D4-0x296FD, 0x29B89-0x29C01, 0x29C0E-0x29C74 fd2_execute_combat_hit_cinematic；src src/anim/anispell.c:144-180,229-275 fd2_animate_bg_scroll_right_transition | 修改 | 原來沒有寫；補上 |
| 物理攻擊只有 lead_in_scene 不為 0 時才載入橫條紋圖與另一方背景 | ghidra 0x28CB0-0x28CB4, 0x28D2F-0x28D34, 0x28D6F-0x28DF8 fd2_play_full_combat_cinematic | 修改 | 原來把三張說成每次都載入；補上條件 |
| 劍技對每個目標各捲動一次，淒煌斬不捲動、從頭用目標的背景 | ghidra 0x27982-0x279B0, 0x27B85-0x27BC1 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1128-1135 fd2_execute_special_attack_skill；data FDTXT.DAT[0] | 修改 | 原來沒有寫；0x1C 是淒煌斬 |
| 轉職時在角色後方輪流顯示三張 | ghidra 0x2A3ED-0x2A41B, 0x2A47B-0x2A48A, 0x2A498, 0x2A54A fd2_play_class_promotion_cinematic；ghidra 0x2A61F-0x2A65F fd2_cycle_sprite_anim_with_bg_frames | 修改 | 原來只說載入；補上怎麼用 |

## L68-69 2:cd8f7a455d83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| bg_tai_decoder.py 的 --list 與 --decode-bg | repo tools/decoders/bg_tai_decoder.py:36-66；repo tools/decoders/rle_decoder.py:182-190；run `python tools/decoders/bg_tai_decoder.py --decode-bg 34`，輸出 318×100 的 PGM，另以 `--list` 列出兩個檔各 56 筆 | 修改 | 原來只寫「解碼，與 TAI.DAT 共用」；補上能做什麼 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每章 tile 系有自己的 terrain palette | data FDSHAP.DAT[1]；ghidra 0x12E67-0x12E9C fd2_read_tile_attribute_at_pos | 刪除 | 原在「idx 公式」；沒有這種調色盤，各章只是屬性表的值不同，已由 fdshap.md 說明 |
| 分類統計表（documented_static 3、documented_dynamic_domain 43、placeholder 10） | run 逐筆解碼與比對屬性表的值 | 刪除 | 原在「完整分類」；是整理進度用的分類，43 筆也不都是由地形選用；筆數已寫進「檔案格式」的表 |
