# chapters/_index.md

判斷者：agent
commit：62d36e662

## L3-4 2:f1536e04ed34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每份文件的內容 | run 列出 30 份 chapters/chapter_NN.md 的二級標題：加入角色、敵人配置、寶物、商店、特殊機制、程式流程、事件、對話，30 份都有 | 修改 | 原寫「劇情概要 → … → Handler 流程 → FDFIELD event script」的舊節名，而且說只有部分章有商店一節；各章文件的節已經一致 |
| 章號從 1 起算，chapter_id 是章號減 1 | src src/table/chtab.c:74-105 data_fd2_chapter_init_handler_table；src src/table/chtab.c:118-149 data_fd2_chapter_end_handler_table | 修改 | 原寫「0-based（ch1 = 0）」，改成白話 |

## L6-6 1:3da24a73f790

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文字行之後直接接文字或說話者就是 LINE_ADVANCE，其他控制碼照寫 | run 改寫前統計 30 份文件的對話：3267 個 LINE_ADVANCE 都在文字行之後，接著是文字 2198 處、說話者 1069 處，沒有連續出現，文字行之後接文字或說話者而沒有 LINE_ADVANCE 的是 0 處；run `python tools/decoders/fdtxt_dialog_decoder.py --check --all`，全部相同；ghidra 0x16322-0x16365 fd2_display_dialog_scene | 修改 | 新增；原來每個換行都另寫一行 `[LINE_ADVANCE]` |

## L8-8 1:1000748be54e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共通的內容在別的文件 | repo program_info/field.md；repo program_info/known_bugs.md；repo program_info/util.md | 修改 | 原說本索引是「跨章節事實的唯一正典」；現在勝敗條件、事件、bug、編成的正本都在別處 |

## L10-17 8:9ab7e82afc59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 流程、勝敗條件、事件對照表 | repo program_info/field.md | 改成連結 | 原總表的勝敗判定欄與「共用 handler 組」重複了 field.md 的內容，而且用 chars[0x32] 這類寫法、把第 29 章寫成踩格事件 |
| 原版 bug | repo program_info/known_bugs.md | 修改 | 原來沒有指引，補上 |
| 刪減與未用的內容 | repo cut_content/_index.md | 修改 | 原來沒有指引，補上 |
| 一定要選的出戰隊員 | repo program_info/util.md | 修改 | 原來沒有指引，補上 |
| FDFIELD.DAT 的編號 | repo resource_info/fdfield.md | 改成連結 | 原有 30 列的編號表與換算式，fdfield.md「各地圖一覽」已有同樣的表 |
| FDTXT.DAT 的編號 | repo resource_info/fdtxt.md | 改成連結 | 原有同一張表的對話編號欄與序章的說明，fdtxt.md「各筆的用途」已有 |

## L21-21 1:b06cc5caf10c

commit：3f8e3ca2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有註明的章敵人全滅就過關，所有章節索爾陣亡都算戰敗 | src src/battle/btl_turn.c:358-378 fd2_check_battle_end_condition；src src/field/chpost.c:288-301 fd2_chapter_18_post_action；src src/field/chpost.c:375-423 fd2_chapter_20_post_action；src src/field/chpost.c:526-540 fd2_chapter_23_post_action；src src/field/chpost.c:642-663 fd2_chapter_29_post_action；src src/field/chpost.c:696-714 fd2_chapter_30_post_action | 修改 | 原寫在「共用 handler 組」的 default post_action 一項，改成一句話，細節在 field.md；不做一般判定的第 18、20、23、29、30 章也都檢查索爾 |
| 過關條件只寫與一般情形不同的，其餘是特點 | repo program_info/field.md | 修改 | 原說整欄「只寫與這兩點不同的條件」，但這一欄多半還寫援軍與寶物 |

## L23-54 32:7d3d939f7f31

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 個章名與各章檔案的對應 | data FDTXT.DAT[0]；run 比對 global_text.md 第 550～579 頁、本表的章名與各章文件的一級標題，30 章全部相同 | 修改 | 原來沒有連結到各章文件，補上 |
| 第 1 章：序章在開戰前播放；四名隊員由開場加入 | src src/field/chinit.c:52-188 fd2_chapter_01_init | 修改 | 原寫「30 章唯一 prologue（Phase A–D 四段）」「悠妮預」；悠妮是正式隊員，序章是兩張地圖 |
| 第 1 章：哈諾第 3 回合登場並加入；他被打倒的事件把哈瓦特改成友軍 | src src/field/chevt1.c:172-195 fd2_chapter_event_handler_00__ch1_hanno_recruit；src src/field/chevt1.c:369-376 fd2_chapter_event_handler_04__ch1_hawat_berserk；data FDFIELD.DAT[1] | 修改 | 原寫「哈諾 turn-3」「哈瓦特暴走」，改成白話 |
| 第 2 章：結尾加入希莉亞；六名村民都活著時得到力量藥水 | src src/field/chend1.c:62-113 fd2_chapter_02_end | 修改 | 原寫「end +8」「item 0xC6」，原在總表與「隱藏獎勵」各寫一次 |
| 第 2 章：六名村民全部陣亡就戰敗 | src src/field/chpost.c:24-40 fd2_chapter_02_post_action | 修改 | 原寫「chars[5..10] survival」，看不出是全部陣亡才算 |
| 第 3 章：單位 6（鐵諾）沒有陣亡時加入 | src src/field/chend1.c:140-167 fd2_chapter_03_end | 修改 | 原寫「char[6] 存活條件」 |
| 第 3 章：第 3 回合的援軍，鐵諾陣亡就不來 | src src/field/chevt1.c:522-535 fd2_chapter_event_handler_09__ch3_reinforcement；data FDFIELD.DAT[7] | 修改 | 原寫「條件式招募」，沒有提援軍 |
| 第 4 章：第 4 回合四個獸人出場，打倒一個後其餘逃走 | src src/field/chevt1.c:558-565 fd2_chapter_event_handler_0b__ch4_reinforcement；src src/field/chevt1.c:589-599 fd2_chapter_event_handler_0c__ch4_orc_flee；data FDFIELD.DAT[10] | 修改 | 原寫「過場章」，不正確；這一章是正常的戰鬥 |
| 第 5 章：結尾加入瑪琳 | src src/field/chend1.c:222-244 fd2_chapter_05_end | 修改 | 原寫「end +10」 |
| 第 5 章：盜賊團與獸人逃走的時機 | src src/field/chevt1.c:849-869 fd2_chapter_event_handler_13__ch5_boss_defeat；src src/field/chevt1.c:737-744 fd2_chapter_event_handler_10__ch5_reinforcement；src src/field/chevt1.c:775-785 fd2_chapter_event_handler_11__ch5_orc_flee；data FDFIELD.DAT[13] | 修改 | 原來是「—」，補上 |
| 第 6 章：結尾加入貝克威 | src src/field/chend1.c:268-278 fd2_chapter_06_end | 修改 | 原寫「end +13」 |
| 第 6 章：打倒小隊長就沒有援軍 | src src/field/chevt1.c:952-960 fd2_chapter_event_handler_16__ch6_reinforcement；src src/field/chevt1.c:995-1013 fd2_chapter_event_handler_17__ch6_captain_defeat；data FDFIELD.DAT[16] | 修改 | 原寫「極簡 init」，不是玩家看得到的特點，也不是最短的開場函式 |
| 第 7 章：凱麗加入的條件：登場過，而且沒有陣亡 | src src/field/chend1.c:305-335 fd2_chapter_07_end | 修改 | 原寫「tile_event[0x11] AND char[0x2B] 存活」 |
| 第 7 章：登場的前提是第 10 回合敵方行動前有單位走過事件格 | src src/field/chevt1.c:1155-1161 fd2_chapter_event_handler_1a__ch7_ai_ctrl；src src/field/chevt1.c:1123-1137 fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[19] | 修改 | 原把 0x11 說成踩格事件的旗標；它是凱麗登場時設的（0x34996），前提是走過事件格設的 0x10（0x349D4） |
| 第 8 章：結尾加入洛娜 | src src/field/chend1.c:370-407 fd2_chapter_08_end | 修改 | 原寫「end +5」 |
| 第 8 章：第 2～7 回合的騎兵，守軍轉為進攻的時機 | src src/field/chevt1.c:1181-1189 fd2_chapter_event_handler_1b__ch8_reinforcement；src src/field/chevt1.c:1205-1216 fd2_chapter_event_handler_1c__ch8_ai_ctrl；src src/field/chevt1.c:1245-1250 fd2_chapter_event_handler_1d__ch8_captain_defeat；data FDFIELD.DAT[22] | 修改 | 原寫「每回合騎兵援軍 6 波；章末黑屏 fade」；援軍只在第 2～7 回合，也漏了守軍的變化 |
| 第 9 章：沒有人加入，萊汀變成友軍，援軍分三批 | src src/field/chend1.c:439-450 fd2_chapter_09_end；src src/field/chevt1.c:1287-1320 fd2_chapter_event_handler_1e__ch9_laiten_defeat；src src/field/chevt1.c:1350-1366 fd2_chapter_event_handler_1f__ch9_reinforcement；data FDFIELD.DAT[25] | 修改 | 原寫「end revive char[11]」「援軍 state machine（flag[0x10]）」；萊汀到第 10 章結尾才加入 |
| 第 10 章：結尾加入索菲亞與萊汀 | src src/field/chend1.c:488-553 fd2_chapter_10_end | 修改 | 原寫「end +11 +6」 |
| 第 10 章：兩名人質開場就麻痺，任一陣亡就戰敗 | src src/field/chinit.c:573-589 fd2_chapter_10_init；src src/field/chpost.c:60-70 fd2_chapter_10_post_action | 修改 | 原寫「麻痹」與 char[0x32]，也沒有寫陣亡就戰敗 |
| 第 10 章：索菲亞帶著黃金徽章 | src src/table/btltab3.c:641,653 data_fd2_battle_character_base_table | 修改 | 原來沒有寫，補上 |
| 第 11 章：結尾加入珊 | src src/field/chend1.c:580-587 fd2_chapter_11_end | 修改 | 原寫「end +14」 |
| 第 11 章：獸人搶寶物；寶物 0 是星之眼 | data FDFIELD.DAT[31] | 修改 | 原來是「—」，補上 |
| 第 12 章：結尾加入米亞斯多德，他陣亡就戰敗 | src src/field/chend1.c:615-643 fd2_chapter_12_end；src src/field/chpost.c:91-101 fd2_chapter_12_post_action | 修改 | 原寫「保護 char[0xE]」 |
| 第 12 章：打倒獸人隊長引來兩批敵方援軍 | src src/field/chevt1.c:1607-1629 fd2_chapter_event_handler_25__ch12_orc_captain_defeat；data FDFIELD.DAT[34] | 修改 | 原寫「cutscene 先於 dialog」，換成玩家看得到的特點 |
| 第 13 章：結尾加入哈瓦特；精靈與哈瓦特的戰敗條件 | src src/field/chend1.c:666-673 fd2_chapter_13_end；src src/field/chpost.c:129-161 fd2_chapter_13_post_action | 修改 | 原寫「init 17 B / post_action 189 B 工作量倒置」；17 bytes 沒有算進共用的尾段，也不是最短的開場函式 |
| 第 13 章：獸人搶寶物，寶物 8 是火之眼 | data FDFIELD.DAT[37] | 修改 | 原來沒有寫，補上 |
| 第 14 章：踩到事件格後敵人才全部進攻 | src src/field/chevt1.c:1652-1662 fd2_chapter_event_handler_0a__ch14_ai_ctrl；data FDFIELD.DAT[40] | 修改 | 原寫「位置觸發援軍（tile-step）」，不正確；沒有援軍 |
| 第 15 章：結尾加入塞可邦勒，他陣亡就戰敗 | src src/field/chend1.c:759-769 fd2_chapter_15_end；src src/field/chpost.c:178-187 fd2_chapter_15_post_action | 修改 | 原寫「end +15」「char[0x40]」 |
| 第 15 章：第 7 回合的獸人帶著光之眼 | src src/field/chevt1.c:1687-1694 fd2_chapter_event_handler_26__ch15_reinforcement；src src/field/chevt1.c:1719-1726 fd2_chapter_event_handler_27__ch15_light_eye_drop；data FDFIELD.DAT[43] | 修改 | 原寫「首章 conditional dialog（含凱麗切兩線）」；第 7 章結尾已經有兩種對話。凱麗的影響移到「跨章節隱藏機制鏈」 |
| 第 16 章：蜜蒂加入的三項條件 | src src/field/chend1.c:957-1007 fd2_chapter_16_end；src src/include/field.h:11-13 | 修改 | 原列出 HP_max、回合數變數與 chars[0x42..0x49]，與 chapter_16.md 重複；只留最容易錯過的一項 |
| 第 16 章：蜜蒂陣亡就戰敗 | src src/field/chpost.c:206-215 fd2_chapter_16_post_action | 修改 | 原寫在總表的「char[0x41]」 |
| 第 17 章：結尾加入凱拉斯 | src src/field/chend1.c:810-854 fd2_chapter_17_end | 修改 | 原寫「end +16」 |
| 第 17 章：蜜蒂不在隊伍中時另外登場，陣亡就戰敗 | src src/field/chinit.c:834-843 fd2_chapter_17_init；src src/field/chpost.c:244-258 fd2_chapter_17_post_action | 修改 | 原寫「gated lose」「conditional dialog（是否有蜜蒂）」 |
| 第 17 章：打倒水魔神得到冰之眼 | src src/field/chevt1.c:1785-1794 fd2_chapter_event_handler_29__ch17_ice_eye_drop；data FDFIELD.DAT[49] | 修改 | 原來沒有寫，補上 |
| 第 18 章：結尾加入約拿與蘭斯洛特；勝敗條件 | src src/field/chend1.c:882-925 fd2_chapter_18_end；src src/field/chpost.c:288-301 fd2_chapter_18_post_action；data FDFIELD.DAT[52] | 修改 | 原寫「end +21 +7」「boss-kill = win」 |
| 第 19 章：巴拿羅西亞第 6 回合登場並加入 | src src/field/chevt1.c:1922-1930 fd2_chapter_event_handler_2e__ch19_banarosia_recruit；data FDFIELD.DAT[55] | 修改 | 原寫「FDFIELD +0x40」；0x40 是戰場上的單位編號 |
| 第 19 章：第 7 回合起他陣亡就戰敗 | src src/field/chpost.c:327-340 fd2_chapter_19_post_action | 修改 | 原寫「gated lose char[0x40]」 |
| 第 20 章：謝多加入；達克塞要在第 15 回合以內過關 | src src/field/chend2.c:100-181 fd2_chapter_20_end；src src/include/field.h:18 | 修改 | 原寫「end +25 +28」「data_fd2_battle_turn_counter < 16」 |
| 第 20 章：勝敗條件；沼澤怪物不必打倒 | src src/field/chpost.c:375-423 fd2_chapter_20_post_action；data FDFIELD.DAT[58] | 修改 | 原寫「殲滅敵組 = 勝」，沒有說明是哪些敵人 |
| 第 20 章：寶物 7 是暗之眼 | data FDFIELD.DAT[58] | 修改 | 原來沒有寫，補上 |
| 第 21 章：結尾加入希爾法與羅蘭，兩人陣亡就戰敗 | src src/field/chend2.c:253-320 fd2_chapter_21_end；src src/field/chpost.c:446-457 fd2_chapter_21_post_action | 修改 | 原寫「end +24 +23」「char[0x10]/[0x11]」 |
| 第 21 章：湊齊六件換天空之鑰 | src src/field/chend2.c:253-320 fd2_chapter_21_end | 修改 | 原寫「6 件收集 → item 100」，改成白話 |
| 第 22 章：莎拉第 5 回合登場並加入；打倒風魔神得到傳送法杖 | src src/field/chevt2.c:142-153 fd2_chapter_event_handler_32__ch22_sara_recruit；src src/field/chevt2.c:178-186 fd2_chapter_event_handler_33__ch22_teleport_staff_drop；data FDFIELD.DAT[64] | 修改 | 原寫「全螢幕填色後 fade-to-black 收尾」，換成影響遊戲的特點 |
| 第 22 章：單位 1（希爾法）陣亡就戰敗 | src src/field/chpost.c:482-492 fd2_chapter_22_27_28_post_action_shared；repo program_info/util.md | 修改 | 原寫「char[1]」 |
| 第 23 章：卡里斯與羅德曼加入的條件 | src src/field/chend2.c:514-614 fd2_chapter_23_end；src src/include/field.h:24 | 修改 | 原寫「data_fd2_battle_turn_counter < 15」；有效的最後一回合是第 14 回合 |
| 第 23 章：打倒機甲隊長才過關，三人陣亡就戰敗 | src src/field/chpost.c:527-541 fd2_chapter_23_post_action | 修改 | 原寫「章內 mid-handler reload 進第二戰場」「最大 init+end」；結尾換地圖只是演出，沒有第二場戰鬥，開場最大的是第 1 章 |
| 第 24 章：四批援軍的回合 | src src/field/chevt2.c:335-349 fd2_chapter_event_handler_36__ch24_reinforcement；data FDFIELD.DAT[70] | 修改 | 原寫開場的鏡頭與結尾的捲動（「30 章唯一」），換成影響戰鬥的特點；捲動見 chapter_24.md |
| 第 25 章：結尾加入聖寇拉斯與亞齊梅吉 | src src/field/chend2.c:710-723 fd2_chapter_25_end | 修改 | 原寫「亞齊梅吉在 save 後 init（不進 template）」，不正確；0x24E79 之後直接把他加到隊伍名單 |
| 第 25 章：聖寇拉斯陣亡就戰敗 | src src/field/chpost.c:564-574 fd2_chapter_25_post_action | 修改 | 原寫「char[0x10]」 |
| 第 25 章：索爾在火龍面前完成行動，火龍攻擊他，反擊打倒火龍就得到炎龍劍 | src src/field/chevt2.c:383-402 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；ghidra 0x35433-0x35455 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；data FDFIELD.DAT[73] | 修改 | 原寫「init 4 連震 cutscene」，換成影響遊戲的特點；火龍是友軍，玩家不能直接攻擊，觸發方式是在格子上完成行動（FDFIELD.DAT 第 73 筆 +0x33 是 37 01） |
| 第 26 章：用控制中樞讓渥德加入 | src src/field/chevt2.c:616-662 fd2_chapter_event_handler_3d__ch26_ward_recruit；data FDFIELD.DAT[76] | 修改 | 原只寫「FDFIELD（渥德）」 |
| 第 26 章：五個寶箱只能選一件武器；九批援軍 | src src/field/chevt2.c:501-539 fd2_chapter_event_handler_3a__ch26_pickup；src src/field/chevt2.c:459-466 fd2_chapter_event_handler_39__ch26_reinforcement；data FDFIELD.DAT[76] | 修改 | 原寫「5 寶箱選 1 切 5 路線 dynamic dialog」，不正確 |
| 第 26 章：結尾的對話與寶箱無關 | src src/field/chend2.c:785-839 fd2_chapter_26_end | 修改 | 結尾只看渥德有沒有加入（0x24F35、0x24FB6）；這一點寫在 chapter_26.md，索引不重複 |
| 第 26 章：亞齊梅吉或悠妮陣亡就戰敗 | src src/field/chpost.c:597-608 fd2_chapter_26_post_action；repo program_info/util.md | 修改 | 原寫「char[1]/[2]」 |
| 第 27 章：悠妮（單位 1）陣亡就戰敗 | src src/field/chpost.c:482-492 fd2_chapter_22_27_28_post_action_shared；repo program_info/util.md | 修改 | 原寫「char[1]」 |
| 第 27 章：第三個機甲隊長倒下時其餘敵人一起倒下 | src src/field/chevt2.c:761-783 fd2_chapter_event_handler_40__ch27_mech_captain_defeat；data FDFIELD.DAT[79] | 修改 | 原來沒有寫，補上 |
| 第 27 章：沒有天空之鑰就在這一章結局 | src src/field/chend2.c:900-992 fd2_chapter_27_end | 修改 | 原寫「GOOD/BAD ENDING FORK」，改成中文 |
| 第 28 章：悠妮陣亡就戰敗；第二名機甲隊長倒下時其餘敵人一起倒下 | src src/field/chpost.c:482-492 fd2_chapter_22_27_28_post_action_shared；src src/field/chevt2.c:1037-1047 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；data FDFIELD.DAT[82] | 修改 | 原寫「全清隊 + revive；3× cutscene 0x55」，不是玩家看得到的特點 |
| 第 28 章：出戰人數從這一章起是 20 人 | data FDFIELD.DAT[79]；data FDFIELD.DAT[82]；data FDFIELD.DAT[85]；data FDFIELD.DAT[88] | 修改 | 原來沒有寫，補上；戰場設定 +0x01 由 16 變成 20 |
| 第 29 章：三條巨龍都被擊倒才過關，悠妮陣亡就戰敗 | src src/field/chpost.c:643-664 fd2_chapter_29_post_action；src src/field/chevt2.c:1103-1108 fd2_chapter_event_handler_49__ch29_dragon_down_1；src src/field/chevt2.c:1307-1312 fd2_chapter_event_handler_4d__ch29_dragon_down_2；src src/field/chevt2.c:1332-1337 fd2_chapter_event_handler_4e__ch29_dragon_down_3；data FDFIELD.DAT[85] | 修改 | 原寫「30 章唯一 tile_event win」，不正確；旗標由擊倒三條龍的掉落物事件設定 |
| 第 29 章：悠妮操作控制盤後巨龍才出現 | src src/field/chevt2.c:1187-1212 fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger；src src/field/chevt2.c:1250-1288 fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene | 修改 | 原寫「char[0x14] 變身」，換成過關必須知道的事 |
| 第 30 章：打倒空魔神才過關，悠妮陣亡就戰敗 | src src/field/chpost.c:697-715 fd2_chapter_30_post_action | 修改 | 原寫「char[0x14] = win」 |
| 第 30 章：四個魔神逐一上場 | src src/field/chevt2.c:1439-1446 fd2_chapter_event_handler_51__ch30_boss_defeat_pump；src src/field/chevt2.c:1483-1513 fd2_chapter_event_handler_52__ch30_fiend_warp；data FDFIELD.DAT[88] | 修改 | 原來沒有寫，補上 |
| 第 30 章：過關後播放結局 | src src/field/chend2.c:1201-1264 fd2_chapter_30_end | 修改 | 原寫「GOOD ENDING + staff roll（epilogue map）」，改成中文 |

## L58-59 2:5cc745b253d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章名是存檔格上章號右邊的文字 | src src/gfx/rndmenu.c:647-695 fd2_render_save_slot_grid | 保留 |  |
| 文字的位置 | repo assets/text/global_text.md | 改成連結 | 原把頁碼算式寫在這裡，global_text.md 的分頁表已有 |
| 攻略本有三章不同，fd2-knowledge 照攻略本轉錄 | ext 攻略本 walkthrough.htm 的章名，轉錄在 .claude/skills/fd2-knowledge/data/chapters/_index.md；run 比對 30 個章名，只有第 1、22、30 章不同 | 保留 |  |

## L61-65 5:582469ce64e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三章的兩種章名 | data FDTXT.DAT[0]；ext 攻略本 walkthrough.htm 的章名 | 保留 |  |

## L69-69 1:886eb288a6ac

commit：3f8e3ca2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出跨章的影響 | repo program_info/known_bugs.md；src src/field/chend2.c:253-320 fd2_chapter_21_end；src src/field/chend2.c:514-614 fd2_chapter_23_end；src src/field/chend2.c:900-992 fd2_chapter_27_end | 修改 | 原來只有結局分歧、招募與獎勵三張表；同一章內的條件已在一覽表與各章文件，這裡只留跨章的影響 |

## L71-77 6:16413896280e

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六件材料出自第 10、11、13、15、17、20 章 | repo assets/items.md；data FDFIELD.DAT[31]；data FDFIELD.DAT[37]；data FDFIELD.DAT[58]；src src/field/chevt1.c:1719-1726 fd2_chapter_event_handler_27__ch15_light_eye_drop；src src/field/chevt1.c:1785-1794 fd2_chapter_event_handler_29__ch17_ice_eye_drop；src src/table/btltab3.c:641,653 data_fd2_battle_character_base_table | 改成連結 | 來源表的正本是 items.md；原寫「黃金徽章 0xD1 + 5 顆眼 0xD2..0xD6」，沒有說出自哪幾章 |
| 第 21 章在出戰的隊員（單位 0～0xF）身上找六件，換成天空之鑰 | src src/field/chend2.c:253-320 fd2_chapter_21_end；ghidra 0x2418A-0x24229 fd2_chapter_21_end | 修改 | 原寫「收齊 6 件」，沒有說只算出戰的隊員。程式數的是「道具 × 持有的單位」恰好六件；每種道具正常只有一件，這個細節寫在 items.md |
| 第 23、27 章只看出戰的隊員 | src src/field/chend2.c:514-614 fd2_chapter_23_end；src src/field/chend2.c:900-992 fd2_chapter_27_end；src src/util/misc.c:45-59 fd2_any_char_has_item | 修改 | 原寫「持有」，沒有說放在沒有出戰的人身上不算 |
| 第 27 章沒有鑰匙時播放結局後停住 | src src/field/chend2.c:900-992 fd2_chapter_27_end | 修改 | 原以程式流程圖與 GOOD PATH、BAD ENDING 表示，改成步驟 |
| 第 30 章過關後在結局的地圖演出，再播放結局 | src src/field/chend2.c:1201-1264 fd2_chapter_30_end | 修改 | 原寫 game_event_flag = 2 與 epilogue map；game_event_flag 是舊名，戰鬥結束碼的說明在 field.md |

## L79-79 1:3b9eb9d745e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標題 | repo chapters/_index.md | 保留 |  |

## L81-88 8:80c966478433

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哈諾、巴拿羅西亞、莎拉只在回合事件中加入，太早過關就不會加入 | src src/field/chevt1.c:172-195 fd2_chapter_event_handler_00__ch1_hanno_recruit；src src/field/chend1.c:21-27 fd2_chapter_01_end；src src/field/chevt1.c:1922-1930 fd2_chapter_event_handler_2e__ch19_banarosia_recruit；src src/field/chend1.c:1033-1039 fd2_chapter_19_end；src src/field/chevt2.c:142-153 fd2_chapter_event_handler_32__ch22_sara_recruit；src src/field/chend2.c:392-429 fd2_chapter_22_end；repo program_info/known_bugs.md | 修改 | 原來沒有寫，補上並連到正本第 19 項；三章的結尾都沒有補上加入 |
| 說話者不在戰場也不在隊伍名單中時，頭像變成索爾 | src src/battle/btl_turn.c:166-196 fd2_find_char_by_id_or_template；ghidra 0x12C77 fd2_find_char_by_id_or_template；repo program_info/known_bugs.md | 修改 | 原來只在哈諾那一列提到，現在凱麗、巴拿羅西亞與莎拉也寫，正本是第 33 項 |
| 哈諾沒有加入時過場走錯人 | repo program_info/known_bugs.md | 修改 | 原來沒有寫，補上並連到正本第 36 項 |
| 鐵諾沒有加入時，第 11 章開場的貝克威站在畫面外 | src src/rsrc/rsrc.c:322-347 fd2_load_chapter_battle_data；ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；data FDFIELD.DAT[32]+0x2；src src/field/chinit.c:613-629 fd2_chapter_11_init；repo program_info/known_bugs.md | 修改 | 原來沒有寫，補上；第 6 號留空而出場位置不跳過，單位 8 的貝克威用到我方第 8 個位置 (8,15)，視窗左緣在 x=10 |
| 凱麗決定第 15 章的對話；她在第 14 章開場第 0 頁與第 16 章結尾第 4 頁的台詞沒有先檢查她在不在 | src src/field/chinit.c:763-782 fd2_chapter_15_init；src src/field/chend1.c:759-769 fd2_chapter_15_end；src src/field/chinit.c:728-735 fd2_chapter_14_init；src src/field/chend1.c:957-1007 fd2_chapter_16_end | 修改 | 原只寫第 15 章 |
| 蜜蒂影響第 17、23 章 | src src/field/chinit.c:834-843 fd2_chapter_17_init；src src/field/chend1.c:810-854 fd2_chapter_17_end；src src/field/chend2.c:514-614 fd2_chapter_23_end | 修改 | 原分散在總表、一覽表與招募矩陣 |
| 巴拿羅西亞在第 19、20、23、25 章有台詞，顯示前不檢查他在不在 | src src/field/chend1.c:1033-1039 fd2_chapter_19_end；src src/field/chend2.c:100-181 fd2_chapter_20_end；src src/field/chinit.c:980-1028 fd2_chapter_23_init；src src/field/chend2.c:514-614 fd2_chapter_23_end；src src/field/chinit.c:1094-1121 fd2_chapter_25_init；data FDTXT.DAT[20]；data FDTXT.DAT[23]；data FDTXT.DAT[25] | 修改 | 原來沒有寫，補上 |
| 莎拉在第 24 章開場第 1 頁與結尾第 2 頁有台詞 | src src/field/chinit.c:1054-1071 fd2_chapter_24_init；src src/field/chend2.c:644-681 fd2_chapter_24_end；data FDTXT.DAT[24] | 修改 | 原來沒有寫，補上 |

## L90-90 1:5c5ca8181302

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 17 章的寶物 1 是控制中樞，第 26 章用掉它 | data FDFIELD.DAT[49]；src src/field/chevt2.c:616-662 fd2_chapter_event_handler_3d__ch26_ward_recruit | 修改 | 原來沒有寫，補上 |

## L94-94 1:421ad7061dd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有第 19～21 章共用開場函式，結尾函式每章一個 | src src/table/chtab.c:74-105 data_fd2_chapter_init_handler_table；src src/table/chtab.c:118-149 data_fd2_chapter_end_handler_table | 修改 | 原另有「共用 handler 組」一節；勝敗判定的共用在 field.md |
| 勝敗判定函式 | repo program_info/field.md | 改成連結 | 原在總表的 post_action 欄，與 field.md 重複 |

## L96-127 32:7700aaa874b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章的兩個函式 | ghidra 0x3231B fd2_chapter_01_init；ghidra 0x22EF6 fd2_chapter_01_end | 保留 |  |
| 第 2 章的兩個函式 | ghidra 0x32D18 fd2_chapter_02_init；ghidra 0x22F37 fd2_chapter_02_end | 保留 |  |
| 第 3 章的兩個函式 | ghidra 0x32E8C fd2_chapter_03_init；ghidra 0x230F2 fd2_chapter_03_end | 保留 |  |
| 第 4 章的兩個函式 | ghidra 0x32FB2 fd2_chapter_04_init；ghidra 0x231BC fd2_chapter_04_end | 保留 |  |
| 第 5 章的兩個函式 | ghidra 0x33049 fd2_chapter_05_init；ghidra 0x231F9 fd2_chapter_05_end | 保留 |  |
| 第 6 章的兩個函式 | ghidra 0x3314B fd2_chapter_06_init；ghidra 0x23296 fd2_chapter_06_end | 保留 |  |
| 第 7 章的兩個函式 | ghidra 0x33169 fd2_chapter_07_init；ghidra 0x232E8 fd2_chapter_07_end | 保留 |  |
| 第 8 章的兩個函式 | ghidra 0x33219 fd2_chapter_08_init；ghidra 0x234BB fd2_chapter_08_end | 保留 |  |
| 第 9 章的兩個函式 | ghidra 0x3327D fd2_chapter_09_init；ghidra 0x235BC fd2_chapter_09_end | 保留 |  |
| 第 10 章的兩個函式 | ghidra 0x3332B fd2_chapter_10_init；ghidra 0x235F9 fd2_chapter_10_end | 保留 |  |
| 第 11 章的兩個函式 | ghidra 0x33367 fd2_chapter_11_init；ghidra 0x23790 fd2_chapter_11_end | 保留 |  |
| 第 12 章的兩個函式 | ghidra 0x333F5 fd2_chapter_12_init；ghidra 0x237D5 fd2_chapter_12_end | 保留 |  |
| 第 13 章的兩個函式 | ghidra 0x3346B fd2_chapter_13_init；ghidra 0x2389F fd2_chapter_13_end | 保留 |  |
| 第 14 章的兩個函式 | ghidra 0x3347C fd2_chapter_14_init；ghidra 0x238DC fd2_chapter_14_end | 保留 |  |
| 第 15 章的兩個函式 | ghidra 0x334D9 fd2_chapter_15_init；ghidra 0x239BD fd2_chapter_15_end | 保留 |  |
| 第 16 章的兩個函式 | ghidra 0x335A0 fd2_chapter_16_init；ghidra 0x23A0A fd2_chapter_16_end | 保留 |  |
| 第 17 章的兩個函式 | ghidra 0x335AA fd2_chapter_17_init；ghidra 0x23B5F fd2_chapter_17_end | 保留 |  |
| 第 18 章的兩個函式 | ghidra 0x335DA fd2_chapter_18_init；ghidra 0x23CD5 fd2_chapter_18_end | 保留 |  |
| 第 19 章的兩個函式 | ghidra 0x33674 fd2_chapter_19_20_21_init_shared；ghidra 0x23E39 fd2_chapter_19_end | 保留 |  |
| 第 20 章的兩個函式 | ghidra 0x33674 fd2_chapter_19_20_21_init_shared；ghidra 0x23E74 fd2_chapter_20_end | 保留 |  |
| 第 21 章的兩個函式 | ghidra 0x33674 fd2_chapter_19_20_21_init_shared；ghidra 0x240FA fd2_chapter_21_end | 保留 |  |
| 第 22 章的兩個函式 | ghidra 0x3367E fd2_chapter_22_init；ghidra 0x244B6 fd2_chapter_22_end | 保留 |  |
| 第 23 章的兩個函式 | ghidra 0x336A0 fd2_chapter_23_init；ghidra 0x24754 fd2_chapter_23_end | 保留 |  |
| 第 24 章的兩個函式 | ghidra 0x338C4 fd2_chapter_24_init；ghidra 0x24C1E fd2_chapter_24_end | 保留 |  |
| 第 25 章的兩個函式 | ghidra 0x3396A fd2_chapter_25_init；ghidra 0x24DF2 fd2_chapter_25_end | 保留 |  |
| 第 26 章的兩個函式 | ghidra 0x33AAE fd2_chapter_26_init；ghidra 0x24E80 fd2_chapter_26_end | 保留 |  |
| 第 27 章的兩個函式 | ghidra 0x33AF1 fd2_chapter_27_init；ghidra 0x250CC fd2_chapter_27_end | 保留 |  |
| 第 28 章的兩個函式 | ghidra 0x33C9D fd2_chapter_28_init；ghidra 0x25464 fd2_chapter_28_end | 保留 |  |
| 第 29 章的兩個函式 | ghidra 0x33DBA fd2_chapter_29_init；ghidra 0x2548C fd2_chapter_29_end | 保留 |  |
| 第 30 章的兩個函式 | ghidra 0x33E3C fd2_chapter_30_init；ghidra 0x25757 fd2_chapter_30_end | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各函式的大小與「最大」「最小」 | repo chapters/chapter_01.md；repo chapters/chapter_19.md | 刪除 | 原在總表；大小寫在各章文件。原說第 13 章的 17 bytes 最小、第 23 章的 548 bytes 最大都不對：最小的是第 16、19～21 章的 10 bytes（0x335A0、0x33674），最大的是第 1 章的 1626 bytes（0x3231B） |
| 一般判定共 11 章，與 0x51B19 的項目編號 | repo program_info/field.md | 刪除 | 原在「共用 handler 組」；正本是 field.md「一般判定」 |
| 條件招募矩陣 | repo chapters/chapter_16.md；repo chapters/chapter_23.md | 刪除 | 條件已在一覽表的「加入的角色」欄，完整條件在各章文件的「加入角色」 |
| 隱藏獎勵／兌換表 | src src/field/chend1.c:62-113 fd2_chapter_02_end；src src/field/chend2.c:253-320 fd2_chapter_21_end | 刪除 | 兩項都已在一覽表；第 21 章的規則另見 items.md |
| 譯名說明（塞可邦勒、達克塞、亞齊梅吉） | repo assets/names.md | 刪除 | 原在一覽表下方；本文已沒有對話中的別名，names.md 是正本 |
| 三個攻略本章名在 FDTXT.DAT 的字模與全部遊戲檔都找不到 | data FDTXT.DAT[0] | 刪除 | 原在「章名的出處」；三章的正名已由 FDTXT.DAT 直接確定，不需要這個反面查證 |
| 章號對 FDFIELD.DAT 與 FDTXT.DAT 編號的 30 列表 | repo resource_info/fdfield.md；repo resource_info/fdtxt.md | 刪除 | 兩份格式文件都有同樣的表，只留連結 |
| 結局演出另有 FDFIELD.DAT 第 90..98 筆 | repo resource_info/fdfield.md | 刪除 | 原在文末，而且不正確：第 90～92 筆是結局地圖，第 93～98 筆是序章的兩張地圖 |
