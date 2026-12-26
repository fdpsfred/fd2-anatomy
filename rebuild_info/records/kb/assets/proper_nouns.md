# assets/proper_nouns.md

判斷者：agent
commit：d43c3ca74

## L3-9 6:f218cda47c45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命名規則見 `GLOSSARY.md`「專有名詞識別字」 | repo GLOSSARY.md | 保留 | |
| 角色、單位、種族、職業、道具、法術、章節副標的中文名取自 FDTXT.DAT 第 0 筆的名稱表 | data FDTXT.DAT[0]；src src/include/dialog.h:16-18,50,80；src src/gfx/rndmenu.c:783,788,793 | 保留 | |
| 地名與組織取自對白、結局文字與章節副標 | data FDTXT.DAT[0]；data FDTXT.DAT[31]；run 解開 FDTXT.DAT 全部 34 筆，去掉換行與空白後逐一搜尋地名 | 修改 | 原寫只取自對白與結局文字；幻之森林、北山道只出現在章節副標 |
| 章節的中文名是存檔格顯示的副標 | src src/gfx/rndmenu.c:690 fd2_render_save_slot_grid；data FDTXT.DAT[0] | 保留 | |
| 攻略本有三章寫法不同，對照見 `chapters/_index.md`「章名的出處」 | repo .claude/skills/fd2-knowledge/data/chapters/chapter_01.md:1；repo .claude/skills/fd2-knowledge/data/chapters/chapter_22.md:1；repo .claude/skills/fd2-knowledge/data/chapters/chapter_30.md:1；repo chapters/_index.md:93-106 | 保留 | 30 份攻略的標題都與副標比對過，只有這三章不同 |
| 識別字欄不含類別前綴，前綴與 enum 寫法見 `src_conventions.md`「命名」 | src src/include/common.h:412-523；repo rebuild_info/src_conventions.md:13-17 | 保留 | |
| 既有寫法欄是還留在 src/ 或知識庫、與名稱表或本表不一致的寫法，是待修正清單 | run 在 src/ 與知識庫搜尋欄中每一種寫法；repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 修改 | 原來還列著 src/ 註解中已經改掉或本來就正確的寫法；只留還要改的 |
| 欄的格式，以及出現位置由 `tools/proper_noun_occurrences/` 列出 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py | 保留 | |
| 本檔由 `render_table.py` 產生，識別字的正本是 `proper_nouns.tsv` | repo tools/proper_noun_inventory/render_table.py；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 | |

## L13-48 35:8f3580d63081

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 個角色的編號、中文名與識別字 | compare 角色；src src/include/common.h:413-444 | 保留 | |
| 每個角色是西方原名或自訂拼寫；聖寇拉斯的「聖」意譯 | repo GLOSSARY.md；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 | 這是本表自己訂的命名分類，不是遊戲中的事實 |
| 索爾：第 1 章的文件寫成 Lan | repo chapters/chapter_01.md:9 | 修改 | 刪去 src/ 的 Sol：它就是正確的英文名 |
| 哈瓦特在對白與結局另作哈瓦那 | data FDTXT.DAT[13]；data FDTXT.DAT[31] | 修改 | 原來只寫對白；第 13 筆第 1、9 頁，第 31 筆第 13、15 頁 |
| 萊汀沒有要改的既有寫法；同名敵方單位是 0x76 | ghidra 0x34A7A fd2_chapter_event_handler_1e__ch9_laiten_defeat；data FDTXT.DAT[0]；src src/include/common.h:419,505 | 修改 | 刪去 laiting：函式已改名為 laiten |
| 塞可邦勒在對白與結局另作賽可邦勒、賽可邦德 | data FDTXT.DAT[15]；data FDTXT.DAT[16]；data FDTXT.DAT[17]；data FDTXT.DAT[31] | 修改 | 原來只寫對白；結局第 24、27 頁也這樣寫 |
| 蜜蒂在失敗條件、對白與結局作密蒂 | data FDTXT.DAT[0]；data FDTXT.DAT[16]；data FDTXT.DAT[17]；data FDTXT.DAT[23]；data FDTXT.DAT[31] | 修改 | 原來沒有寫失敗條件（第 0 筆第 628 頁） |
| 達克塞：`rules.md` 寫成 Dakuse | repo rebuild_info/equivalence/rules.md:252 | 修改 | 刪去 src/ 的 btltab.c，那裡已經沒有這個寫法 |
| 亞齊梅吉在對白與結局另作亞奇梅吉 | data FDTXT.DAT[25]；data FDTXT.DAT[26]；data FDTXT.DAT[31] | 修改 | 原來只寫對白；結局第 41 頁也這樣寫 |
| 其餘角色沒有要改的既有寫法 | run 在 src/ 搜尋 Lancelot、Yuni、Sophia、Shan、Sumeti、Mitti、Sara，只剩註解中的正確名稱，Sumeti 已不存在 | 修改 | 刪去這些寫法與「沿用 src」：它們是正確的英文名，或已經改掉 |
| `proper_noun_occurrences` 列在本表的各處都是正確的識別字或正確的中文名 | run 逐列看過 occurrences.tsv 中位置在本檔的每一處 | 保留 | 例如 `SHORT_SWORD` 中的 Sword、女村民與男村民，都是別的名詞的正確寫法 |

## L52-123 71:de8e7051dd35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 68 個單位的編號、中文名與識別字 | compare 單位；src src/include/common.h:455-522 | 保留 | |
| 0x44 士兵在第 1～30 章只以友軍出場（第 1、5、16、17 章），序章第一個場景以敵方出場 | data FDFIELD.DAT[1]；data FDFIELD.DAT[13]；data FDFIELD.DAT[46]；data FDFIELD.DAT[49]；data FDFIELD.DAT[97]；src src/field/chinit.c:57 fd2_chapter_01_init | 修改 | 原來沒有寫序章的例外；看過 33 份戰場設定的全部出場紀錄 |
| 0x45 騎兵在第 1～30 章只以友軍出場（第 5、10 章），序章第一個場景以敵方出場；兩章的文件寫成王國正規軍 | data FDFIELD.DAT[13]；data FDFIELD.DAT[28]；data FDFIELD.DAT[97]；repo chapters/chapter_05.md:31；repo chapters/chapter_10.md:32 | 修改 | 補上出場章；「王國正規軍」只在第 5 筆第 4 頁的對白出現，不是單位名稱 |
| 0x46 傭兵只以友軍出場（第 6 章） | data FDFIELD.DAT[16] | 保留 | |
| 0x47 豹人只以友軍出場（第 15 章） | data FDFIELD.DAT[43] | 保留 | |
| 0x48 精靈只以友軍出場（第 13、20、21 章） | data FDFIELD.DAT[37]；data FDFIELD.DAT[58]；data FDFIELD.DAT[61] | 保留 | |
| 0x49 龍人只以友軍出場（第 25 章）；第 25 章的文件寫成龍劍士 | data FDFIELD.DAT[73]；repo chapters/chapter_25.md:35 | 保留 | |
| 0x4A 惡魔沒有任何出場紀錄 | data FDFIELD.DAT+0x0-0x3B5E0 | 修改 | 原寫「30 章」未使用；結局地圖與序章兩張地圖也沒有 |
| 0x44 與 0x4C、0x45 與 0x52、0x46 與 0x4F、0x4A 與 0x6D 同名 | data FDTXT.DAT[0] | 保留 | |
| 0x4B 名稱頁空白，只在序章第二個場景出場一筆 | data FDTXT.DAT[0]；data FDFIELD.DAT[94]；src src/field/chinit.c:119 fd2_chapter_01_init | 保留 | |
| 0x4B 的頭像是系統對話的說話者：結束回合、存檔、讀檔、離開戰場、出擊、錯誤訊息 | src src/ui_menu/menu.c:132；src src/ui_menu/menufld.c:277,360,395；src src/field/chtrans.c:377,581；src src/ui_menu/promote.c:834；src src/life/main.c:402 fd2_load_save_and_init_engine；src src/util/misc.c:198 fd2_require_char_id_in_active_party | 修改 | 原來漏了結束回合與讀檔；「章節轉換」其實是存檔與出擊的詢問 |
| 0x67 獸人隊長沒有要改的既有寫法 | ghidra 0x34CCC fd2_chapter_event_handler_25__ch12_orc_captain_defeat | 修改 | 刪去 orc_leader：函式已改名為 orc_captain；0x66 的 orc 是正確的識別字，也刪去 |
| 火龍在第 25 章是友軍、第 29 章是敵軍 | data FDFIELD.DAT[73]；data FDFIELD.DAT[85] | 保留 | |
| 0x70 與 0x72 的名稱在五章的文件中互換 | data FDTXT.DAT[0]；repo chapters/chapter_23.md:21-25；repo chapters/chapter_26.md:24-25；repo chapters/chapter_28.md:19-20；repo chapters/chapter_29.md:19-25 | 保留 | 第 27 章的文件也是 |
| 0x71 字模是「砲」，三章的文件寫成「炮」 | data FDTXT.DAT[0]；repo chapters/chapter_27.md:15；repo chapters/chapter_28.md:18；repo chapters/chapter_29.md:18 | 保留 | |
| 卡特那（序章第二個場景、第 5 章）、萊汀（第 6、9 章）、薩卡（第 15 章）、瑪爾（序章第二個場景、第 21 章）只以敵方出場 | data FDFIELD.DAT[13]；data FDFIELD.DAT[16]；data FDFIELD.DAT[25]；data FDFIELD.DAT[43]；data FDFIELD.DAT[61]；data FDFIELD.DAT[94] | 保留 | |
| 五個「魔神」一律譯 FIEND | src src/include/common.h:509-513；src src/include/common.h:118-334 item_id | 保留 | |
| 水魔神在第 17 章的對白稱冰魔神 | data FDTXT.DAT[17]；data FDFIELD.DAT[49] | 保留 | 第 4～8 頁；那一章的魔神是 0x7B |
| 0x80～0x84 名稱頁空白、未出場 | data FDTXT.DAT[0]；data FDFIELD.DAT+0x0-0x3B5E0 | 保留 | |
| 0x80～0x84 的頭像依序是武器店、酒店、道具店、教會、神秘商店的說話者 | src src/table/chtab3.c:15-22 data_fd2_ui_town_menu_speaker_portrait_id_table；src src/rsrc/rsrc.c:571-579 fd2_dialog_open_speaker_portrait | 保留 | |
| 0x85 是女村民、0x86 是男村民，第 2 章的文件寫反了 | data FDTXT.DAT[0]；data FDFIELD.DAT[4]；repo chapters/chapter_02.md:24-25 | 保留 | |
| 卡納恩三世以友軍陣營在第 10 章出場，是被俘的國王 | data FDFIELD.DAT[28]；data FDTXT.DAT[10] | 保留 | |

## L127-140 13:d4828718a945

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 個種族的編號、中文名與識別字 | compare 種族；src src/include/common.h:584-595 race_id | 保留 | |
| 精靈作種族時譯 ELF | src src/include/common.h:586 | 保留 | |

## L144-176 32:756765df7d27

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 29 個職業的編號、中文名與識別字 | compare 職業；src src/include/common.h:534-564 job_id | 修改 | 0x00 的識別字改正為 `NONE`，原為 `DRAGON`；其餘不變 |
| 0x00 不是職業，沒有單位使用；這一頁是種族 0x0A 的名稱 | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；run 讀出 32 個角色、68 個單位與 36 筆轉職資料的 `job_id`，沒有 0；src src/include/common.h:535,583,594；data FDTXT.DAT[0] | 修改 | 改正：原本只寫無單位使用，把「龍」當成職業名稱；種族名稱頁是 `race_id` + 0x8C，種族 0x0A 與職業 0x00 是同一頁 0x96 |
| 職業 0x08～0x18 沒有要改的既有寫法 | run 在 src/ 搜尋 monk、SwordMaster、Paladin、HolyKnight、ArchMage、DragonKnightL、RuneWarrior、martial-saint、Magician 等，都是 0 處 | 修改 | 刪去既有寫法與「沿用 src」「易混淆」「與名稱表不符」等備註：src/ 的註解都已改掉 |
| 職業 0x1A 由火龍、雷龍、暗黑龍、魔鬼、惡魔（0x6D）、大惡魔與五個魔神使用，沒有名稱的單位 0x80～0x83 也是 | ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；data FDTXT.DAT[0] | 修改 | 原寫「龍、魔神、魔族 boss 共用」；魔鬼、惡魔、大惡魔是一般的敵人，不是 boss |
| 職業 0x1B 的名稱頁是兩個全形空白，女村民、男村民、卡納恩三世使用 | data FDTXT.DAT[0]；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table | 保留 | |
| 職業 0x1C 顯示 ？？？，沼澤怪物與達克塞使用 | data FDTXT.DAT[0]；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；run 讀出 data_fd2_battle_character_base_table，只有第 0x1C 筆是這個職業 | 保留 | |

## L180-398 218:bdd6a19aa5b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 215 個道具的編號、中文名與識別字 | compare 道具；src src/include/common.h:118-334 item_id | 保留 | |
| 同一個詞素的譯法：巨魔 troll、炎龍 flame dragon、魔神 fiend、巨神 titan、封咒 silence、爪類的指環 knuckle、金鋼 adamant、武者 fighter、武神 martial god | src src/include/common.h:118-334 item_id；src src/include/common.h:534-564 job_id；src src/include/common.h:605-642 spell_id | 保留 | |
| 斬馬刀屬槍類；爪類包含三個指環 | src src/include/table.h:76-83 item_type；run 讀出 data_fd2_battle_item_effect_table，斬馬刀的種類是 3，皇帝、金鋼、巨神、鬥神指環是 7 | 保留 | |
| 遊戲字模：光束炮與激水炮用「炮」，火燄與冰燄用「燄」，祭司袍用「司」 | data FDTXT.DAT[0] | 保留 | |
| 拳頭是地魔神的天生武器（第 10 章） | data FDFIELD.DAT[28] | 修改 | 原寫「怪物天生武器」；全部出場紀錄中只有第 10 章的地魔神帶它 |
| 激水炮是水魔神的天生武器（第 17、30 章） | data FDFIELD.DAT[49]；data FDFIELD.DAT[88] | 保留 | |
| 精靈契印的精靈譯 spirit，是悠妮轉職召喚師的道具 | src src/ui_menu/promote.c:384,431 | 修改 | 刪去「src 把 0x5A 寫成 Sword」，src/ 已經沒有這個寫法 |
| 天空之鑰沒有要改的既有寫法 | src src/include/common.h:118-334 item_id | 修改 | 刪去 Sky Key 與「沿用 src」：它就是正確的英文名 |
| 0x6C～0x7A 的名稱頁空白 | data FDTXT.DAT[0] | 保留 | |
| 0x7D、0x7E 的名稱頁是「11」「22」 | data FDTXT.DAT[0] | 保留 | |
| 祭司袍、武神護甲、藥草、退麻劑在章節文件中寫錯 | repo chapters/chapter_09.md:43；repo chapters/chapter_10.md:46；repo chapters/chapter_26.md:47；run 搜尋草藥（第 1～11 章）與退麻藥（第 12～21 章）的章節文件 | 保留 | |
| 勒皮沒有單位攜帶、沒有拾取點，商店也不賣 | data FDFIELD.DAT+0x0-0x3B5E0；run 讀出 data_fd2_chapter_town_metadata_table 與 data_fd2_battle_character_base_table，都沒有 0xB9 | 修改 | 補上商店 |
| 「勒」推測為「鞣」之誤 | infer 名稱是硬皮、青色硬皮、龍鱗之後的皮革類護甲，「鞣皮」才說得通，但整個 FDTXT.DAT 沒有「鞣」字，無法證實 | 修改 | 原寫「推測」，改寫成「推論」並保留「未證實」 |

## L402-441 39:4b61cbfee3d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 36 個法術的編號、中文名與識別字 | compare 法術；src src/include/common.h:605-642 spell_id | 保留 | |
| 炎龍與道具 0x0B 同譯；暗邪鬼譯 wraith，FIEND 只給魔神 | src src/include/common.h:605-642 spell_id | 保留 | |
| 咒殺術在 95 初版是「咒　殺」 | ext 95 初版的 FDTXT.DAT 第 0 筆第 450 頁，字模編號 221、181、135 | 修改 | 原寫「咒殺」；中間其實有一個全形空格 |
| 魔刃術、魔鎧術、風行術、毒擊術在 95 初版是攻擊術、防禦術、速度術、施毒術 | ext 95 初版的 FDTXT.DAT 第 0 筆第 458、459、460、467 頁，以各頁對齊的字模編號解成文字 | 修改 | 「95 版」改寫成「95 初版」，與 version_diff.md 一致 |
| 袪麻術、麻庳術照遊戲字模 | data FDTXT.DAT[0] | 保留 | |
| 破龍擊是索爾、熾炎刀是鐵諾、音速刃是蜜蒂的劍技 | run 讀出 data_fd2_battle_character_growth_table 與 data_fd2_battle_spell_learning_table：分別由形態 0x20、0x22、0x12 學會；src src/include/common.h:599-604 | 保留 | |
| 淒煌斬是羅德曼的劍技 | data FDFIELD.DAT[67] | 保留 | 升級學不到；第 23 章羅德曼的出場紀錄帶著這個法術的 bit |
| 行動術讓行動過的人再次行動 | src src/spell/spelleff.c:995-1003 | 保留 | |
| 0x1F 的名稱頁空白；0x20～0x23 是召喚 | data FDTXT.DAT[0]；src src/include/common.h:597-604 | 保留 | |
| 法術只剩袪麻術的「祛麻」要改 | repo program_info/spell.md；run 在 src/ 搜尋 earthquake、heal、Haste、teleport，都是正確的英文名或一般用語 | 修改 | 刪去這些寫法與「沿用 src」 |

## L445-478 33:39f42185e1ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章的 chapter_id、副標與識別字 | compare 章節；src src/include/common.h:54-64 chapter_id | 保留 | |
| 每章副標的英譯 | data FDTXT.DAT[0]；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 | 本表自己的翻譯，遊戲沒有英文版 |
| 第 1、22、30 章在攻略本是初試身手、遠古呼喚、傳說的終章－結局 | repo .claude/skills/fd2-knowledge/data/chapters/chapter_01.md:1；repo .claude/skills/fd2-knowledge/data/chapters/chapter_22.md:1；repo .claude/skills/fd2-knowledge/data/chapters/chapter_30.md:1 | 保留 | |
| 章名沒有要改的既有寫法 | run 在 src/ 搜尋初試身手、遠古呼喚、Bei Shan Dao、Hasmir、Ping Yuan、Ice Plain、Blade of Blood and Ice、Distant Shore，都是 0 處；src src/field/chinit.c:1337 | 修改 | 刪去這些寫法與「沿用 src」；第 30 章的註解已寫「傳說的終章」 |
| 北山道、平原是描述性的名稱 | data FDTXT.DAT[0] | 保留 | |

## L482-518 36:372ef14bd155

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33 個地名與組織都出現在遊戲文字中 | run 解開 FDTXT.DAT 全部 34 筆，去掉換行與空白後逐一搜尋 | 修改 | 「哈斯米爾鎮」在遊戲文字中一處也沒有，改成哈斯米爾；原有的其餘 27 個都找得到 |
| 每個名稱是自訂拼寫、西方原名、音譯或描述性意譯 | repo GLOSSARY.md；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 | 這是本表自己訂的命名分類 |
| 馬拉大陸：序章、第 1、2、17、22、29、30 章、結局 | data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[17]；data FDTXT.DAT[22]；data FDTXT.DAT[29]；data FDTXT.DAT[30]；data FDTXT.DAT[31]；data FDTXT.DAT[32] | 修改 | 補上序章 |
| 亞克斯王國：第 1、2、6、8、10 章、結局；王城是它的 | data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[6]；data FDTXT.DAT[8]；data FDTXT.DAT[10]；data FDTXT.DAT[31] | 修改 | 補上第 10 章 |
| 羅特帝亞王國只在序章；其他地方只稱羅特帝亞 | data FDTXT.DAT[33]；data FDTXT.DAT[16]；data FDTXT.DAT[18]；data FDTXT.DAT[27]；data FDTXT.DAT[29]；data FDTXT.DAT[30]；data FDTXT.DAT[31]；data FDTXT.DAT[32] | 修改 | 原寫「結局」；結局只稱羅特帝亞，全名在序章第一個場景 |
| 羅德鎮：第 2 章副標與對白 | data FDTXT.DAT[0]；data FDTXT.DAT[2] | 修改 | 補上對白 |
| 塞拉村：第 3～5 章副標；第 3、4 章對白作賽拉村 | data FDTXT.DAT[0]；data FDTXT.DAT[3]；data FDTXT.DAT[4]；data FDTXT.DAT[5] | 修改 | 補上章號；第 5 章的對白寫塞拉村 |
| 普里茲港：第 6 章副標；第 5～7、9 章對白 | data FDTXT.DAT[0]；data FDTXT.DAT[5]；data FDTXT.DAT[6]；data FDTXT.DAT[7]；data FDTXT.DAT[9] | 修改 | 補上對白 |
| 維克勒城：第 6 章 | data FDTXT.DAT[6] | 保留 | |
| 哈斯米爾是精靈族的都城：第 13 章副標，第 12～15、20 章對白、結局；第 13 章的文件還寫哈斯米爾鎮 | repo chapters/chapter_13.md；data FDTXT.DAT[0]；data FDTXT.DAT[12]；data FDTXT.DAT[13]；data FDTXT.DAT[14]；data FDTXT.DAT[15]；data FDTXT.DAT[20]；data FDTXT.DAT[31] | 修改 | 原寫哈斯米爾鎮、只列第 13 章；對白稱它精靈城鎮、精靈都城、精靈族的都城 |
| 拉卡湖：第 15 章副標，第 14 章對白 | data FDTXT.DAT[0]；data FDTXT.DAT[14] | 修改 | 原來看不出哪一章是副標 |
| 艾斯島：第 15、16 章；第 15、17 章對白另稱冰島 | data FDTXT.DAT[15]；data FDTXT.DAT[16]；data FDTXT.DAT[17] | 修改 | 補上冰島出現的章 |
| 亞述森林：第 21 章副標，第 20、21 章對白 | data FDTXT.DAT[0]；data FDTXT.DAT[20]；data FDTXT.DAT[21] | 修改 | 原來看不出哪一章是副標 |
| 愛爾夫森林是貝克威的故鄉、精靈族居地：第 11 章，另作艾爾夫森林 | data FDTXT.DAT[11]；data FDTXT.DAT[31] | 修改 | 補上第 11 筆第 0 頁的另一種寫法；故鄉的依據是第 3 頁，居地的依據是結局第 25 頁 |
| 幻之森林：第 11 章副標 | data FDTXT.DAT[0] | 保留 | |
| 迷霧森林：第 11 章 | data FDTXT.DAT[11] | 保留 | |
| 黑森林：第 11、15、17、19 章、結局 | data FDTXT.DAT[11]；data FDTXT.DAT[15]；data FDTXT.DAT[17]；data FDTXT.DAT[19]；data FDTXT.DAT[31] | 修改 | 漏了第 17 章 |
| 北森林：第 12 章 | data FDTXT.DAT[12] | 保留 | |
| 精靈都城就是哈斯米爾：第 12 章，另稱精靈城鎮 | data FDTXT.DAT[12] | 修改 | 原寫第 12、13 章與「精靈城」；第 13 章沒有這個稱呼 |
| 北山道：第 12 章副標 | data FDTXT.DAT[0] | 修改 | 刪去 src/ 的 Bei Shan Dao，已經不存在 |
| 冰原：第 16 章副標，第 11 章對白 | data FDTXT.DAT[0]；data FDTXT.DAT[11] | 修改 | 分清副標與對白；刪去 src/ 的 Ice Plain，已經不存在 |
| 西方高塔就是聖靈之塔：第 19 章 | data FDTXT.DAT[19] | 修改 | 補上第 3 頁說兩者是同一座塔 |
| 聖靈之塔：第 19～22 章 | data FDTXT.DAT[19]；data FDTXT.DAT[20]；data FDTXT.DAT[21]；data FDTXT.DAT[22] | 保留 | |
| 惡魔之山：第 24 章 | data FDTXT.DAT[24] | 保留 | |
| 火焰之谷：第 24 章 | data FDTXT.DAT[24] | 修改 | 原寫第 24、25 章；第 25 章沒有 |
| 熔岩洞窟：第 25 章 | data FDTXT.DAT[25] | 保留 | |
| 黃金城：第 23、25～29 章、結局，另作黃金之城、黃金的城堡 | data FDTXT.DAT[23]；data FDTXT.DAT[25]；data FDTXT.DAT[26]；data FDTXT.DAT[27]；data FDTXT.DAT[28]；data FDTXT.DAT[29]；data FDTXT.DAT[31] | 修改 | 原寫第 21～30 章；第 21、22、24、30 章沒有 |
| 第一空中要塞就是黃金城：第 26、27、30 章 | data FDTXT.DAT[26]；data FDTXT.DAT[27]；data FDTXT.DAT[30] | 修改 | 原寫第 26～28 章；第 28 章只說「要塞」，第 27 筆第 9 頁說兩者是同一個 |
| 禁衛軍：第 3、9、10、21、23 章、結局，另作禁衛騎士團 | data FDTXT.DAT[3]；data FDTXT.DAT[9]；data FDTXT.DAT[10]；data FDTXT.DAT[21]；data FDTXT.DAT[23]；data FDTXT.DAT[31] | 保留 | |
| 黑暗軍：第 20、21 章、結局 | data FDTXT.DAT[20]；data FDTXT.DAT[21]；data FDTXT.DAT[31] | 保留 | |
| 蘭迪平原：第 13、15 章 | data FDTXT.DAT[13]；data FDTXT.DAT[15] | 修改 | 新增；原表漏列 |
| 史威特平原：第 17、18 章 | data FDTXT.DAT[17]；data FDTXT.DAT[18] | 修改 | 新增；原表漏列 |
| 黑暗沼澤：第 18 章 | data FDTXT.DAT[18] | 修改 | 新增；原表漏列 |
| 死之沼澤：第 19、20 章，第 19 章另作死亡沼澤 | data FDTXT.DAT[19]；data FDTXT.DAT[20] | 修改 | 新增；原表漏列 |
| 死亡骷髏是傭兵團：第 18～21 章 | data FDTXT.DAT[18]；data FDTXT.DAT[19]；data FDTXT.DAT[20]；data FDTXT.DAT[21] | 修改 | 新增；原表漏列 |

## 比對 角色

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 char_id + 1 頁（fd2_render_party_roster_grid 等）；識別字是 enum char_id 的成員去掉 CHAR_"
heading = "角色（char_id 0x00–0x1F）"
index = 'int(cell["id"], 16)'
indexes = 'range(0x20)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(i + 1)'
"識別字" = '"`" + enum("char_id", i).replace("CHAR_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 單位

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 char_id + 1 頁；識別字是 enum char_id 的成員去掉 UNIT_"
heading = "敵我軍單位（char_id 0x44–0x87）"
index = 'int(cell["id"], 16)'
indexes = 'range(0x44, 0x88)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(i + 1).strip() or "（空白）"'
"識別字" = '"`" + enum("char_id", i).replace("UNIT_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 種族

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 race_id + 0x8C 頁（GAME_TEXT_RACE_NAME_BASE）；識別字是 enum race_id 的成員去掉 RACE_"
heading = "種族（race_id）"
index = 'int(cell["id"], 16)'
indexes = 'range(1, 0x0B)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(0x8C + i)'
"識別字" = '"`" + enum("race_id", i).replace("RACE_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 職業

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 job_id + 0x96 頁（GAME_TEXT_JOB_NAME_BASE）；識別字是 enum job_id 的成員去掉 JOB_"
heading = "職業（job_id）"
index = 'int(cell["id"], 16)'
indexes = 'range(0x1D)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(0x96 + i)'
"識別字" = '"`" + enum("job_id", i).replace("JOB_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 道具

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 item_id + 0xB5 頁（GAME_TEXT_ITEM_NAME_BASE）；識別字是 enum item_id 的成員去掉 ITEM_"
heading = "道具（item_id）"
index = 'int(cell["id"], 16)'
indexes = 'range(0xD7)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(0xB5 + i).strip() or "（空白）"'
"識別字" = '"`" + enum("item_id", i).replace("ITEM_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 法術

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 spell_id + 0x1B9 頁（GAME_TEXT_SPELL_NAME_BASE）；識別字是 enum spell_id 的成員去掉 SPELL_"
heading = "法術（spell_id）"
index = 'int(cell["id"], 16)'
indexes = 'range(0x24)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(0x1B9 + i).strip() or "（空白）"'
"識別字" = '"`" + enum("spell_id", i).replace("SPELL_", "", 1) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```

## 比對 章節

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆第 chapter_id + 0x226 頁（GAME_TEXT_CHAPTER_SUBTITLE_BASE）；識別字是 enum chapter_id 的成員"
heading = "章節（chapter_id；中文為場景副標）"
index = 'int(cell["id"], 16)'
indexes = 'range(0x1E)'

[columns]
"id" = 'f"0x{i:02X}"'
"中文名" = 'text(0x226 + i)'
"識別字" = '"`" + enum("chapter_id", i) + "`"'

[skip]
"src／知識庫既有寫法" = "人工撰寫的待修正清單，由引用的段落核對"
"備註" = "人工撰寫的說明，由引用的段落逐句核對"
```
