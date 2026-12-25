# program_info/town_menu.md

判斷者：agent
commit：a024ac956

## L3-7 4:524f7690fb37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍：城鎮、商店、酒店、教會、轉職、復活、出戰編成，以及戰場也用的狀態畫面與背包 | ghidra 0x2CAD7 fd2_chapter_transition_menu；ghidra 0x2D093 fd2_enter_town_facility；ghidra 0x17AED fd2_open_char_status_screen | 修改 | 原寫「劇情章顯示城鎮、戰鬥章只顯示存檔提示」；每一章都有戰鬥，差別只在戰前有沒有城鎮 |
| 戰場的選單、章節處理、文字、圖片、音樂、讀鍵在其他文件 | repo program_info/ui_menu.md；repo program_info/field.md；repo assets/text/global_text.md；repo resource_info/fdother.md；repo resource_info/fdmus.md；repo program_info/input.md | 改成連結 | 原本列出的資源檔清單與對話頁說明改成連到各正本 |

## L11-35 25:bd6754833279

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 進入點、設施與城鎮畫面函式的位址、檔案與用途 | src src/field/chtrans.c:307 fd2_chapter_transition_menu；src src/field/chtrans.c:564 fd2_enter_town_facility；src src/gfx/rndmenu.c:192 fd2_render_town_screen；src src/ui_menu/chintro.c:31 fd2_town_facility_menu_input_loop；src src/ui_menu/chintro.c:109 fd2_run_town_shop_menu；src src/ui_menu/chintro.c:292 fd2_run_town_tavern_menu；src src/ui_menu/chintro.c:440 fd2_run_town_church_menu | 修改 | 原「驗證對象」清單與後面各節重複，改成一張表。原寫酒店有「開戰」，正確是離開遊戲 |
| 名單、道具清單與買、賣、裝備、給予函式的位址、檔案與用途 | src src/ui_menu/chintro.c:588 fd2_party_roster_single_select_loop；src src/ui_menu/chintro.c:720 fd2_party_roster_class_select_loop；src src/ui_menu/shop.c:178 fd2_open_shop_dialog_panel；src src/ui_menu/shop.c:86 fd2_shop_menu_input_loop；src src/ui_menu/shop.c:262 fd2_run_buy_item_menu；src src/ui_menu/shop.c:500 fd2_run_sell_item_menu；src src/ui_menu/shop.c:636 fd2_run_equip_member_menu；src src/ui_menu/shop.c:705 fd2_run_give_item_menu | 保留 |  |
| 轉職、復活、編成與狀態函式的位址、檔案與用途 | src src/ui_menu/promote.c:481 fd2_run_class_promotion_menu_main；src src/ui_menu/promote.c:402 fd2_build_promotion_candidates_with_targets；src src/ui_menu/promote.c:318 fd2_execute_class_promotion_with_dialog；src src/ui_menu/promote.c:888 fd2_run_revive_menu_main；src src/ui_menu/promote.c:643 fd2_run_recruitment_or_branch_screen；src src/ui_menu/status.c:1084 fd2_run_status_screen_member_menu；src src/ui_menu/status.c:273 fd2_open_char_status_screen；src src/gfx/rndstat.c:173 fd2_render_full_char_stat_panel | 修改 | 原寫「建目標職業表」；算出的是轉職後的形態編號，職業另外查表 |

## L39-50 8:a185cd909e4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個呼叫者：打完一章之後，以及標題選單讀取 slot 存檔之後 | ghidra 0x25E1E-0x25E2A main；ghidra 0x260DE-0x260E5 fd2_main_menu_dispatcher | 修改 | 原寫只由主迴圈經每章的派發表呼叫；它是直接呼叫，而且還有標題選單讀檔這一處 |
| 釋放戰場資料，依隊伍名單重新載入地圖小圖 | ghidra 0x2CB04-0x2CBEF fd2_chapter_transition_menu | 修改 | 原寫「依當前出戰名單」；迴圈跑的是整份隊伍名單 |
| 依 0x526B9 的表分成有城鎮與沒有城鎮 | ghidra 0x2CBF7-0x2CBFE fd2_chapter_transition_menu | 修改 | 原把兩邊稱為「劇情章」與「戰鬥章」 |
| 沒有城鎮的是第 23、24、25、28、29、30 章 | repo assets/tables/chapter_no_town_flag.md | 改成連結 | 原文沒有列出是哪幾章 |
| 回傳 0 進入戰場，接著初始化並播放音樂；回傳 1 是離開遊戲 | ghidra 0x25E2F-0x25E59 main；ghidra 0x2CF58-0x2CF65 fd2_chapter_transition_menu；ghidra 0x2FE4D fd2_run_town_tavern_menu | 修改 | 原本沒有寫回傳值的意義 |
| 這段期間角色陣列的指標指向隊伍名單，離開後設成 0 | ghidra 0x2D161-0x2D170, 0x2D190-0x2D195, 0x2D30A fd2_enter_town_facility；ghidra 0x2CCCC-0x2CCDB fd2_chapter_transition_menu | 修改 | 原本沒有寫，補上 |

## L54-62 8:289707832bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清除畫面，詢問要不要記錄戰況，選「是」才存檔 | ghidra 0x2CC04-0x2CCB6 fd2_chapter_transition_menu；data FDTXT.DAT[0]+0x1056 | 保留 |  |
| slot 選擇畫面的操作 | repo program_info/save.md | 改成連結 | 與 save.md 重複 |
| 重複開啟編成畫面直到確認出戰，然後畫面變黑 | ghidra 0x2CCCC-0x2CCFF fd2_chapter_transition_menu | 保留 |  |
| 存檔後圖集已釋放但指標沒有清成 0 | ghidra 0x2CCBE-0x2CCC9 fd2_chapter_transition_menu | 保留 |  |
| 下次載入圖集時同一個位址會再釋放一次，後果未能以 runtime 確認 | ghidra 0x111CB-0x111D0 fd2_load_dat_resource；ghidra 0x2CC9A-0x2CCA7 fd2_chapter_transition_menu；ghidra 0x25F48-0x25F55 fd2_main_menu_dispatcher | 修改 | 原本只寫「不清除」，沒有說明下次載入時會重複釋放 |
| 第二次釋放遇到已配置的區塊時，會提前釋放章節文字或戰場背景；實測的畫面與流程都正常 | ghidra 0x2CCBE-0x2CCC9 fd2_chapter_transition_menu；ghidra 0x111CB-0x111D0 fd2_load_dat_resource；run 以未修改的原版從第 23、24、25 章存檔，由快照走訪堆積，看舊位址當時配置給誰，並走到下一章 | 修改 | 原來寫未能以 runtime 確認 |

## L66-80 13:53a88ccd6aac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `category` 決定城鎮圖與設施位置，以 `category` × 6 加游標查兩張位置表 | ghidra 0x2CD24-0x2CD58 fd2_chapter_transition_menu；ghidra 0x2D01E-0x2D05A fd2_render_town_screen | 修改 | 原稱 `bCategory`，並把 0x526D7 寫成一張全域表；它是函式內區域陣列的初值 |
| 各章的城鎮資料、圖片編號 | repo assets/tables/chapter_town_metadata.md | 改成連結 | 原本列出的圖片編號與 fdother.md 重複 |
| 主角的小圖站在游標所在的設施，招牌在右下角 | ghidra 0x2CFAC-0x2D05A fd2_render_town_screen；data FDTXT.DAT[0] | 修改 | 原寫「游標人物」；畫的是隊伍名單第 0 格的主角 |
| 游標 0–5 對應的設施 | ghidra 0x2D28C-0x2D2EB fd2_enter_town_facility；ghidra 0x2CFE7-0x2CFF9 fd2_render_town_screen；src src/include/ui_menu.h:23-31 town_menu_option | 保留 |  |
| 各設施的音樂 | ghidra 0x2D295-0x2D2E2 fd2_enter_town_facility | 修改 | 原本沒有寫，補上 |

## L82-94 10:b82f90f40252

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 進入時游標在酒店 | ghidra 0x2CD3C fd2_chapter_transition_menu | 保留 |  |
| 左鍵加 1、右鍵減 1，在 0–4 之間循環 | ghidra 0x2CE7A-0x2CED2 fd2_chapter_transition_menu | 修改 | 原寫「左右鍵循環」，沒有說明方向與一般習慣相反 |
| Enter、空白鍵、數字鍵盤 Enter 與 Insert 都是確定 | ghidra 0x2CE34-0x2CE41, 0x2CF01-0x2CF34 fd2_chapter_transition_menu | 修改 | 補上數字鍵盤 Enter 與 Insert |
| 隱藏熱鍵只在游標停在指定設施時把游標移到 5，要再按確定 | ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu | 修改 | 原寫「特殊 hotkey 提交時為 5」；熱鍵只移動游標，不會進店 |
| 各章的熱鍵 | repo assets/tables/chapter_town_metadata.md | 改成連結 | 原文只提到有熱鍵，沒有說是哪些鍵；逐章的資料在這份表 |
| G 鍵換音樂 | ghidra 0x2CE4D-0x2CE6D fd2_chapter_transition_menu；repo resource_info/fdmus.md | 修改 | 原本沒有寫，補上 |
| 進入時 10 格放大變暗，離開時 11 格縮小變亮，之後播放 0x0A | ghidra 0x2D1BC-0x2D275, 0x2D2F5-0x2D2F9 fd2_enter_town_facility；ghidra 0x2FEDA-0x2FF7E fd2_run_town_tavern_menu；ghidra 0x2E5DC-0x2E680 fd2_run_town_shop_menu；ghidra 0x30950-0x309F4 fd2_run_town_church_menu | 修改 | 原寫離開時「降亮度淡出」；參數由 40 降到 0，畫面是由暗變亮。原文也沒有提到進入時的放大 |
| 出口先詢問；超過 16 人才開編成畫面，沒有確認就回城鎮 | ghidra 0x2D0C4-0x2D18B fd2_enter_town_facility；data FDTXT.DAT[0]+0x166C | 修改 | 原寫「晚期章再觸發出戰編成」；條件是隊伍人數，不是章節早晚 |
| 第 28 章起超過 20 人的條件走不到 | ghidra 0x2D14F-0x2D15F fd2_enter_town_facility；ghidra 0x2CBF7-0x2CBFE fd2_chapter_transition_menu；repo assets/tables/chapter_no_town_flag.md | 修改 | 原本沒有寫，補上 |

## L98-113 14:8727655d40fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五家設施的共同流程 | ghidra 0x2E38E-0x2E5AA fd2_run_town_shop_menu；ghidra 0x2FCAC-0x2FEA8 fd2_run_town_tavern_menu；ghidra 0x30756-0x3091E fd2_run_town_church_menu | 保留 |  |
| 四個選項排成一列，左右鍵循環，Enter 或空白鍵確定，Esc 離開 | ghidra 0x2D7CA-0x2D855 fd2_town_facility_menu_input_loop | 修改 | 原稱「四方向」選單；只有左右鍵有作用 |
| Insert 等於 Enter，Delete 等於 Esc | ghidra 0x2D9C2-0x2D9EF fd2_wait_input_with_town_menu_blink | 修改 | 原本沒有寫，補上 |
| 回到選項時停在上次選的那一個 | ghidra 0x2E4B5, 0x2E4D6 fd2_run_town_shop_menu；ghidra 0x2FD33, 0x2FD54 fd2_run_town_tavern_menu；ghidra 0x30851, 0x30872 fd2_run_town_church_menu | 修改 | 原本沒有寫，補上 |
| 各設施的圖集編號與選項 | ghidra 0x2E35C-0x2E39F, 0x2E50D-0x2E543 fd2_run_town_shop_menu；ghidra 0x2FCAC, 0x2FD77-0x2FDB3 fd2_run_town_tavern_menu；ghidra 0x30756, 0x30895-0x308CD fd2_run_town_church_menu | 修改 | 原寫酒店的存檔是「存檔 slot 1」、第 4 項是「開戰」；參數 1 是讀鍵的方式，第 4 項是離開遊戲 |
| 頭像編號取自 0x52659 的表 | ghidra 0x2E3D3-0x2E3E0 fd2_run_town_shop_menu；ghidra 0x2FCED fd2_run_town_tavern_menu；ghidra 0x30797 fd2_run_town_church_menu | 保留 |  |
| 商店與教會顯示金錢，酒店沒有 | ghidra 0x2E3E8-0x2E454 fd2_run_town_shop_menu；ghidra 0x307A7-0x30813 fd2_run_town_church_menu；ghidra 0x2FCED-0x2FD29 fd2_run_town_tavern_menu | 修改 | 原本只寫商店，教會也有；螢幕位址等細節刪去 |
| 酒店的存檔與讀檔由玩家選 slot | ghidra 0x2FD92-0x2FDA9 fd2_run_town_tavern_menu；repo program_info/save.md | 修改 | 原寫固定存到 slot 1 |
| 離開遊戲的詢問、回應與結果 | ghidra 0x2FDB3-0x2FE52 fd2_run_town_tavern_menu；ghidra 0x2CF58-0x2CF65 fd2_chapter_transition_menu；ghidra 0x25E31-0x25E59 main；data FDTXT.DAT[0]+0x10AC；data FDTXT.DAT[0]+0x10BC | 修改 | 原寫顯示「戰鬥開始」並開始戰鬥；文字是「那麼請休息吧！」，main 收到非 0 就結束遊戲 |
| 商品由 0x2D392 從城鎮資料讀出 | ghidra 0x2D392-0x2D3FE fd2_load_chapter_shop_item_ids | 修改 | 原本沒有寫，補上 |

## L117-132 13:f767bf885940

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 2 欄 3 列的名單與它的用途 | ghidra 0x2E795-0x2E8C4 fd2_party_roster_single_select_loop；ghidra 0x2F33B fd2_run_buy_item_menu；ghidra 0x2F714 fd2_run_sell_item_menu；ghidra 0x2F898 fd2_run_equip_member_menu；ghidra 0x2F9F6, 0x2FAD4 fd2_run_give_item_menu；ghidra 0x2FFBC fd2_run_status_screen_member_menu | 修改 | 原本漏了「裝備」也用這個名單 |
| 單欄 3 人的名單，只用於買裝備 | ghidra 0x2E9BC-0x2EA85 fd2_party_roster_class_select_loop；ghidra 0x2F327 fd2_run_buy_item_menu | 保留 |  |
| 復活與轉職各有單欄 3 人的名單 | ghidra 0x30D17-0x30DB8 fd2_revive_member_select_loop；ghidra 0x312D5-0x3137A fd2_promote_member_select_loop；ghidra 0x30B5A-0x30B62 fd2_render_revive_members_grid；ghidra 0x310B5-0x3112B fd2_render_promote_candidates_grid | 修改 | 原寫只有兩種名單 |
| 操作方式，頭尾停住 | ghidra 0x2E79F-0x2E8BD fd2_party_roster_single_select_loop；ghidra 0x2E9C6-0x2EA7E fd2_party_roster_class_select_loop | 保留 |  |
| 分 6 格滑入，由呼叫者滑出並釋放緩衝區 | ghidra 0x2E76E-0x2E793 fd2_party_roster_single_select_loop；ghidra 0x2E172-0x2E197 fd2_open_shop_dialog_panel；ghidra 0x2D326-0x2D388 fd2_close_intro_dialog_with_slide_out | 保留 |  |
| 三塊緩衝區 | repo program_info/dialog.md | 改成連結 | 與 dialog.md 重複 |
| 滑出時內容跳回剛開啟的樣子 | ghidra 0x2DFD4-0x2DFE7 fd2_shop_menu_input_loop；ghidra 0x2E7EA-0x2E7F5 fd2_party_roster_single_select_loop；ghidra 0x2D32D-0x2D340 fd2_close_intro_dialog_with_slide_out | 修改 | 原本沒有寫，補上 |
| 向下箭頭的條件，清單總數只影響箭頭 | ghidra 0x2DAF5-0x2DB03, 0x2DB8A-0x2DB8F fd2_render_town_menu_panels；ghidra 0x2E7A4, 0x2E879 fd2_party_roster_single_select_loop；ghidra 0x2DF91, 0x2E06B fd2_shop_menu_input_loop | 修改 | 原本沒有寫，補上；下面的原版 bug 需要這個說明 |

## L136-152 13:52bf97962080

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 種類與價格取自道具表，`type` 小於 0x20 是裝備 | ghidra 0x2F10A-0x2F133, 0x2F22A fd2_run_buy_item_menu；repo assets/tables/item_effect.md | 保留 |  |
| 道具清單 2 欄 3 列，一頁 6 件 | ghidra 0x2DF82-0x2E0B1 fd2_shop_menu_input_loop | 保留 |  |
| 買的步驟與順序 | ghidra 0x2F1B0-0x2F4B9 fd2_run_buy_item_menu | 修改 | 原把詢問寫成「買給誰確認」；詢問的是要不要買，之後才選人。補上沒有人能裝備的情形 |
| 訊息的頁碼 | ghidra 0x2F0C5-0x2F0F4, 0x2F3C1 fd2_run_buy_item_menu；repo assets/text/global_text.md | 改成連結 | 原寫「取自五張表」；其中 4 張是函式內的區域陣列，只有 0x5265F 是全域表 |
| 同一次進店中記住游標與捲動位置 | ghidra 0x2F1B0-0x2F1BF, 0x2F1E4-0x2F1F3 fd2_run_buy_item_menu；ghidra 0x2E4A1-0x2E4AB fd2_run_town_shop_menu | 修改 | 補上進店時歸零 |
| 裝備前後的四種能力值 | ghidra 0x2EC42-0x2EC74, 0x2ED26 fd2_render_party_roster_with_item_stat_preview | 保留 |  |
| 預覽的算法與 0x14 的分界 | ghidra 0x2EFD4-0x2F0A8 fd2_compute_equipped_stats_with_item_preview | 保留 |  |
| 不變白色、上升綠色、下降黃色 | ghidra 0x2EF99-0x2EFB6 fd2_pick_stat_compare_color；data FDOTHER.DAT[5]；data FDOTHER.DAT[0] | 修改 | 原本沒有寫是哪些顏色；回傳的是數字圖的起始編號 0x1F、0x2A、0x77，解出圖片後確認顏色 |

## L156-161 4:d718625cbf28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 賣價是四分之三，小數捨去 | ghidra 0x2F7BE-0x2F7D6 fd2_run_sell_item_menu | 保留 |  |
| 每家店都收購任何道具，賣掉後重算能力值 | ghidra 0x2F673-0x2F688, 0x2F84C-0x2F877 fd2_run_sell_item_menu | 修改 | 原本沒有寫，補上 |
| 裝備畫面與戰場相同，可連續更換，不能單獨卸下 | ghidra 0x2F8AF-0x2F8B5 fd2_run_equip_member_menu；ghidra 0x1C022-0x1C0D9 fd2_equip_unequip_inventory_menu；ghidra 0x1BFC6 fd2_item_command_menu_dispatch | 修改 | 原稱「裝備／卸下」；選中的一格一定設成裝備中，沒有卸下的功能 |

## L165-168 3:80d119fba85c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 商店與教會共用；選擇的順序與結果 | ghidra 0x2F994-0x2FB9A fd2_run_give_item_menu；ghidra 0x2E543 fd2_run_town_shop_menu；ghidra 0x308AD fd2_run_town_church_menu | 保留 |  |
| 受贈者滿 8 件時不移動，也不交換 | ghidra 0x2FAE9-0x2FB67 fd2_run_give_item_menu | 修改 | 原本沒有寫，補上 |
| 可以給自己，道具移到最後一格並變成沒有裝備；全滿時也不行 | ghidra 0x2FAD4-0x2FAFA, 0x2FB6C-0x2FB92 fd2_run_give_item_menu | 修改 | 原本沒有寫，補上 |

## L172-176 4:d6cacc08aadf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 買與賣以 `form_id` + 1 查名字，轉職後名字空白；給予用 `char_id` | ghidra 0x2F385-0x2F38C fd2_run_buy_item_menu；ghidra 0x2F6A2-0x2F6A8 fd2_run_sell_item_menu；ghidra 0x2F932, 0x2FB12 fd2_run_give_item_menu；data FDTXT.DAT[0] | 修改 | 原把 `portrait_id+1` 當成正常的查法列出，沒有指出是 bug |
| 取消、答「否」或錢不夠時沒有改回商品數 | ghidra 0x2F23E-0x2F244, 0x2F2B3, 0x2F2C0, 0x2F305, 0x2F342 fd2_run_buy_item_menu | 修改 | 原本沒有寫，補上 |
| 選受贈者時清單總數仍是道具數 | ghidra 0x2FA52, 0x2FAD4 fd2_run_give_item_menu | 修改 | 原本沒有寫，補上 |

## L180-194 12:a4430ea470e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 候選條件、道具與轉職後的職業 | ghidra 0x317DE-0x3184A fd2_build_promotion_candidates_with_targets；repo assets/tables/class_promotion.md；repo assets/jobs.md | 改成連結 | 原文用舊欄位名 `portrait_id` 又把形態說成職業；規則的正本在這兩份 |
| 只有使用道具的轉職扣道具 | ghidra 0x3150F-0x31538 fd2_run_class_promotion_menu_main | 保留 |  |
| 播放 0x10 與演出後恢復 0x0B | ghidra 0x31540-0x3155D fd2_run_class_promotion_menu_main；repo program_info/anim.md | 修改 | 補上曲號 |
| 寫入 `job_id`、`form_id`，重新載入地圖小圖 | ghidra 0x31565-0x315DF fd2_run_class_promotion_menu_main | 修改 | 原稱 `portrait_id`，現名是 `form_id` |
| 新職業的訊息與五項成長 | ghidra 0x31646-0x316F6 fd2_execute_class_promotion_with_dialog；data FDTXT.DAT[0]+0x19F0；repo program_info/battle.md | 修改 | 原寫「依新職業的成長表」；成長表以形態編號查（0x31625） |
| 有移動力加成時顯示訊息，加到 `move_range` | ghidra 0x316FB-0x3175E fd2_execute_class_promotion_with_dialog；data FDTXT.DAT[0]+0x19FE | 修改 | 原寫以 `portrait_id` 查表、byte[1] 是「此職業」的加成；實際以 `form_id` 查，欄位名是 `mv_bonus` |
| 重算能力值，等級 1、經驗值 0、HP 與 MP 補滿 | ghidra 0x31761-0x31786 fd2_execute_class_promotion_with_dialog | 保留 |  |
| 凱拉斯會出現在名單中 | ghidra 0x317EB-0x317F3 fd2_build_promotion_candidates_with_targets；repo program_info/known_bugs.md | 修改 | 原本沒有寫，補上一句連結 |
| 讓凱拉斯轉職，遊戲停在轉職動畫 | ghidra 0x2A508 fd2_play_class_promotion_cinematic；ghidra 0x29375；run 以未修改的原版讓凱拉斯轉職，兩個存檔都停在畫新造型第一張圖的地方 | 修改 | 原來寫轉職後會當掉 |

## L198-205 6:fd6e180b597a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 陣亡名單與費用的算法 | ghidra 0x30A16-0x30A3B fd2_build_dead_chars_list_for_revive；ghidra 0x30EDD-0x30EF0 fd2_run_revive_menu_main；repo assets/jobs.md | 保留 |  |
| 扣款與名單的費用用同一個算式 | ghidra 0x30EE1 fd2_run_revive_menu_main；ghidra 0x30B5A-0x30B62 fd2_render_revive_members_grid | 保留 |  |
| 扣錢、清 `flags`、補滿 HP，不補 MP；播放 0x11 | ghidra 0x30F39-0x30F44, 0x30F8E-0x30FFD fd2_run_revive_menu_main | 修改 | 補上不補 MP |
| 恢復的 0x0B 只播一次，其他兩處是循環；未能以 runtime 確認 | ghidra 0x31002-0x31006 fd2_run_revive_menu_main；ghidra 0x2D2B2-0x2D2B6 fd2_enter_town_facility；ghidra 0x31559-0x3155D fd2_run_class_promotion_menu_main | 修改 | 原寫「播復活音效（0x11 → 0x0B）」；兩首都是音樂，而且第二首的播放次數與其他地方不同 |

## L209-226 13:858d6600a895

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每列 10 人，主角不列出；第 27 章以前選 15 人，第 28 章起 19 人 | ghidra 0x318BE, 0x318D7-0x318E0 fd2_run_recruitment_or_branch_screen；ghidra 0x31F19-0x31F1F, 0x31F7E-0x32002 fd2_render_recruitment_select_screen | 保留 |  |
| 顯示還要選幾人與游標所在隊員的能力值；沒有選中的畫成灰色 | ghidra 0x31ED2-0x31F1F, 0x31FCC-0x31FFD fd2_render_recruitment_select_screen | 修改 | 原本沒有寫，補上 |
| 左右循環，上下不循環 | ghidra 0x31A7C-0x31B08 fd2_run_recruitment_or_branch_screen | 修改 | 原本沒有寫，補上 |
| Enter 或空白鍵切換並右移一格 | ghidra 0x31A3D-0x31A58 fd2_run_recruitment_or_branch_screen；ghidra 0x32090-0x320A8 fd2_wait_input_with_recruitment_repaint | 修改 | 原寫只有 Enter；空白鍵在讀鍵函式中換成 Enter |
| 選滿自動結束 | ghidra 0x31A5D-0x31A74 fd2_run_recruitment_or_branch_screen | 保留 |  |
| Esc 或 Delete 放棄，回傳 0 | ghidra 0x31A33-0x31A38, 0x31CD4-0x31DB4 fd2_run_recruitment_or_branch_screen；ghidra 0x320B6-0x320BB fd2_wait_input_with_recruitment_repaint | 修改 | 原寫「無法用 Esc 略過，兩個呼叫端都重跑」；Esc 會離開，有城鎮時是回到城鎮選單 |
| 重排、檢查必須出場的角色、移動、最後詢問 | ghidra 0x31A74, 0x31BD7-0x31DB4 fd2_run_recruitment_or_branch_screen；ghidra 0x31E03-0x31E72 fd2_require_char_id_in_active_party；data FDTXT.DAT[0]+0x1D82；data FDTXT.DAT[0]+0x1D94 | 保留 |  |
| 各章的角色與四個工具函式 | repo program_info/util.md | 改成連結 | 原寫見 field.md 與各章文件，又把亞齊梅吉寫成「亞奇梅吉」；逐章的表在 util.md |
| 回傳 0 時的去處；隊伍順序不會復原 | ghidra 0x2D17A-0x2D17C fd2_enter_town_facility；ghidra 0x2CCE5-0x2CCE7 fd2_chapter_transition_menu；ghidra 0x32113-0x321C0 fd2_reorder_party_by_selection | 修改 | 補上隊伍順序已經改變 |

## L230-245 12:c1122e021e5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選隊員、看狀態、回到名單；戰場也用同一個畫面 | ghidra 0x2FFB2-0x3000C fd2_run_status_screen_member_menu；ghidra 0x11926, 0x11A17 fd2_game_main_loop | 保留 |  |
| 在教會看完後，神父的位置畫成酒店老闆 | ghidra 0x2FFE9-0x30004 fd2_run_status_screen_member_menu；ghidra 0x3089E fd2_run_town_church_menu；ghidra 0x2D97F-0x2D981 fd2_wait_input_with_town_menu_blink | 修改 | 原寫「重載被覆蓋的頭像」，沒有指出固定載入酒店老闆 |
| 三個面板的位置，頭像以 `form_id` 載入 | ghidra 0x17EFA-0x17FA6 fd2_render_status_screen_static_layout；repo program_info/anim.md | 修改 | 原本沒有寫，補上 |
| 會法術時換成法術清單，不看 MP 與封咒 | ghidra 0x17B04-0x17CE6 fd2_open_char_status_screen；ghidra 0x1C296-0x1C2D3 fd2_build_usable_spell_list | 修改 | 原寫「有可用法術」；程式只看有沒有學會 |
| 等級、經驗值、移動力是綠色 2 位數 | ghidra 0x1809E-0x180ED fd2_render_full_char_stat_panel；data FDOTHER.DAT[5] | 修改 | 原寫白色；數字圖編號 0x2A 是綠色 |
| HP 與 MP 的量條、目前值與上限 | ghidra 0x18002-0x18096 fd2_render_full_char_stat_panel | 保留 |  |
| 能力值平常綠色、強化時黃色，命中與迴避都看速度強化 | ghidra 0x180F5-0x181AD fd2_render_full_char_stat_panel；data FDOTHER.DAT[5] | 修改 | 原寫強化時是紅字；數字圖編號 0x77 是黃色 |
| 速度是 `base_dx`，一定是綠色 | ghidra 0x1814F-0x18164 fd2_render_full_char_stat_panel | 保留 |  |
| 名字、種族、職業、陣營標誌與三種狀態圖示 | ghidra 0x181B5-0x182AB fd2_render_full_char_stat_panel | 修改 | 原把種族寫成「原型」 |

## L249-258 8:164a398d8bbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 格、每格 2 bytes 與旗標的意義 | ghidra 0x1B8CE-0x1B8DE fd2_count_occupied_inventory_slots；ghidra 0x1BBBF-0x1BBCB fd2_add_item_to_inventory；ghidra 0x1C1BB fd2_equip_item_in_slot | 保留 |  |
| 背包永遠緊密，第幾個道具就是第幾格 | ghidra 0x1BBB2-0x1BBCB fd2_add_item_to_inventory；ghidra 0x1B908-0x1B92C fd2_remove_inventory_slot_at；ghidra 0x10F06-0x10F69 fd2_init_runtime_char_for_battle；ghidra 0x1134D-0x11395 fd2_init_runtime_char_from_base_growth | 修改 | 原本只在移除函式的說明中提到；補上初始資料與複製也不會產生空格 |

## L260-277 16:14862cc69ca0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數、加入、移除 | ghidra 0x1B8A6 fd2_count_occupied_inventory_slots；ghidra 0x1BB8C-0x1BBDB fd2_add_item_to_inventory；ghidra 0x1B8E7-0x1B931 fd2_remove_inventory_slot_at | 保留 |  |
| 裝備、職業檢查、裝備畫面 | ghidra 0x1C142-0x1C1C2 fd2_equip_item_in_slot；ghidra 0x1C1E7-0x1C21B fd2_check_job_can_equip_item；ghidra 0x1BFFE fd2_equip_unequip_inventory_menu；repo assets/tables/job_allowed_items.md | 保留 |  |
| 選道具、共用的按鍵處理、尋找道具 | ghidra 0x1B95A-0x1B9D9 fd2_inventory_selection_modal_dispatch；ghidra 0x1BA30-0x1BB88 fd2_inventory_grid_input_step；ghidra 0x1C025 fd2_equip_unequip_inventory_menu；ghidra 0x31876-0x318A3 fd2_find_inventory_slot_with_item | 保留 |  |
| 給第一個有空格的我方單位，全滿時道具消失 | ghidra 0x1C22C-0x1C268 fd2_give_item_to_first_player_char；ghidra 0x22F9F fd2_chapter_02_end；ghidra 0x24224 fd2_chapter_21_end | 修改 | 原本沒有列出這個函式，補上 |
| 一類是武器、一類是防具，以編號 0x80 分界 | ghidra 0x1C18A-0x1C1B0 fd2_equip_item_in_slot | 修改 | 原寫「物理／魔法、一武器加一法術書」；0x80 以上是防具，遊戲沒有法術書這種裝備 |
| 0x7B、0x7C、0x7F 是防具卻算成武器 | ghidra 0x1C18A-0x1C1B0 fd2_equip_item_in_slot；repo assets/tables/item_effect.md | 修改 | 原本沒有寫，補上 |
| 三個函式不重算能力值 | ghidra 0x1BB8C-0x1BBDB fd2_add_item_to_inventory；ghidra 0x1B8E7-0x1B931 fd2_remove_inventory_slot_at；ghidra 0x1C142-0x1C1C2 fd2_equip_item_in_slot | 修改 | 原本沒有寫，補上 |

## L281-294 13:9df0d1cf8235

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 游標、捲動位置與清單總數 | ghidra 0x2E72D-0x2E733 fd2_party_roster_single_select_loop；ghidra 0x2DAF5-0x2DB03 fd2_render_town_menu_panels | 保留 |  |
| 隊員清單的指標指向堆疊上的陣列 | ghidra 0x2F24A-0x2F24C fd2_run_buy_item_menu；ghidra 0x30CAD fd2_revive_member_select_loop；ghidra 0x31267 fd2_promote_member_select_loop | 修改 | 補上指向堆疊上的陣列 |
| 買的清單上次的游標與捲動位置 | ghidra 0x2F1B0-0x2F1F3 fd2_run_buy_item_menu | 保留 |  |
| 圖集離開設施時釋放並清成 0 | ghidra 0x2E686-0x2E694 fd2_run_town_shop_menu；ghidra 0x2FF84-0x2FF92 fd2_run_town_tavern_menu | 保留 | 沒有清成 0 的例外寫在「沒有城鎮的章節」 |
| 動畫步 0–3 循環 | ghidra 0x2CDEA-0x2CDF9 fd2_chapter_transition_menu；ghidra 0x2D920-0x2D92F fd2_wait_input_with_town_menu_blink | 修改 | 原本沒有列出，補上 |
| 城鎮資料的指標與招牌底圖 | ghidra 0x2CD24, 0x2CD8A-0x2CDA5 fd2_chapter_transition_menu | 修改 | 原本沒有列出，補上 |
| 滑動用的三塊緩衝區 | repo program_info/dialog.md | 改成連結 | 與 dialog.md 重複 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設施位置表也是「離開設施時 zoom-out 動畫的座標」單獨一項 | ghidra 0x2D1DB-0x2D227 fd2_enter_town_facility | 刪除 | 進入時的放大也用同一張表；改寫成「以該設施為中心」一句 |
| 不要把 `bCategory` 當成劇情／戰鬥旗標 | ghidra 0x2CBF7 fd2_chapter_transition_menu | 刪除 | 兩張表已分開說明，不需要提醒 |
| 費用的寫法不可誤當成前一個符號的越界索引 | ghidra 0x30EE1 fd2_run_revive_menu_main | 刪除 | 這是重建時的注意事項，改用一句話說明讀到的是同一筆 |
| 從某格起連按 Enter 會勾選連續的上限人數 | ghidra 0x31A54-0x31A58 fd2_run_recruitment_or_branch_screen | 刪除 | 由「切換並往右移一格」就能得知 |
| 戰場道具選單的「施法書 teleport」分支屬 battle.md | ghidra 0x1BDB1 fd2_item_command_menu_dispatch；repo program_info/ui_menu.md | 刪除 | 那是傳送法杖，不是施法書；說明在 ui_menu.md |
| 隊伍狀態總覽由戰場選單使用 | repo program_info/ui_menu.md | 刪除 | 不屬於本文件，ui_menu.md 已有 |
| 對話用的文字頁參數 0x53AD9 | repo program_info/dialog.md | 刪除 | 對話系統的變數，不屬於本文件 |
| 面板各數值的畫面位移 | ghidra 0x180AC, 0x180C9, 0x180E6 fd2_render_full_char_stat_panel | 刪除 | 對理解畫面沒有幫助，需要時看 `fd2_render_full_char_stat_panel` |
