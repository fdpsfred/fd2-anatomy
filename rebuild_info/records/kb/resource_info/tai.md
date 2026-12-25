# resource_info/tai.md

判斷者：agent
commit：c530ae994

## L1-7 5:9ddd12a148b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| TAI.DAT 是右側單位（非敵方）腳下的地形底座；敵方在左側、沒有底座 | ghidra 0x2918A-0x29271, 0x2927E-0x29356 fd2_play_char_intro_slide_in_anim；src src/anim/anicine.c:640-672 fd2_play_char_intro_slide_in_anim | 保留 | |
| 用於物理攻擊、法術、必殺技、召喚的全螢幕演出 | ghidra 0x28C46 fd2_play_full_combat_cinematic；ghidra 0x2A935 fd2_play_spell_cast_sequence；ghidra 0x278A4 fd2_execute_special_attack_skill；ghidra 0x28058 fd2_execute_summon_spell_cast | 保留 | |
| 每張底座是橢圓平台，表面是草地、泥土、木板、石板、雪地等材質 | data TAI.DAT[4]；data TAI.DAT[7]；data TAI.DAT[17]；data TAI.DAT[40]；run 以 FDOTHER.DAT 第 0 筆的調色盤解出全部 56 筆逐張看過，40 張底座圖都是橢圓平台 | 保留 | |
| 檔案大小 94,917 bytes，56 筆，編號 0–55 | data TAI.DAT+0x6-0xE9；run 讀位移表：57 個位移、最後一個等於檔案大小 | 保留 | |
| 檔案裡只有圖，沒有調色盤或戰鬥數值 | run 逐筆依 RLE 4-op 解碼，56 筆都剛好用完全部 bytes，沒有多出的資料 | 修改 | 原來還寫「palette 另由 FDOTHER.DAT 載入」，與本檔無關，刪去；只留檔案內容本身的說法 |

## L11-20 8:ed8016d74e8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL archive，每筆是 RLE 4-op 圖 | repo resource_info/overview.md；repo resource_info/codecs.md；data TAI.DAT+0x0-0x5；ghidra 0x111BA fd2_load_dat_resource；ghidra 0x4E63D fd2_rle_blit_sprite | 改成連結 | 原來重述 stream 的欄位位移與 command byte；正本在 codecs.md，這裡只留寬高與連結 |
| 40 張底座圖，寬 153–155、高 39–42；16 筆空白圖的編號與內容 | run 逐筆解碼：寬高的最小與最大值、內容等於 `0A 00 03 00 C9 C9 C9` 的編號 | 修改 | 原來只寫 16 筆空白，沒有列出編號，也沒有底座的尺寸；補上 |
| 空白圖三列都是跳過 10 像素，畫了看不到 | data TAI.DAT[3]；run 解碼後不透明像素為 0；ghidra 0x4E6DC-0x4E6E9 fd2_rle_blit_sprite | 保留 | |

## L24-35 11:358f6ce8c3cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號與 BG.DAT 共用地形編號，取自格子地形屬性 +2 byte | ghidra 0x12E99-0x12E9C fd2_read_tile_attribute_at_pos；src src/battle/battle.c:811-830 fd2_read_tile_attribute_at_pos；src src/include/battle.h:59；ghidra 0x28052-0x28073 fd2_execute_summon_spell_cast | 修改 | 原來稱 tile attribute byte（out-buf +6）；+6 是讀出後暫存結構的位移，改寫成屬性表本身的 +2 |
| 全程式 6 處載入，都經由 fd2_load_dat_resource，檔名字串在 0x52393 | ghidra 0x52393 data_fd2_string_resource_filename_tai_dat；run 查 0x52393 的參照，恰好 6 筆：0x278A4、0x28058、0x28837、0x28C46、0x2A935、0x2C58A | 保留 | |
| fd2_play_full_combat_cinematic 用非敵方單位腳下的地形 | ghidra 0x28B51-0x28B5F, 0x28BB6-0x28C11, 0x28C41-0x28C4B fd2_play_full_combat_cinematic；src src/anim/anicine.c:387-443 fd2_play_full_combat_cinematic | 修改 | 原來只說「腳下」，沒有說是哪一方；是攻擊者或防守者中不屬於敵方的那一個 |
| fd2_play_spell_cast_sequence 施法者是敵方時用目標的地形，否則用施法者的 | ghidra 0x2A8B8-0x2A93A fd2_play_spell_cast_sequence；src src/anim/anispell.c:680-700 fd2_play_spell_cast_sequence | 修改 | 原來寫「施法者／目標」，沒有說明何時用哪一個 |
| fd2_execute_special_attack_skill 用施法者腳下的地形 | ghidra 0x2783D-0x278A9 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1064-1077 fd2_execute_special_attack_skill | 保留 | |
| fd2_execute_summon_spell_cast 用施法者腳下的地形 | ghidra 0x2803A-0x2805D fd2_execute_summon_spell_cast；src src/spell/spellcin.c:1336-1344 fd2_execute_summon_spell_cast | 保留 | |
| fd2_play_figani_char_intro_animation 固定載入 3 | ghidra 0x28833-0x2883C fd2_play_figani_char_intro_animation | 保留 | |
| fd2_play_final_chapter_30_ending 固定載入 3 | ghidra 0x2C584-0x2C58F fd2_play_final_chapter_30_ending | 保留 | |

## L37-48 10:8485df88b00f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哪些單位會飛行見 races.md（職業龍騎士或種族龍人、魔族，達克塞除外） | repo assets/races.md；ghidra 0x28BDA-0x28BF8 fd2_play_full_combat_cinematic；ghidra 0x1F183 fd2_check_char_is_flying；src src/battle/battle.c:420-432 fd2_check_char_is_flying；data FDTXT.DAT[0] | 修改 | 原來寫 bClass 0x13、archetype 4/5、portrait≠0x1c，看不出是哪些單位；改用名稱 |
| 該表只有 0 與 3 兩種值，各章的值見 bg.md | ghidra 0x52363 data_fd2_chapter_combat_cinematic_default_terrain_table；src src/table/chtab2.c:133-151 data_fd2_chapter_combat_cinematic_default_terrain_table | 修改 | 原來稱 per-chapter cinematic override byte，沒有寫出內容 |
| 物理攻擊直接用這個值，飛行單位腳下一律沒有底座 | ghidra 0x28BFA-0x28C0A, 0x28C41 fd2_play_full_combat_cinematic；data TAI.DAT[0]；data TAI.DAT[3] | 修改 | 原來只寫「override==0 亦不退回」，沒有說出結果；表中的值只有 0 與 3，兩張都是空白圖 |
| 法術在預設值是 0 時改用格子的地形 | ghidra 0x2A8C5-0x2A8E4 fd2_play_spell_cast_sequence；ghidra 0x2B634-0x2B64E fd2_resolve_terrain_for_aoe_targets | 修改 | 原來沒有寫法術對飛行單位的規則；補上 |
| 多個目標時從最後一個往前決定 | ghidra 0x2B602-0x2B650 fd2_resolve_terrain_for_aoe_targets；src src/battle/btl_aitg.c:935-955 fd2_resolve_terrain_for_aoe_targets | 修改 | 原來沒有寫；補上 |
| 片尾對打逐組指定地形編號，直接當編號用 | ghidra 0x2C2A0 fd2_play_game_ending_cinematic；ghidra 0x28C15-0x28C23 fd2_play_full_combat_cinematic；src src/anim/aniend.c:501-504,666-667 fd2_play_game_ending_cinematic | 修改 | 原來寫「scripted event 強制固定值」；值是片尾每一組各自指定的，不是固定值 |
| 攻擊者是聖寇拉斯、龍騎士亞雷斯，或防守者是龍騎士洛娜時改用 3 | ghidra 0x28C27-0x28C3C fd2_play_full_combat_cinematic；ghidra 0x31823-0x31825 fd2_build_promotion_candidates_with_targets；ghidra 0x6162A data_fd2_battle_class_promotion_data_table；data FDTXT.DAT[0] | 修改 | 原來沒有寫這個例外；0x36、0x37 是亞雷斯、洛娜的編號加 0x32，轉職表中職業都是 0x13 龍騎士 |

## L52-61 8:ed4f8e7aa310

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 定位 (0xA4, 0x9D)，在 (0, 0x32) 的背景之上、右側單位之下 | ghidra 0x291AB-0x291CF fd2_play_char_intro_slide_in_anim；ghidra 0x28F5D-0x28F97 fd2_play_full_combat_cinematic；ghidra 0x29E92-0x29EBB fd2_animate_bg_scroll_left_transition；ghidra 0x2B369-0x2B39D, 0x2B444-0x2B476 fd2_play_spell_cast_sequence；ghidra 0x2B795-0x2B7BF fd2_play_figani_animation_loop | 保留 | |
| 非敵方單位滑入時底座一起移動，每格 10 像素 | ghidra 0x291A5-0x291CF fd2_play_char_intro_slide_in_anim；src src/anim/anicine.c:640-659 fd2_play_char_intro_slide_in_anim | 修改 | 原來寫「每次都固定畫在」同一座標；滑入時底座會跟著單位移動 |
| 敵方單位滑入時底座先畫好；右側沒有單位時不畫 | ghidra 0x2927E-0x292A6 fd2_play_char_intro_slide_in_anim | 修改 | 原來沒有寫；補上 |
| 施法動作到達命中格時背景與底座染色 | ghidra 0x2B738-0x2B7C4 fd2_play_figani_animation_loop；src src/anim/anicine.c:1166-1185 fd2_play_figani_animation_loop | 修改 | 原來只說會交給換色版函式，沒有說何時 |
| 法術結束時三格依序換用三張換色表，最後畫回原色 | ghidra 0x2B30F-0x2B3A2, 0x2B3FE-0x2B47B fd2_play_spell_cast_sequence；src src/anim/anispell.c:924-946 fd2_play_spell_cast_sequence | 修改 | 同上；補上時機 |

## L65-67 3:83f16f389dc9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 雙方同在一個畫面的物理攻擊，背景依左側單位、底座依右側單位 | ghidra 0x28B51-0x28C11, 0x28CBD-0x28D4D fd2_play_full_combat_cinematic | 修改 | 原來寫背景與底座「成對載入」，容易誤會成同號；兩者各依一側的地形 |
| 法術的背景依左側單位、底座依右側單位 | ghidra 0x2A8FC-0x2A93A fd2_play_spell_cast_sequence | 修改 | 同上 |
| 召喚的背景與底座都依施法者的地形 | ghidra 0x2804E-0x28078 fd2_execute_summon_spell_cast | 保留 | |
| BG.DAT 空白圖內容相同、10 筆；0–3、25、48 只有 TAI.DAT 是空白 | data BG.DAT[11]；data BG.DAT[3]；data BG.DAT[25]；data BG.DAT[48]；run 比對兩檔每一筆是否等於 `0A 00 03 00 C9 C9 C9` | 修改 | 原來只說共用同一個空白內容；補上兩檔筆數不同與差在哪幾筆 |

## L71-72 2:14d3451e5d1b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| bg_tai_decoder.py 能列出大小與開頭 bytes、統計 TAI.DAT 的大小，不能輸出底座圖 | repo tools/decoders/bg_tai_decoder.py:36-86；run `python tools/decoders/bg_tai_decoder.py --tai-summary`，56 筆，7 bytes 的 16 筆 | 修改 | 原來寫有解碼與 round-trip render 驗證；工具沒有解 TAI.DAT 的功能 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔名 TAI 近似 Terrain AI 的縮寫，與 AI 邏輯無關 | data TAI.DAT+0x0-0x5；ghidra 0x52393 data_fd2_string_resource_filename_tai_dat | 刪除 | 原在開頭；檔案與程式都沒有檔名由來的證據，讀者也不需要 |
| 6 個載入點的 old_buf 都是 0，TAI 與 BG 各自配置與釋放 | ghidra 0x111C7-0x111D5 fd2_load_dat_resource | 刪除 | 原在「載入與繪製」；說法沒錯，但那是載入函式的一般用法，對了解這個檔沒有幫助 |
