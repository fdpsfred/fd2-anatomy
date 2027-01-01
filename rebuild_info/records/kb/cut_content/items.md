# cut_content/items.md

判斷者：agent
commit：87b9b4433

## L3-5 3:489488e02d5b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類規則與名詞、數值的正本 | repo assets/items.md；repo assets/tables/item_effect.md；repo GLOSSARY.md | 保留 | |
| 本檔收拿不到的道具、沒有內容的編號與欄位、沒有放進地圖的寶物與填錯的掉落物 | repo rebuild_info/records/cut_content/C019.md；repo rebuild_info/records/cut_content/C094.md；repo rebuild_info/records/cut_content/C096.md；repo rebuild_info/records/cut_content/C076.md | 保留 | |

## L9-19 10:98500a22ba83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 途徑只有七種：把道具放進道具欄的函式有 13 個呼叫點，來源是寶物、掉落物、給予與交換、買與給予、電腦取走寶物、第 26 章寶箱、第 2 與 21 章結尾、第 13 章事件 | ghidra 0x19239, 0x1933C, 0x1AB12, 0x1ACCC, 0x1BF33, 0x1BF88, 0x1BF9F, 0x13CF8, 0x2F3FD, 0x2FB89, 0x35610, 0x1C259, 0x34E02；src src/ui_menu/status.c:161-182 fd2_add_item_to_inventory；run 在 Ghidra 查 0x1BB8C 的引用，共 13 處 | 保留 | |
| 此外只有兩個建立單位的函式直接寫道具欄：依角色基本表加入隊伍、依出場紀錄上場 | src src/battle/btl_init.c:318-333 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:214-232 fd2_init_runtime_char_for_battle；run 在 src/ 搜尋全部寫入 item_id 的敘述 | 保留 | |
| 有些角色由出場紀錄放上戰場而且由玩家操作，用出場紀錄的道具 | ghidra 0x10F06-0x10F31 fd2_init_runtime_char_for_battle；run 以 `tools/cut_content/survey.py` 列出會放置、陣營是 2 的出場紀錄，共 17 名角色 | 保留 | |
| 23 個章節在出戰前有城鎮 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table | 保留 | |
| 神秘商店要按隱藏熱鍵 | ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu | 保留 | |
| 寶物要有格子指到，由道具種類的項目給予；第 26 章的五選一寶箱由事件給予 | src src/ui_menu/menufld.c:84-97 fd2_handle_tile_event_interaction；src src/field/chevt2.c:501-537 fd2_chapter_event_handler_3a__ch26_pickup | 保留 | |
| 掉落物取自出場紀錄的掉落欄，只給我方單位，與身上帶的道具無關 | src src/battle/btl_init.c:239-240 fd2_init_runtime_char_for_battle；ghidra 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；repo program_info/battle.md | 保留 | |

## L21-29 9:e04e71d8696d

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 章村民全部生還時得到力量藥水 | ghidra 0x22F9F fd2_chapter_02_end；src src/field/chend1.c:70-82 fd2_chapter_02_end | 保留 | |
| 第 13 章索爾走到事件格而且道具欄有空位時得到勇者徽章 | ghidra 0x34E02 fd2_chapter_event_handler_08__ch13_hero_badge_pickup；src src/field/chevt1.c:480-487 | 保留 | |
| 第 15 章打倒帶事件 0x27 的獸人得到光之眼 | ghidra 0x34F96 fd2_chapter_event_handler_27__ch15_light_eye_drop；data FDFIELD.DAT+0x165BD-0x165D6；src src/field/chevt1.c:1719-1723 fd2_chapter_event_handler_27__ch15_light_eye_drop | 保留 | |
| 第 17 章打倒水魔神得到冰之眼 | ghidra 0x35039 fd2_chapter_event_handler_29__ch17_ice_eye_drop；data FDFIELD.DAT+0x1AC83-0x1AC9C | 保留 | |
| 第 21 章結尾以六件道具換取天空之鑰 | ghidra 0x24224 fd2_chapter_21_end；src src/field/chend2.c:279-296 fd2_chapter_21_end | 保留 | |
| 第 22 章打倒風魔神得到傳送法杖 | ghidra 0x352BC fd2_chapter_event_handler_33__ch22_teleport_staff_drop；data FDFIELD.DAT+0x255C0-0x255D9 | 保留 | |
| 第 25 章索爾在 (10,1) 完成行動、火龍已倒下時得到炎龍劍 | ghidra 0x35442-0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop；data FDFIELD.DAT[73]+0x33-0x34；src src/field/chevt2.c:383-399 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 原寫走到事件格；觸發方式是在格子上完成行動，而且還要火龍已倒下 |

## L31-36 5:5d263e3bca93

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 給予與交換的對象只限我方單位，商店的給予只在隊員之間 | src src/ui_menu/status.c:745-795 fd2_item_command_menu_dispatch；src src/ui_menu/shop.c:816-818 fd2_run_give_item_menu | 保留 | |
| 友軍加入時道具依角色基本表設定 | ghidra 0x112A5-0x11451 fd2_init_runtime_char_from_base_growth；src src/battle/btl_init.c:318-333 fd2_init_runtime_char_from_base_growth | 保留 | |
| 第 11、13、16、19 章有會取走寶箱的敵人 | run 用 python 列出會放置、行動方式是 5 的敵方出場紀錄，只在這四章 | 保留 | |
| 他取走的道具會成為自己的掉落物 | ghidra 0x13CBF-0x13CF8 fd2_enemy_turn_action_dispatcher；src src/battle/btl_ai.c:740-749 fd2_enemy_turn_action_dispatcher | 保留 | |
| 轉職只會移除道具 | src src/ui_menu/promote.c:550-554；ghidra 0x19239, 0x1933C, 0x1AB12, 0x1ACCC, 0x1BF33, 0x1BF88, 0x1BF9F, 0x13CF8, 0x2F3FD, 0x2FB89, 0x35610, 0x1C259, 0x34E02 | 保留 | |

## L38-40 3:3402042779d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 215 個編號中拿得到 165 個、拿不到 50 個（29＋4＋17） | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，再與會放置的單位帶著的道具比對 | 保留 | |
| 有名稱的 33 件列在 assets/items.md | repo assets/items.md | 保留 | |
| 只有敵人或友軍帶著的道具在戰場上使用，不算刪減內容 | repo GLOSSARY.md；repo rebuild_info/records/cut_content/C019.md | 保留 | |

## L46-46 1:487067de4186

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可裝備種類表的位址 | ghidra 0x6188A data_fd2_battle_job_allowed_items_table | 保留 | |

## L48-58 9:1331c1839bfb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五件武器只有敵人帶 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具；run 以 `tools/cut_content/survey.py` 列出帶著它們的出場紀錄，陣營都是 0 | 保留 | |
| 七個職業的資格 | ghidra 0x618C2, 0x618C9, 0x618D7, 0x618DE, 0x618F3, 0x61901, 0x6192B data_fd2_battle_job_allowed_items_table；src src/table/btltab3.c:422-452 data_fd2_battle_job_allowed_items_table | 保留 | |
| 五件各自獨占一個類型，編號是 0x4C～0x50 | ghidra 0x60981, 0x60998, 0x609AF, 0x609C6, 0x609DD data_fd2_battle_item_effect_table；run 用 python 將整張道具表依類型分組 | 保留 | |
| 英雄索爾能裝備光束劍並攻擊 | run 見 `rebuild_info/records/cut_content/C019.md` 的「實跑」 | 保留 | |

## L59-59 1:4df531617d85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七種途徑都沒有這五件 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具 | 保留 | |
| 資格只在我方換裝與買東西時檢查 | ghidra 0x1C060 fd2_equip_unequip_inventory_menu；ghidra 0x2F120 fd2_run_buy_item_menu；src src/ui_menu/status.c:93-112 fd2_check_job_can_equip_item | 保留 | |
| 敵人出場時直接裝備 | ghidra 0x10F06-0x10F31 fd2_init_runtime_char_for_battle | 保留 | |

## L60-60 1:9d26bb800f29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 曾打算讓我方使用（推論） | infer 資格只對我方有作用，但沒有直接證據 | 保留 | |
| 帶光束武器的敵人除了空魔神都是機兵，機兵不能裝備光束武器 | ghidra 0x61939 data_fd2_battle_job_allowed_items_table；run 用 python 對照出場紀錄與敵方能力表的職業 | 保留 | |
| 五件的價格都是 0 | ghidra 0x60981-0x609F3 data_fd2_battle_item_effect_table | 保留 | |

## L61-61 1:2ea094a76ce3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱在第 0x101～0x105 頁 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L65-65 1:3bba79e43ba8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具表的位址與編號 | ghidra 0x602AD data_fd2_battle_item_effect_table | 保留 | |

## L67-74 7:f4c47793a7f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四件只有敵人帶著 | run 以 `tools/cut_content/survey.py` 列出帶著它們的出場紀錄，陣營都是 0 | 保留 | |
| 四件的價格 | ghidra 0x603EB, 0x60419, 0x60BEA, 0x613D2 data_fd2_battle_item_effect_table | 保留 | |
| 同類道具的價格 | src src/table/btltab3.c:90-306 data_fd2_battle_item_effect_table；run 用 python 讀出整張道具表的價格欄 | 保留 | |

## L76-76 1:e5c38242a13f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 價格只有商店讀取 | ghidra 0x2DEB7 fd2_render_shop_item_grid；ghidra 0x2F22A fd2_run_buy_item_menu；ghidra 0x2F7BE fd2_run_sell_item_menu | 保留 | |
| 玩家拿不到這四件 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具 | 保留 | |

## L77-77 1:b09b22257d7e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 曾打算讓玩家買到（推論） | infer 價格落在同類道具之間，而價格對敵人沒有作用，沒有直接證據 | 保留 | |

## L78-78 1:724d6cb8ce43

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四件的名稱頁 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L82-82 1:3cfaec7fc181

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具表的位址與編號 | ghidra 0x602AD data_fd2_battle_item_effect_table | 保留 | |

## L84-89 5:ece1d7402465

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有任何單位帶著這四件 | run 用 python 搜尋 33 張地圖的 1899 筆出場紀錄，0 筆 | 保留 | |
| 四件的類型與數值，小刀的攻擊力低於短劍 | ghidra 0x602AD, 0x603C1, 0x60A0B, 0x61152, 0x6134C data_fd2_battle_item_effect_table | 保留 | |
| 防禦力 300 是最高，同值的另外兩件（巨岩鎧、虛無護甲）只有敵人穿 | run 用 python 將整張道具表依防禦力排序，並列出穿著它們的出場紀錄 | 保留 | |
| 能穿鎧甲的四個職業 | ghidra 0x61898, 0x618D0, 0x618D7, 0x61908 data_fd2_battle_job_allowed_items_table | 保留 | |
| 觸手與勒皮各自獨占一個類型，沒有職業能裝備 | run 用 python 將道具表依類型分組，並逐列搜尋可裝備種類表 | 保留 | |
| 小刀與龍神鎧甲能由我方裝備 | run 見 `rebuild_info/records/cut_content/C048.md` 的「實跑」 | 保留 | |

## L90-90 1:6889cba733d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七種途徑與出場單位都沒有這四件 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具；run 用 python 搜尋 33 張地圖的出場紀錄，0 筆 | 保留 | |

## L91-91 1:be906864301f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原本的用途（推論） | infer 依價格、類型與同類道具比較，沒有直接證據 | 保留 | |
| 小刀價格 30，龍神鎧甲 0；龍鱗甲 0，只能從寶物取得 | src src/table/btltab3.c:90-306 data_fd2_battle_item_effect_table；run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具 | 保留 | |
| 現有的敵方單位都已經配好別的武器與防具 | run 以 `tools/cut_content/story.py` 的 `placed_spawns` 列出每種敵方單位的前兩件道具 | 保留 | |
| 字型沒有「鞣」 | repo assets/text/glyph_table.md | 保留 | |

## L92-92 1:d05baed5b588

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四件的名稱頁 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L96-96 1:0b1768e43f4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址 | ghidra 0x190AC fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:44 fd2_handle_tile_event_interaction | 保留 | |

## L98-98 1:99a733fca3c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 金額是 0 時依寶箱或寶藏顯示兩句話，並標記為已取走 | ghidra 0x19429-0x19475, 0x194EE-0x194F7 fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:151-179 fd2_handle_tile_event_interaction | 保留 | |
| 改成 0 元後兩句話都正常顯示 | run 見 `rebuild_info/records/cut_content/C049.md` 的「實跑」 | 保留 | |

## L99-99 1:38b4b841e854

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有格子指到的寶物沒有 0 元的，最少 2500 元 | run 用 python 比對 33 張地圖的格子、圖磚屬性與寶物表 | 保留 | |
| 執行中只有交換會改寫寶物，而且只寫道具編號 | ghidra 0x19344-0x19357 fd2_handle_tile_event_interaction | 保留 | |

## L100-100 1:1f7bcb17beaf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 曾打算放空的寶箱與寶藏（推論） | infer 訊息與判斷都是專為 0 元做的，沒有直接證據 | 保留 | |
| 寶物表有 0 元的項目，沒有對應的格子 | data FDFIELD.DAT+0xB1A-0xB1C；data FDFIELD.DAT+0x1871-0x1873；data FDFIELD.DAT+0x39E5D-0x39E5F | 保留 | |

## L101-101 1:8074f1a542ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩頁文字的編號 | src src/include/dialog.h:36,40；data FDTXT.DAT[0] | 保留 | |

## L105-105 1:6354d6eeb156

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三張地圖的寶物表位置 | data FDFIELD.DAT[1]+0x77-0x82；data FDFIELD.DAT[4]+0x77-0x82；data FDFIELD.DAT[94]+0x77-0x82 | 保留 | |

## L107-107 1:37c3f40a855b

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三張地圖最後四項相同，依序是事件 0、光之杖、光之斧、0 元 | data FDFIELD.DAT+0xB11-0xB1C；data FDFIELD.DAT+0x1868-0x1873；data FDFIELD.DAT+0x39E54-0x39E5F；src src/include/common.h:159,180 | 保留 | |
| 事件 0 是哈諾登場 | src src/field/chevt1.c:172-177 fd2_chapter_event_handler_00__ch1_hanno_recruit | 保留 | |

## L108-108 1:2d81e3b4ce82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章的格子用到第 0～2 項，第 2 章第 0～3 項，序章第二個場景沒有寶物格 | run 以 `tools/cut_content/story.py` 的 `walkable_pickups` 與 FDSHAP.DAT 的圖磚屬性列出 | 保留 | |
| 寶物編號來自地圖格子 | ghidra 0x12E6D-0x12E79 fd2_read_tile_attribute_at_pos | 保留 | |
| 序章第二個場景只演過場 | ghidra 0x3252E-0x32538, 0x327EB, 0x3281D fd2_chapter_01_init | 保留 | |
| 敵人也要找到對應的格子 | ghidra 0x13C53-0x13C63 fd2_enemy_turn_action_dispatcher；ghidra 0x15E42-0x15E55 fd2_find_tile_with_attribute_match | 保留 | |
| 光之杖最早在第 26 章、光之斧最早在第 21 章拿得到 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具 | 保留 | |

## L109-109 1:804658cb2dd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 試寶物功能的設定（推論） | infer 種類齊全、位在表尾、與使用中的項目不相連，武器遠超過開頭兩章，沒有直接證據 | 保留 | |
| 前面隔著空項 | data FDFIELD.DAT+0xAF6-0xB10；data FDFIELD.DAT+0x1850-0x1867 | 保留 | |
| 序章第二個場景與第 1 章的寶物表相同 | data FDFIELD.DAT[1]+0x53-0x82；data FDFIELD.DAT[94]+0x53-0x82 | 保留 | |

## L113-113 1:8edc1bd3177f

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 殘留內容，用到它的是購買程式 | src src/ui_menu/shop.c:265-296 fd2_run_buy_item_menu；repo rebuild_info/records/cut_content/C105.md | 修改 | 新增條目 |

## L115-115 1:16a9a2fc387a

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有人能裝備時的訊息，武器店用第 0x1F9 頁，另外兩種商店用第 0x1B5 頁 | src src/ui_menu/shop.c:265-296 fd2_run_buy_item_menu；data FDTXT.DAT[0]；repo rebuild_info/records/cut_content/C105.md | 修改 | 新增 |
| 改掉悠妮的職業，神秘商店就會說出這句話 | run 以改過職業的存檔在未修改的原版上購買釘頭鎚，過程在 C105 紀錄；repo rebuild_info/records/cut_content/C105.md | 修改 | 新增 |

## L116-116 1:ca918065874c

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具店只賣消耗品，神秘商店的 13 件裝備都一定有人能用 | repo rebuild_info/records/shown_text/entry_00.tsv；repo assets/tables/chapter_town_metadata.md；repo rebuild_info/records/cut_content/C105.md | 修改 | 新增；逐件的角色與職業在 C105 紀錄 |

## L117-118 2:da8efe8966fa

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 跟著武器店的訊息一起準備（推論） | infer 三種商店的訊息各有一組頁碼，只有這一頁的條件在遊戲資料下不會成立，沒有直接證據 | 修改 | 新增 |
| 文字在第 0x1B5 頁 | data FDTXT.DAT[0] | 修改 | 新增 |

## L122-122 1:6a8888cdaa80

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩章的出場紀錄位置 | data FDFIELD.DAT[46]；data FDFIELD.DAT[49] | 保留 | |

## L124-124 1:ce22991baacf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 16 章蜜蒂與八名士兵、第 17 章八名士兵帶著解毒劑，全部出場紀錄只有這 17 名 | data FDFIELD.DAT+0x188BC-0x189A5；data FDFIELD.DAT+0x1B045-0x1B114；run 用 python 搜尋全部出場紀錄 | 保留 | |

## L125-125 1:cf96daf0c774

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 電腦只替恢復 HP 與造成傷害的道具評分，0 分不會使用 | ghidra 0x15891, 0x158A3-0x158AF, 0x15929-0x15936 fd2_score_item_candidate；ghidra 0x157F8-0x15823 fd2_ai_score_item_use；src src/battle/btl_aisc.c:171-206 fd2_score_item_candidate | 保留 | |
| 不是掉落物 | run 用 python 列出這 17 筆的掉落欄，沒有解毒劑 | 保留 | |
| 不能向友軍拿道具 | src src/ui_menu/status.c:745-755 fd2_item_command_menu_dispatch | 保留 | |
| 蜜蒂加入時道具重新設定，沒有解毒劑 | ghidra 0x23B48 fd2_chapter_16_end；src src/table/btltab3.c:641-675 data_fd2_battle_character_base_table | 保留 | |
| 狀態畫面看得到 | ghidra 0x11912-0x11926；src src/ui_menu/menu.c:273-283 | 保留 | |

## L126-126 1:9a3dfc2597d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 配解毒劑的用意（推論） | infer 第 16 章同時有會下毒的敵人與帶解毒劑的友軍，沒有直接證據 | 保留 | |
| 第 16 章有會下毒的敵人，第 17 章沒有 | run 用 python 比對兩章敵人的武器特效與法術 | 保留 | |
| 電腦施放解毒術時，中毒的對象有分數 | ghidra 0x15CC6-0x15CF7 fd2_score_spell_candidate；src src/battle/btl_aisc.c:105-111 fd2_score_spell_candidate | 保留 | |

## L127-127 1:6e9c1cdd2635

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱在第 0x179 頁 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L133-133 1:3f941086dbbc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩筆的位置 | ghidra 0x60DE8, 0x60DFF data_fd2_battle_item_effect_table | 保留 | |

## L135-135 1:801ebd945036

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數值照抄短劍，只有 0x7E 的價格是 70 | ghidra 0x602AD-0x602C3, 0x60DE8-0x60DFE, 0x60DFF-0x60E15 data_fd2_battle_item_effect_table | 保留 | |
| 名稱是「11」「22」 | data FDTXT.DAT+0xDD6-0xDDD；repo assets/proper_nouns.md | 保留 | |

## L136-136 1:e4db7ee68e6b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有單位帶著，七種途徑也都沒有 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具；run 用 python 搜尋全部出場紀錄，0 筆 | 保留 | |

## L137-137 1:f2b6fce37d94

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 暫填的代號（推論） | infer 名稱是兩個連續的重複數字，數值沒有自己的內容，沒有直接證據 | 保留 | |

## L138-138 1:0893757a6137

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱頁的編號 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L142-142 1:8b5e1388f8d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十五筆的位置 | ghidra 0x60C61-0x60DB9 data_fd2_battle_item_effect_table | 保留 | |

## L144-144 1:88ab2871d612

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連續十五號沒有名稱，前後是冰燄、黑暗波與巨岩鎧、魔神甲 | data FDTXT.DAT+0xDA8-0xDC5；repo assets/proper_nouns.md | 保留 | |

## L145-145 1:42911a8cbdd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱頁是空的，數值與短劍完全相同 | data FDTXT.DAT+0xDA8-0xDC5；ghidra 0x602AD-0x602C3, 0x60C61-0x60DB9 data_fd2_battle_item_effect_table | 保留 | |
| 沒有單位帶著，七種途徑也都沒有 | run 以 `tools/cut_content/survey.py` 的 `item_ways` 列出全部初始裝備、出場紀錄、店單、有格子指到的寶物、掉落物與程式給予的道具，沒有這些道具；run 用 python 搜尋全部出場紀錄，0 筆 | 保留 | |

## L146-146 1:b16c51324359

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 後面還有使用中的道具，不是結尾多留的空間 | ghidra 0x60DBA-0x60DE7 data_fd2_battle_item_effect_table | 保留 | |
| 短劍的數值是預設內容（推論） | infer 十五號與 0x7D 的內容完全相同，沒有直接證據 | 保留 | |

## L150-150 1:0b364d8e2eb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄位與函式的位置 | src src/include/table.h:37；ghidra 0x29F72 fd2_calculate_combat_hit_outcome；src src/battle/battle.c:493 fd2_calculate_combat_hit_outcome | 保留 | |

## L152-154 3:69b86fedc125

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 特效編號的意義 | repo assets/tables/item_effect.md；ghidra 0x2A0F0-0x2A147 fd2_calculate_combat_hit_outcome | 保留 | |
| 結果的六個欄位 | src src/include/battle.h:272-279 combat_hit_outcome | 保留 | |

## L155-155 1:e66b729a119e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有道具的特效編號是 1 | run 用 python 統計整張道具表的 +9，只有 0、2、3、4 | 保留 | |
| 程式只認得 2、3、4 | ghidra 0x2A0F0-0x2A147 fd2_calculate_combat_hit_outcome；ghidra 0x1EE17-0x1EE2C fd2_execute_attack_damage_calculation；ghidra 0x1E8B1-0x1E8B6 fd2_animate_combat_hit_with_hp_drain | 保留 | |
| 空欄只會清成 0，沒有程式讀它 | ghidra 0x29FA3 fd2_calculate_combat_hit_outcome；ghidra 0x29504 fd2_execute_combat_hit_cinematic | 保留 | |

## L156-156 1:78f1bf6b01ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 替另一種攻擊效果留的（推論） | infer 前後都是攻擊效果的欄位，沒有文件可以對照 | 保留 | |

## L160-160 1:9c8b087c4f69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 盜賊那一列的位置 | ghidra 0x618BB-0x618C1 data_fd2_battle_job_allowed_items_table | 保留 | |

## L162-162 1:d5f441f5f6cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有盜賊的列含類型 0x02 | ghidra 0x618BB data_fd2_battle_job_allowed_items_table；run 用 python 逐列搜尋 | 保留 | |
| 命中動畫與刀劍相同 | ghidra 0x61959, 0x6195D data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 | 保留 | |

## L163-163 1:05e30b58267b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有道具是類型 0x02，0x01～0x22 的其他類型都有 | run 用 python 統計整張道具表的類型 | 保留 | |
| 盜賊匕首是刀劍 | ghidra 0x60406 data_fd2_battle_item_effect_table | 保留 | |

## L164-164 1:f51e860e9fc9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原本要給盜賊專用的武器（推論） | infer 有獨立的類型與動畫格，沒有直接證據 | 保留 | |
| 我方沒有盜賊 | repo rebuild_info/records/cut_content/C068.md；ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x615FE data_fd2_battle_class_promotion_data_table | 保留 | |

## L168-168 1:428febd0a711

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表的位址與欄位 | ghidra 0x6188A data_fd2_battle_job_allowed_items_table | 保留 | |

## L170-170 1:6ceab0011910

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 29 列的最後 1 byte 都是 1，不能裝備的職業也是 | src src/table/btltab3.c:422-452 data_fd2_battle_job_allowed_items_table；ghidra 0x6188A-0x61890, 0x61940-0x6194D data_fd2_battle_job_allowed_items_table | 保留 | |

## L171-171 1:912d0927882f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查只比對前 6 個 byte，沒有別的讀取 | ghidra 0x1C201-0x1C21F fd2_check_job_can_equip_item；ghidra 0x4E54B fd2_get_job_allowed_items_table_entry | 保留 | |

## L172-172 1:e57beefa32d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄位的意義（推論） | infer 由類型 1 是刀劍、各列實際填了 0～6 種推得，沒有讀它的程式 | 保留 | |

## L176-176 1:94bfe2244df9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表的位址與欄位 | ghidra 0x602AD data_fd2_battle_item_effect_table | 保留 | |

## L178-178 1:448a20d53a23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每筆 23 byte，215 筆的最後 1 byte 都是 0 | ghidra 0x4E572-0x4E57F fd2_get_item_effect_entry；src src/table/btltab3.c:90-306 data_fd2_battle_item_effect_table；run 用 python 逐筆讀出 | 保留 | |

## L179-179 1:da478b258cb6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 23 個讀取的地方都不讀最後的 byte | repo rebuild_info/records/cut_content/C094.md；ghidra 0x4E579 fd2_get_item_effect_entry；run 在 src/ 搜尋 unknown_16 的讀取，0 筆 | 保留 | |

## L180-180 1:bea1cc2e87db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 留了位置沒有用上的設定（推論） | infer 沒有讀它的程式，也沒有不是 0 的值 | 保留 | |

## L186-186 1:613a87a1e504

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄的位置 | data FDFIELD.DAT[43]；data FDFIELD.DAT+0x16333-0x1634C | 保留 | |

## L188-188 1:486766c23caa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| LV19 的獸人，開場在 (37,15) | data FDFIELD.DAT+0x16333-0x1634C；data FDFIELD.DAT[44]；src src/rsrc/rsrc.c:452 | 保留 | |
| 藍寶石原價 20000，賣出 15000 | ghidra 0x614EA data_fd2_battle_item_effect_table；src src/ui_menu/shop.c:587 fd2_run_sell_item_menu | 保留 | |

## L189-189 1:5d5af46a60df

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掉落資料寫著藍寶石的道具編號 | data FDFIELD.DAT[43]+0x3F3-0x3F5 | 保留 | |
| 遊戲看不懂這筆資料，不給道具也沒有訊息 | ghidra 0x1AC70-0x1AC75, 0x1AB90-0x1AB93, 0x1AC05-0x1AC08, 0x1AC26-0x1AC29 fd2_process_battle_drop_entries；src src/battle/btl_turn.c:914-1012 fd2_process_battle_drop_entries | 保留 | |
| 資料填錯，成因見 known_bugs.md | repo program_info/known_bugs.md | 改成連結 | 原把填錯寫成事實，又在這裡重複成因（種類與參數兩格、0xCB、只認得 0～3）；填錯改標推論，成因的正本是第 50 項 |

## L190-190 1:d000b5e5b25b

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 他原本要掉一顆藍寶石（推論） | infer 0xCB 是有效的道具編號，而且別章的敵人就是這樣掉落藍寶石 | 修改 | 原重複「種類 0、參數 0xCB」的填法，已寫在 known_bugs.md 第 50 項 |
| 第 13、16、17 章共四名敵人的藍寶石填寫正確 | data FDFIELD.DAT+0x10DB5-0x10DCE；data FDFIELD.DAT+0x184E0-0x184F9；data FDFIELD.DAT+0x1869A-0x186B3；data FDFIELD.DAT+0x1AFDD-0x1AFF6 | 保留 | |

## L191-191 1:71033669ab15

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱在第 0x180 頁 | data FDTXT.DAT[0]；src src/include/dialog.h:18 | 保留 | |

## L195-195 1:e290b26a9cb4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄的位置 | data FDFIELD.DAT[73]+0x2A5-0x2BE | 保留 | |

## L197-197 1:4fb7da4665dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場有六名友軍龍人，其中一名的掉落物是 15000 元 | data FDFIELD.DAT+0x2BAE5-0x2BAFE；run 用 python 列出這一章的出場紀錄 | 保留 | |
| 另外 13 筆的其他欄位相同，沒有掉落物 | data FDFIELD.DAT+0x2BA97-0x2BB32；data FDFIELD.DAT+0x2BD6F-0x2BE3E | 保留 | |

## L198-198 1:2bddfc973335

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這筆錢等他倒下才掉出來 | data FDFIELD.DAT+0x2BAE5-0x2BAFE；src src/battle/btl_turn.c:535-543 fd2_collect_pending_death_drops | 保留 | |
| 玩家不能攻擊友軍 | ghidra 0x18F4D-0x18F76 fd2_player_inline_action_menu_dispatch；ghidra 0x1D30D-0x1D35C, 0x1D378-0x1D38E fd2_spell_selection_menu_main；ghidra 0x1BD76-0x1BD93 fd2_item_command_menu_dispatch；repo rebuild_info/records/cut_content/C079.md | 保留 | |
| 被敵人打倒時接收者不是我方 | ghidra 0x15608-0x1560E, 0x1564C-0x15652 fd2_execute_ai_physical_attack；ghidra 0x15433 fd2_execute_ai_offensive_spell；ghidra 0x152F0 fd2_execute_ai_item_use | 保留 | |
| 中毒而死不收集掉落物 | ghidra 0x1A941 fd2_tick_status_effects_and_show_messages | 保留 | |
| 成因見 known_bugs.md | repo program_info/known_bugs.md | 改成連結 | 原在這裡重複成因（金錢只交給打倒他的我方單位、各種目標的限制）；正本是第 51 項 |

## L199-199 1:af031786d5d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 填錯了對象（推論） | infer 友軍的掉落金錢沒有任何作用，但檔案無法證明原意 | 保留 | |
| 敵方龍人戰士有一名帶著 10000 元 | data FDFIELD.DAT+0x2BA7D-0x2BA96 | 保留 | |

## L205-205 1:3b1d932355e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類 | repo GLOSSARY.md | 保留 | |

## L207-207 1:a64ca025642d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 23 個章節有城鎮，每一家都進得去、貨都買得到 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；ghidra 0x6238D data_fd2_chapter_town_metadata_table；run 用 python 逐章讀出熱鍵、游標與清單 | 保留 | |

## L208-208 1:48005369bb25

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 熱鍵與游標位置都有效 | src src/table/chtab3.c:52-79 data_fd2_chapter_town_metadata_table；run 用 python 檢查 23 章的掃描碼都在 0x54～0x71，游標都在 0～4 | 保留 | |
| 方向鍵在五個設施之間循環 | ghidra 0x2CE7A-0x2CED2 fd2_chapter_transition_menu | 保留 | |
| 熱鍵不會先被其他按鍵攔走：先比對的掃描碼都不在 0x54～0x71 | ghidra 0x2CE2D-0x2CEF7 fd2_chapter_transition_menu | 保留 | |

## L209-209 1:bf0df5d1ebbb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 清單有 2～6 件，每件都有名稱與價格 | run 用 python 讀出 23 章的清單與道具表的價格；ghidra 0x2D392-0x2D3FE fd2_load_chapter_shop_item_ids | 保留 | |
| 買裝備要有人能裝備 | ghidra 0x2F10A-0x2F12D fd2_run_buy_item_menu；src src/ui_menu/shop.c:334-346 fd2_run_buy_item_menu | 保留 | |
| 一定會加入的隊員中有人能裝備，轉職後也一樣：刀劍與皮甲有索爾，槍矛有亞雷斯，棍杖有悠妮，弓有希莉亞，爪有塞可邦勒，斧有哈瓦特 | repo assets/characters.md；src src/table/btltab3.c:422-452 data_fd2_battle_job_allowed_items_table；ghidra 0x615FE data_fd2_battle_class_promotion_data_table；ghidra 0x61DA1 data_fd2_battle_character_base_table | 保留 | |

## L210-210 1:c063c99969ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 23～25 章的資料全部是 0，也沒有城鎮 | src src/table/chtab3.c:52-79 data_fd2_chapter_town_metadata_table；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table | 保留 | |

## L214-214 1:3b1d932355e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類 | repo GLOSSARY.md | 保留 | |

## L216-216 1:93d4320b779b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用到的編號是 0x05～0x18，共 20 種 | run 用 python 統計整張道具表的 +13 | 保留 | |
| 每一種都有處理的程式 | ghidra 0x20CC3-0x2103E fd2_apply_use_effect_dispatch；src src/spell/spelleff.c:59-182 fd2_apply_use_effect_dispatch | 保留 | |

## L217-217 1:90906fcc0f44

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x01～0x04 沒有處理，也沒有道具使用 | ghidra 0x20CC3-0x2102D fd2_apply_use_effect_dispatch；run 同上一列 | 保留 | |
| 光束炮、修理套件與雷神鞭只有敵人帶著 | run 以 `tools/cut_content/survey.py` 列出取得途徑與帶著它們的出場紀錄 | 保留 | |

## L218-218 1:b342a5298e96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 182 件的編號是 0 | run 用 python 統計整張道具表的 +13 | 保留 | |
