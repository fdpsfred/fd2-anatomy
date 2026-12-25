# 專有名詞識別字對照表

遊戲專有名詞的英文識別字。命名規則見 `GLOSSARY.md`「專有名詞識別字」。

- 中文名一律照遊戲字模：角色、單位、種族、職業、道具、法術、章節副標取自遊戲檔 FDTXT.DAT entry 0 名稱表，地名與組織取自對白、結局文字與章節副標。
- 章節的中文名是存檔格顯示的場景副標，也就是本專案的章名；攻略本另有三章寫法不同，對照見 `chapters/_index.md`「章名的出處」。
- 「識別字」欄只列識別字本體，類別前綴（如 `ITEM_`）與 enum 寫法見 `rebuild_info/src_conventions.md`「命名」。
- 「src／知識庫既有寫法」欄記錄還留在 src/ 或知識庫、與名稱表或本表不一致的寫法，是待修正清單。格式為以「; 」分隔的段落，每段是可省略的「來源: 」、以「 / 」分隔的寫法、可省略的「 (位置)」與可省略的「，」開頭附註；每種寫法在 src/、Ghidra、知識庫的出現位置由 `tools/proper_noun_occurrences/` 列出。
- 本檔由 `tools/proper_noun_inventory/render_table.py` 產生，識別字的正本是 `tools/proper_noun_inventory/data/proper_nouns.tsv`。

## 角色（char_id 0x00–0x1F）

共 32 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 索爾 | `SOL` | KB: Lan (chapters/chapter_01.md) | 自訂拼寫 |
| 0x01 | 哈諾 | `HANNO` |  | 自訂拼寫 |
| 0x02 | 鐵諾 | `TINO` |  | 自訂拼寫 |
| 0x03 | 哈瓦特 | `HAWAT` |  | 自訂拼寫；對白與結局另作哈瓦那 |
| 0x04 | 亞雷斯 | `ARES` |  | 西方原名 |
| 0x05 | 洛娜 | `LORNA` |  | 西方原名 |
| 0x06 | 萊汀 | `LAITEN` | src: laiting (fd2_chapter_event_handler_1e__ch9_laiting_defeat) | 自訂拼寫；同名敵方單位見 unit 0x76 |
| 0x07 | 蘭斯洛特 | `LANCELOT` |  | 西方原名 |
| 0x08 | 希莉亞 | `CELIA` |  | 西方原名 |
| 0x09 | 悠妮 | `YUNI` |  | 自訂拼寫 |
| 0x0A | 瑪琳 | `MARIN` |  | 自訂拼寫 |
| 0x0B | 索菲亞 | `SOPHIA` |  | 西方原名 |
| 0x0C | 凱麗 | `KELLY` |  | 西方原名 |
| 0x0D | 貝克威 | `BECKWITH` |  | 西方原名 |
| 0x0E | 珊 | `SHAN` |  | 自訂拼寫 |
| 0x0F | 塞可邦勒 | `SECOBANLE` |  | 自訂拼寫；對白與結局另作賽可邦勒、賽可邦德 |
| 0x10 | 凱拉斯 | `KAILAS` |  | 自訂拼寫 |
| 0x11 | 米亞斯多德 | `MIASTOD` |  | 自訂拼寫 |
| 0x12 | 蜜蒂 | `MITTI` |  | 自訂拼寫；失敗條件、對白與結局作密蒂 |
| 0x13 | 羅德曼 | `RODMAN` |  | 西方原名 |
| 0x14 | 莎拉 | `SARA` |  | 西方原名 |
| 0x15 | 約拿 | `JONAH` |  | 西方原名 |
| 0x16 | 卡里斯 | `KARIS` |  | 自訂拼寫 |
| 0x17 | 羅蘭 | `ROLAND` |  | 西方原名 |
| 0x18 | 希爾法 | `SYLPHA` |  | 自訂拼寫 |
| 0x19 | 謝多 | `SHEDO` |  | 自訂拼寫 |
| 0x1A | 聖寇拉斯 | `SAINT_KOLAS` |  | 自訂拼寫；聖 意譯 |
| 0x1B | 巴拿羅西亞 | `BANAROSIA` |  | 自訂拼寫 |
| 0x1C | 達克塞 | `DAKSE` | KB: Dakuse (rebuild_info/equivalence/rules.md) | 自訂拼寫 |
| 0x1D | 亞齊梅吉 | `AZIMEGI` |  | 自訂拼寫；對白與結局另作亞奇梅吉 |
| 0x1E | 蓋亞 | `GAIA` |  | 西方原名 |
| 0x1F | 渥德 | `WARD` |  | 西方原名 |

## 敵我軍單位（char_id 0x44–0x87）

共 68 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x44 | 士兵 | `SOLDIER_ALLY` |  | 第 1～30 章只以友軍出場（ch1,5,16,17），序章第一個場景以敵方出場；與 4C 同名 |
| 0x45 | 騎兵 | `CAVALRY_ALLY` | KB: 王國正規軍 (chapters/chapter_05.md、chapter_10.md) | 遊戲名稱為騎兵；第 1～30 章只以友軍出場（ch5,10），序章第一個場景以敵方出場；與 52 同名 |
| 0x46 | 傭兵 | `MERCENARY_ALLY` |  | 只以友軍出場（ch6）；與 4F 同名 |
| 0x47 | 豹人 | `LEOPARDFOLK_ALLY` |  | 只以友軍出場（ch15） |
| 0x48 | 精靈 | `ELF_ALLY` |  | 只以友軍出場（ch13,20,21） |
| 0x49 | 龍人 | `DRAGONKIN_ALLY` | KB: 龍劍士 (chapters/chapter_25.md) | 遊戲名稱為龍人；只以友軍出場（ch25） |
| 0x4A | 惡魔 | `DEMON_UNUSED` |  | 沒有任何出場紀錄；與 6D 同名 |
| 0x4B | （空白） | `SYSTEM_SPEAKER` |  | 名稱頁空白；只在序章第二個場景出場一筆；頭像是系統對話（結束回合、存檔、讀檔、離開戰場、出擊、錯誤訊息）的說話者 |
| 0x4C | 士兵 | `SOLDIER` |  |  |
| 0x4D | 精英戰士 | `ELITE_WARRIOR` |  |  |
| 0x4E | 鎧甲武士 | `ARMORED_WARRIOR` |  |  |
| 0x4F | 傭兵 | `MERCENARY` |  |  |
| 0x50 | 黑暗戰士 | `DARK_WARRIOR` |  |  |
| 0x51 | 狂戰士 | `BERSERKER` |  |  |
| 0x52 | 騎兵 | `CAVALRY` |  |  |
| 0x53 | 突擊騎兵 | `ASSAULT_CAVALRY` |  |  |
| 0x54 | 地獄騎士 | `HELL_KNIGHT` |  |  |
| 0x55 | 黑暗騎士 | `DARK_KNIGHT` |  |  |
| 0x56 | 龍騎士 | `DRAGON_KNIGHT` |  |  |
| 0x57 | 弓箭手 | `ARCHER` |  |  |
| 0x58 | 黑暗射手 | `DARK_ARCHER` |  |  |
| 0x59 | 狙擊手 | `SNIPER` |  |  |
| 0x5A | 魔法師 | `MAGICIAN` |  |  |
| 0x5B | 黑暗法師 | `DARK_MAGE` |  |  |
| 0x5C | 巫師 | `SORCERER` |  |  |
| 0x5D | 僧侶 | `CLERIC` |  |  |
| 0x5E | 黑暗僧侶 | `DARK_CLERIC` |  |  |
| 0x5F | 大祭師 | `HIGH_PRIEST` |  |  |
| 0x60 | 盜賊 | `THIEF` |  |  |
| 0x61 | 盜賊頭目 | `THIEF_BOSS` |  |  |
| 0x62 | 影之忍者 | `SHADOW_NINJA` |  |  |
| 0x63 | 黑暗殺手 | `DARK_ASSASSIN` |  |  |
| 0x64 | 武術家 | `MARTIAL_ARTIST` |  |  |
| 0x65 | 黑暗鬥士 | `DARK_GLADIATOR` |  |  |
| 0x66 | 獸人 | `ORC` |  |  |
| 0x67 | 獸人隊長 | `ORC_CAPTAIN` | src: orc_leader (fd2_chapter_event_handler_25__ch12_orc_leader_defeat) |  |
| 0x68 | 火龍 | `FIRE_DRAGON` |  | ch25 以友軍、ch29 以敵軍出場 |
| 0x69 | 雷龍 | `THUNDER_DRAGON` |  |  |
| 0x6A | 龍人戰士 | `DRAGONKIN_WARRIOR` |  |  |
| 0x6B | 龍人法師 | `DRAGONKIN_MAGE` |  |  |
| 0x6C | 魔鬼 | `DEVIL` |  |  |
| 0x6D | 惡魔 | `DEMON` |  |  |
| 0x6E | 大惡魔 | `ARCHDEMON` |  |  |
| 0x6F | 機甲兵 | `MECH_SOLDIER` |  |  |
| 0x70 | 機甲突擊兵 | `MECH_ASSAULT_TROOPER` | KB: 機甲射手 (chapters/chapter_23.md 等) | 章節文件與 72 名稱互換 |
| 0x71 | 光束砲座 | `BEAM_TURRET` | KB: 光束炮座 (chapters/chapter_27.md 等) | 遊戲字模為砲 |
| 0x72 | 機甲射手 | `MECH_GUNNER` | KB: 機甲突擊兵 (chapters/chapter_23.md 等) | 章節文件與 70 名稱互換 |
| 0x73 | 機甲守衛 | `MECH_GUARD` |  |  |
| 0x74 | 機甲隊長 | `MECH_CAPTAIN` |  |  |
| 0x75 | 卡特那 | `KATNA` |  | 自訂拼寫；只以敵方出場（序章第二個場景、ch5） |
| 0x76 | 萊汀 | `LAITEN_ENEMY` |  | 自訂拼寫；與角色 0x06 同名，敵方版本（ch6,9） |
| 0x77 | 薩卡 | `SAKA` |  | 自訂拼寫；只以敵方出場（ch15） |
| 0x78 | 瑪爾 | `MARL` |  | 自訂拼寫；只以敵方出場（序章第二個場景、ch21） |
| 0x79 | 沼澤怪物 | `SWAMP_MONSTER` |  |  |
| 0x7A | 地魔神 | `EARTH_FIEND` |  | 魔神 一律譯 FIEND |
| 0x7B | 水魔神 | `WATER_FIEND` |  | 對白另稱冰魔神（ch17） |
| 0x7C | 風魔神 | `WIND_FIEND` |  |  |
| 0x7D | 火魔神 | `FIRE_FIEND` |  |  |
| 0x7E | 空魔神 | `SKY_FIEND` |  |  |
| 0x7F | 暗黑龍 | `DARK_DRAGON` |  |  |
| 0x80 | （空白） | `WEAPON_SHOP_SPEAKER` |  | 名稱頁空白；未出場；頭像是武器店的說話者 |
| 0x81 | （空白） | `TAVERN_SPEAKER` |  | 名稱頁空白；未出場；頭像是酒店的說話者 |
| 0x82 | （空白） | `ITEM_SHOP_SPEAKER` |  | 名稱頁空白；未出場；頭像是道具店的說話者 |
| 0x83 | （空白） | `CHURCH_SPEAKER` |  | 名稱頁空白；未出場；頭像是教會的說話者 |
| 0x84 | （空白） | `MYSTERY_SHOP_SPEAKER` |  | 名稱頁空白；未出場；頭像是神秘商店的說話者 |
| 0x85 | 女村民 | `VILLAGER_FEMALE` | KB: 男村民 (chapters/chapter_02.md) | 章節文件與 86 名稱互換 |
| 0x86 | 男村民 | `VILLAGER_MALE` | KB: 女村民 (chapters/chapter_02.md) | 章節文件與 85 名稱互換 |
| 0x87 | 卡納恩三世 | `CANAAN_III` |  | 西方原名 + 羅馬數字世代；以 NPC 陣營出場（ch10，被俘的國王） |

## 種族（race_id）

共 10 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x01 | 人類 | `HUMAN` |  |  |
| 0x02 | 精靈 | `ELF` |  | 精靈 作種族譯 ELF |
| 0x03 | 豹人 | `LEOPARDFOLK` |  |  |
| 0x04 | 龍人 | `DRAGONKIN` |  |  |
| 0x05 | 魔族 | `DEMON` |  |  |
| 0x06 | 機械 | `MACHINE` |  |  |
| 0x07 | 元素 | `ELEMENTAL` |  |  |
| 0x08 | 獸人 | `ORC` |  |  |
| 0x09 | 其他 | `OTHER` |  |  |
| 0x0A | 龍 | `DRAGON` |  |  |

## 職業（job_id）

共 29 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 龍 | `DRAGON` |  | 無單位使用此 job_id |
| 0x01 | 劍士 | `SWORDSMAN` |  |  |
| 0x02 | 戰士 | `WARRIOR` |  |  |
| 0x03 | 騎士 | `KNIGHT` |  |  |
| 0x04 | 弓兵 | `ARCHER` |  |  |
| 0x05 | 法師 | `MAGE` |  |  |
| 0x06 | 僧侶 | `CLERIC` |  |  |
| 0x07 | 盜賊 | `THIEF` |  |  |
| 0x08 | 武者 | `FIGHTER` |  |  |
| 0x09 | 劍聖 | `SWORD_MASTER` |  |  |
| 0x0A | 聖戰士 | `HOLY_WARRIOR` |  |  |
| 0x0B | 聖騎士 | `HOLY_KNIGHT` |  |  |
| 0x0C | 狙擊手 | `SNIPER` |  |  |
| 0x0D | 大法師 | `ARCHMAGE` |  |  |
| 0x0E | 祭師 | `PRIEST` |  |  |
| 0x0F | 龍劍士 | `DRAGON_SWORDSMAN` |  |  |
| 0x10 | 鬥士 | `GLADIATOR` |  |  |
| 0x11 | 英雄 | `HERO` |  |  |
| 0x12 | 魔戰士 | `MAGIC_WARRIOR` |  |  |
| 0x13 | 龍騎士 | `DRAGON_KNIGHT` |  |  |
| 0x14 | 神射手 | `SHARPSHOOTER` |  |  |
| 0x15 | 召喚師 | `SUMMONER` |  |  |
| 0x16 | 聖者 | `SAINT` |  |  |
| 0x17 | 忍者 | `NINJA` |  |  |
| 0x18 | 武聖 | `WAR_SAINT` |  |  |
| 0x19 | 機兵 | `MECH` |  |  |
| 0x1A | ？？？ | `UNKNOWN` |  | 名稱表顯示 ？？？；火龍、雷龍、暗黑龍、魔鬼、惡魔（6D）、大惡魔與五個魔神使用，沒有名稱的單位 80–83 也是這個編號 |
| 0x1B | 　　 | `BLANK` |  | 名稱頁是兩個全形空白；女村民、男村民、卡納恩三世使用 |
| 0x1C | ？？？ | `UNKNOWN_1C` |  | 名稱表顯示 ？？？；沼澤怪物、達克塞使用 |

## 道具（item_id）

共 215 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 短劍 | `SHORT_SWORD` |  |  |
| 0x01 | 闊劍 | `BROADSWORD` |  |  |
| 0x02 | 長劍 | `LONG_SWORD` |  |  |
| 0x03 | 巨劍 | `GREAT_SWORD` |  |  |
| 0x04 | 黑暗劍 | `DARK_SWORD` |  |  |
| 0x05 | 戰士劍 | `WARRIOR_SWORD` |  |  |
| 0x06 | 巨魔劍 | `TROLL_SWORD` |  | 巨魔 譯 troll |
| 0x07 | 斬鐵劍 | `IRONCUT_SWORD` |  |  |
| 0x08 | 流水劍 | `FLOWING_WATER_SWORD` |  |  |
| 0x09 | 大地之劍 | `EARTH_SWORD` |  |  |
| 0x0A | 龍神劍 | `DRAGON_GOD_SWORD` |  |  |
| 0x0B | 炎龍劍 | `FLAME_DRAGON_SWORD` |  | 炎龍 譯 flame dragon（與法術 02 同譯） |
| 0x0C | 小刀 | `KNIFE` |  |  |
| 0x0D | 匕首 | `DAGGER` |  |  |
| 0x0E | 淬毒刀 | `POISON_BLADE` |  |  |
| 0x0F | 盜賊匕首 | `THIEF_DAGGER` |  |  |
| 0x10 | 暗殺刀 | `ASSASSIN_BLADE` |  |  |
| 0x11 | 護手刀 | `GUARD_BLADE` |  |  |
| 0x12 | 忍者刀 | `NINJA_BLADE` |  |  |
| 0x13 | 地獄刀 | `HELL_BLADE` |  |  |
| 0x14 | 刺矛 | `PIKE` |  |  |
| 0x15 | 騎槍 | `LANCE` |  |  |
| 0x16 | 長戟 | `LONG_HALBERD` |  |  |
| 0x17 | 先鋒矛 | `VANGUARD_SPEAR` |  |  |
| 0x18 | 斬馬刀 | `HORSE_SLAYER` |  | 斬馬刀，屬槍類 |
| 0x19 | 惡魔之矛 | `DEMON_SPEAR` |  |  |
| 0x1A | 黃金之戟 | `GOLDEN_HALBERD` |  |  |
| 0x1B | 龍之槍 | `DRAGON_LANCE` |  |  |
| 0x1C | 破魔槍 | `EVILBANE_LANCE` |  |  |
| 0x1D | 戰神戟 | `WAR_GOD_HALBERD` |  |  |
| 0x1E | 聖之槍 | `HOLY_LANCE` |  |  |
| 0x1F | 巨神戟 | `TITAN_HALBERD` |  | 巨神 譯 titan |
| 0x20 | 手斧 | `HAND_AXE` |  |  |
| 0x21 | 迴旋斧 | `BOOMERANG_AXE` |  |  |
| 0x22 | 戰斧 | `BATTLE_AXE` |  |  |
| 0x23 | 戰鎚 | `WAR_HAMMER` |  |  |
| 0x24 | 巨斧 | `GREAT_AXE` |  |  |
| 0x25 | 血之斧 | `BLOOD_AXE` |  |  |
| 0x26 | 閃電鎚 | `LIGHTNING_HAMMER` |  |  |
| 0x27 | 狂暴之斧 | `BERSERK_AXE` |  |  |
| 0x28 | 光之斧 | `LIGHT_AXE` |  |  |
| 0x29 | 力量之斧 | `POWER_AXE` |  |  |
| 0x2A | 大地之鎚 | `EARTH_HAMMER` |  |  |
| 0x2B | 魔神斧 | `FIEND_AXE` |  | 魔神 一律譯 FIEND |
| 0x2C | 短弓 | `SHORT_BOW` |  |  |
| 0x2D | 長弓 | `LONG_BOW` |  |  |
| 0x2E | 黑暗弓 | `DARK_BOW` |  |  |
| 0x2F | 巨弓 | `GREAT_BOW` |  |  |
| 0x30 | 精靈弓 | `ELVEN_BOW` |  |  |
| 0x31 | 狙擊弓 | `SNIPER_BOW` |  |  |
| 0x32 | 封魔弓 | `SEALING_BOW` |  | 封魔弓 |
| 0x33 | 風神弓 | `WIND_GOD_BOW` |  |  |
| 0x34 | 長棍 | `QUARTERSTAFF` |  |  |
| 0x35 | 釘頭鎚 | `SPIKED_MACE` |  |  |
| 0x36 | 巨鎚 | `GREAT_MACE` |  |  |
| 0x37 | 槤枷 | `FLAIL` |  |  |
| 0x38 | 魔法杖 | `MAGIC_STAFF` |  |  |
| 0x39 | 封咒杖 | `SILENCE_STAFF` |  | 封咒 與法術 SILENCE 同譯 |
| 0x3A | 力之杖 | `POWER_STAFF` |  |  |
| 0x3B | 黑暗杖 | `DARK_STAFF` |  |  |
| 0x3C | 龍之杖 | `DRAGON_STAFF` |  |  |
| 0x3D | 光之杖 | `LIGHT_STAFF` |  |  |
| 0x3E | 鐵指套 | `IRON_KNUCKLES` |  |  |
| 0x3F | 鐵爪 | `IRON_CLAW` |  |  |
| 0x40 | 皇帝指環 | `EMPEROR_KNUCKLE` |  | 爪類的 指環 譯 knuckle |
| 0x41 | 毒爪 | `POISON_CLAW` |  |  |
| 0x42 | 殭屍爪 | `ZOMBIE_CLAW` |  |  |
| 0x43 | 碎岩爪 | `ROCKBREAKER_CLAW` |  |  |
| 0x44 | 金鋼指環 | `ADAMANT_KNUCKLE` |  | 金鋼 譯 adamant |
| 0x45 | 裂刃爪 | `RENDING_CLAW` |  |  |
| 0x46 | 巨神指環 | `TITAN_KNUCKLE` |  |  |
| 0x47 | 魔龍爪 | `DEMON_DRAGON_CLAW` |  |  |
| 0x48 | 威力手臂 | `POWER_ARM` |  |  |
| 0x49 | 金鋼手臂 | `ADAMANT_ARM` |  |  |
| 0x4A | 雷神手臂 | `THUNDER_GOD_ARM` |  |  |
| 0x4B | 衝擊手臂 | `IMPACT_ARM` |  |  |
| 0x4C | 光束劍 | `BEAM_SWORD` |  |  |
| 0x4D | 狙擊槍 | `SNIPER_RIFLE` |  |  |
| 0x4E | 光束槍 | `BEAM_GUN` |  |  |
| 0x4F | 光束炮 | `BEAM_CANNON` |  | 遊戲字模為炮 |
| 0x50 | 拳頭 | `FIST` |  | 地魔神的天生武器（ch10） |
| 0x51 | 利爪 | `TALON` |  |  |
| 0x52 | 觸手 | `TENTACLE` |  |  |
| 0x53 | 巨岩手臂 | `BOULDER_ARM` |  |  |
| 0x54 | 激水炮 | `WATER_CANNON` |  | 遊戲字模為炮；水魔神的天生武器（ch17,30） |
| 0x55 | 風牙斬 | `WIND_FANG` |  |  |
| 0x56 | 魔燄波 | `DEMON_FLAME_WAVE` |  |  |
| 0x57 | 空雷震 | `SKY_THUNDER_QUAKE` |  |  |
| 0x58 | 聖者之戒 | `SAINTS_RING` |  |  |
| 0x59 | 勇者徽章 | `HERO_BADGE` |  |  |
| 0x5A | 精靈契印 | `SPIRIT_PACT_SEAL` |  | 精靈 在此取 spirit（悠妮轉職召喚師的道具） |
| 0x5B | 領悟之書 | `BOOK_OF_INSIGHT` |  |  |
| 0x5C | 心眼之書 | `MIND_EYE_BOOK` |  |  |
| 0x5D | 白金徽章 | `PLATINUM_BADGE` |  |  |
| 0x5E | 生命之實 | `LIFE_FRUIT` |  |  |
| 0x5F | 魔力水晶 | `MANA_CRYSTAL` |  |  |
| 0x60 | 風精之羽 | `WIND_SPIRIT_FEATHER` |  |  |
| 0x61 | 十字弓 | `CROSSBOW` |  |  |
| 0x62 | 水晶弓 | `CRYSTAL_BOW` |  |  |
| 0x63 | 雷神鞭 | `THUNDER_GOD_WHIP` |  |  |
| 0x64 | 天空之鑰 | `SKY_KEY` |  |  |
| 0x65 | 傳送法杖 | `TELEPORT_STAFF` |  |  |
| 0x66 | 修理套件 | `REPAIR_KIT` |  |  |
| 0x67 | 火燄 | `FLAME` |  | 遊戲字模為燄 |
| 0x68 | 火神弓 | `FIRE_GOD_BOW` |  |  |
| 0x69 | 鬥神指環 | `BATTLE_GOD_KNUCKLE` |  |  |
| 0x6A | 冰燄 | `ICE_FLAME` |  | 遊戲字模為燄 |
| 0x6B | 黑暗波 | `DARK_WAVE` |  |  |
| 0x6C | （空白） | `UNUSED_6C` |  | 名稱頁空白 |
| 0x6D | （空白） | `UNUSED_6D` |  | 名稱頁空白 |
| 0x6E | （空白） | `UNUSED_6E` |  | 名稱頁空白 |
| 0x6F | （空白） | `UNUSED_6F` |  | 名稱頁空白 |
| 0x70 | （空白） | `UNUSED_70` |  | 名稱頁空白 |
| 0x71 | （空白） | `UNUSED_71` |  | 名稱頁空白 |
| 0x72 | （空白） | `UNUSED_72` |  | 名稱頁空白 |
| 0x73 | （空白） | `UNUSED_73` |  | 名稱頁空白 |
| 0x74 | （空白） | `UNUSED_74` |  | 名稱頁空白 |
| 0x75 | （空白） | `UNUSED_75` |  | 名稱頁空白 |
| 0x76 | （空白） | `UNUSED_76` |  | 名稱頁空白 |
| 0x77 | （空白） | `UNUSED_77` |  | 名稱頁空白 |
| 0x78 | （空白） | `UNUSED_78` |  | 名稱頁空白 |
| 0x79 | （空白） | `UNUSED_79` |  | 名稱頁空白 |
| 0x7A | （空白） | `UNUSED_7A` |  | 名稱頁空白 |
| 0x7B | 巨岩鎧 | `BOULDER_ARMOR` |  |  |
| 0x7C | 魔神甲 | `FIEND_ARMOR` |  |  |
| 0x7D | 11 | `PLACEHOLDER_7D` |  | 名稱頁為佔位字串「11」 |
| 0x7E | 22 | `PLACEHOLDER_7E` |  | 名稱頁為佔位字串「22」 |
| 0x7F | 魔岩鎧 | `DEMON_ROCK_ARMOR` |  |  |
| 0x80 | 布衣 | `CLOTHES` |  |  |
| 0x81 | 旅行裝 | `TRAVEL_CLOTHES` |  |  |
| 0x82 | 精靈披風 | `ELVEN_CLOAK` |  |  |
| 0x83 | 元素護體 | `ELEMENTAL_WARD` |  |  |
| 0x84 | 皮甲 | `LEATHER_ARMOR` |  |  |
| 0x85 | 硬皮甲 | `HARD_LEATHER_ARMOR` |  |  |
| 0x86 | 夜行裝 | `NIGHT_SUIT` |  |  |
| 0x87 | 魔法皮甲 | `MAGIC_LEATHER_ARMOR` |  |  |
| 0x88 | 盜賊之衣 | `THIEF_GARB` |  |  |
| 0x89 | 忍者裝 | `NINJA_GARB` |  |  |
| 0x8A | 潛行服 | `STEALTH_SUIT` |  |  |
| 0x8B | 神祕裝 | `MYSTIC_GARB` |  |  |
| 0x8C | 暗殺服 | `ASSASSIN_GARB` |  |  |
| 0x8D | 黑暗之衣 | `DARK_GARB` |  |  |
| 0x8E | 惡魔皮甲 | `DEMON_LEATHER_ARMOR` |  |  |
| 0x8F | 雷神服 | `THUNDER_GOD_GARB` |  |  |
| 0x90 | 環狀甲 | `RING_MAIL` |  |  |
| 0x91 | 鎖子甲 | `CHAIN_MAIL` |  |  |
| 0x92 | 鱗甲 | `SCALE_MAIL` |  |  |
| 0x93 | 連環鋼甲 | `LINKED_STEEL_MAIL` |  |  |
| 0x94 | 合金鎖甲 | `ALLOY_CHAIN_MAIL` |  |  |
| 0x95 | 魔法鱗甲 | `MAGIC_SCALE_MAIL` |  |  |
| 0x96 | 血環甲 | `BLOOD_RING_MAIL` |  |  |
| 0x97 | 金鋼鎖甲 | `ADAMANT_CHAIN_MAIL` |  |  |
| 0x98 | 黑暗鱗甲 | `DARK_SCALE_MAIL` |  |  |
| 0x99 | 力量鎖甲 | `POWER_CHAIN_MAIL` |  |  |
| 0x9A | 惡魔鱗甲 | `DEMON_SCALE_MAIL` |  |  |
| 0x9B | 龍鱗甲 | `DRAGON_SCALE_MAIL` |  |  |
| 0x9C | 鎧甲 | `PLATE_ARMOR` |  |  |
| 0x9D | 銀鎧甲 | `SILVER_PLATE` |  |  |
| 0x9E | 魔法鎧甲 | `MAGIC_PLATE` |  |  |
| 0x9F | 重鎧甲 | `HEAVY_PLATE` |  |  |
| 0xA0 | 地獄鎧甲 | `HELL_PLATE` |  |  |
| 0xA1 | 聖鎧甲 | `HOLY_PLATE` |  |  |
| 0xA2 | 大地鎧甲 | `EARTH_PLATE` |  |  |
| 0xA3 | 龍神鎧甲 | `DRAGON_GOD_PLATE` |  |  |
| 0xA4 | 長袍 | `ROBE` |  |  |
| 0xA5 | 法師袍 | `MAGE_ROBE` |  |  |
| 0xA6 | 僧侶袍 | `CLERIC_ROBE` |  |  |
| 0xA7 | 祭司袍 | `PRIEST_ROBE` | KB: 祭師袍 (chapters/chapter_09.md、chapter_10.md) | 遊戲字模為祭司袍 |
| 0xA8 | 聖者袍 | `SAINT_ROBE` |  |  |
| 0xA9 | 霧之袍 | `MIST_ROBE` |  |  |
| 0xAA | 黑暗之袍 | `DARK_ROBE` |  |  |
| 0xAB | 天之袍 | `HEAVEN_ROBE` |  |  |
| 0xAC | 武道服 | `MARTIAL_ARTS_GI` |  |  |
| 0xAD | 武鬥裝 | `FIGHTING_GARB` |  |  |
| 0xAE | 鬥士服 | `GLADIATOR_GARB` |  |  |
| 0xAF | 武者鎧甲 | `FIGHTER_ARMOR` |  | 武者 與職業 FIGHTER 同譯 |
| 0xB0 | 妖魔鬥服 | `DEMONIC_BATTLE_GARB` |  |  |
| 0xB1 | 武神護甲 | `MARTIAL_GOD_ARMOR` | KB: 武神鬥服 (chapters/chapter_26.md) | 遊戲名稱為武神護甲；武神 譯 martial god，與 戰神 WAR_GOD 區隔 |
| 0xB2 | 戰鬥裝甲 | `COMBAT_ARMOR` |  |  |
| 0xB3 | 突擊裝甲 | `ASSAULT_ARMOR` |  |  |
| 0xB4 | 重裝甲 | `HEAVY_ARMOR` |  |  |
| 0xB5 | 特殊裝甲 | `SPECIAL_ARMOR` |  |  |
| 0xB6 | 硬皮 | `HARD_HIDE` |  |  |
| 0xB7 | 青色硬皮 | `BLUE_HIDE` |  |  |
| 0xB8 | 龍鱗 | `DRAGON_SCALES` |  |  |
| 0xB9 | 勒皮 | `TANNED_HIDE` |  | 沒有單位攜帶，沒有拾取點，商店也不賣；推論「勒」是「鞣」之誤（未證實） |
| 0xBA | 虛無護甲 | `VOID_ARMOR` |  |  |
| 0xBB | 王袍 | `ROYAL_ROBE` |  |  |
| 0xBC | 鬥士護甲 | `GLADIATOR_ARMOR` |  |  |
| 0xBD | 地之袍 | `EARTH_ROBE` |  |  |
| 0xBE | 水之袍 | `WATER_ROBE` |  |  |
| 0xBF | 大地裝甲 | `EARTH_ARMOR` |  |  |
| 0xC0 | 藥草 | `HERB` | KB: 草藥 (chapters/) | 遊戲名稱為藥草 |
| 0xC1 | 回復劑 | `RESTORATIVE` |  |  |
| 0xC2 | 再生藥 | `REGEN_MEDICINE` |  |  |
| 0xC3 | 神聖之水 | `HOLY_WATER` |  |  |
| 0xC4 | 解毒劑 | `ANTIDOTE` |  |  |
| 0xC5 | 退麻劑 | `ANTI_PARALYTIC` | KB: 退麻藥 (chapters/) | 遊戲名稱為退麻劑 |
| 0xC6 | 力量藥水 | `POWER_POTION` |  |  |
| 0xC7 | 耐力藥水 | `STAMINA_POTION` |  |  |
| 0xC8 | 速度藥水 | `SPEED_POTION` |  |  |
| 0xC9 | 綠寶石 | `EMERALD` |  |  |
| 0xCA | 紅寶石 | `RUBY` |  |  |
| 0xCB | 藍寶石 | `SAPPHIRE` |  |  |
| 0xCC | 鑽石 | `DIAMOND` |  |  |
| 0xCD | 飛龍卵 | `WYVERN_EGG` |  |  |
| 0xCE | 魔法水 | `MAGIC_WATER` |  |  |
| 0xCF | 水晶粒 | `CRYSTAL_SHARD` |  |  |
| 0xD0 | 控制中樞 | `CONTROL_CORE` |  |  |
| 0xD1 | 黃金徽章 | `GOLD_BADGE` |  |  |
| 0xD2 | 星之眼 | `STAR_EYE` |  |  |
| 0xD3 | 光之眼 | `LIGHT_EYE` |  |  |
| 0xD4 | 暗之眼 | `DARK_EYE` |  |  |
| 0xD5 | 冰之眼 | `ICE_EYE` |  |  |
| 0xD6 | 火之眼 | `FIRE_EYE` |  |  |

## 法術（spell_id）

共 36 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 火炎術 | `FIRE` |  |  |
| 0x01 | 烈炎術 | `BLAZE` |  |  |
| 0x02 | 炎龍術 | `FLAME_DRAGON` |  | 炎龍 譯 flame dragon（與道具 0B 同譯） |
| 0x03 | 天火術 | `SKYFIRE` |  |  |
| 0x04 | 電擊術 | `SHOCK` |  |  |
| 0x05 | 落雷術 | `THUNDERBOLT` |  |  |
| 0x06 | 轟雷術 | `THUNDERCLAP` |  |  |
| 0x07 | 神雷術 | `DIVINE_THUNDER` |  |  |
| 0x08 | 聖光彈 | `HOLY_BOLT` |  |  |
| 0x09 | 咒殺術 | `DEATH_CURSE` |  | 95 初版名稱為咒　殺（中間是全形空格） |
| 0x0A | 碎岩術 | `STONE_BREAK` |  |  |
| 0x0B | 地震術 | `EARTHQUAKE` |  |  |
| 0x0C | 裂地術 | `FISSURE` |  |  |
| 0x0D | 治療術 | `HEAL` |  |  |
| 0x0E | 回復術 | `RECOVER` |  |  |
| 0x0F | 再生術 | `REGENERATE` |  |  |
| 0x10 | 神恩術 | `DIVINE_GRACE` |  |  |
| 0x11 | 魔刃術 | `MAGIC_BLADE` |  | 95 初版名稱為攻擊術 |
| 0x12 | 魔鎧術 | `MAGIC_ARMOR` |  | 95 初版名稱為防禦術 |
| 0x13 | 風行術 | `HASTE` |  | 95 初版名稱為速度術 |
| 0x14 | 解毒術 | `CURE_POISON` |  |  |
| 0x15 | 袪麻術 | `CURE_PARALYSIS` | KB: 祛麻 (program_info/spell.md) | 遊戲字模為袪麻術 |
| 0x16 | 封咒術 | `SILENCE` |  |  |
| 0x17 | 傳送術 | `TELEPORT` |  |  |
| 0x18 | 破龍擊 | `DRAGON_BREAKER` |  | 劍技（索爾） |
| 0x19 | 行動術 | `REACTIVATE` |  | 使行動過的人再次行動 |
| 0x1A | 毒擊術 | `POISON_STRIKE` |  | 95 初版名稱為施毒術 |
| 0x1B | 麻庳術 | `PARALYZE` |  | 遊戲字模為麻庳術 |
| 0x1C | 淒煌斬 | `BLEAK_RADIANCE_SLASH` |  | 劍技（羅德曼） |
| 0x1D | 熾炎刀 | `BLAZING_BLADE` |  | 劍技（鐵諾） |
| 0x1E | 音速刃 | `SONIC_BLADE` |  | 劍技（蜜蒂） |
| 0x1F | （空白） | `UNUSED_1F` |  | 名稱頁空白 |
| 0x20 | 熾天使 | `SERAPH` |  | 召喚 |
| 0x21 | 風妖精 | `SYLPH` |  | 召喚 |
| 0x22 | 破壞神 | `DESTROYER` |  | 召喚 |
| 0x23 | 暗邪鬼 | `DARK_WRAITH` |  | 召喚；鬼 譯 wraith，FIEND 專屬 魔神 |

## 章節（chapter_id；中文為場景副標）

共 30 筆。

| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|---|
| 0x00 | 孤島 | `CH01` |  | Lonely Island；攻略本的章名是初試身手 |
| 0x01 | 羅德鎮 | `CH02` |  | Rhode Town |
| 0x02 | 往塞拉村途中 | `CH03` |  | On the Way to Sera Village |
| 0x03 | 塞拉村前 | `CH04` |  | Before Sera Village |
| 0x04 | 塞拉村 | `CH05` |  | Sera Village |
| 0x05 | 普里茲港 | `CH06` |  | Pritz Port |
| 0x06 | 往王城的途中 | `CH07` |  | On the Way to the Royal Castle |
| 0x07 | 王城前的戰鬥 | `CH08` |  | Battle Before the Royal Castle |
| 0x08 | 騎士的抉擇 | `CH09` |  | The Knight's Choice |
| 0x09 | 洞窟中的激戰 | `CH10` |  | Fierce Battle in the Cave |
| 0x0A | 幻之森林 | `CH11` |  | Phantom Forest |
| 0x0B | 北山道 | `CH12` |  | North Mountain Road；北山道 為描述性地名 |
| 0x0C | 哈斯米爾之戰 | `CH13` |  | Battle of Hasmir |
| 0x0D | 平原的會戰 | `CH14` |  | Battle on the Plains；平原 不是專有名詞 |
| 0x0E | 拉卡湖的激戰 | `CH15` |  | Fierce Battle at Laka Lake |
| 0x0F | 冰原之戰 | `CH16` |  | Battle on the Ice Field |
| 0x10 | 血與冰之刃 | `CH17` |  | Blade of Blood and Ice |
| 0x11 | 遙遠的彼岸 | `CH18` |  | The Distant Shore |
| 0x12 | 黑暗中的狙擊 | `CH19` |  | Sniping in the Dark |
| 0x13 | 死亡般的沈寂 | `CH20` |  | Deathly Silence |
| 0x14 | 亞述森林 | `CH21` |  | Assyria Forest |
| 0x15 | 遠古的呼喚 | `CH22` |  | Call of the Ancients；攻略本的章名是遠古呼喚 |
| 0x16 | 向天空之旅 | `CH23` |  | Journey to the Sky |
| 0x17 | 在天空的彼方 | `CH24` |  | Beyond the Sky |
| 0x18 | 火焰的審判 | `CH25` |  | Judgment of Flame |
| 0x19 | 未知的迴廊 | `CH26` |  | The Unknown Corridor |
| 0x1A | 命運的交會點 | `CH27` |  | Crossroads of Fate |
| 0x1B | 探索者 | `CH28` |  | The Seeker |
| 0x1C | 無邊的黑暗之中 | `CH29` |  | In the Boundless Darkness |
| 0x1D | 傳說的終章 | `CH30` |  | Final Chapter of the Legend；攻略本的章名是傳說的終章－結局 |

## 地名與組織（對白與副標）

共 33 筆。

| 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |
|---|---|---|---|
| 馬拉大陸 | `MALA_CONTINENT` |  | 自訂拼寫 + 類別字意譯；序章、ch1,2,17,22,29,30、結局 |
| 亞克斯王國 | `AKES_KINGDOM` |  | 自訂拼寫 + 類別字意譯；ch1,2,6,8,10、結局；王城 = AKES_ROYAL_CASTLE |
| 羅特帝亞王國 | `ROTEDIA_KINGDOM` |  | 自訂拼寫；序章；ch16,18,27,29,30 與結局只稱羅特帝亞 |
| 羅德鎮 | `RHODE_TOWN` |  | 自訂拼寫；ch2 副標與對白 |
| 塞拉村 | `SERA_VILLAGE` |  | 自訂拼寫；ch3–5 副標；ch3,4 的對白另作賽拉村 |
| 普里茲港 | `PRITZ_PORT` |  | 自訂拼寫；ch6 副標；ch5–7,9 對白 |
| 維克勒城 | `VICKLE_CASTLE` |  | 自訂拼寫；ch6 |
| 哈斯米爾 | `HASMIR` | KB: 哈斯米爾鎮 (chapters/chapter_13.md) | 自訂拼寫；精靈族的都城；ch13 副標；ch12–15,20 對白、結局 |
| 拉卡湖 | `LAKA_LAKE` |  | 自訂拼寫；ch15 副標；ch14 對白 |
| 蘭迪平原 | `LANDI_PLAIN` |  | 自訂拼寫；ch13,15 |
| 史威特平原 | `SWITT_PLAIN` |  | 自訂拼寫；ch17,18 |
| 艾斯島 | `ICE_ISLAND` |  | 艾斯 為 ice 音譯；ch15,16；ch15,17 的對白另稱冰島 |
| 亞述森林 | `ASSYRIA_FOREST` |  | 西方原名；ch21 副標；ch20,21 對白 |
| 愛爾夫森林 | `ELF_FOREST` |  | 愛爾夫 為 elf 音譯（貝克威的故鄉、精靈族居地）；ch11（另作艾爾夫森林） |
| 幻之森林 | `PHANTOM_FOREST` |  | 描述性地名意譯；ch11 副標 |
| 迷霧森林 | `MISTY_FOREST` |  | 描述性；ch11 |
| 黑森林 | `BLACK_FOREST` |  | 描述性；ch11,15,17,19、結局 |
| 北森林 | `NORTH_FOREST` |  | 描述性；ch12 |
| 精靈都城 | `ELF_CAPITAL` |  | 描述性；ch12；指哈斯米爾（另稱精靈城鎮） |
| 北山道 | `NORTH_MOUNTAIN_ROAD` |  | 描述性；ch12 副標 |
| 黑暗沼澤 | `DARK_SWAMP` |  | 描述性；ch18 |
| 死之沼澤 | `DEATH_SWAMP` |  | 描述性；ch19,20（ch19 另作死亡沼澤） |
| 冰原 | `ICE_FIELD` |  | 描述性；ch16 副標；ch11 對白 |
| 西方高塔 | `WEST_TOWER` |  | 描述性；ch19；就是聖靈之塔 |
| 聖靈之塔 | `HOLY_SPIRIT_TOWER` |  | 描述性；ch19–22 |
| 惡魔之山 | `DEMON_MOUNTAIN` |  | 描述性；ch24 |
| 火焰之谷 | `FLAME_VALLEY` |  | 描述性；ch24 |
| 熔岩洞窟 | `LAVA_CAVE` |  | 描述性；ch25 |
| 黃金城 | `GOLDEN_CITY` |  | 描述性；ch23,25–29、結局（另作黃金之城、黃金的城堡） |
| 第一空中要塞 | `FIRST_SKY_FORTRESS` |  | 描述性；ch26,27,30；就是黃金城 |
| 禁衛軍 | `ROYAL_GUARD` |  | 組織；ch3,9,10,21,23、結局（另作禁衛騎士團） |
| 黑暗軍 | `DARK_ARMY` |  | 組織；ch20,21、結局 |
| 死亡骷髏 | `DEATH_SKULL` |  | 組織；傭兵團；ch18–21 |
