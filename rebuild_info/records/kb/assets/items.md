# assets/items.md

判斷者：agent
commit：44294ceb7

## L3-4 2:9133266b798c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號 0x00..0xD6，共 215 項，數值取自道具表 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 保留 | |
| 欄位、類型代碼、附加屬性與使用效果的算法見 `item_effect.md` | repo assets/tables/item_effect.md | 改成連結 | 原寫表的位址與每筆 23 bytes；那些的正本在 `item_effect.md` |
| 名稱在 FDTXT.DAT 第 0 筆第「編號 + 0xB5」頁 | ghidra 0x1857B-0x18587 fd2_render_inventory_item_grid；data FDTXT.DAT[0] | 修改 | 新增名稱的出處 |

## L6-11 5:027b85d3fab4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類型是道具表的 `type`，職業能裝備的類型見 `job_allowed_items.md` | ghidra 0x1C1F0-0x1C213 fd2_check_job_can_equip_item；repo assets/tables/job_allowed_items.md | 改成連結 | 原本在備註寫「劍士系、忍者」「英雄、龍騎士、弓兵系」等，漏了部分職業，改連到完整的表 |
| 寫成法術名稱的使用效果與那個法術相同 | ghidra 0x20E51-0x20ECB, 0x20F5F-0x2103E fd2_apply_use_effect_dispatch | 保留 | 各效果呼叫的就是該法術的函式，或以法術編號查威力 |
| 距離從使用者起算，範圍以選定的格為中心，0 只有那一格 | ghidra 0x1BD2D-0x1BD43, 0x1BD7D-0x1BD93 fd2_item_command_menu_dispatch | 修改 | 原文用「距 3 範 1」而沒有說明意思 |
| 使用道具得不到經驗值，擊倒敵人也一樣 | ghidra 0x21046 fd2_apply_use_effect_dispatch；src src/ui_menu/menu.c:641-649 fd2_player_inline_action_menu_dispatch | 修改 | 原文只說裝備上帶的法術；所有道具用完都會把待領的經驗值清成 0 |
| 除了傳送法杖扣 20 MP，使用道具不消耗 MP | ghidra 0x20CC3-0x2103E fd2_apply_use_effect_dispatch；ghidra 0x221A5-0x221AB fd2_cast_spell_17_teleport；ghidra 0x61A9E-0x61AA4 data_fd2_battle_spell_effect_table | 修改 | 原寫「不會損耗法力」；傳送法杖是例外 |
| 買價與賣價（買價 × 3 / 4，捨去小數） | ghidra 0x2F22A-0x2F22E fd2_run_buy_item_menu；ghidra 0x2F7BE-0x2F7D6 fd2_run_sell_item_menu | 修改 | 新增；原文只有四種寶石的賣價 |
| 不在商店出售的道具，買價欄只用來算賣價 | ghidra 0x2F22A fd2_run_buy_item_menu；ghidra 0x2F7BE fd2_run_sell_item_menu；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 修改 | 新增；例如炎龍劍的買價是 2 |

## L15-20 5:ea9d63ab2619

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 武器與防具各最多裝備一件，只看編號是否小於 0x80；裝上新的會卸下同類的舊裝備 | ghidra 0x1C178-0x1C1BB fd2_equip_item_in_slot | 修改 | 新增 |
| 尋找目前裝備的武器用同一個分法 | ghidra 0x1B875-0x1B899 fd2_find_equipped_item_by_kind | 修改 | 新增；8 個呼叫者都只找武器 |
| 巨岩鎧、魔神甲、魔岩鎧的類型是防具（0x15、0x18、0x15），會被當成武器 | ghidra 0x60DBA, 0x60DD1, 0x60E16 data_fd2_battle_item_effect_table；ghidra 0x1B87E-0x1B888 fd2_find_equipped_item_by_kind | 修改 | 新增 |
| 只有地魔神與風魔神帶著它們，真正的武器在前一格 | data FDFIELD.DAT[28]；data FDFIELD.DAT[64]；data FDFIELD.DAT[88]；ghidra 0x1B863-0x1B89B fd2_find_equipped_item_by_kind | 修改 | 新增；掃過 33 份戰場設定的全部出場紀錄，道具欄是 `50 7F`、`53 7B`、`55 7C`，從第 0 格開始找，先遇到武器 |

## L24-41 17:4970c769a0c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各類型商店中最強與拿得到的最強 | compare 最強裝備 | 修改 | 原表把衝擊手臂、特殊裝甲列為商店貨，其實沒有商店賣機兵的裝備；龍神鎧甲漏寫 EV 20，而且拿不到，移到「玩家拿不到的道具」；補上布衣類；「武神鬥服」改成名稱表的「武神護甲」 |
| 各類型的種類名稱 | repo assets/tables/item_effect.md；src src/include/table.h:76-94 | 保留 | |
| 「拿得到」的來源與排序方式 | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；data FDFIELD.DAT+0x0-0x3B5E0；data FDSHAP.DAT+0x0-0x3649A1；ghidra 0x1BB8C fd2_add_item_to_inventory | 修改 | 新增；排除的道具與「玩家拿不到的道具」一節同一份清單 |

## L43-45 3:a93ad275901d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰神戟、魔神斧、風神弓、光之杖、魔龍爪在第 26 章的五個寶箱，只能開一個 | ghidra 0x35606-0x35633 fd2_chapter_event_handler_3a__ch26_pickup；ghidra 0x5274E-0x52752；data FDFIELD.DAT[76]+0x53-0x61 | 修改 | 新增；開一個就把五個寶箱都記成已開 |
| 炎龍劍來自第 25 章的事件 | ghidra 0x353EB-0x35470 fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop | 修改 | 新增 |
| 機兵的裝備不在任何商店出售 | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x61939-0x6193F data_fd2_battle_job_allowed_items_table | 修改 | 原表把衝擊手臂、特殊裝甲列在「商店貨」；商店清單中沒有類型 0x08 與 0x1B |

## L49-50 2:40333769fdb9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 距離是最小與最大攻擊距離 | ghidra 0x18E00-0x18E25 fd2_player_inline_action_menu_dispatch | 修改 | 原以「2 格攻距」「射程 +1」等備註表示，改成直接列數值 |
| 光束炮的距離是 0，選不到攻擊目標，只能以使用效果攻擊 | ghidra 0x609C6-0x609DC data_fd2_battle_item_effect_table；ghidra 0x142B2-0x142BE fd2_ai_score_physical_attack；ghidra 0x1489A-0x148C2 fd2_compute_aoe_targets | 修改 | 新增；距離 0 只涵蓋自己所在的格 |
| 傳送法杖只有希爾法能使用 | ghidra 0x1BDAD-0x1BDDE fd2_item_command_menu_dispatch；repo assets/tables/item_effect.md | 改成連結 | 原寫「希爾法專用」；完整條件連到正本 |

## L52-154 102:fe86652204cf

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 武器的全部數值 | compare 武器 | 修改 | 數值原本都對；補上買價、類型與距離欄，命中與防禦等分欄；「光束砲」「激水砲」「火焰」「冰焰」改成名稱表的「光束炮」「激水炮」「火燄」「冰燄」；光之杖的使用效果原寫「神恩術效果」，實際是恢復 HP 500；「斬鐵劍 30% 暴擊」改寫成暴擊率 +30%，因為是加在職業的暴擊率上 |
| 附加屬性的中毒、暴擊率、連續攻擊 | ghidra 0x1EE17-0x1EE5D fd2_execute_attack_damage_calculation；ghidra 0x1E8AD-0x1E8B6 fd2_animate_combat_hit_with_hp_drain | 保留 | |
| 使用效果的說明文字 | ghidra 0x20CC3-0x2103E fd2_apply_use_effect_dispatch | 保留 | |
| 0x7D、0x7E 的名稱是「11」「22」，0x6C..0x7A 沒有名稱、數值與短劍相同 | data FDTXT.DAT[0]；ghidra 0x60C61-0x60DB9, 0x602AD-0x602C3 data_fd2_battle_item_effect_table | 修改 | 原文沒有列這 17 個編號 |
| 這 17 個編號沒有單位攜帶，也沒有來源 | data FDFIELD.DAT+0x0-0x3B5E0；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x61DA1-0x620A0 data_fd2_battle_character_base_table；run 逐筆讀角色表、33 份戰場設定的出場紀錄、寶物與掉落、城鎮資料與事件給予的道具，沒有這 17 個編號 | 修改 | 新增 |
| 兩種編號的條目見 `cut_content/items.md` 的 C025 與 C026 | repo cut_content/items.md | 改成連結 | 新增的連結；原本只寫沒有單位攜帶也沒有來源，看不出是什麼，說明的正本在條目 |

## L158-228 70:1d32e4c62aa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 防具的全部數值 | compare 防具 | 修改 | 數值原本都對；補上買價與類型；「祭師袍」「武神鬥服」改成名稱表的「祭司袍」「武神護甲」；巨岩鎧等三件從武器之間移到防具表 |
| 防具都不加攻擊力與命中率，也沒有附加屬性與使用效果 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 修改 | 新增；類型 0x15..0x1F 的每一筆 ap、ht、special_type、use_effect 都是 0 |

## L232-250 18:fb74ed94d8cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 消耗品的使用效果與買價 | compare 消耗品 | 修改 | 補上買價；「草藥」「退麻藥」改成名稱表的「藥草」「退麻劑」；力量藥水等寫明是永久提高；修理套件補上「恢復」 |
| 使用效果的說明文字 | ghidra 0x20CC3-0x20F5A fd2_apply_use_effect_dispatch；ghidra 0x210BB-0x210D8 fd2_apply_item_stat_modifier_with_anim | 保留 | |
| 用過就消失 | ghidra 0x20CEB-0x20D37 fd2_apply_use_effect_dispatch；ghidra 0x21108-0x21110 fd2_apply_item_stat_modifier_with_anim | 修改 | 新增 |
| 實際恢復基礎值的 90% 到 99.9% | ghidra 0x1C947-0x1C998 fd2_apply_hp_heal_and_award_xp；ghidra 0x1CA0F-0x1CA62 fd2_apply_mp_heal_and_award_xp；repo assets/tables/item_effect.md | 修改 | 原文讓人以為正好恢復表中的數字 |
| 解毒劑與退麻劑另外恢復 9 HP | ghidra 0x22B7F-0x22BA9 fd2_cast_status_cure_spell；ghidra 0x1C947-0x1C982 fd2_apply_hp_heal_and_award_xp | 修改 | 新增 |

## L254-261 7:070802579783

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寶石的買價與賣價 | compare 寶石 | 修改 | 賣價原本都對；補上買價 |
| 不能裝備也不能使用，只能賣錢 | ghidra 0x614BC-0x61517 data_fd2_battle_item_effect_table；ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table | 修改 | 新增；use_effect 是 0，沒有職業能裝備類型 0x21，也沒有程式找這四個編號 |

## L265-283 18:98e7840036bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用效果與買價 | compare 劇情道具 | 修改 | 補上買價；「麻痹術」改成名稱表正名「麻庳術」 |
| 使用效果的說明文字 | ghidra 0x20E51-0x20ECB fd2_apply_use_effect_dispatch | 保留 | |
| 之眼使用後不會消失 | ghidra 0x20CE8-0x20CEE, 0x20E51-0x20ECB fd2_apply_use_effect_dispatch | 修改 | 新增 |
| 各轉職道具轉成的職業 | ghidra 0x317DE-0x31850 fd2_build_promotion_candidates_with_targets；ghidra 0x526A7-0x526B8 data_fd2_ui_per_basic_form_class_change_key_item_id_table；ghidra 0x615FE-0x61645 data_fd2_battle_class_promotion_data_table | 保留 | |
| 轉職道具適用的角色見 `jobs.md` | repo assets/jobs.md | 改成連結 | 原寫「武者轉職武聖物品」等；轉職前的職業與角色的正本在 `jobs.md` |
| 控制中樞在第 26 章使渥德加入 | ghidra 0x356B7 fd2_chapter_event_handler_3d__ch26_ward_recruit；src src/field/chevt2.c:629-672 fd2_chapter_event_handler_3d__ch26_ward_recruit | 修改 | 補上章號 |
| 天空之鑰是卡里斯加入與第 27 章後繼續的條件 | ghidra 0x247BE fd2_chapter_23_end；ghidra 0x25186 fd2_chapter_27_end | 修改 | 原寫「進入隱藏關物品」 |
| 黃金徽章與五種之眼用來換取天空之鑰 | ghidra 0x2418A-0x24229 fd2_chapter_21_end | 修改 | 原也寫「進入隱藏關物品」；它們本身不決定劇情，要先換成天空之鑰 |

## L287-300 12:2aba05580726

commit：3f8e3ca2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在前 16 個欄位的背包找六種道具，恰好六件時收走這六件，換成天空之鑰 | ghidra 0x2418A-0x24229 fd2_chapter_21_end | 修改 | 原只寫「收齊 6 件兌換」；補上計算方式，同一種道具由兩個單位各帶一件會多算 |
| 六種道具的編號與名稱 | compare 六種道具 | 保留 | |
| 黃金徽章是索菲亞加入時自帶 | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x112A5 fd2_init_runtime_char_from_base_growth | 修改 | 新增來源欄；角色編號 0x0B 的攜帶道具有 0xD1 |
| 星之眼、暗之眼、火之眼是第 11、20、13 章的寶物 | data FDFIELD.DAT[31]+0x53；data FDFIELD.DAT[58]+0x68；data FDFIELD.DAT[37]+0x6b | 修改 | 新增來源欄；三處都有帶寶物屬性的地圖格指到 |
| 光之眼是第 15 章敵人的掉落物，冰之眼是第 17 章水魔神的掉落物 | ghidra 0x52742-0x52747；ghidra 0x34F74 fd2_chapter_event_handler_27__ch15_light_eye_drop；data FDFIELD.DAT[43]；data FDFIELD.DAT[49]；src src/field/chevt1.c:1785-1789 fd2_chapter_event_handler_29__ch17_eye_gem_drop | 修改 | 新增來源欄；兩筆出場紀錄的掉落物是事件 0x27 與 0x29 |
| 天空之鑰影響第 23 章與第 27 章的結尾 | ghidra 0x247BE fd2_chapter_23_end；ghidra 0x25186 fd2_chapter_27_end | 保留 | |
| 流程見 `chapters/_index.md` 的「跨章節隱藏機制鏈」 | repo chapters/_index.md | 改成連結 | 原連結只到檔案，補上標題的錨點；更早沒有寫成 Markdown，並同時指到 `program_info/field.md`，那份沒有這項內容 |

## L304-310 5:21981872adc9

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這些道具沒有任何來源 | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；data FDFIELD.DAT+0x0-0x3B5E0；data FDSHAP.DAT+0x0-0x3649A1；ghidra 0x1BB8C fd2_add_item_to_inventory | 修改 | 原文只說龍神鎧甲拿不到；逐一查過商店清單、有地圖格指到的寶物、出場紀錄的掉落物、角色自帶的道具，以及放入背包的 13 處呼叫 |
| 哪些有敵方或友軍單位帶著、哪些沒有 | data FDFIELD.DAT+0x0-0x3B5E0 | 修改 | 新增；統計 33 份戰場設定的全部出場紀錄，帶著的 29 件都在編號 0x44 以上的單位身上，另外 4 件沒有單位帶著 |
| 沒有任何單位帶著的四件見 C048 | repo cut_content/items.md | 改成連結 | 新增的連結；原本只列名稱 |
| 只有敵方帶著、我方職業有裝備資格的見 C019a | repo cut_content/items.md；ghidra 0x6188A-0x61954 data_fd2_battle_job_allowed_items_table | 改成連結 | 新增的連結；光束劍、狙擊槍、光束槍、光束炮、拳頭的類型 0x09..0x0D 都在職業的清單中 |
| 只有敵方帶著、價格與同類道具排得上卻沒有商店販賣的見 C019b | repo cut_content/items.md；ghidra 0x603EB, 0x60419, 0x60BEA, 0x613D2 data_fd2_battle_item_effect_table；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 改成連結 | 新增的連結；初稿寫「標了價格」不夠精確，雷神鞭等九件也有 2 或 50 的價格而沒有商店販賣，改成與同類道具排得上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各系最強武器與防具的備註 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 刪除 | 原在各道具的備註，與「各類型最強的裝備」重複，其中 0xA3 龍神鎧甲拿不到 |
| 弓的標準射程是 2-4，其他以加減表示 | ghidra 0x602AD-0x615FD data_fd2_battle_item_effect_table | 刪除 | 原在短弓的備註；改成每件列出實際距離 |

## 比對 最強裝備

```toml
kind = "table"
basis = "table.h 的 struct item_effect 與 chapter_town_metadata_entry 的三個商店清單（0xFF 是空位，全 0 的筆沒有商店）；武器比 ap，防具先比 dp 再比 ev。none 是查過全部來源後玩家拿不到的道具；只列玩家的職業能裝備、而且拿得到的類型。"
heading = "各類型最強的裝備"
index = 'int(cells[0], 16)'
indexes = '[1, 3, 4, 5, 6, 7, 8, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x1B]'

[columns]
"類型" = 'f"0x{i:02X}"'
"商店中最強" = '([text(0xB5 + k) for _, k in sorted([((e.ap, e.dp, e.ev), k) for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == i and any(k in s.weapon_shop_items or k in s.item_shop_items or k in s.mystery_shop_items for s in table("data_fd2_chapter_town_metadata_table") if any(s.raw))])[-1:]] or ["—"])[0]'
"#4" = '([(f"AP {q[0]}" if i < 0x15 else f"DP {q[1]}" + (f" EV {q[2]}" if q[2] else "")) for q in sorted([(e.ap, e.dp, e.ev) for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == i and any(k in s.weapon_shop_items or k in s.item_shop_items or k in s.mystery_shop_items for s in table("data_fd2_chapter_town_metadata_table") if any(s.raw))])[-1:]] or ["—"])[0]'
"拿得到的最強" = '[text(0xB5 + k) for _, k in sorted([((e.ap, e.dp, e.ev), k) for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == i and k not in v["none"]])[-1:]][0]'
"#6" = '[(f"AP {q[0]}" if i < 0x15 else f"DP {q[1]}" + (f" EV {q[2]}" if q[2] else "")) for q in sorted([(e.ap, e.dp, e.ev) for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == i and k not in v["none"]])[-1:]][0]'

[skip]
"種類" = "判斷者依類型底下的道具寫的說明，與 item_effect.md 的「道具類型」相同"

[values]
none = [0x63, 0x67, 0x6A, 0x6B, 0x7B, 0x7C, 0x7F, 0x83, 0xA3, 0xB4, 0xBB, 0xBE]
```

## 比對 武器

```toml
kind = "table"
basis = "table.h 的 struct item_effect；武器是 type 0x01..0x14，不列沒有名稱的。使用效果依 fd2_apply_use_effect_dispatch：以法術函式執行的寫法術名稱，cast_range 在 0x10 以上是直線。"
heading = "武器"
index = 'int(cells[0], 16)'
indexes = '[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type <= 0x14 and text(0xB5 + k)]'

[source]
symbol = "data_fd2_battle_item_effect_table"

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'
"類型" = 'f"0x{e.type:02X}"'
"攻擊力" = 'e.ap'
"命中率" = 'e.ht'
"防禦力" = 'str(e.dp or "—")'
"迴避率" = 'str(e.ev or "—")'
"距離" = 'str(e.range_min) if e.range_min == e.range_max else f"{e.range_min}–{e.range_max}"'
"附加屬性" = '{0: "—", 2: f"中毒 {e.special_chance}%", 3: "連續攻擊兩次", 4: f"暴擊率 +{e.special_chance}%"}[e.special_type]'
"使用效果" = '"—" if e.use_effect == 0 else (f"恢復 HP {e.use_param}" if e.use_effect == 0x0D else text(0x1B9 + {0x16: 0x16, 0x17: 0x17}.get(e.use_effect, e.use_param))) + (f"（直線 {e.cast_range - 16}" if e.cast_range >= 16 else f"（距離 {e.cast_range}") + f"，範圍 {e.area}）"'
"買價" = 'e.price'
```

## 比對 防具

```toml
kind = "table"
basis = "table.h 的 struct item_effect；防具是 type 0x15..0x1F"
heading = "防具"
index = 'int(cells[0], 16)'
indexes = '[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if 0x15 <= e.type <= 0x1F]'

[source]
symbol = "data_fd2_battle_item_effect_table"

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'
"類型" = 'f"0x{e.type:02X}"'
"防禦力" = 'e.dp'
"迴避率" = 'str(e.ev or "—")'
"買價" = 'e.price'
```

## 比對 消耗品

```toml
kind = "table"
basis = "table.h 的 struct item_effect；消耗品是 type 0x20。效果文字依 fd2_apply_use_effect_dispatch 的各分支。"
heading = "消耗品"
index = 'int(cells[0], 16)'
indexes = '[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == 0x20]'

[source]
symbol = "data_fd2_battle_item_effect_table"

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'
"使用效果" = '{5: f"恢復 HP {e.use_param}", 6: "解除中毒", 7: "解除麻痺", 8: f"攻擊力永久 +{e.use_param}", 9: f"防禦力永久 +{e.use_param}", 10: f"DX 永久 +{e.use_param}", 11: f"恢復 MP {e.use_param}", 17: f"HP 上限永久 +{e.use_param}", 18: f"MP 上限永久 +{e.use_param}", 19: f"移動力永久 +{e.use_param}"}[e.use_effect] + f"（距離 {e.cast_range}，範圍 {e.area}）"'
"買價" = 'e.price'
```

## 比對 寶石

```toml
kind = "table"
basis = "table.h 的 struct item_effect；寶石是 type 0x21；賣價的算法在 fd2_run_sell_item_menu（0x2F7BE-0x2F7D6）"
heading = "寶石"
index = 'int(cells[0], 16)'
indexes = '[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == 0x21]'

[source]
symbol = "data_fd2_battle_item_effect_table"

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'
"買價" = 'e.price'
"賣價" = 'e.price * 3 // 4'
```

## 比對 劇情道具

```toml
kind = "table"
basis = "table.h 的 struct item_effect；轉職與劇情道具是 type 0x22。五種之眼的效果依 fd2_apply_use_effect_dispatch 呼叫的法術函式。"
heading = "轉職與劇情道具"
index = 'int(cells[0], 16)'
indexes = '[k for k, e in enumerate(table("data_fd2_battle_item_effect_table")) if e.type == 0x22]'

[source]
symbol = "data_fd2_battle_item_effect_table"

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'
"使用效果" = '"—" if e.use_effect == 0 else (f"恢復 HP {e.use_param}" if e.use_effect == 0x0D else text(0x1B9 + {0x0C: 0x13, 0x0E: 0x1B, 0x0F: 0x12, 0x10: 0x11}[e.use_effect])) + f"（距離 {e.cast_range}，範圍 {e.area}）"'
"買價" = 'e.price'

[skip]
"用途" = "程式中以道具編號判斷的用途，由段落逐一列出依據"
```

## 比對 六種道具

```toml
kind = "table"
basis = "fd2_chapter_21_end 從 0xD1 找到 0xD6（0x2418A-0x2419F）；名稱是 FDTXT 第 0 筆第 0xB5 頁起"
heading = "天空之鑰"
index = 'int(cells[0], 16)'
indexes = 'range(0xD1, 0xD7)'

[columns]
"編號" = 'f"{i:02X}"'
"名稱" = 'text(0xB5 + i)'

[skip]
"來源" = "由段落逐一列出依據"
```
