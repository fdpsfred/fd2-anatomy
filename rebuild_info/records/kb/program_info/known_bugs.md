# program_info/known_bugs.md

判斷者：agent
commit：ea8993bc5

## L3-5 2:0674675dea96

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收錄範圍：成因已查清楚的程式或資料錯誤，重建版照原樣保留 | repo CLAUDE.md；repo GLOSSARY.md | 修改 | 原文列了每筆的固定項目（本質、驗證對象）與別的文件的去處，改成說明怎麼分組 |
| 「實測」欄的意義：以未修改的原版重現，多半先改存檔安排條件 | run 相關結果 R-01～R-21、P1-50、84、132、221、248、275、507、542 的 runtime 各節 | 修改 | 新增；原文沒有 |
| 影響大的在前，編號只供引用、不代表順序 | repo program_info/known_bugs.md | 修改 | 原寫「依影響大小排列」；第 50～54 項放在所屬的組內，不更動既有編號，別的文件以編號與標題連結引用它們 |

## L9-74 65:65550c17894a

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清單的名稱、後果與實測欄 | run 相關結果 R-01～R-21 與 P1-50、84、132、221、248、275、507、542 的結論，7、41、43 沒有 runtime | 修改 | 原清單只有 3 項、「系統」一欄；改成玩家看得到的後果與有沒有實測，依據見各節 |
| 第 50～54 項的名稱、後果與實測欄 | repo rebuild_info/records/cut_content/C076.md；repo rebuild_info/records/cut_content/C079.md；repo rebuild_info/records/cut_content/C044.md；run 相關結果 R-13 (b) 的快照；run 第 8 章木橋的實跑，見第 53 項的段落 | 修改 | 新增；第 50、51 項沒有實跑，其餘以未修改的原版執行檔確認 |
| 第 7、42 項的後果欄；第 55～60 項的名稱、後果與實測欄 | repo program_info/known_bugs.md；run 相關結果 R-20、R-21 的 runtime 各節 | 修改 | 新增六項；第 56、58～60 項沒有實跑 |
| 第 58 項的後果欄 | repo program_info/known_bugs.md | 修改 | 原寫已經打倒的敵人說話；友軍與隊員也一樣 |
| 第 61 項的名稱、後果與實測欄 | repo program_info/known_bugs.md；run 以未修改的原版在 DOSBox-X 執行，見第 61 項的段落 | 修改 | 新增 |
| 第 62 項的名稱、後果與實測欄 | repo rebuild_info/records/cut_content/C107.md；run 以未修改的原版播放第 10、23 章的兩頁，見第 62 項的段落 | 修改 | 新增 |

## L80-90 7:340ddb6a9612

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 20 級後出現在名單、可轉聖戰士，確認後在換成新造型時停住 | ghidra 0x317E6-0x317F0 fd2_build_promotion_candidates_with_targets；ghidra 0x2A508 fd2_play_class_promotion_cinematic；run 相關結果 R-15：未修改的原版停在 0x2A508 → 0x29393 → 0x4E63D | 修改 | 原寫「遊戲當掉」；是停在解碼迴圈 |
| 名單的三個條件、形態 0x10、只排除蘭斯洛特 | ghidra 0x317E6-0x317F0 fd2_build_promotion_candidates_with_targets；repo assets/characters.md | 修改 | 原用舊欄位名 portrait_id，並引用 src/ 已不存在的註解；0x10 與 0x30 是形態編號 |
| 目標是形態加 0x20，轉職表與成長表都有這一筆 | ghidra 0x31802 fd2_build_promotion_candidates_with_targets；repo assets/tables/class_promotion.md；repo assets/tables/character_growth.md | 修改 | 原文在這裡重列表格的原始 byte 並說是「殘留的錯配佔位資料」，沒有依據，刪去 |
| FIGANI.DAT 第 144～146 筆是 3 bytes 的空圖表 | data FIGANI.DAT[144]；data FIGANI.DAT[145]；data FIGANI.DAT[146]；run 解出三筆，內容都是 00 00 0A | 修改 | 原寫 FIGANI 的索引在界內、停住的位置尚未定位；索引確實在界內，但內容是空的 |
| 不檢查空圖表就畫，+8 讀到別的資料，停在 0x4E63D | ghidra 0x2A3A8-0x2A508 fd2_play_class_promotion_cinematic；ghidra 0x29375-0x29393 fd2_blit_indexed_sprite；ghidra 0x4E63D fd2_rle_blit_sprite；run 相關結果 R-15 | 修改 | 原寫「確切 faulting 點尚未靜態定位」 |
| 停住時結果還沒有寫入，選「否」沒有問題 | ghidra 0x31551-0x31569 fd2_run_class_promotion_menu_main；run 相關結果 R-15 | 修改 | 新增；原文沒有 |
| 第 17 章結尾加入 | repo assets/characters.md；run 相關結果 R-15 | 修改 | 新增；原文沒有 |
| 對應的刪減內容在 units.md 的 C013 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L94-98 3:4e5dd2104e6a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 255 回合停住，第 254 回合正常 | run 相關結果 R-14 (b)：第 22 章，未修改的原版 | 修改 | 新增；原文沒有 |
| 每章 16 項，空項目是 0xFF、0xFF、敵方階段 | repo resource_info/fdfield.md；run 讀 FDFIELD.DAT 30 章的回合事件表，都有「FF FF 00」的項目 | 修改 | 新增；原文沒有 |
| 只比對回合與階段就呼叫 | ghidra 0x1A840-0x1A85A fd2_fire_chapter_turn_events_for_phase | 修改 | 新增；原文沒有 |
| 處理函式表只有 90 項，第 255 項是別的資料 | ghidra 0x1A852-0x1A85A fd2_fire_chapter_turn_events_for_phase；run 讀 Ghidra 0x51F8D 的 4 bytes 是 00 05 03 02 | 修改 | 新增；原文沒有 |
| 在第 255 回合存檔也沒有用 | run 相關結果 R-14 (b)；ghidra 0x1A840-0x1A85A fd2_fire_chapter_turn_events_for_phase | 修改 | 新增；原文沒有 |

## L102-113 8:989af141406f

commit：cee2ca3ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 站在 (0,0) 的電腦單位走出地圖，下一次輪到時卡死 | run 相關結果 P1-132：把一個敵人放到 (0,0)，未修改的原版 | 修改 | 新增；原文沒有 |
| 借用 (0,0) 當沒有目的地，起點就算抵達 | ghidra 0x141B8-0x141E7 fd2_ai_seek_optimal_position；ghidra 0x4E268 fd2_pathfind_to_destination | 修改 | 新增；原文沒有 |
| 讀沒有寫入的座標，留著 AP 減 DP 的差 | ghidra 0x141E2-0x141E7 fd2_ai_seek_optimal_position；ghidra 0x14F5F fd2_attack_action_dispatch | 修改 | 新增；原文沒有 |
| 只檢查 0，把 0xFF 當步數 | ghidra 0x14EB7 fd2_ai_walk_to_target_tile | 修改 | 新增；原文沒有 |
| 移游標的迴圈不會結束 | ghidra 0x12D09-0x12D40 fd2_pan_cursor_to_tile_animated | 修改 | 新增；原文沒有 |
| 三個條件；自己走到 (0,0) 的過程沒有重現 | run 相關結果 P1-132 | 修改 | 新增；原文沒有 |
| 走的 255 步取自沒有初始化的記憶體 | ghidra 0x14BE9 fd2_ai_walk_to_target_tile；ghidra 0x134AF-0x134E2 fd2_walk_path_animation_loop；run 相關結果 P1-132：把走路時的 255 個 byte 重放，得到停下的那一格 | 修改 | 新增；原文沒有 |
| 終點隨 DOS 環境變數改變；三種環境變數下重建版都與原版停在同一格 | run 相關結果 P1-132：同一份存檔與按鍵，未修改的原版與重建版預設都停在 (237,16)，`set PROMPT=` 後都停在 (235,4)，`set AA=123456789` 後都停在 (237,16) | 修改 | 原寫重建版停的位置可能與原版不同；main 帶命令列參數之後，重建版開機時也配置 argv，三種環境都停在同一格。改連到執行紀錄 |

## L117-125 6:66e93e035e41

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫面全黑後結束 | run 相關結果 R-02：未修改的原版 | 修改 | 新增；原文沒有 |
| 第一次存 slot 時先填 0xFF；戰場選單只看檔案能不能開啟 | ghidra 0x30073-0x3007E fd2_save_current_state_to_slot；ghidra 0x19E2F-0x19E71 fd2_field_menu_status_save_load_quit_dispatch；repo src/ui_menu/menufld.c | 修改 | 新增；原文沒有 |
| 標題畫面會檢查 | ghidra 0x1FDF4-0x1FE07；repo program_info/save.md | 修改 | 新增；原文沒有 |
| 載入函式不檢查，讀第 767 筆 | ghidra 0x10143-0x10162 fd2_load_save_and_init_engine；run 255 × 3 + 2 = 767，FDFIELD.DAT 只有 99 筆 | 修改 | 新增；原文沒有 |
| 配置失敗後印訊息並結束 | ghidra 0x1125A-0x11273 fd2_load_dat_resource；run 相關結果 R-02：算出 16,777,977 bytes | 修改 | 新增；原文沒有 |
| 在戰場存過就正常，城鎮存檔不受影響 | run 相關結果 R-02 | 修改 | 新增；原文沒有 |

## L129-165 28:64899af72978

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具、金錢、劇情、援軍、對話都不發生；第 29 章不過關 | run 相關結果 R-04：未修改的原版，中毒死亡沒有掉落，第 29 章一條龍毒死後另兩條打倒也不過關 | 修改 | 新增；原文沒有 |
| 中毒直接標成死亡，之後的收集會跳過 | ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；ghidra 0x1B6ED fd2_collect_pending_death_drops | 修改 | 新增；原文沒有 |
| 第 29 章只看三個標記，標記只由掉落事件設定 | ghidra 0x20B81-0x20B93 fd2_chapter_29_post_action；ghidra 0x35C23-0x35C2D；ghidra 0x35EBE；ghidra 0x35ED2 | 修改 | 新增；原文沒有 |
| 會下毒的武器與法術；三條龍與魔神不會中毒擊術但會中武器的毒 | repo assets/tables/item_effect.md；ghidra 0x22DB0-0x22DB8；ghidra 0x2A0FF-0x2A12F fd2_calculate_combat_hit_outcome；ghidra 0x1EE29-0x1EE5D fd2_execute_attack_damage_calculation | 修改 | 新增；原文沒有 |
| 達克塞裝備毒爪、亞齊梅吉裝備黑暗杖 | repo assets/characters.md；run 相關結果 R-04 | 修改 | 新增；原文沒有 |
| 各章帶事件的敵人與後果 | run 相關結果 R-04：逐章核對出場紀錄的掉落種類與事件函式；data FDFIELD.DAT[85] | 修改 | 新增；原文沒有 |
| 缺火之眼、光之眼或冰之眼就換不到天空之鑰 | ghidra 0x241D6-0x24224 fd2_chapter_21_end | 修改 | 新增；原文沒有 |
| 第 6 章：貝克威結尾不走進場；第 9 章：萊汀結尾重新出現、士兵不走進場 | ghidra 0x34823-0x34835 fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x235C6-0x235D0 fd2_chapter_09_end；run 相關結果 R-18 (a)：第 9 章以未修改的原版確認，第 6 章死於中毒的情形只有推導 | 修改 | 新增；原文沒有 |
| 搶到寶物的敵人死於中毒，寶物消失；第 11、13、16、19 章 | ghidra 0x13CE2-0x13CEC；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；run 讀 30 章的出場紀錄：會出場而行為類別是 5 的敵人只在這四章，第 13 章有 10 名 | 修改 | 新增；原文沒有 |
| 第 30 章少算一個階段時，空魔神不會傳送到中央 | ghidra 0x35F79-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump；src src/field/chevt2.c:1483-1513 fd2_chapter_event_handler_52__ch30_fiend_warp；data FDFIELD.DAT[88] | 修改 | 原只寫那一階段的對話與援軍不出現；傳送空魔神的是第 4 階段，只由擊倒事件累加 |
| 倒下時的話存在掉落欄位，死於中毒就不說；第 15、16、25、26 章的例子 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages；data FDFIELD.DAT[43]；data FDFIELD.DAT[46]；data FDFIELD.DAT[73]；data FDFIELD.DAT[76] | 修改 | 新增；原文沒有 |
| 米亞斯多德裝備黑暗劍；火之眼也是換天空之鑰的道具 | data FDFIELD.DAT[34]；ghidra 0x241D6-0x24224 fd2_chapter_21_end | 修改 | 新增；原文沒有 |
| 第 30 章：還沒來的魔神都留在上方；再打倒一個魔神階段才繼續，但空魔神一定不會傳送到中央 | ghidra 0x35F79-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump；ghidra 0x35FF0-0x36083 fd2_chapter_event_handler_52__ch30_fiend_warp；data FDFIELD.DAT[88]+0x83-0x1D4 | 修改 | 原寫少一段對話與兩名機甲隊長。階段 1～3 才放機甲隊長，階段 4 只有對話與傳送空魔神；四個魔神都要親手打倒才到得了階段 4，所以少掉的一定是空魔神那一階段 |
| 第 30 章的空魔神死於中毒時仍然過關 | ghidra 0x20BF5-0x20C6E fd2_chapter_30_post_action；ghidra 0x1A941-0x1A94D fd2_tick_status_effects_and_show_messages | 修改 | 原與第 7、10、23 章寫在同一句，容易與表中的魔神混淆 |

## L169-184 10:cbb0cf005a29

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 過關時悠妮在 y 62 或 63，第 13 頁之後的震動讓遊戲停住；實測是 (15,62)，(15,60) 的對照組正常演完 | run 以未修改的原版在 DOSBox-X 執行 `tools/fd2_diff/run_original.py` 兩次，存檔由 tests/saves/battle/ch29.sav 改成（章節事件狀態 0x12～0x14 設成 1，悠妮與站在那一格的隊員交換位置），按鍵是讀取戰場存檔、讓一名隊員待機、再以 g 翻頁。悠妮在 (15,62) 時視窗停在 (9,56)，遊戲不再讀鍵，約 8500 個 BIOS tick 之後仍停在 0x4DD3A。悠妮在 (15,60) 時演完結尾，進入第 30 章戰前的存檔詢問；run 以模擬器執行原版的 fd2_chapter_29_end，悠妮在 y 62、63（x 8、12、13、14、15、17、18、22）時，第二組三次震動的視窗都在 y 56，畫到第 64 列，在 y 60、61 時分別在 y 54、55，都在地圖內 | 修改 | 新增；原文沒有 |
| 第 13 頁只有悠妮說話，對話框打開前鏡頭移到她身上 | data FDTXT.DAT[29]；run `python tools/decoders/fdtxt_parser.py --tokenize 29 13`：只有一個說話者指令，char_id 是 9；ghidra 0x165D6 fd2_play_dialog_open_animation；src src/field/chend2.c:1059-1124 fd2_chapter_29_end | 修改 | 新增；原文沒有。另外兩組震動之前，最後說話的都是空魔神 (15,10)，視窗在 y 2 |
| 震動時多畫一列，不檢查是否在地圖內 | ghidra 0x24B5D-0x24B7D fd2_animate_screen_shake；ghidra 0x12199-0x121B3 fd2_composite_battle_tile_map；src src/anim/aniui.c:107-128 fd2_animate_screen_shake | 修改 | 新增；原文沒有 |
| 地圖高 64 格，圖磚 384 張 | data FDFIELD.DAT[84]；data FDSHAP.DAT[56]；run 讀第 84 筆的開頭：寬 31、高 64，讀第 56 筆的圖片位移表：384 項，圖磚組編號 0x1C 取自 FDFIELD.DAT 第 85 筆的第一個 byte | 修改 | 新增；原文沒有 |
| 地圖資料之後是戰場單位陣列，索爾 +0x28 的欄位被當成第 457 號圖磚，查到的位址在記憶體之外 | run 讀原版執行時的快照：單位陣列的位址比地圖資料多 7944 bytes（地圖 7940 bytes 加 4 bytes 的區塊標頭），由戰場存檔載入與由城鎮進度開戰都相同，第 64 列 x 11 的 4 bytes 就是單位 0 的 +0x28～+0x2B，編號是 0x1C9，查到的位址是 0x6389EA7D；run 停住時的 ESI 從 0x638A0729 起一路增加；ghidra 0x121EC-0x121F8 fd2_composite_battle_tile_map；ghidra 0x112A5-0x1144C fd2_init_runtime_char_from_base_growth；run 解開 tests/saves/ 的 30 個戰場存檔與 8 個城鎮存檔，索爾 +0x28～+0x30 的值都相同 | 修改 | 新增；原文沒有。加入隊伍的函式不寫這個欄位 |
| 實測用的 DOSBox-X 從不存在的記憶體讀到 0xFF；0xFF 解讀成把底下的 64 點換色，剩餘點數不會歸零，迴圈不結束並改寫後面的記憶體 | ghidra 0x4DCC6-0x4DD50 fd2_tile_blit_24x24_remap；run 停住時的快照：EDI 從工作區之後一路增加，工作區後面的堆積區塊標頭已經損壞；run 計算：剩餘點數是 1 byte（BH），從 24 每次減 64，只會是 24、216、152、88 | 修改 | 新增；原文沒有 |
| 結尾演完之前不能存檔；悠妮陣亡就戰敗 | src src/field/chend2.c:1059-1124 fd2_chapter_29_end；ghidra 0x20B72-0x20BF4 fd2_chapter_29_post_action | 修改 | 新增；原文沒有。戰敗的判定寫在過關之後，會蓋過它 |
| 出發點走得到最下面兩列，從 (15,21) 走回 y 62 至少要 44 點移動力 | data FDFIELD.DAT[84]；data FDSHAP.DAT[57]；repo assets/tables/movement_cost.md；run 以一般職業的移動花費在地圖上算最短路徑：到 (14,62) 與 (16,62) 都是 44，y 63 的 x 12～18 也走得到，不計單位阻擋 | 修改 | 新增；原文沒有。開場她在 (15,60) |
| 實機讀取不存在的記憶體沒有驗證 | run 以模擬器執行 fd2_composite_battle_tile_map，記憶體之外讀到 0 時正常返回，讀到 0xFF 時不返回 | 修改 | 新增；原文沒有 |
| 第 23 章結尾與第 25 章開場的視窗不在地圖最底部 | run 以模擬器執行原版的 fd2_chapter_23_end 與 fd2_chapter_25_init：震動時視窗在 y 14（地圖高 40）與 y 21（地圖高 53）；run 搜尋 src/ 中 fd2_animate_screen_shake 的呼叫處，只有第 23、25、29 章 | 修改 | 新增；原文沒有 |

## L190-194 3:a351592178f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 萊汀的等級、經驗值與道具消失，陣亡也以滿 HP 加入 | run 相關結果 R-19：未修改的原版兩次，一次升到 19 級帶著道具過關，一次在戰鬥中陣亡 | 修改 | 新增；原文沒有 |
| 他整場由玩家操作；基礎裝備與等級 | data FDFIELD.DAT[28]；repo assets/characters.md；run 讀第 41 筆出場紀錄：陣營 2、角色編號 6、出場群組 0 | 修改 | 新增；原文沒有 |
| 先寫回再加入 | ghidra 0x2376A-0x2377B fd2_chapter_10_end | 修改 | 新增；原文沒有 |
| 寫回只處理已在名單中的人 | ghidra 0x11555-0x11577 fd2_save_runtime_char_to_template | 修改 | 新增；原文沒有 |
| 加入時填基礎值 | ghidra 0x112CC-0x1144C fd2_init_runtime_char_from_base_growth | 修改 | 新增；原文沒有 |
| 瑪琳與洛娜先加入再寫回 | ghidra 0x2327B-0x23285 fd2_chapter_05_end；ghidra 0x235B5-0x235B7 fd2_chapter_08_end | 修改 | 新增；原文沒有 |

## L198-209 7:96373ae2980d

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 友軍打倒時道具與金錢消失，第 15、17 章的兩顆眼睛也是 | ghidra 0x1AB95-0x1AB9C fd2_process_battle_drop_entries；ghidra 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；ghidra 0x1564C fd2_execute_ai_physical_attack | 修改 | 新增；原文沒有 |
| 事件在裡面再把道具交給同一個接收者 | ghidra 0x34F92-0x34F96；ghidra 0x35035-0x35039 | 修改 | 新增；原文沒有 |
| 友軍以法術打倒時只收集對話，道具、金錢與事件都不處理 | ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1B68F fd2_collect_dead_char_drops | 修改 | 新增；原文沒有 |
| 會用攻擊法術的友軍是第 11 章的珊與第 18 章的約拿，兩章都會遇到 | run 讀 30 章的出場紀錄：其他友軍都沒有攻擊法術；ghidra 0x13CE2-0x13CEC；ghidra 0x35091；data FDFIELD.DAT[31]；data FDFIELD.DAT[52] | 修改 | 原寫原版的配置不會遇到；第 11 章的敵人搶到寶物後就有掉落物，約拿在第 3 回合的事件之後會攻擊 |
| 有這種情形的章；未能以 runtime 確認 | run 讀 30 章的出場紀錄：逐章列出會攻擊或反擊的友軍、帶道具或金錢的敵人與會搶寶物的敵人；run 相關結果 R-04 | 修改 | 新增；原文沒有 |
| 不在隊伍中的蜜蒂打倒水魔神，冰之眼跟著她消失 | ghidra 0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop；ghidra 0x11555-0x1155F fd2_save_runtime_char_to_template；data FDFIELD.DAT[49] | 修改 | 新增；原文沒有 |

## L213-217 3:8908f4528633

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 落空也中毒，兩種模式相同 | ghidra 0x2A0FF-0x2A162 fd2_calculate_combat_hit_outcome；ghidra 0x1EE29-0x1EED7 fd2_execute_attack_damage_calculation；run 相關結果 R-05 (1)：未修改的原版 | 修改 | 新增；原文沒有 |
| 會下毒的武器 | repo assets/tables/item_effect.md | 修改 | 新增；原文沒有 |

## L221-225 3:ee9271ef350a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只拿最後一下的經驗值 | run 相關結果 R-05 (2)：未修改的原版 | 修改 | 新增；原文沒有 |
| 每一下直接寫入，沒有累加 | ghidra 0x2A25B-0x2A275 fd2_calculate_combat_hit_outcome；ghidra 0x1F024-0x1F03C fd2_execute_attack_damage_calculation | 修改 | 新增；原文沒有 |
| 打倒時給完整的擊倒經驗值 | ghidra 0x2A25B-0x2A275 fd2_calculate_combat_hit_outcome；run 相關結果 R-05 (2) | 修改 | 新增；原文沒有 |
| 一般武器 3%，魔龍爪必定連打 | ghidra 0x2946A-0x29480 fd2_execute_combat_hit_cinematic；ghidra 0x294DA-0x294E9 fd2_execute_combat_hit_cinematic；ghidra 0x1E8B1-0x1E8D4 fd2_animate_combat_hit_with_hp_drain | 修改 | 新增；原文沒有 |

## L229-261 24:94606e58b0d7

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| HP 增加、可超過上限、經驗值為負、連升數級 | run 相關結果 R-06：未修改的原版 | 修改 | 新增；原文沒有 |
| 相減後不檢查負數 | ghidra 0x27C31-0x27C44 fd2_execute_special_attack_skill | 修改 | 新增；原文沒有 |
| 只檢查小於 0；經驗值也是負數 | ghidra 0x1C850-0x1C8E2 fd2_apply_damage_and_award_xp | 修改 | 新增；原文沒有 |
| 只存回最低 1 byte | ghidra 0x1E513-0x1E517 fd2_process_xp_and_level_up_for_char | 修改 | 新增；原文沒有 |
| 差 2 以上才會增加、倍率 | repo assets/spells.md；run 相關結果 R-06：實際傷害是基礎傷害的 90%～99.9%，差 1 時捨去成 0 | 修改 | 新增；原文沒有 |
| 各角色遇不遇得到；鐵諾不含武器的 AP 最低 152 | ghidra 0x31602-0x3162F fd2_execute_class_promotion_with_dialog；ghidra 0x620A1；ghidra 0x61DA1；run 以成長的最低值計算：4 級加入 24，升到 20 級加 96，轉職以新形態的成長加 8，升到 4 級加 24 | 修改 | 新增；原文沒有 |
| 各章的敵人與 DP | run 讀 30 章的出場紀錄，由敵人表的 DP 加上防具算出全部敵人的 DP，與（152 ＋ 武器的 AP）× 1.2 逐一比較；repo rebuild_info/records/runtime/R-06.md | 修改 | 原寫第 26～30 章的機甲隊長、光束砲座與魔神在 540～622；下限不對，也漏了第 23 章、機甲守衛、機甲兵與三條龍，第 26、30 章沒有光束砲座 |
| 當時買得到的最強刀劍 | repo assets/tables/chapter_town_metadata.md；repo assets/items.md；repo assets/tables/job_allowed_items.md | 修改 | 新增；原文沒有 |
| 第 20、24、25 章的武器只弱一級就可能補血 | run 讀第 20、24、25 章的出場紀錄：第 20 章（152＋135）× 1.2 是 344，低於沼澤怪物 360，第 24、25 章（152＋165）× 1.2 是 380，低於大惡魔 400 與 420、龍人戰士 384～408、惡魔 412、地獄騎士 404、火魔神 421。改拿地獄刀是 422，不會補血；repo assets/items.md | 修改 | 原寫武器弱很多時才會發生 |

## L265-269 3:6256aeaf156f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 升到 30 級時歸零，所有角色都一樣 | ghidra 0x1E3EE-0x1E419 fd2_process_xp_and_level_up_for_char；ghidra 0x1E4F6-0x1E4FF fd2_process_xp_and_level_up_for_char；run 相關結果 R-07 (1)，含蓋亞 | 修改 | 原寫只有「一般角色」，並把形態 0x1E、0x1F 稱為主角索爾系；兩者是蓋亞與渥德，不是 99 級時一樣走到 0x1E4F6 |
| 真正的上限是 99 與 40 | ghidra 0x1E2E0-0x1E2F2 fd2_process_xp_and_level_up_for_char | 修改 | 原文貼了用舊欄位名（status_flags_block、exp_carry）的程式片段，改成敘述 |
| 只發生一次，之後仍能升到上限 | ghidra 0x1E2E0-0x1E2F2 fd2_process_xp_and_level_up_for_char；run 相關結果 R-07 (1) | 保留 |  |
| 一次最多損失 98 點 | ghidra 0x11959-0x11962 fd2_game_main_loop；ghidra 0x1E3EE fd2_process_xp_and_level_up_for_char | 修改 | 原寫「最多可接近甚至超過一整級」；玩家行動時一次最多 99 點，加上原有的 99 點再扣 100，最多剩 98 |

## L273-277 3:9e11d6a1cfd3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 39 級反擊升到 41 級以上，之後不受限 | ghidra 0x1E2EF-0x1E2F2 fd2_process_xp_and_level_up_for_char；run 相關結果 R-07 (2)：未修改的原版升到 41 級 | 修改 | 新增；原文沒有 |
| 主迴圈限制 99 點，反擊沒有 | ghidra 0x11959-0x11962 fd2_game_main_loop；ghidra 0x1566A fd2_execute_ai_physical_attack | 修改 | 新增；原文沒有 |
| 需要合計 200 點；已轉職的要龍或魔神 | ghidra 0x1E3EE-0x1E419 fd2_process_xp_and_level_up_for_char；run 相關結果 R-07 (2)：依經驗值公式逐章計算 | 修改 | 新增；原文沒有 |

## L281-290 7:e985f4b7dded

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 友軍攻擊後敵人連升兩、三級，士兵的力量、耐力各加 255 | run 相關結果 R-07 (3)：第 6 章，未修改的原版 | 修改 | 原寫「在有我方 AI 友軍參戰的章節，全部能力暴增」，沒有寫會連升 |
| 經驗值算給被攻擊的一方，不檢查陣營 | ghidra 0x15664-0x1566A fd2_execute_ai_physical_attack | 保留 |  |
| 提早返回時沒有清掉：死亡或已達上限 | ghidra 0x1E2D6-0x1E2F2 fd2_process_xp_and_level_up_for_char；ghidra 0x1E51A fd2_process_xp_and_level_up_for_char；ghidra 0x118EE fd2_game_main_loop | 修改 | 原文只舉已達上限，漏了被反擊打倒的情形，也沒有說只有回合最後一次行動會留下來 |
| 敵人的經驗值初值是 0xFF，留下 1 點就連升 | ghidra 0x10FDD fd2_init_runtime_char_for_battle；run 相關結果 R-07 (3) | 修改 | 原寫「先累積，跨過 100 才真正升級」；初值已經是 255，當場就升 |
| 成長表 68 筆，敵人的編號超出範圍 | ghidra 0x4E4D1 fd2_get_char_growth_entry；repo src/table/table.c | 保留 |  |
| 只有 HP 上限增加 | run 相關結果 R-07 (3) | 修改 | 新增；原文沒有 |

## L294-302 6:3cc07cd85148

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種情形都保留加成 | run 相關結果 R-09 (a)、(b)：三種都以未修改的原版確認 | 修改 | 新增；原文沒有 |
| 寶箱與掉落物換完沒有重算 | ghidra 0x19332-0x1933C fd2_handle_tile_event_interaction；ghidra 0x1AB08-0x1AB1A fd2_process_battle_drop_entries | 修改 | 新增；原文沒有 |
| 給予只重算給予者 | ghidra 0x1BF7E-0x1BFB2 fd2_item_command_menu_dispatch | 修改 | 新增；原文沒有 |
| 什麼時候會重算；選「丟棄」再取消可以更正 | run 相關結果 R-09：列出 fd2_recalculate_combat_stats 的 12 個呼叫點 | 修改 | 新增；原文沒有 |

## L306-310 3:2d6ee287bad7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 藥水消失而沒有提示 | run 相關結果 R-09 (c)：未修改的原版 | 修改 | 新增；原文沒有 |
| 找第一個有空格的單位，全滿時直接返回 | ghidra 0x1C220-0x1C268 fd2_give_item_to_first_player_char；ghidra 0x22F9A-0x22F9F fd2_chapter_02_end | 修改 | 新增；原文沒有 |
| 第 21 章先收走六件道具，天空之鑰不會消失 | ghidra 0x241D6-0x24224 fd2_chapter_21_end；run 相關結果 R-09 (c) | 修改 | 新增；原文沒有 |

## L314-318 3:a12ee5b5fe2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| MP 不到 20 仍能用，之後用不完、顯示 000 | run 相關結果 P1-542：第 28 章，未修改的原版，MP 5 變成 65521 | 修改 | 新增；原文沒有 |
| 檢查的是上限 | ghidra 0x1BDCC-0x1BDDE fd2_item_command_menu_dispatch | 修改 | 新增；原文沒有 |
| 扣除時不檢查；法術選單以無號數比較 | ghidra 0x1CAB7-0x1CAC1 fd2_deduct_caster_mp；ghidra 0x221A5-0x221AB fd2_cast_spell_17_teleport；ghidra 0x1D68A-0x1D6A6 | 修改 | 新增；原文沒有 |
| 持續到戰鬥結束或使用恢復 MP 的道具 | run 相關結果 P1-542 | 修改 | 新增；原文沒有 |

## L322-335 9:449efe24bf05

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最後一個能行動的單位踩到時不發生 | run 相關結果 R-17 (a)：未修改的原版 | 修改 | 新增；原文沒有 |
| 先跑完友軍與敵方的回合才執行事件，記錄已被清掉 | ghidra 0x1197B-0x1199C fd2_game_main_loop；ghidra 0x1D853；ghidra 0x1D8F8；ghidra 0x1D9B0 | 修改 | 新增；原文沒有 |
| 可以再走上去補救；有踩格事件的章節；第 7 章的期限 | run 相關結果 R-17 (a)：逐章核對踩格事件 | 修改 | 新增；原文沒有 |
| 「走到格子上」的事件，行軍不會遺失 | ghidra 0x1711B-0x1712D fd2_field_command_menu_loop | 修改 | 新增；原文沒有 |
| 兩種觸發方式各在哪些章；原地再行動只對「完成行動」的有效，行軍只觸發「走到格子上」的 | data FDFIELD.DAT[19]；data FDFIELD.DAT[37]；data FDFIELD.DAT[40]；data FDFIELD.DAT[73]；data FDFIELD.DAT[76]；data FDFIELD.DAT[79]；data FDFIELD.DAT[82]；data FDFIELD.DAT[85]；data FDFIELD.DAT[88]；ghidra 0x13167-0x13175；ghidra 0x18AE4-0x18AEF, 0x18B01-0x18B0C, 0x18B5B-0x18B66 fd2_player_action_menu_loop；ghidra 0x13E6C-0x13E77；run 讀 30 章戰場設定的 step_events，逐項列出觸發方式 | 修改 | 原寫一律可以在原地再行動一次，而且行軍都不會遺失 |

## L339-343 3:96ddd7d6e68f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 處理行軍時只檢查三個旗標，0x04 沒有程式設定 | ghidra 0x170E4 fd2_field_command_menu_loop；repo src/include/common.h；repo program_info/overview.md | 修改 | 新增；原文沒有 |
| 行軍時麻痺的單位會走 | ghidra 0x170E4-0x17113 fd2_field_command_menu_loop；run 相關結果 R-17 (c)：未修改的原版 | 修改 | 新增；原文沒有 |
| 其他地方會檢查麻痺 | ghidra 0x1191D fd2_game_main_loop；ghidra 0x1D910 | 修改 | 新增；原文沒有 |
| 行軍之後回合結束 | run 相關結果 R-17 (c) | 修改 | 新增；原文沒有 |

## L347-357 8:0b874cc258ba

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三名隊員登場與加入的時間 | ghidra 0x341E6-0x341E8 fd2_chapter_event_handler_00__ch1_hanno_recruit；ghidra 0x35107-0x35109 fd2_chapter_event_handler_2e__ch19_banarosia_recruit；ghidra 0x3528B-0x3528D fd2_chapter_event_handler_32__ch22_sara_recruit；repo assets/characters.md | 修改 | 新增；原文沒有 |
| 莎拉在第 5 回合前過關不加入 | run 相關結果 R-14 (e)：未修改的原版 | 修改 | 新增；原文沒有 |
| 三章的結尾都不檢查也不補 | repo src/field/chend1.c；repo src/field/chend2.c；run 列出 fd2_init_runtime_char_from_base_growth 的全部呼叫，這三人各只有一處 | 修改 | 新增；原文沒有 |
| 第 22 章結尾固定擺第 0x48 號單位 | ghidra 0x244F3-0x24512 fd2_chapter_22_end；ghidra 0x2342B-0x23458 | 修改 | 新增；原文沒有 |
| 第 22 章要先打倒五十名左右的敵人 | run 相關結果 R-14 (e)：開場 50 名，第 3 回合後 56 名 | 修改 | 新增；原文沒有 |
| 由最後一個能行動的單位打倒最後敵人時，第 1、19 章的人仍會登場 | ghidra 0x11985 fd2_game_main_loop；ghidra 0x1A4C7-0x1A4D9 fd2_run_full_turn_cycle；data FDFIELD.DAT[1]；data FDFIELD.DAT[55] | 修改 | 新增；原文沒有 |

## L361-367 4:0dc7020ec16d

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 13、22 回合沒有敵人，四批 24 名不登場 | run 相關結果 R-11 (c)；run 讀 FDFIELD.DAT 第 23 章的出場紀錄，第 4～7 組各 6 名（機甲突擊兵與機甲射手各 3 名） | 修改 | 新增；原文沒有 |
| 組別的算式 | ghidra 0x352EC-0x35313 fd2_chapter_event_handler_34__ch23_spawn_cutscene | 修改 | 新增；原文沒有 |
| 推論回合填錯 | infer 第 15～18 回合代入算式剛好是第 2～9 組 | 修改 | 新增；原文沒有 |
| 第 13 與第 22 回合都有實測 | run 相關結果 R-11 (c)；run 條目 C077 的第一、二次實跑：未修改的原版，第 13 與第 22 回合單位數都維持 42 名，第 22 回合鏡頭移到兩座魔法陣，陣上沒有人；repo rebuild_info/records/cut_content/C077.md | 修改 | 原寫「第 22 回合只有 asm 依據」 |
| 對應的刪減內容在 story.md | repo rebuild_info/records/cut_content/C077.md | 修改 | 新增連結 |

## L371-375 3:55ffed0a158b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三波的觸發方式，敵方階段觸發就不來 | run 相關結果 R-11 (d)、R-17 (b)：第一波以未修改的原版確認 | 修改 | 新增；原文沒有 |
| 排在目前這一回合，敵方階段的事件只在開頭檢查 | ghidra 0x359A5-0x359C3 fd2_chapter_event_handler_41__ch28_arm_turn_event；ghidra 0x35A39-0x35A44；ghidra 0x1A552-0x1A554 | 修改 | 新增；原文沒有 |
| 三格是步行往西的唯一通道 | run 相關結果 R-17 (b)：以地圖與移動花費逐格計算 | 修改 | 新增；原文沒有 |
| 第二波由反擊觸發只有 asm 依據 | ghidra 0x35A39-0x35A44；ghidra 0x1A552-0x1A554 | 修改 | 新增；原文沒有 |

## L379-386 5:affc1539478d

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連續打倒兩個時少一個階段，機甲隊長留在小房間，可能傳送已倒下的魔神 | run 相關結果 R-11 (e)、(f)：未修改的原版 | 修改 | 新增；原文沒有 |
| 階段數加 1，同一個事件排到下一回合 | ghidra 0x35F79-0x35F8E fd2_chapter_event_handler_51__ch30_boss_defeat_pump | 修改 | 新增；原文沒有 |
| 只用階段數推算單位編號 | ghidra 0x35FF4-0x3606E fd2_chapter_event_handler_52__ch30_fiend_warp | 修改 | 新增；原文沒有 |
| 過關只看空魔神；等待的地方要會飛或用傳送術才過得去 | run 相關結果 R-11 (e)；ghidra 0x11637-0x11714；data FDFIELD.DAT[87] | 修改 | 新增；原文沒有 |
| 已經倒下的魔神照樣回答「領命」 | src src/field/chevt2.c:1483-1513 fd2_chapter_event_handler_52__ch30_fiend_warp；ghidra 0x12C99-0x12CA0 fd2_find_char_by_id_or_template；data FDTXT.DAT[30] | 修改 | 新增；原文沒有 |

## L390-417 21:66033e3d92d0

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八章的援軍會疊在同一格，只選得到編號小的 | ghidra 0x12C0D；run 相關結果 R-11 (g)：第 2 章，未修改的原版 | 修改 | 新增；原文沒有 |
| 旗標不是 0 就不找空格；第 1 章第 6 回合與第 2、5、7、12、13 章設了旗標 | ghidra 0x10CB7-0x10CC0 fd2_init_runtime_char_for_battle；ghidra 0x10D4E-0x10D5A fd2_init_runtime_char_for_battle | 修改 | 新增；原文沒有 |
| 各章的出場時間與終點格 | run 相關結果 R-11 (g)：由出場紀錄與走位腳本算出 | 修改 | 新增；原文沒有 |
| 第 1 章第 3～5 回合與第 25 章沒有設旗標，出場後照固定步數走，不檢查終點 | ghidra 0x13930-0x13988 fd2_cutscene_event_trigger；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle；ghidra 0x354A9；data FDFIELD.DAT[0]；data FDFIELD.DAT[1]；data FDFIELD.DAT[72]；data FDFIELD.DAT[73]；run 逐一看過全部會放置單位的事件函式，由出場位置與走位腳本算出終點，再以移動花費算我方走不走得到 | 修改 | 新增；原文沒有 |
| 第 30 章的魔神傳送到 (22,18)、機甲隊長傳送到 (21,18) 與 (23,18)，不檢查有沒有人；我方都進不去，會飛的與傳送術也一樣 | ghidra 0x22355-0x2235F fd2_animate_warp_teleport_char；src src/field/chevt2.c:1483-1513 fd2_chapter_event_handler_52__ch30_fiend_warp；data FDFIELD.DAT[87]；ghidra 0x35FF0-0x36073 fd2_chapter_event_handler_52__ch30_fiend_warp；ghidra 0x61646 data_fd2_battle_movement_cost_table；ghidra 0x115B6 fd2_wait_for_action_target_input；run 讀地形類別，(21,18)～(23,18) 都是 5，走路與飛行都要 20 點 | 修改 | 原只寫走路的單位走不進去，也沒有提到魔神 |
| 只實測第 2 章 | run 相關結果 R-11 (g) | 修改 | 新增；原文沒有 |
| (14,47) 是第 9 名隊員的出場位置 | data FDFIELD.DAT[74]+0x1D6-0x1DB；data FDFIELD.DAT[73] | 修改 | 新增；原文沒有 |

## L421-425 3:c0d348d654b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走向屍體並停在那裡 | run 相關結果 R-10 (a)：未修改的原版 | 修改 | 新增；原文沒有 |
| 不檢查死亡旗標；距離 0 時仍選到它 | ghidra 0x13EFA-0x13F2A fd2_ai_advance_to_nearest_team_target；ghidra 0x13F72-0x13F84 fd2_ai_advance_to_nearest_team_target | 修改 | 新增；原文沒有 |
| 先以 28 步搜尋，失敗才走這裡 | ghidra 0x141A8 fd2_ai_seek_optimal_position；run 相關結果 R-10 (a) | 修改 | 新增；原文沒有 |

## L429-442 10:61c4160ee276

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同分時站著不動 | ghidra 0x14F84-0x15041 fd2_attack_action_dispatch；run 相關結果 R-10 (b)：未修改的原版 | 修改 | 新增；原文沒有 |
| 打不倒的目標都給 8 分；哪些攻擊法師與章節 | ghidra 0x15978 fd2_score_item_candidate；run 相關結果 R-10 (b)：讀出場資料 | 修改 | 新增；原文沒有 |
| 大祭師也會同分；恢復法術對 HP 不到三分之一的同伴給 8 分 | ghidra 0x15B77 fd2_score_spell_candidate；ghidra 0x15880 fd2_score_item_candidate；src src/battle/btl_aisc.c:44-140 fd2_score_spell_candidate；run 讀 30 章的出場紀錄：有攻擊或恢復法術又帶著攻擊用道具的敵人，只有第 17、22 章的黑暗法師、第 18～21 章的巫師與大祭師、第 24～26 章的龍人法師 | 修改 | 原只寫攻擊法師 |

## L446-450 3:786c08966f91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具看 0x80，法術看位元 0 | ghidra 0x158D1 fd2_score_item_candidate；ghidra 0x15C53 fd2_score_spell_candidate；run 相關結果 R-10 (c)：未修改的原版 | 修改 | 新增；原文沒有 |
| 兩者本來應該相同 | infer 由道具的寫法與出場資料中 0x80 標在頭目身上推得 | 修改 | 新增；原文沒有 |

## L454-458 3:6b81607612e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地形只套用在會飛的單位，與實際公式相反 | ghidra 0x143D7 fd2_ai_score_physical_attack；ghidra 0x14540 fd2_ai_score_physical_attack；ghidra 0x1ED8C fd2_execute_attack_damage_calculation；ghidra 0x1EDD1 fd2_execute_attack_damage_calculation；run 相關結果 R-10 (d)：未修改的原版 | 修改 | 新增；原文沒有 |
| 修正最多 10% | run 相關結果 R-10 (d)：讀 0x51A12 與 0x51A2A 的兩個表 | 修改 | 新增；原文沒有 |

## L462-466 3:5da9955d92a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依人數選，同數依上、左、右、下 | run 相關結果 P1-50：第 27 章，未修改的原版 | 修改 | 新增；原文沒有 |
| 評分時拿編號 3 當威力 | ghidra 0x15941-0x15946 fd2_score_item_candidate；ghidra 0x15978 fd2_score_item_candidate；run 讀 Ghidra 的道具 0x4F 與法術 3：參數是 3，威力是 0x01F4 = 500 | 修改 | 新增；原文沒有 |

## L470-479 6:8a34c0a3a0da

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| LV19 獸人在 (37,15)，種類 0xCB、參數 0 | data FDFIELD.DAT[43]+0x3DD-0x3F6；data FDFIELD.DAT[44]；run 用 python 讀第 33 筆紀錄與位置：00 66 … CB 00 00 …，位置 25 00 0F 00 | 修改 | 新增；原文沒有 |
| 種類 0～3 是道具、金錢、事件、對話，都不符合就到下一筆，不給道具也沒有訊息 | ghidra 0x1AC70-0x1AC75, 0x1AB90-0x1AB93, 0x1AC05-0x1AC08, 0x1AC26-0x1AC29, 0x1AC51-0x1AC52 fd2_process_battle_drop_entries | 修改 | 新增；原文沒有 |
| 收集時只略過 0xFF | ghidra 0x1B6F3-0x1B71F fd2_collect_pending_death_drops | 修改 | 新增；原文沒有 |
| 0xCB 是藍寶石，賣 15000 元 | repo assets/items.md:260；ghidra 0x614EA；src src/ui_menu/shop.c:586-589 | 修改 | 新增；原文沒有 |
| 推論是把編號填到種類那一格；沒有實跑 | infer 0xCB 是有效的道具編號而參數是空的，別章同類敵人填的是種類 0、參數 0xCB | 修改 | 新增；原文沒有 |
| 第 13、16、17 章共有四名敵人填寫正確 | repo rebuild_info/records/cut_content/C076.md；data FDFIELD.DAT+0x10DB5-0x10DCE；data FDFIELD.DAT+0x184E0-0x184F9；data FDFIELD.DAT+0x1869A-0x186B3；data FDFIELD.DAT+0x1AFDD-0x1AFF6 | 修改 | 新增；原文沒有 |

## L483-494 8:f93df0a28ed3

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的六名友軍龍人中一名帶著 15000 元 | data FDFIELD.DAT[73]+0x2A5-0x2BE；run 用 python 讀第 21 筆紀錄：陣營 1、形態 0x49、出場組 0、掉落 01 98 3A；repo rebuild_info/records/cut_content/C079.md | 修改 | 新增；原文沒有 |
| 推論是填錯了對象 | infer 友軍的掉落金錢沒有任何作用，其他有金錢的戰場單位都是敵人 | 修改 | 新增；原文沒有 |
| 玩家不能以友軍為攻擊目標 | ghidra 0x18F4D-0x18F76 fd2_player_inline_action_menu_dispatch；ghidra 0x14992-0x1499F fd2_compute_aoe_targets；repo rebuild_info/records/cut_content/C079.md | 修改 | 新增；原文沒有 |
| 一般攻擊與反擊時接收者是被攻擊的一方；道具是使用者 | ghidra 0x1562C-0x15652 fd2_execute_ai_physical_attack；ghidra 0x21055-0x21072 fd2_apply_use_effect_dispatch；ghidra 0x152E5-0x152F0 fd2_execute_ai_item_use | 修改 | 新增；原文沒有 |
| 接收者不是我方就結束 | ghidra 0x1AB95-0x1AB9C fd2_process_battle_drop_entries | 修改 | 新增；原文沒有 |
| 法術只收集對話，中毒不收集 | ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x1B68B-0x1B692 fd2_collect_dead_char_drops；ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 修改 | 新增；原文沒有 |

## L498-513 10:6af70a375cf6

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 4 章第 4 回合過關被取消，第 3 回合正常 | run 相關結果 R-20 的 runtime 一節：第 3 回合結束碼是 2 並過關，第 4 回合單位數由 24 變 28，結束碼由 2 變回 0，進入第 5 回合 | 修改 | 新增；原文沒有 |
| 判定勝負之後，不看結束碼就開始友軍與敵方的回合 | ghidra 0x1196D-0x11985 fd2_game_main_loop；ghidra 0x13565-0x135C5 fd2_check_all_player_acted_or_incapacitated | 修改 | 新增；原文沒有 |
| 先執行友軍階段的事件與中毒結算，才檢查結束碼 | ghidra 0x1A4C5-0x1A4E0 fd2_run_full_turn_cycle | 修改 | 新增；原文沒有 |
| 中毒結算後重新判定勝負 | ghidra 0x1A941-0x1A954 fd2_tick_status_effects_and_show_messages | 修改 | 新增；原文沒有 |
| 友軍階段事件放出敵人的只有第 2 章的 0x06 與第 4 章的 0x0B | data FDFIELD.DAT[4]；data FDFIELD.DAT[10]；run 讀 30 章的回合事件表，友軍階段的事件共 12 項，逐一看過事件函式與它放置的出場群組的陣營 | 修改 | 新增；原文沒有 |
| 第 1、19 章的人仍會登場加入 | data FDFIELD.DAT[1]；data FDFIELD.DAT[55]；ghidra 0x341E6-0x341E8 fd2_chapter_event_handler_00__ch1_hanno_recruit；ghidra 0x35107-0x35109 fd2_chapter_event_handler_2e__ch19_banarosia_recruit | 修改 | 新增；原文沒有 |
| 五章的友軍死於中毒會使過關變成戰敗 | src src/field/chpost.c:60-70 fd2_chapter_10_post_action；src src/field/chpost.c:91-101 fd2_chapter_12_post_action；src src/field/chpost.c:129-161 fd2_chapter_13_post_action；src src/field/chpost.c:178-187 fd2_chapter_15_post_action；src src/field/chpost.c:206-215 fd2_chapter_16_post_action；run 讀 30 章的出場紀錄：這五章都有裝備黑暗劍、黑暗弓或會毒擊術的敵人 | 修改 | 新增；原文沒有 |

## L519-526 5:bfa6897d0a9a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定關不掉，會存進存檔 | run 相關結果 R-01：完全不改存檔，未修改的原版 | 修改 | 新增；原文沒有 |
| 先寫入再檢查是不是空的 | ghidra 0x2604A-0x260A9 fd2_main_menu_dispatcher | 修改 | 新增；原文沒有 |
| 以 XOR 1 切換；音樂與音效以是不是 0 切換 | ghidra 0x173A5 fd2_game_options_menu_loop；ghidra 0x173BA fd2_game_options_menu_loop；ghidra 0x17364-0x173DB fd2_game_options_menu_loop | 修改 | 新增；原文沒有 |

## L530-534 3:e0970471c7ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 顯示放棄讀取後照樣載入 | ghidra 0x100AD-0x1010A fd2_load_save_and_init_engine；run 相關結果 R-14 (a)：未修改的原版 | 修改 | 新增；原文沒有 |
| 標題畫面不提供繼續遊戲；存檔會重算檢查碼 | run 相關結果 R-14 (a)；repo program_info/save.md | 修改 | 新增；原文沒有 |

## L538-542 3:b7c732c29cc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 已轉職的隊員沒有名字 | ghidra 0x2F385 fd2_run_buy_item_menu；ghidra 0x2F6A2 fd2_run_sell_item_menu；run 相關結果 R-08 (a)：未修改的原版 | 修改 | 新增；原文沒有 |

## L546-553 5:c7fbbf13828e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種情形的箭頭不準 | run 相關結果 R-08 (b)、P1-507：未修改的原版 | 修改 | 新增；原文沒有 |
| 箭頭依清單總數判斷 | ghidra 0x2DAFD-0x2DB03 fd2_render_town_menu_panels | 修改 | 新增；原文沒有 |
| 購買：改成人數，只有選過人才改回 | ghidra 0x2F23E-0x2F244 fd2_run_buy_item_menu；ghidra 0x2F2B3-0x2F342 fd2_run_buy_item_menu | 修改 | 新增；原文沒有 |
| 給予：改成道具數而沒有改回 | ghidra 0x2FA52 fd2_run_give_item_menu；ghidra 0x2FAD4 fd2_run_give_item_menu | 修改 | 新增；原文沒有 |

## L559-574 12:60c682eb7bb1

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 14 章凱麗的話顯示索爾的頭像 | run 相關結果 R-17 (d)：未修改的原版 | 修改 | 新增；原文沒有 |
| 指標維持 0，直接讀頭像編號 | ghidra 0x12C77 fd2_find_char_by_id_or_template；ghidra 0x161A7-0x161AD fd2_display_dialog_scene；ghidra 0x1628C-0x16292 fd2_display_dialog_scene | 修改 | 新增；原文沒有 |
| 沒有判斷角色在不在；第 15 章有 | ghidra 0x3347C；ghidra 0x23B40；ghidra 0x248BC；ghidra 0x334F3-0x33510；run 相關結果 R-16、R-17 (d) | 修改 | 新增；原文沒有 |
| 各人不在時頭像不對的台詞 | data FDTXT.DAT[1]；repo src/field/chinit.c；repo src/field/chend1.c；repo src/field/chend2.c；repo src/field/chevt1.c；run 逐頁列出 FDTXT.DAT 第 1～30 筆以角色編號指定的說話者，對照顯示該頁的呼叫有沒有條件 | 修改 | 新增；原文沒有 |
| 哈瓦特不在場的兩處台詞 | src src/field/chend1.c:21-27 fd2_chapter_01_end；src src/field/chend1.c:666-673 fd2_chapter_13_end；data FDFIELD.DAT[1]；data FDFIELD.DAT[37]；data FDTXT.DAT[1]；data FDTXT.DAT[13] | 修改 | 原漏了哈瓦特；兩章的結尾都直接顯示第 9 頁，不檢查他登場了沒有 |

## L578-582 3:6824c3da478f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 悠妮跟著跳並顯示成亞雷斯 | run 相關結果 P1-221：未修改的原版 | 修改 | 新增；原文沒有 |
| 腳本寫 5 個只有 4 個，讀到下一段開頭 | run 讀 Ghidra 0x62BD0 起 13 bytes：01 80 05 30 00 31 00 32 00 33 00 01 05 | 修改 | 新增；原文沒有 |
| 兩個函式都不檢查方向 | ghidra 0x1373C-0x1373F fd2_cutscene_event_trigger；ghidra 0x1291E-0x12935 fd2_paint_char_sprite_at_world_pos | 修改 | 新增；原文沒有 |

## L586-602 13:13993aaf061b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 6 章貝克威、第 9 章士兵停在出場的位置 | run 相關結果 R-18 (a)：未修改的原版，第 6 章兩次（含對照）、第 9 章兩次 | 修改 | 新增；原文沒有 |
| 五章的條件 | data FDFIELD.DAT[4]；data FDFIELD.DAT[16]；data FDFIELD.DAT[25]；data FDFIELD.DAT[49]；data FDFIELD.DAT[73]；run 依我方欄位數與各出場群組的筆數算出編號，與腳本 0x0E、0x10、0x1B、0x24、0x33、0x34、0x4B 指定的編號對照 | 修改 | 新增；原文沒有 |
| 編號依放上戰場的先後 | ghidra 0x10C69-0x10C7F fd2_init_runtime_char_for_battle；ghidra 0x10B4E fd2_place_spawn_group_and_dump_tmp | 修改 | 新增；原文沒有 |
| 第 6 章多出 13 名援軍，腳本仍移動第 0x22 號 | ghidra 0x34823-0x34837 fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x232AA-0x232C2 fd2_chapter_06_end；run 相關結果 R-18 (a) | 修改 | 新增；原文沒有 |
| 其他四章播放腳本的位置 | ghidra 0x22FF0-0x22FF2 fd2_chapter_02_end；ghidra 0x23099-0x2309B fd2_chapter_02_end；ghidra 0x235EA-0x235EC fd2_chapter_09_end；ghidra 0x23BE6-0x23C5F fd2_chapter_17_end；ghidra 0x24E39-0x24E3B fd2_chapter_25_end | 修改 | 新增；原文沒有 |
| 播放時不檢查編號 | ghidra 0x137CE-0x137E6 fd2_cutscene_event_trigger；ghidra 0x13882-0x138A2 fd2_cutscene_event_trigger | 修改 | 新增；原文沒有 |
| 不影響對話、加入與資料 | run 相關結果 R-18 (a) | 修改 | 新增；原文沒有 |

## L606-618 10:1e9b2fefdb83

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 8 章結尾走進城的是鐵諾 | run 相關結果 R-18 (b)：未修改的原版，隊伍改成沒有哈諾時的排列 | 修改 | 新增；原文沒有 |
| 各段過場移動的編號 | src src/table/chtab3.c:97；ghidra 0x23537-0x23539 fd2_chapter_08_end；ghidra 0x2357C-0x2357E fd2_chapter_08_end；ghidra 0x23698-0x236A2 fd2_chapter_10_end；ghidra 0x23739-0x2373B fd2_chapter_10_end；run 讀腳本 0x21、0x22、0x23、0x25 都以第 5 號為希莉亞，0x27、0x2D 移動第 8 號 | 修改 | 新增；原文沒有 |
| 隊員依加入順序編號，第 6 號保留給鐵諾 | ghidra 0x10A6D-0x10B00 fd2_load_chapter_battle_data；ghidra 0x10AE1-0x10AF4 fd2_load_chapter_battle_data | 修改 | 新增；原文沒有 |
| 第 11 章轉身並跳一下，第 12 章只跳一下 | run 讀腳本 0x27（0x62D91）與 0x2D（0x62EAB）：後者只有模式 0x80、面向上；ghidra 0x52145；src src/field/chend1.c:615-643 fd2_chapter_12_end | 修改 | 原把兩章都寫成轉身；第 12 章的貝克威在這之前已由站位表面向上 |
| 少一人時，第 11 章的貝克威站在 (8,15)，不在畫面內 | ghidra 0x10AE1-0x10B17 fd2_load_chapter_battle_data；data FDFIELD.DAT[32]；src src/field/chinit.c:613-629 fd2_chapter_11_init | 修改 | 新增；原文沒有 |

## L622-626 3:387b43406fe9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一顆雷球高 13 列 | run 相關結果 P1-248：未修改的原版 | 修改 | 新增；原文沒有 |
| 垂直位置寫成半徑 42 而不是 55 | ghidra 0x26F13-0x26F3A fd2_tick_cast_anim_thunderclap | 修改 | 新增；原文沒有 |

## L630-637 5:1049ffaa992b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 窄條跳 4 列，兩個面板晚一格出現 | run 相關結果 P1-84：未修改的原版 | 修改 | 新增；原文沒有 |
| 只滑 12 格，窄條要第 13 格 | ghidra 0x1B2E9 fd2_open_party_status_overview_screen；ghidra 0x1B17B-0x1B18A fd2_slide_panel_step_bottom_small | 修改 | 新增；原文沒有 |
| 減法寫反 | ghidra 0x1B102 fd2_slide_panel_step_bottom_main；ghidra 0x1B19E fd2_slide_panel_step_bottom_small | 修改 | 新增；原文沒有 |

## L641-645 3:9c43a4375560

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑出時跳回剛開啟的樣子 | run 相關結果 R-08 (f)：讀原版記憶體中的面板影像 | 修改 | 新增；原文沒有 |
| 移動時只重畫螢幕 | ghidra 0x306BD-0x306CF fd2_save_slot_selector_ui；ghidra 0x306F9-0x30705 fd2_save_slot_selector_ui；ghidra 0x2DFD4-0x2DFE7 fd2_shop_menu_input_loop；ghidra 0x2E7EA-0x2E7F5 fd2_party_roster_single_select_loop | 修改 | 新增；原文沒有 |

## L649-653 3:3a66da43b14a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 看完隊員後神父變成酒店老闆 | ghidra 0x2FFE9 fd2_run_status_screen_member_menu；run 相關結果 R-08 (d)：未修改的原版 | 修改 | 新增；原文沒有 |

## L657-661 3:695e376b94f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播放次數給 1，其他地方給 0 | ghidra 0x31002-0x31006 fd2_run_revive_menu_main；ghidra 0x2D2B6；ghidra 0x31559-0x3155D fd2_run_class_promotion_menu_main | 修改 | 新增；原文沒有 |
| 約兩分鐘；未能以 runtime 確認 | run 相關結果 R-08 (e)：FDMUS.DAT 第 0x0B 筆約 114 秒，測試環境沒有音樂驅動程式 | 修改 | 新增；原文沒有 |

## L665-669 3:06376d4dd145

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 再玩第 24 章時背景飛快捲動 | run 相關結果 R-14 (c)：未修改的原版 | 修改 | 新增；原文沒有 |
| 列數不改回 1 | ghidra 0x24D39 fd2_scroll_map_bg_down_by_rows；ghidra 0x24C82 fd2_chapter_24_end；ghidra 0x24CF3 fd2_chapter_24_end；ghidra 0x120B1 | 修改 | 新增；原文沒有 |
| 重玩第 23 章時，結尾的起飛畫面也會變快；只打完第 23 章不會 | ghidra 0x24D2E-0x24D39 fd2_scroll_map_bg_down_by_rows；ghidra 0x24957 fd2_chapter_23_end；ghidra 0x24A9A fd2_chapter_23_end；ghidra 0x12096-0x120B1；run 列出 0x51A10 的全部引用，只有 0x24D39 寫入 | 修改 | 原寫打完第 23 章之後也會；把列數調大的只有第 24 章的結尾 |

## L673-677 3:d8aefadd1f92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 低 16 位元當有號數，差 2 以上才更新 | ghidra 0x16D05-0x16D18 fd2_wait_for_input_dialog_with_blink；ghidra 0x16D9A-0x16DA2 fd2_wait_for_input_dialog_with_blink | 修改 | 新增；原文沒有 |
| 其他等待迴圈有處理；約每小時一次；未能以 runtime 確認 | run 相關結果 R-14 (d)：逐一看其他等待迴圈，0x8000 個 tick 約 1800 秒，每 3600 秒經過一次 | 修改 | 新增；原文沒有 |

## L681-687 4:0037905d9e8c

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 少播目標人數的格數 | run 相關結果 R-10 (e)：未修改的原版 | 修改 | 新增；原文沒有 |
| 沒有設定初值 | ghidra 0x288FB-0x28960 fd2_play_figani_char_intro_animation；ghidra 0x1511C fd2_execute_ai_item_use | 修改 | 新增；原文沒有 |
| 對應的刪減內容在 battle_assets.md 的 C069 | repo cut_content/battle_assets.md | 改成連結 | 新增的連結 |

## L691-695 3:75662d3c20ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 跳過其餘隊員，最後一位重播 | run 相關結果 P1-275：未修改的原版 | 修改 | 新增；原文沒有 |
| 按鍵把編號設成 1，播完減 1 | ghidra 0x2C959 fd2_play_final_chapter_30_ending；ghidra 0x2C5E8 fd2_play_final_chapter_30_ending | 修改 | 新增；原文沒有 |

## L699-703 3:0dd4e40e29e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先播動畫才判斷 | ghidra 0x18E67-0x18EC8 fd2_player_inline_action_menu_dispatch | 修改 | 新增；原文沒有 |
| 展開途中畫成可以選，停住後正確 | run 相關結果 R-13 (e)：第 5 章，未修改的原版 | 修改 | 新增；原文沒有 |

## L707-717 7:b4f4d30b82c6

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 所有法術都是淡藍色，快速模式是黃綠色 | run 相關結果 R-13 (a)：未修改的原版 | 修改 | 新增；原文沒有 |
| 不讀顏色參數，拿列寬的最低 byte 當顏色 | ghidra 0x4DDDD-0x4DDEE fd2_tile_blit_24x24_solid_color；ghidra 0x1C34B-0x1C357 fd2_animate_status_effect_overlay_flicker；ghidra 0x1EA47-0x1EA4F fd2_animate_attack_hit_sequence；ghidra 0x1DB4E-0x1DB58 fd2_paint_char_sprite_at_world_with_mode | 修改 | 新增；原文沒有 |
| 四個法術的顏色各不相同 | run 讀 Ghidra 0x51F15 起 30 bytes：0x11～0x13 是 0x92、0x48、0xD8，0x16 是 0x23，其餘是 0xC0 | 修改 | 新增；原文沒有 |
| 休息回復 HP 的剪影指定白色，實際是淡藍色；原地待機與結束回合都一樣 | ghidra 0x14045-0x14060 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B-0x1A393 fd2_run_full_turn_cycle；ghidra 0x1DB4E-0x1DB58 fd2_paint_char_sprite_at_world_with_mode；run 條目 C028 的錄影：未修改的原版，兩種休息的剪影都是 RGB 203、227、255，即第 0xC8 色 | 修改 | 新增；原文只寫法術與快速模式 |
| 各處指定顏色的位址；休息回復的列寬也是 0x1C8 | ghidra 0x1C34B fd2_animate_status_effect_overlay_flicker；ghidra 0x14045-0x14050 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B-0x1A383 fd2_run_full_turn_cycle；ghidra 0x1EA47-0x1EA4F fd2_animate_attack_hit_sequence | 修改 | 原只列 0x1C34B 與 0x1EA47 |
| 對應的刪減內容在 battle_assets.md 的 C027 | repo cut_content/battle_assets.md | 改成連結 | 新增的連結；原只連到檔案，改成連到條目 |

## L721-725 3:bb8835621fda

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 打倒時血條剩一小段 | run 相關結果 R-13 (b)：第 5 章，未修改的原版 | 修改 | 新增；原文沒有 |
| 終點加 1；平常的函式先排除 0 | ghidra 0x1E930-0x1E93E fd2_animate_combat_hit_with_hp_drain；ghidra 0x1E823-0x1E831 fd2_render_combatant_hp_bar_proportional | 修改 | 新增；原文沒有 |

## L729-740 9:f01f9ab1ac45

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四處對話留下殘影 | run 相關結果 R-13 (g)、(i)：第 26、27 章以未修改的原版確認；run 第 10、23 章以未修改的原版播放，第 10 章留下「‥」的一個點，第 23 章留下「行」的左半邊；repo rebuild_info/records/cut_content/C107.md | 修改 | 原寫三處，第 23 章寫 4 個點；那是字模模擬的結果，沒有算到超出文字區的部分 |
| 搬 208 點，起點偏左 1 點 | ghidra 0x16E60-0x16EE3 fd2_scroll_portrait_dialog_text_up_one_line | 修改 | 新增；原文沒有 |
| 結局的對話從第 84 欄開始，捲動從第 94 欄開始 | ghidra 0x2C3CE fd2_show_portrait_dialog_with_input；ghidra 0x16E60 fd2_scroll_portrait_dialog_text_up_one_line；run 0xA9514 是第 119 列第 84 欄，0xA951F 減 1 是第 119 列第 94 欄 | 修改 | 新增；原文沒有 |
| 第 10、23 章多出來的筆畫沒有搬到 | ghidra 0x16E60-0x16EE3 fd2_scroll_portrait_dialog_text_up_one_line；repo rebuild_info/records/cut_content/C107.md | 修改 | 新增；太長的成因在第 62 項 |

## L744-753 6:fea9c802a1f0

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| G 鍵每次加 1，到 10 回到 0 | ghidra 0x2CE4D-0x2CE72 fd2_chapter_transition_menu | 修改 | 新增；原文沒有 |
| 第 0、2、5、7、9 筆只有 3 bytes | data FDMUS.DAT[0]；data FDMUS.DAT[2]；data FDMUS.DAT[5]；data FDMUS.DAT[7]；data FDMUS.DAT[9] | 修改 | 新增；原文沒有 |
| 載入時先釋放上一首；初始化失敗時不更新位址；不檢查就從舊的位址開始播放 | ghidra 0x259EB-0x25A32 fd2_set_bgm_track_with_fade；ghidra 0x111C7-0x111D0 fd2_load_dat_resource；ghidra 0x421E2-0x42208；ghidra 0x4409E-0x440C9；ghidra 0x4445E-0x4446E | 修改 | 新增；原文沒有 |
| 輪到空的編號時重播上一首，第 8 號連播兩次；緩衝區當時沒有被蓋掉 | run 條目 C044 的實跑：未修改的原版執行檔，MDI.INI 改用 MPU401.MDI，曲號 2、5、7、9、0 時播放的是第 1、4、6、8、8 號；repo rebuild_info/records/cut_content/C044.md | 修改 | 新增；原文沒有 |
| 沒有驗證內容被蓋掉時會怎樣 | repo rebuild_info/records/cut_content/C044.md | 修改 | 新增；原文沒有 |

## L757-763 4:bb1b4c56c04f

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在橋上戰鬥時背景是城鎮，腳下是泥土與草地 | run 未修改的原版執行檔，起點 tests/saves/battle/ch08.sav：第 0 號單位（索爾）移到 (14,15)，第 14、22、23 號敵人移到 (14,16)、(15,15)、(13,15)，行動類別改成 0、攻擊 320、命中 400，遊戲速度維持一般，結束回合一次。三名敵人攻擊時共 17 張快照的背景與 BG.DAT 第 44 筆同位置的像素有 17118～23309 點相同（全圖 32000 點，其餘被人物與面板蓋住），與第 45 筆最多 191 點 | 修改 | 新增；原文沒有 |
| 背景與平台取自所站圖磚的地形編號 | ghidra 0x28B99-0x28C4B, 0x28CBD-0x28CCC fd2_play_full_combat_cinematic；ghidra 0x12E80-0x12E9C | 修改 | 新增；原文沒有 |
| 橋的 84 格都是第 44 號 | data FDFIELD.DAT[21]；data FDSHAP.DAT[15]；run 用 python 列出全圖地形編號是 44 的格子：84 格，x 11～17、y 9～20 | 修改 | 新增；原文沒有 |
| 第 45 號是城門前的木橋與木板平台，沒有地圖使用 | data BG.DAT[45]；data TAI.DAT[45]；repo rebuild_info/records/cut_content/C004.md | 修改 | 新增；原文沒有 |
| 推論是編號差了一號 | infer 第 45 號的畫面與這座橋相符，編號又相鄰 | 修改 | 新增；原文沒有 |
| 快速模式中只有玩家自己的攻擊播放戰鬥動畫 | ghidra 0x154F5-0x154FE, 0x15618-0x1561F fd2_execute_ai_physical_attack；ghidra 0x18FBC-0x18FC6 fd2_player_inline_action_menu_dispatch | 修改 | 新增；原文沒有 |

## L767-771 3:7353b68f6190

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內框有 5 個點變成血條的顏色 | run 相關結果 R-13 (b) 的同一次執行（未修改的原版，第 5 章）快照 352：兩個面板內框的那一欄，血條所在的 5 列分別是第 0x25 與 0xC3 色，上下兩列仍是內框的第 0x4B 色 | 修改 | 新增；原文沒有 |
| 血槽寬 70 欄，下一欄是內框 | data FDOTHER.DAT[6]；run `python tools/media_convert/convert.py FDOTHER.DAT 6 0x30`：第 6～10 列的第 7～76 欄是血槽，第 77 欄是內框 | 修改 | 新增；原文沒有 |
| 有填滿的部分時畫 71 欄 | ghidra 0x1E759-0x1E7C0, 0x1E7DF-0x1E7E9 fd2_render_combat_hp_bar_segments | 修改 | 新增；原文沒有 |
| 只在快速模式中電腦單位攻擊時出現 | ghidra 0x154F5-0x15569 fd2_execute_ai_physical_attack；repo rebuild_info/records/cut_content/C010.md | 修改 | 新增；原文沒有 |

## L775-786 8:8c2958df71f3

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 顯示兩次的順序 | ghidra 0x1197B-0x11985 fd2_game_main_loop；ghidra 0x1A4C7-0x1A4E0 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages | 修改 | 新增；原文沒有 |
| 第 17、29、30 章的遺言，人物由玩家操作 | ghidra 0x2088F-0x208C4 fd2_chapter_17_post_action；ghidra 0x20BE2 fd2_chapter_29_post_action；src src/field/chpost.c:696-714 fd2_chapter_30_post_action；data FDFIELD.DAT[49] | 修改 | 新增；原文沒有 |
| 第 13、20 章只顯示一次 | src src/field/chpost.c:129-161 fd2_chapter_13_post_action；src src/field/chpost.c:375-423 fd2_chapter_20_post_action；run 逐一看過 30 個勝敗判定函式，會顯示對話的只有第 13、17、20、29、30 章 | 修改 | 新增；原文沒有 |

## L790-794 3:861f62b61955

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 換成岩石的畫面後仍看得到他站在 (19,25) | run 相關結果 R-21 的 runtime 一節：第 23 章沒有天空之鑰過關，視窗由 (14,14) 移到 (14,29) 再移回，兩次的快照都有他一個人在岩石南端 | 修改 | 新增；原文沒有 |
| 沒有標成陣亡，羅德曼有 | ghidra 0x24806-0x24833 fd2_chapter_23_end；ghidra 0x24881 fd2_chapter_23_end；ghidra 0x248FB fd2_chapter_23_end | 修改 | 新增；原文沒有 |
| 換地圖後座標不變 | ghidra 0x24A3E-0x24ACA fd2_chapter_23_end | 修改 | 新增；原文沒有 |

## L798-831 25:c94f743585b5

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各章說話的人與時機 | data FDFIELD.DAT[1]；data FDFIELD.DAT[16]；data FDFIELD.DAT[28]；data FDFIELD.DAT[40]；data FDFIELD.DAT[43]；data FDFIELD.DAT[64]；data FDFIELD.DAT[73]；data FDTXT.DAT[1]；data FDTXT.DAT[6]；data FDTXT.DAT[10]；data FDTXT.DAT[14]；data FDTXT.DAT[15]；data FDTXT.DAT[22]；data FDTXT.DAT[25]；run 逐一看過全部事件函式顯示的對話與它的說話者，再以移動花費計算事件之前走不走得到 | 修改 | 新增；原文沒有 |
| 顯示對話時不檢查死活；以角色編號找人時先找活著的，找不到就用倒下的 | ghidra 0x12C6D-0x12CB9 fd2_find_char_by_id_or_template；src src/field/chevt1.c:890-896 fd2_chapter_event_handler_14__ch6_dialog；src src/field/chevt1.c:369-376 fd2_chapter_event_handler_04__ch1_hawat_berserk | 修改 | 新增；原文沒有 |
| 火龍倒下後還會攻擊索爾 | ghidra 0x353F3-0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；data FDFIELD.DAT[73] | 修改 | 新增；原文沒有 |
| 隊員倒下也一樣；第 1、2、3、15 章的例子 | data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[3]；data FDTXT.DAT[15]；ghidra 0x12C6D-0x12CB9 fd2_find_char_by_id_or_template | 修改 | 這幾頁以角色編號指定亞雷斯、希莉亞、米亞斯多德與珊；原寫第 10 章最容易遇到 |
| 第 2 章的兩名村民是單位 8 與 7，HP 36 與 42，事件前就在場 | src src/field/chevt1.c:400-421 fd2_chapter_event_handler_06__ch2_reinforcement；data FDFIELD.DAT[4]；repo rebuild_info/records/dialog_speakers/entry_02.tsv | 修改 | 原表漏列 |
| 第 5 章的卡特那與獸人 | src src/field/chevt1.c:656-664 fd2_chapter_event_handler_0e__ch5_ai_ctrl；src src/field/chevt1.c:699-714 fd2_chapter_event_handler_0f__ch5_reinforcement_ai_ctrl；src src/field/chevt1.c:775-785 fd2_chapter_event_handler_11__ch5_orc_flee；data FDTXT.DAT[5] | 修改 | 原表漏列；三頁都以角色編號指定說話者，獸人有一個還活著就由活著的說 |
| 第 14 章第一句是單位 0x20，三名隊長是 0x10～0x12 | repo rebuild_info/records/dialog_speakers/entry_14.tsv；data FDFIELD.DAT[40]；data FDFIELD.DAT[41] | 修改 | 原只寫獸人隊長 |
| 第 15 章第 0xA 頁責備運寶隊的是單位 0x1E，在 (31,12) | repo rebuild_info/records/dialog_speakers/entry_15.tsv；ghidra 0x34F42-0x34F6F fd2_chapter_event_handler_26__ch15_reinforcement；data FDFIELD.DAT[43]；data FDFIELD.DAT[44] | 修改 | 原表漏列 |
| 第 21 章的瑪爾由事件 0x2F 第 3 頁說話，不檢查 | src src/field/chevt2.c:28-55 fd2_chapter_event_handler_2f__ch21_reinforcement；data FDTXT.DAT[21] | 修改 | 原表漏列 |
| 卡特那正常遊玩來不及打倒；有風精之羽時第 4 回合才剛好打得到 | data FDFIELD.DAT[12]；data FDFIELD.DAT[13]；data FDFIELD.DAT[14]；repo chapters/chapter_04.md；infer 沒有實測：以移動花費計算，亞雷斯開場站在 (13,20)，到她兩格內要 32 點，四回合走 28 點，移動力 8 才剛好 32 點。第 3 回合敵方階段之前只有三次行動，要移動力 11。友軍士兵移動力 4，騎兵在這個事件才出場，都更到不了 | 修改 | 一次攻擊要打掉 240，只有高等級又連打才可能 |
| 瑪爾正常遊玩來不及打倒 | data FDFIELD.DAT[60]；data FDFIELD.DAT[61]；infer 沒有實測：以移動花費計算，隊員到她兩格內最少要 29 點（會飛的也一樣），五格內 26 點，六格內 25 點，八格內 23 點，事件之前只有兩次行動，她的 HP 是 1440 | 修改 | 新增；原文沒有 |

## L835-839 3:8c6929ace825

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只檢查渥德加入了沒有，不檢查陣營 | ghidra 0x356C3-0x35745 fd2_chapter_event_handler_3d__ch26_ward_recruit；src src/field/chevt2.c:558-563 fd2_chapter_event_handler_3b__ch26_ai_ctrl；src src/field/chevt2.c:584-590 fd2_chapter_event_handler_3c__ch26_ai_ctrl | 修改 | 新增；原文沒有 |
| 敵人行動後也執行踩格事件 | ghidra 0x1D95C, 0x1D9EC fd2_enemy_turn_phase_team0；ghidra 0x13E6C-0x13E77 | 修改 | 新增；原文沒有 |
| 敵人走得到 (1,46)；台詞是第 2 頁 | data FDFIELD.DAT[75]；data FDFIELD.DAT[76]；data FDTXT.DAT[26]；run 以移動花費計算，開場的敵人最近的要 16 點 | 修改 | 新增；原文沒有 |

## L843-847 3:ae4032eb99bd

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先放置獸人才排站位；(18,13) 有人而 (18,14) 空著時改放到 (18,14)，走 4 格後停在 (18,10)；(18,14) 也有人就改放到別格 | ghidra 0x238EB-0x23990 fd2_chapter_14_end；src src/field/chend1.c:705-734 fd2_chapter_14_end；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle；data FDFIELD.DAT[39]；data FDFIELD.DAT[41]；run 讀腳本 0x2F：第 0x43 號單位往上 4 格 | 修改 | 距離相同時取最後掃到的格子（0x10D28 只排除更遠的），掃描由上往下，所以優先選 (18,14) |

## L851-860 8:0cc316110f3a

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四行對話超過 13 個字 | data FDTXT.DAT[10]；data FDTXT.DAT[23]；run 逐頁計算說話者對話框每一行的字數 | 修改 | 新增 |
| 四行各自看到的樣子 | run 以未修改的原版播放這兩頁並擷取畫面，「，」少兩點依字模與頭像位置計算；repo rebuild_info/records/cut_content/C107.md | 修改 | 新增 |
| 第 23 章那一頁的條件 | src src/field/chend2.c:557-558 fd2_chapter_23_end；ghidra 0x248B5-0x248FB fd2_chapter_23_end | 修改 | 新增 |

## L862-862 1:c32d40293f2f

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不自動換行，也不檢查範圍 | src src/dialog/dialog.c:95-301 fd2_display_dialog_scene；ghidra 0x15F84 fd2_display_dialog_scene | 修改 | 新增 |
| 每兩個字重畫一次頭像，把字蓋掉 | ghidra 0x164E8 fd2_portrait_blink_animation_step；ghidra 0x16559-0x165AB fd2_paint_portrait_to_dialog_area | 修改 | 新增 |

## L864-864 1:0f5d49c9854b

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只影響外觀；看不到的字見 C107 | repo cut_content/story.md | 改成連結 | 新增 |

## L870-884 13:e6ab73c92052

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 法術評估漏 404 bytes | ghidra 0x15A08-0x15A14 fd2_ai_score_offensive_spell；ghidra 0x15B61-0x15B6D fd2_ai_score_offensive_spell；run 相關結果 P1-437：未修改的原版 | 修改 | 新增；原文沒有 |
| 道具評估 | ghidra 0x156F2 fd2_ai_score_item_use；ghidra 0x1586A-0x15878 fd2_ai_score_item_use；run 相關結果 P1-437：只有哈瓦特走得到 | 修改 | 新增；原文沒有 |
| 遠景戰鬥動畫 | ghidra 0x29011-0x2904E fd2_play_full_combat_cinematic；run 相關結果 R-16：FIGANI.DAT 的攻擊圖表平均約 90 KB | 修改 | 新增；原文沒有 |
| 光柱 | ghidra 0x2462D fd2_cast_screen_wide_spell_with_fade；ghidra 0x2474A fd2_cast_screen_wide_spell_with_fade；ghidra 0x1D4D5-0x1D4F0 fd2_load_spell_sfx_bank；run FDOTHER.DAT 第 0x50 筆 116,165 bytes，兩份是 232,330；run 相關結果 P1-352：未修改的原版 | 修改 | 新增；原文沒有 |
| 地震類法術 | ghidra 0x2160B-0x21610 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x217BD-0x217EB fd2_cast_earthquake_spell_with_screen_shake | 修改 | 新增；原文沒有 |
| 快速模式的面板 | ghidra 0x1E672-0x1E677 fd2_render_combat_combatant_panels；ghidra 0x1E6F0-0x1E6F5 fd2_render_combat_combatant_panels | 修改 | 新增；原文沒有 |
| 標題前導 | ghidra 0x1F78A-0x1F7A3 fd2_display_cinematic_image_with_fade；run FDOTHER.DAT 第 0x64、0x4B 筆是 15,746 與 37,776 bytes | 修改 | 新增；原文沒有 |
| 尋路失敗時的路徑緩衝區 | ghidra 0x18912-0x18916 fd2_player_action_menu_loop；ghidra 0x18B24-0x18B29 fd2_player_action_menu_loop；ghidra 0x18B77-0x18B83 fd2_player_action_menu_loop；repo program_info/pathfind.md | 修改 | 新增；原文沒有 |
| 結局 | ghidra 0x2BD58-0x2BD7F fd2_play_game_ending_cinematic；run FDOTHER.DAT 第 0x36 筆 263,655 bytes，加上 64,000 | 修改 | 新增；原文沒有 |
| 合計的推論與沒有重現過 | infer 依各項的頻率估計；run 相關結果 R-16 | 修改 | 新增；原文沒有 |
| 不足時印出訊息並結束 | ghidra 0x1125A-0x11273 fd2_load_dat_resource | 修改 | 新增；原文沒有 |

## L888-909 22:ce058aae58c0

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 尋路堆疊 32 層；移動力最多 21 | ghidra 0x4E27C-0x4E28B fd2_pathfind_recursive_with_direction；repo program_info/pathfind.md；run 相關結果 R-03：未修改的原版以改過的移動力重現 | 修改 | 新增；原文沒有 |
| 行軍的 32 bytes 路徑緩衝區，移動力 33 以上可能寫超過 | ghidra 0x14BE9-0x14BEB fd2_ai_walk_to_target_tile；ghidra 0x4E437-0x4E440 fd2_pathfind_check_destination_save_path；ghidra 0x3D27A-0x3D281 __MemAllocator；run 相關結果 R-03 | 修改 | 新增；原文沒有 |
| 施法格緩衝區只有 200 格，為什麼不會超過 | ghidra 0x159D8 fd2_ai_score_offensive_spell；ghidra 0x15A39-0x15A6C fd2_ai_score_offensive_spell；ghidra 0x14B62-0x14B6E fd2_collect_unmarked_tile_positions；run 讀 36 筆法術：音速刃以外最大 8 步，菱形範圍 145 格，並讀 33 張地圖的出場紀錄，會音速刃的只有第 14 章一名獸人隊長，戰場起點的 MP 是 0，其他會它的是由玩家操作的蜜蒂 | 修改 | 新增；原文沒有 |
| 六章存檔後選單圖集重複釋放；第 23 章存檔後戰敗時釋放到章節文字，第 24、25 章存檔後可能是戰場背景 | ghidra 0x2CC9A-0x2CCC9 fd2_chapter_transition_menu；ghidra 0x111CB-0x111D0 fd2_load_dat_resource；repo assets/tables/chapter_no_town_flag.md；run 相關結果 P1-526、R-14：未修改的原版 | 修改 | 新增；原文沒有 |
| 劍技的背景圖釋放兩次 | ghidra 0x27E80-0x27EB2 fd2_execute_special_attack_skill；ghidra 0x3D331 | 修改 | 新增；原文沒有 |
| 魔刃術以魔鎧術的編號扣 MP | ghidra 0x226FE-0x22704 fd2_cast_spell_11_ap_boost；repo assets/spells.md | 修改 | 新增；原文沒有 |
| 永久提高能力的道具重算的是使用者 | ghidra 0x210BB-0x210D8 fd2_apply_item_stat_modifier_with_anim；ghidra 0x210FC-0x21100 fd2_apply_item_stat_modifier_with_anim；repo assets/tables/item_effect.md | 修改 | 新增；原文沒有 |
| 轉職新造型的第一張圖 | ghidra 0x2A4C6-0x2A4FC fd2_play_class_promotion_cinematic；run 相關結果 R-15 (b)：逐一計算 32 種造型，位移後都在畫面外 | 修改 | 新增；原文沒有 |
| 0 元寶物 | ghidra 0x19432-0x19434 fd2_handle_tile_event_interaction；ghidra 0x194E3-0x194E8 fd2_handle_tile_event_interaction；run 相關結果 P1-522：33 張地圖 190 個寶物格沒有 0 元 | 修改 | 新增；原文沒有 |
| 三章的勝敗順序 | ghidra 0x20903-0x2091B fd2_chapter_18_post_action；ghidra 0x20999-0x20A42 fd2_chapter_20_post_action；ghidra 0x20AF1-0x20B09 fd2_chapter_23_post_action；run 相關結果 R-11 (a) | 修改 | 新增；原文沒有 |
| 回合數 1 byte | ghidra 0x103DC-0x103DF fd2_load_save_and_init_engine；ghidra 0x1A05A-0x1A060 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 新增；原文沒有 |
| 陣亡位置 30 格 | ghidra 0x1DC29 fd2_play_death_animation_and_mark_dead；run 相關結果 R-16 表 2 | 修改 | 新增；原文沒有 |
| 第 30 章倒下的只有 13 個單位 | ghidra 0x360BB；repo chapters/chapter_30.md | 修改 | 原來沒提第 30 章；最後一批援軍的編號到 0x20 |
| 浮動數字 200 格 | ghidra 0x1E160-0x1E1D0 fd2_show_damage_number；run 相關結果 R-16 表 2 | 修改 | 新增；原文沒有 |
| 收集掉落不檢查筆數 | ghidra 0x1B6ED-0x1B720 fd2_collect_pending_death_drops；ghidra 0x1B69C-0x1B6B5 fd2_collect_dead_char_drops；run 相關結果 R-16 表 2、P1-459 | 修改 | 新增；原文沒有 |
| 四個函式沒有武器時當成短劍 | ghidra 0x1E9A7-0x1E9B4 fd2_animate_attack_hit_sequence；ghidra 0x1E88F-0x1E89C fd2_animate_combat_hit_with_hp_drain；ghidra 0x1ED54-0x1ED61 fd2_execute_attack_damage_calculation；ghidra 0x2A02C-0x2A039 fd2_calculate_combat_hit_outcome；ghidra 0x1B741-0x1B74C fd2_get_inventory_slot_item_id | 修改 | 原只列 `fd2_animate_attack_hit_sequence`，補上另外三個函式 |
| 沒有武器的單位不會進行一般攻擊 | ghidra 0x18DD9-0x18DE5 fd2_player_inline_action_menu_dispatch；ghidra 0x14293-0x14296 fd2_ai_score_physical_attack；ghidra 0x1F15B-0x1F15E fd2_check_can_counter_attack；run 相關結果 P1-335 | 保留 | |
| 金錢 8 位數 | ghidra 0x2D43A fd2_animate_money_increment；run 相關結果 R-16 表 2 | 修改 | 新增；原文沒有 |
| 第 255 色不變色 | ghidra 0x28775 fd2_interpolate_palette_range_toward_color；ghidra 0x1FC74-0x1FC7B fd2_title_attract_and_main_menu；ghidra 0x2840C-0x28413 fd2_execute_summon_spell_cast；run 相關結果 R-13 (d)：只有 BG.DAT 的一張圖有 16 個像素用到 | 修改 | 新增；原文沒有 |
| 配置與開檔不檢查 | ghidra 0x30119-0x30166 fd2_save_current_state_to_slot；run 相關結果 R-16 表 2 | 修改 | 新增；原文沒有 |
| 三處結束時只停止第一聲道就釋放共用的音效資料 | ghidra 0x2B4CF-0x2B4E5 fd2_play_spell_cast_sequence；ghidra 0x28552-0x28568 fd2_execute_summon_spell_cast；ghidra 0x1FF58-0x1FF6A fd2_title_attract_and_main_menu；ghidra 0x25AC7-0x25ADA fd2_play_sfx_with_handle | 修改 | 新增；原文沒有 |
| 第二聲道用同一份資料播放 | ghidra 0x26955-0x2695B, 0x2759B-0x275A1；ghidra 0x282B5-0x282BD fd2_execute_summon_spell_cast；ghidra 0x1FD1C-0x1FD24 fd2_title_attract_and_main_menu；ghidra 0x25B76-0x25BE7 fd2_play_sfx_sample_from_bank | 修改 | 新增；原文沒有 |
| 沒有驗證會不會發生；就算發生最多聽到雜音 | infer 沒有比對音效長度與動畫時間，而播放取樣只讀取資料，不寫入 | 修改 | 新增；正文標明推論 |
| 渥德的殘骸也是寶物 12，先拿走短劍渥德就不能加入 | ghidra 0x19246-0x1924B fd2_handle_tile_event_interaction；ghidra 0x356C9 fd2_chapter_event_handler_3d__ch26_ward_recruit；ghidra 0x24F30-0x24FBA fd2_chapter_26_end；data FDFIELD.DAT[75]；data FDFIELD.DAT[76] | 修改 | 新增；原文沒有 |
| 要 20 點移動力；到第 26 章為止拿得到 11 個風精之羽 | data FDFIELD.DAT[75]；run 讀地形類別，(1,44)、(1,45) 是 5，每個職業的花費都是 20；repo assets/characters.md；repo chapters/chapter_26.md | 修改 | 新增；原文沒有 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 凱拉斯轉職停住的位置尚未定位 | ghidra 0x2A508 fd2_play_class_promotion_cinematic；ghidra 0x4E63D fd2_rle_blit_sprite；run 相關結果 R-15 | 刪除 | 已經定位 |
| 轉職表第 0x30 項是殘留的錯配佔位資料 | repo assets/tables/class_promotion.md | 刪除 | 沒有依據能說明它為什麼在那裡 |
| 「資料誤植的本質」「本質」各段 | ghidra 0x317F0 fd2_build_promotion_candidates_with_targets；ghidra 0x1E4F6 fd2_process_xp_and_level_up_for_char | 刪除 | 與成因重複；「歸零的用意是夾住主角」沒有依據 |
| 「驗證對象」「相關 KB」各段 | ghidra 0x1E292 fd2_process_xp_and_level_up_for_char | 刪除 | 位址與檔案改寫在成因裡 |
| 敵人的剩餘經驗值先累積，跨過 100 才升級 | ghidra 0x10FDD fd2_init_runtime_char_for_battle | 刪除 | 初值是 255，不需要累積 |
| 友軍只出現在少數聯合作戰章節 | run 相關結果 R-07 (3)：讀出場資料，開場就有會攻擊的友軍的有 10 章 | 刪除 | 並不少見 |
