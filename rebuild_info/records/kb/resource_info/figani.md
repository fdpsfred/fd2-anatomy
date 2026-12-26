# resource_info/figani.md

判斷者：agent
commit：d5468ad80

## L3-4 2:07d0555b65ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是全螢幕演出中單位的全身動畫 | src src/spell/spellcin.c:1103-1118 fd2_execute_special_attack_skill；src src/spell/spellcin.c:1356-1362 fd2_execute_summon_spell_cast；src src/anim/anicine.c:443-466 fd2_play_full_combat_cinematic；src src/anim/anispell.c:336-342 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:712-732 fd2_play_spell_cast_sequence；src src/anim/aniend.c:818-823 fd2_play_final_chapter_30_ending | 修改 | 原標題與首句寫「劍技／召喚動畫」；一般戰鬥、法術、轉職與結局也用這個檔，每個形態都有自己的姿勢表 |
| 檔案大小 15,279,582 bytes、408 筆 | data FIGANI.DAT+0x0-0x66a；run 讀 fd2_game_files/FIGANI.DAT 的位移表：409 個位移，最後一個等於檔案大小 | 保留 | |

## L6-6 1:dd95f8a50e91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 95 初版有 4 筆不同，細節在版本差異文件 | repo resource_info/version_diff.md；run 逐筆比對 95 初版與 fd2_game_files 的 FIGANI.DAT，只有第 0x96 到 0x99 筆不同 | 改成連結 | 原來重述了索爾台座等細節，正本已有 |

## L10-12 3:2875886a1a9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL 格式 | data FIGANI.DAT+0x0-0x66a；repo resource_info/overview.md | 保留 | |
| 每一筆是檔頭、位移表與一個個帶 RLE 圖的姿勢 | src src/include/anim.h:66-95；src src/anim/anicine.c:701-711 fd2_blit_indexed_sprite；run 解析 264 筆非空資源，第一個位移都等於 8 加姿勢數乘 4，每張圖的寬不超過 320、高不超過 200 | 修改 | 原寫「純 RLE 像素流」；前面其實有檔頭、位移表與每個姿勢的 9 bytes 資料 |
| 沒有 ANI.DAT 那種 AFM 工具檔頭 | data FIGANI.DAT[0]；data ANI.DAT[0]；run 在整個 FIGANI.DAT 搜尋 AFM、Copyright、Tsung、199x，沒有命中；repo resource_info/ani.md | 改成連結 | 原來重述 AFM 檔頭的作者與年份，正本在 ANI.DAT 的文件 |

## L16-22 6:3703723128b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 筆號是 form_id 乘 3 加組內位置 | src src/include/anim.h:35-42；ghidra 0x279DC-0x27A07, 0x280E0-0x28104, 0x2C621-0x2C64B | 修改 | 原用 portrait_id 稱呼；欄位是 runtime_char 的 form_id |
| form_id 與 DATO.DAT 頭像是同一套編號，兩個檔都對應 136 個形態 | src src/anim/aniend.c:812-823,857-860 fd2_play_final_chapter_30_ending；data FIGANI.DAT[407]；data DATO.DAT[135] | 保留 | |
| 組內位置的列舉是 figani_sheet_slot | src src/include/anim.h:37-42 | 保留 | |

## L24-28 5:72f9d29d4eb0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 組內位置 0 是待機姿勢表與它的用途 | src src/spell/spellcin.c:1105-1106,1114-1126 fd2_execute_special_attack_skill；src src/anim/anicine.c:443-448,514-524 fd2_play_full_combat_cinematic；src src/anim/anispell.c:336-342,372-390 fd2_play_class_promotion_cinematic；src src/anim/aniend.c:821-836 fd2_play_final_chapter_30_ending | 修改 | 原只寫「基本動畫」，改寫實際使用處 |
| 組內位置 1 是攻擊姿勢表與它的用途 | src src/anim/anicine.c:449-466 fd2_play_full_combat_cinematic；src src/anim/anicine.c:225-227,241-258 fd2_play_figani_char_intro_animation；src src/battle/btl_ai.c:460-469 fd2_execute_ai_item_use；src src/spell/spellcin.c:1360-1374 fd2_execute_summon_spell_cast；src src/anim/aniend.c:841-851 fd2_play_final_chapter_30_ending | 修改 | 原寫「法術詠唱／特殊攻擊」；主要用途是一般戰鬥的攻擊動作 |
| 組內位置 2 是施法姿勢表，給法術與劍技的施法者 | src src/spell/spellcin.c:1107-1109 fd2_execute_special_attack_skill；src src/anim/anispell.c:716-717 fd2_play_spell_cast_sequence；ghidra 0x27A04-0x27A14, 0x2A9FD-0x2AA0D | 修改 | 原只寫「多半是佔位資料」，沒有說明用途 |

## L30-32 3:129f0c12e7cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 很多形態的第 3 筆是 3 bytes 的空資源 00 00 0A | data FIGANI.DAT[2]；run 逐筆讀取，119 個形態的施法姿勢表都是這 3 bytes | 保留 | |
| 法術演出遇到空資源改載入攻擊姿勢表 | src src/anim/anispell.c:722-726 fd2_play_spell_cast_sequence；ghidra 0x2AA45-0x2AA54 | 修改 | 原文沒有提到這個替代 |
| 劍技不檢查空資源 | src src/spell/spellcin.c:1107-1110 fd2_execute_special_attack_skill；ghidra 0x27A04-0x27A24 | 修改 | 原文沒有提到 |

## L36-41 6:0993e4454f83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有內容與空資源的筆數：125／11、122／14、17／119，合計 264／144 | run 讀 fd2_game_files/FIGANI.DAT 全部 408 筆，依筆號除以 3 的餘數統計 | 保留 | |
| 各組的大小範圍、平均大小與姿勢數範圍 | run 同一支統計腳本：平均 23436.5、90240.8、78738.9 bytes | 修改 | 原寫的大小範圍（17 到 30 KB、30 到 200 KB 以上）與實際不符，改成實際最小、最大與平均值，並補上姿勢數 |

## L43-46 4:5386ea8ceb7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有待機、沒有攻擊姿勢表的形態 | run 逐筆讀取：待機為空的是形態 48、57、66、67、74、75、128 到 132，攻擊為空的再多 133 到 135；data FIGANI.DAT[144]；data FIGANI.DAT[400] | 修改 | 原文只有數量，補上是哪些形態 |
| 有施法姿勢表的 17 個形態 | run 逐筆讀取：18、19、25、32、34、50、90 到 92、104、105、107、110、124 到 127 | 修改 | 原文只有數量，補上是哪些形態 |

## L50-60 10:aa0a43763e87

commit：c14858449

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭 8 bytes 後接位移表，struct 是 anim_sheet | src src/include/anim.h:66-83；ghidra 0x29371-0x29375 | 修改 | 原寫位移表是 u32，src/ 的型別是 i32 |
| +0x00 是 1 byte 的姿勢總數，循環播放的折返點 | ghidra 0x2BA12-0x2BA19, 0x2B907-0x2B90E；src src/anim/anicine.c:1310-1312 fd2_step_figani_pose_animation | 修改 | 原把 +0 寫成 16 bit 的姿勢數；+0 與 +1 是兩個各 1 byte 的欄位 |
| +0x01 非 0 時戰鬥特寫把第一段當成獨立的一幕，之後捲動到對手那一側；0 時不看第一段的長度 | ghidra 0x29510-0x29516, 0x295C3-0x295C9, 0x2969F-0x296A5；src src/anim/anicine.c:870-912 fd2_execute_combat_hit_cinematic | 修改 | 原文沒有這個欄位（併在 16 bit 的姿勢數裡） |
| +0x02 是第一段的姿勢數，其餘是第二段 | ghidra 0x2B6E2-0x2B6EE, 0x27C98-0x27CBD；src src/spell/spellcin.c:1158-1160 fd2_execute_special_attack_skill | 修改 | 原寫成另一個 16 bit 姿勢數（caster 迴圈上界） |
| +0x04 是 1 byte 的音效庫編號，從 1 起算、0 是沒有 | ghidra 0x2BCBD-0x2BCC7 | 修改 | 原寫成 16 bit |
| +0x03、+0x05 起 3 bytes 程式不讀；後者檔案中都是 0 | src src/include/anim.h:70-72；run 逐筆讀取 264 筆非空資源的 +0x05 到 +0x07 | 修改 | 原寫 +6 是 16 bit 的保留欄位 |
| +0x08 起每個姿勢一個位移，從姿勢表開頭起算 | ghidra 0x29366-0x29375；data FIGANI.DAT[0]+0x8-0x17 | 保留 | |
| +0x03 只有第 13 筆是 3，其餘都是 0 | run 用 python 讀 FIGANI.DAT 全部 264 張有內容的姿勢表的 +0x03；data FIGANI.DAT[13] | 修改 | 原文只寫程式不讀 |

## L62-67 5:c69015cec348

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用的播放函式只播施法者姿勢表的第一段 | src src/anim/anicine.c:1155-1158 fd2_play_figani_animation_loop；ghidra 0x2B6E2-0x2B6EE | 修改 | 原把第一段的長度說成一般的迴圈上界 |
| 劍技對每個目標各播一次第二段 | src src/spell/spellcin.c:1128-1160 fd2_execute_special_attack_skill；ghidra 0x27C98-0x27CBD | 修改 | 新增；原文沒有第二段的說明 |
| 法術演出之後停在最後一個姿勢，咒殺術不畫施法者 | src src/anim/anispell.c:766,782-785,829-832,892-895 fd2_play_spell_cast_sequence | 修改 | 新增；原文沒有 |
| 第 30 章結局只播攻擊姿勢表的第一段 | src src/anim/aniend.c:841-851 fd2_play_final_chapter_30_ending；ghidra 0x2C773-0x2C77D | 修改 | 新增；原文沒有 |

## L69-77 8:b081a14ec41b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 264 張中 246 張兩個數目相等 | run 逐筆比較 +0x00 與 +0x02：待機 125、攻擊 108、施法 13 | 修改 | 原寫「通常相等」，改成實際數量 |
| 第一段獨立成幕的旗標只有 0 與 1；是 1 的 15 張與筆號 | run 逐筆讀取 +0x01；data FIGANI.DAT[25]+0x0-0x2；data FIGANI.DAT[98]+0x0-0x2 | 修改 | 新增；原文沒有這個欄位 |
| 程式只讀攻擊姿勢表的這個旗標 | src src/anim/anicine.c:452,870,940,1035；ghidra 0x28CB0, 0x29510, 0x29A52, 0x29B66；run 在 src/ 搜尋 lead_in_scene，只有這兩個函式讀 | 修改 | 新增 |
| 第 59、292、355 筆兩個數目不同而旗標是 0 | data FIGANI.DAT[59]+0x0-0x2；data FIGANI.DAT[292]+0x0-0x2；data FIGANI.DAT[355]+0x0-0x2 | 修改 | 新增 |
| 各組的音效庫編號範圍 | run 逐筆讀取 +0x04 | 修改 | 新增 |

## L79-80 2:bc381fc83088

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音效庫編號 1 到 6 換成 FDOTHER.DAT 第 0x30 到 0x35 筆 | ghidra 0x2BC9A-0x2BCE4 fd2_load_figani_sfx_bank；ghidra 0x525D6-0x525DB | 保留 | |
| 對照表與音效庫內容 | repo resource_info/fdother.md | 改成連結 | 原文重述對照表的位址與標籤，正本已有 |

## L84-97 12:380cb2997fba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個姿勢有 9 bytes 的 anim_frame，之後是 RLE 圖 | src src/include/anim.h:85-105；ghidra 0x2938F-0x29393 | 保留 | |
| +0x00、+0x02 是繪製位置的 x、y 位移 | ghidra 0x2937A-0x2938E；src src/anim/anicine.c:706-710 fd2_blit_indexed_sprite | 修改 | 原寫成圖的寬與高；寬高其實在後面的 RLE 圖開頭 |
| +0x04 是 1 時觸發效果，檔案中只有 0 與 1 | ghidra 0x2B73C-0x2B743, 0x27CF9-0x27D00, 0x29882-0x29889；run 讀取全部 2118 個姿勢 | 修改 | 原寫「1 是施法幀」；戰鬥與劍技也用它標示命中 |
| +0x05 是音效庫中的索引，0 不播 | ghidra 0x2B71D-0x2B730, 0x295D3-0x295EB | 保留 | |
| +0x06 是停留長度，單位是 BIOS tick | ghidra 0x295B5-0x295BA, 0x2B91E-0x2B928, 0x27E33-0x27E35 | 修改 | 原只寫 sub-frame 數，沒有寫一個是多久 |
| +0x07 的 bit 0 決定繪製先後 | ghidra 0x297D5-0x297D9, 0x29839-0x2983D, 0x29AA9-0x29AAD, 0x29B0D-0x29B11 | 修改 | 原文沒有這個欄位 |
| +0x08 程式不讀，檔案中都是 0 | src src/include/anim.h:94；run 讀取全部 2118 個姿勢 | 修改 | 原文沒有這個欄位 |
| RLE 圖的寬高在它自己的開頭 | data FIGANI.DAT[0]+0x21-0x24；repo resource_info/codecs.md | 改成連結 | 編碼的正本在 codecs.md |
| fd2_blit_indexed_sprite 依位移表與 x、y 位移畫一個姿勢 | src src/anim/anicine.c:701-711 fd2_blit_indexed_sprite；ghidra 0x2935B fd2_blit_indexed_sprite | 保留 | |

## L99-106 7:06c140468c75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰鬥特寫中不是 0 的姿勢算一次命中，傷害平均分配，沒落空時震動並閃剪影 | src src/anim/anicine.c:834-843,915-933 fd2_execute_combat_hit_cinematic；ghidra 0x2971C-0x29726 | 修改 | 原只寫施法的情形 |
| 最後一次命中的姿勢等於 1 時，中毒與暴擊閃調色盤第 0 色 | src src/anim/anicine.c:984-1009 fd2_execute_combat_hit_cinematic；ghidra 0x29882-0x2988F | 修改 | 新增 |
| 共用播放函式扣 MP，攻擊法術與召喚另外閃光、播放法術音效 | src src/anim/anicine.c:1168-1187 fd2_play_figani_animation_loop；ghidra 0x2B73C-0x2B7D6 | 修改 | 原寫扣 MP 加閃光，沒有寫閃光只限攻擊法術與召喚 |
| 劍技第二段扣目標的 HP，震動並閃剪影 | src src/spell/spellcin.c:1165-1187 fd2_execute_special_attack_skill；ghidra 0x27CF9-0x27D6A | 修改 | 新增 |

## L108-113 5:b7e4e73a8d3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰鬥特寫、電腦操作的單位使用道具的演出、劍技第二段都播放姿勢的音效；落空的命中姿勢改播第 0 個 | src src/anim/anicine.c:878-880,925-936 fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:246-249 fd2_play_figani_char_intro_animation；src src/spell/spellcin.c:1161-1164 fd2_execute_special_attack_skill；ghidra 0x297A0-0x297A8 | 修改 | 新增 |
| 共用播放函式只在四個劍技時播放 | src src/anim/anicine.c:1160-1166 fd2_play_figani_animation_loop；src src/include/common.h:630-637；ghidra 0x2B70A-0x2B730 | 修改 | 新增 |
| bit 0 的繪製先後：敵軍攻擊時 1 是畫在防守方之後，其他隊伍相反 | src src/anim/anicine.c:948-982 fd2_execute_combat_hit_cinematic；ghidra 0x29A9D-0x29AAD, 0x297D5-0x297D9, 0x29839-0x2983D, 0x29B0D-0x29B11 | 修改 | 新增 |

## L115-138 22:79f83229f493

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 0 筆的檔頭與位移表 | data FIGANI.DAT[0]+0x0-0x17 | 修改 | 數值不變，欄位依 1 byte 的寬度重新標示 |
| 第 0 筆第 0 個姿勢的資料 | data FIGANI.DAT[0]+0x18-0x24 | 修改 | 新增，示範 x、y 位移與圖的寬高是兩組不同的數字 |

## L142-152 10:bfeece1fe6e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 載入的只有 7 個函式，都經過 fd2_load_dat_resource | ghidra 0x52388 data_fd2_string_resource_filename_figani_dat；run 以 Ghidra 列出檔名字串的引用，共 19 筆，全在這 7 個函式，都是推入後呼叫 0x111BA | 修改 | 原寫各呼叫處的引數「尚未定案」，已全部讀過 |
| 劍技載入待機與施法、目標待機 | ghidra 0x279E1-0x27A14, 0x27A64-0x27A81 | 修改 | 原寫第 0、1 筆；施法者的是第 0 與第 2 筆，目標只有第 0 筆 |
| 召喚載入待機與攻擊 | ghidra 0x280E0-0x2810C | 修改 | 原寫「加上由法術編號算出的筆」；法術編號決定的是 FDOTHER.DAT 的召喚圖 |
| 電腦操作的單位使用道具的演出載入待機與攻擊，只有直線範圍才播 | ghidra 0x2884C-0x28876；src src/battle/btl_ai.c:460-469 fd2_execute_ai_item_use | 保留 | |
| 戰鬥特寫載入雙方待機、攻擊方的攻擊，與有條件的防守方攻擊 | ghidra 0x28C57-0x28CA4, 0x28CEF-0x28D23 | 修改 | 原只寫雙方的第 0 筆 |
| 轉職載入前後兩個形態的待機 | ghidra 0x2A377-0x2A3A8；src src/anim/anispell.c:336-342 fd2_play_class_promotion_cinematic | 保留 | |
| 法術演出載入施法者待機與施法（或攻擊）、每個目標待機 | ghidra 0x2A9D6-0x2AA0D, 0x2AA45-0x2AA54, 0x2AA87-0x2AA9D | 修改 | 原文漏了目標與替代的攻擊姿勢表 |
| 結局載入每位隊員的攻擊與待機 | ghidra 0x2C621-0x2C650；src src/anim/aniend.c:804-823 fd2_play_final_chapter_30_ending | 修改 | 原寫反編譯的變數名稱 iVar6，沒有說明 |

## L154-155 2:5357a95c9a7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖上的法術命中動畫不用 FIGANI.DAT | src src/anim/anicombt.c:149-240 fd2_animate_spell_impact_per_target；repo program_info/anim.md | 改成連結 | 原有整節說明三張法術動畫表；它們與這個檔無關，正本在動畫系統的文件 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播放與解碼的程式不是獨立掛名的引擎 | src src/anim/anicine.c:701-711 fd2_blit_indexed_sprite | 刪除 | 原在「檔案格式」；與檔案格式無關 |
| 0x51F75 是音效觸發的畫格編號 | ghidra 0x1C504-0x1C514；src src/anim/anicombt.c:165-168,219-221 fd2_animate_spell_impact_per_target | 刪除 | 原在三張法術動畫表一節；內容其實是第 0 格播放的音效編號，0 表示不播，而且與這個檔無關 |
| 三張表涵蓋法術編號 0 到 35 | src src/anim/anicombt.c:156-168 fd2_animate_spell_impact_per_target | 刪除 | 原在同一節；表只有 33 項 |
| 依「動態範圍」與「佔位」分類的比例表 | run 讀取全部 408 筆：264 筆有內容、144 筆是空資源 | 刪除 | 原在文末；數字與內容統計重複，分類名稱沒有意義 |
