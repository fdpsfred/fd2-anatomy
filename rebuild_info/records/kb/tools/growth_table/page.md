# tools/growth_table/page.md

判斷者：agent
commit：7658b2e1a

## L5-7 3:3d7c0da45d69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單一檔案、不引用外部檔案、系統字型、字級、寬度 | repo tools/growth_table/page_template.html:9-355,499-500；repo tools/growth_table/page_template.html:69,80 | 保留 | |
| 三個分頁的順序與預設，網址記住分頁，其他網址開啟屬性排名 | repo tools/growth_table/page_template.html:380-384,966-995,1021 | 保留 | |
| 左右方向鍵切換 | repo tools/growth_table/page_template.html:985-992 | 修改 | 原寫「左右方向鍵可以切換」；按鍵只掛在分頁標籤上，補上焦點的條件 |
| 主題跟隨系統，按過後記住 | repo tools/growth_table/page_template.html:28,43,54,997-1007 | 保留 | |

## L11-13 3:872a4013b2a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑桿 LV20～LV40，三個分頁都依它計算，範圍來自遊戲 | repo tools/growth_table/page_template.html:1009-1014；repo tools/growth_table/gen_growth.py:137-144；ghidra 0x317E6 fd2_build_promotion_candidates_with_targets；ghidra 0x1E2EF fd2_process_xp_and_level_up_for_char；run gen_growth.load() 的 promote_min 是 20、level_max 是 40 | 保留 | |
| 轉職當下擲一次新職業的成長，等級回到 1，所以 N 級是加 N 次 | ghidra 0x31694-0x316F1, 0x31772 fd2_execute_class_promotion_with_dialog；src src/ui_menu/promote.c:337-346,362 fd2_execute_class_promotion_with_dialog；repo tools/growth_table/page_template.html:527-538 | 修改 | 原寫「加上新職業的成長 ×N」，並只寫檔名；改成「N 次」，補上函式名與位址 |
| 加入時超過所選等級的以加入等級轉職 | repo tools/growth_table/page_template.html:539-556 | 保留 | |

## L17-25 7:34a2ab9b8282

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 累計等級與轉職虛線 | repo tools/growth_table/page_template.html:575-582,846,857-858 | 保留 | |
| 進階職業角色對齊，沒有可轉職角色時照自己的等級 | repo tools/growth_table/page_template.html:562-582,801-819 | 修改 | 補上對齊的方式：它們的 N 級也畫在第 P + N 級，原文只說「之後開始畫」 |
| 莎拉、蘭斯洛特加入時就是進階職業 | run gen_growth.load() 的形態：莎拉只有龍騎士、蘭斯洛特只有聖騎士；ghidra 0x317EB-0x317F3 fd2_build_promotion_candidates_with_targets | 保留 | |
| 蓋亞與渥德照實際等級畫到 99 級 | repo tools/growth_table/page_template.html:568-569,575-582；ghidra 0x1E2E0-0x1E2EA fd2_process_xp_and_level_up_for_char | 保留 | |
| 滑鼠提示與延伸的虛線 | repo tools/growth_table/page_template.html:865-866,882-905 | 保留 | |
| 縱軸用最大成長，範圍模式的畫法 | repo tools/growth_table/page_template.html:832-847,861-864 | 保留 | |
| 角色明細的折線圖是範圍模式 | repo tools/growth_table/page_template.html:712-728 | 修改 | 新增；原文只說範圍模式，沒有寫明細固定用它 |

## L29-32 4:f037bac6faa5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 種顏色依固定順序配給，兩個主題各一組 | repo tools/growth_table/page_template.html:24-25,38-39,50-51,61-62,503,737 | 保留 | |
| 相鄰與前三色的距離至少 15 與 8，並由 test_page.py 檢查 | repo tools/growth_table/test_page.py:331-369；run 以同樣的公式重算兩組顏色：正常視覺最小 19.6 與 19.3，紅色盲 9.1 與 8.4，綠色盲 9.2 與 9.4 | 保留 | |
| 不相鄰的顏色沒有保證 | run 重算不相鄰的組合：紅與橙在兩個主題的正常視覺都是 7.1，綠與青在深色主題是 11.9，淺色主題則在 15 以上 | 修改 | 原寫「紅與橙、綠與青」；綠與青只有深色主題低於門檻，補上這個條件 |
| 圖例、線尾標籤、滑鼠提示與數值表都寫名字 | repo tools/growth_table/page_template.html:783-792,823-829,869-877,890-897 | 保留 | |

## L36-38 3:d10e90724eb5

commit：215082683

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每屬性一欄，每欄 47 條，依最高等級排名 | repo tools/growth_table/page_template.html:910-925；run gen_growth.load() 的 32 名角色共 47 個職業組合 | 保留 | |
| 可切換最大最小與順序 | repo tools/growth_table/page_template.html:916-960 | 保留 | |
| 橫條的兩段、短線與長度 | repo tools/growth_table/page_template.html:341-348,923-934 | 修改 | 原寫「橫條的實色到最小值，淺色段到最大值」；兩段都是半透明的同一種顏色，只有深淺不同，改成較深與較淺的一段 |
| 名次與名字在左、數值在右、都有描邊 | repo tools/growth_table/page_template.html:21-22,349-354,934-935 | 保留 | |
| 窄螢幕一次只顯示一欄 | repo tools/growth_table/page_template.html:324-329,947-955 | 保留 | |
| 47 條全部攤開，隨頁面捲動 | repo tools/growth_table/page_template.html:340；repo tools/growth_table/test_page.py:841-869 | 修改 | 依使用者的決定改了網頁，原來每欄各自捲動，文件沒有寫 |

## L42-45 4:ca62ec64632a

commit：215082683

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選單攤開、隨頁面捲動，窄螢幕時在上方 | repo tools/growth_table/page_template.html:242-247；repo tools/growth_table/test_page.py:841-869 | 修改 | 依使用者的決定改了網頁，原寫選單固定在畫面上 |
| 依角色分組、每個組合一個按鈕，最多 8 條，選滿停用，顏色不變 | repo tools/growth_table/page_template.html:728-735,749-774 | 保留 | |
| 預設四條、最大成長；線尾標籤的條件 | repo tools/growth_table/page_template.html:728-733,842,866-874；run 四個預設形態是索爾的英雄、哈諾的聖戰士、凱麗的武聖、蓋亞的機兵 | 保留 | |
| 數值表每 5 級一次加最後一級，版面同逐級數值表 | repo tools/growth_table/page_template.html:204-218,779-789,690-706 | 保留 | |
| 推導依據移到右欄，在折線圖與數值表下面 | repo tools/growth_table/page_template.html:426-440,977-979 | 修改 | 刪掉「讓左側選單能固定在畫面上」，選單不再固定 |

## L49-51 3:1525e97280ed

commit：215082683

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名單固定在畫面上，放不下時在名單內捲動；窄螢幕時在上方且不固定 | repo tools/growth_table/page_template.html:149-153 | 修改 | 原寫「窄螢幕時同上」，指的是比較分頁的選單；那個選單不再固定，所以在這裡寫明 |
| 名單的三欄與較窄時的一欄 | repo tools/growth_table/page_template.html:144-158,599-621 | 保留 | |
| 右側各區塊的順序與內容 | repo tools/growth_table/page_template.html:644-687,709-725 | 保留 | |

## L53-55 3:9c59709953bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部攤開、表頭留在頂端、可橫向捲動 | repo tools/growth_table/page_template.html:198-219,693-711 | 保留 | |
| 各級學會的法術；基礎職業的表列到上限並標示轉職的位置；轉職後的表以說明列開頭 | repo tools/growth_table/page_template.html:627-645 | 保留 | |

## L59-60 2:47a35961fb35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 網頁內嵌的內容，各級由 JavaScript 計算，gen_growth.py 用相同公式 | repo tools/growth_table/gen_growth.py:239-254；repo tools/growth_table/page_template.html:508-556；repo tools/growth_table/spot_check.py:1-5 | 修改 | 原來只列成長範圍、法術與加入方式；內嵌的參數還有移動力與轉職道具，補上 |

## L62-63 2:23afa95fc482

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料的來源 | repo tools/cut_content/program.py:46-52,133-139,406-419；repo tools/cut_content/units.py:48-69；repo tools/cut_content/story.py:129-132；repo tools/growth_table/gen_growth.py:129-150 | 修改 | 補上出場紀錄讀自 FDFIELD.DAT；原文漏了這個來源 |
| 模板的兩種標記 | repo tools/growth_table/build_page.py:26-32；repo tools/growth_table/page_template.html:461,466,499 | 保留 | |

## L64-67 4:0dc8a9bd702a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 加入等級的兩種來源與工具的判斷 | repo tools/growth_table/gen_growth.py:192-210；ghidra 0x11555-0x11576 fd2_save_runtime_char_to_template；ghidra 0x112EE fd2_init_runtime_char_from_base_growth；run 列出每個加入呼叫：4 個在戰鬥事件中，10 個之後還會寫回，合計 14 名用出場紀錄，其餘用基礎表 | 修改 | 原寫只看「加入之後還會執行寫回」；工具另外把戰鬥中的事件一律算進來，因為寫回在該章結尾的另一個函式 |
| 每名角色只有一種加入等級 | repo tools/growth_table/gen_growth.py:196-210；run gen_growth.load() 對 32 名角色都只得到一種 | 保留 | |
| 加入時的法術與升級學法術 | ghidra 0x11399-0x113A3 fd2_init_runtime_char_from_base_growth；ghidra 0x10F7F-0x10F8D fd2_init_runtime_char_for_battle；ghidra 0x1E374-0x1E39A fd2_process_xp_and_level_up_for_char；repo tools/growth_table/gen_growth.py:167-175 | 保留 | |

## L68-68 1:51fd6baf9c11

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 加入時機的文字來源與章次的核對 | repo tools/growth_table/gen_growth.py:79-92；repo tools/growth_table/test_growth_table.py:274-300；repo assets/characters.md:6-47 | 保留 | |

## L69-69 1:965aa61fe154

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯轉職會停住，不列入 | ghidra 0x317E6-0x317F3 fd2_build_promotion_candidates_with_targets；ghidra 0x2A508 fd2_play_class_promotion_cinematic；data FIGANI.DAT[144]；data FIGANI.DAT[145]；data FIGANI.DAT[146]；repo tools/growth_table/gen_growth.py:25-26,212-219；repo program_info/known_bugs.md:76-86 | 保留 | |

## L70-72 3:db3c84cab926

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最大成長 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；repo tools/growth_table/gen_growth.py:74-76 | 修改 | 補上「成長表的」，原文沒有說是哪一個上界 |
| 出場、升級與轉職的正本 | repo program_info/battle.md:42-60,345-362；repo assets/tables/class_promotion.md:1-35；ghidra 0x10E42-0x10EB9 fd2_init_runtime_char_for_battle | 保留 | |

## L76-78 3:35f0e951a125

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不同之處都是攻略本錯，其他核對過的相同 | run 以 gen_growth.load() 算出逐級數值，和攻略本未更正的各列逐一比較：各屬性共 1145 個值，不同的 36 個全部屬於下表的六名角色，升級增值與移動力的各列也相同；repo tools/growth_table/test_growth_table.py:62-93 | 保留 | |
| 沒有核對的範圍 | repo tools/growth_table/test_growth_table.py:96-107,123-135 | 修改 | 原寫「含裝備的排名」；轉職建議的表也有含裝備的數值，改成「含裝備的數值」 |
| 生命力與速度排名也跟著錯 | run 兩份排名的最大值各列都等於 (M) 列，平均值與更正後的數值相同，但米亞斯多德的 HP 與謝多的 DX 除外；repo tools/growth_table/test_growth_table.py:132-135 | 修改 | 新增；原文沒有說明排名受到影響 |
| 修改版的意思 | repo .claude/skills/fd2-knowledge/data/characters_ranks.md:9-11,78-83；repo tools/growth_table/test_growth_table.py:212-232 | 修改 | 新增；下表用了「修改版」而沒有解釋 |

## L80-84 5:9d8452970a43

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 希爾法 | ghidra 0x61FF3；ghidra 0x10E87-0x10E93 fd2_init_runtime_char_for_battle；run 以 gen_growth.load() 算出逐級數值，和攻略本未更正的各列逐一比較：AP 四列都多 100 | 保留 | |
| 謝多 | ghidra 0x6200F；ghidra 0x10EAD-0x10EB9 fd2_init_runtime_char_for_battle；run 以 gen_growth.load() 算出逐級數值，和攻略本未更正的各列逐一比較：DX 四列都少 27 | 保留 | |
| 巴拿羅西亞 | ghidra 0x6203D；ghidra 0x10E97-0x10EA3 fd2_init_runtime_char_for_battle；run 以 gen_growth.load() 算出逐級數值，和攻略本未更正的各列逐一比較：DP 四列都多 30 | 保留 | |

## L85-85 1:908a262dbebe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 米亞斯多德的加入等級 | ghidra 0x2388B-0x23892 fd2_chapter_12_end；src src/field/chend1.c:640-641 fd2_chapter_12_end；run 解 FDFIELD.DAT 第 12 章的出場紀錄：陣營 1（友軍）、18 級，而基礎表是 21 級 | 修改 | 原寫「客人」；出場紀錄的陣營是友軍 |

## L86-87 2:62fa626fd4af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 渥德 | run 400 + 49 × (8 + 13) ÷ 2 = 914.5，成長範圍與 50 級的 AP 由 gen_growth.load() 取得 | 保留 | |
| 哈瓦特 | ghidra 0x1E546-0x1E558 fd2_roll_stat_gain_and_show_message；run 以 gen_growth.load() 算出逐級數值，和攻略本未更正的各列逐一比較：三個 (M) 列的 DX 各多 17 | 修改 | 補上成長固定時為什麼不會多加，原文只給位址 |
