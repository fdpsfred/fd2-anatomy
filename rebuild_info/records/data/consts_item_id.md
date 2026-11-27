# consts_item_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

道具編號是 `inventory_slot` +0x01 `item_id` 的值（0x00–0xD6，共 215 個，`ITEM_COUNT`；名稱取自 assets/proper_nouns.md「道具」）。背包函式都以這個 byte 為道具編號：fd2_add_item_to_inventory 在 0x1BBC7-0x1BBCB 把第 2 個參數寫進第一個空格（`flags` 帶 0x80 的格，0x1BBBF）的 +1；fd2_get_inventory_slot_item_id 在 0x1B749-0x1B74C 以 `MOVZX` 讀 `runtime_char` +0x0A + 2 × 格 + 1；fd2_find_inventory_slot_with_item 在 0x31890-0x3189A 把每一格讀出的值與第 2 個參數（EBP，0x31872）相等比較，找到回傳格號、找不到在 0x318A3 回傳 −1。

本單位把這個空間寫成一個列舉 `enum item_id`，放在 `src/include/common.h`（`inventory_slot` 所在的共用 header；劇情（field）、轉職選單（ui_menu）、表格（table）多個子系統都以字面值使用道具編號），緊接在 `enum item_id_marker`（`ITEM_ID_EMPTY` = 0xFF）之前，Ghidra category `/fd2/common`。

- 215 個道具全部列出，常數名是 `ITEM_` 加對照表的識別字（`ITEM_SHORT_SWORD` = 0x00 … `ITEM_FIRE_EYE` = 0xD6），成員旁的註解寫中文原名。名稱是對照表的封閉事實（FDTXT.DAT 名稱頁），不需要逐個判斷；其他單位之後退回的同類常數可以直接取用，不必再改 header。名稱頁空白的 0x6C–0x7A（`UNUSED_6C`…）與佔位字串的 0x7D、0x7E（`PLACEHOLDER_7D`、`PLACEHOLDER_7E`）也照對照表列出，讓值域連續。
- `ITEM_ID_EMPTY`（0xFF）不併進本列舉：它不是道具，是道具清單中「沒有道具」的記號，已有自己的 `enum item_id_marker`（rest_battle_btl_init 已定案）。`ITEM_COUNT`（table.h 的表格大小列舉）也不動。
- 與既有 `ITEM_` 開頭的名稱沒有衝突（src/ 與 tests/ 現有的是 `ITEM_TYPE_*`、`ITEM_SPECIAL_*`、`ITEM_COUNT`、`ITEM_ID_EMPTY`；本列舉的 `ITEM_SPECIAL_ARMOR` 是道具 0xB5 特殊裝甲，不屬於 `enum item_special` 那一組）。Ghidra 目前只有 `/fd2/common/item_id_marker`，沒有名為 `item_id` 的型別。

本單位候選中使用的值（14 筆全部讀過 asm）：

| 常數 | 值 | 用途與位址 |
| --- | --- | --- |
| `ITEM_SKY_KEY` | 0x64 | fd2_any_char_has_item 的參數（0x247BC fd2_chapter_23_end、0x25184 fd2_chapter_27_end、0x33B3D fd2_chapter_27_init；callee 0x24B14 把它當第 2 個參數傳給 fd2_find_inventory_slot_with_item）；fd2_give_item_to_first_player_char 的參數（0x24222 fd2_chapter_21_end，收齊 6 件收集道具後給予天空之鑰；callee 0x1C257-0x1C259 原樣推給 fd2_add_item_to_inventory 當道具編號） |
| `ITEM_SPIRIT_PACT_SEAL` | 0x5A | fd2_find_inventory_slot_with_item 的第 2 個參數：0x3182E（fd2_build_promotion_candidates_with_targets，0x31829 形態 9 悠妮且持有它時目標改成 0x34）、0x31516（fd2_run_class_promotion_menu_main，0x3150F 目標是 0x34 時以它為要消耗的道具） |
| `ITEM_HERO_BADGE` | 0x59 | fd2_add_item_to_inventory 的第 2 個參數（0x34DFC PUSH 0x59、0x34DFE 推角色、0x34E02 CALL；fd2_chapter_event_handler_08__ch13_first_time） |
| `ITEM_CONTROL_CORE` | 0xD0 | fd2_find_inventory_slot_with_item 的第 2 個參數（0x356F4 PUSH 0xD0、0x356F9 推角色、0x356FD CALL；fd2_chapter_event_handler_3d__ch26_wode_recruit） |
| `ITEM_POWER_POTION` | 0xC6 | fd2_give_item_to_first_player_char 的參數（0x22F9A PUSH 0xC6、0x22F9F CALL；fd2_chapter_02_end） |
| `ITEM_GOLD_BADGE` | 0xD1 | fd2_chapter_21_end 兩個迴圈的道具編號起點：0x2418A、0x241D6 `MOV byte ptr [ESP+0x54],0xD1`，0x241B6、0x24202 讀出後推給 fd2_find_inventory_slot_with_item 當第 2 個參數（0x241BB、0x24207） |
| `(int)(ITEM_FIRE_EYE + 1)` | 0xD7 | 同函式兩個迴圈的道具編號上界（不含）：0x24195／0x241E1 `MOVZX EAX,byte ptr [ESP+0x54]`，0x2419A／0x241E6 `CMP EAX,0xD7`，0x2419F／0x241EB `JGE`；範圍 0xD1～0xD6 是黃金徽章到火之眼 |
| `ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1` | 6 | 同函式的收集件數門檻：EBX 在 0x2413B 清 0，0x241C5 回傳不是 −1 時 0x241CA 加 1，0x241CD `CMP EBX,0x6`／0x241D0 `JNZ 0x242E9`（不等於就顯示第 6 頁） |

- 收集件數 6 的寫法：EBX 數的是「道具 × 角色槽 0～15」的命中次數，不是不同道具的種數；但門檻 6 就是範圍 0xD1～0xD6 的道具數，src/ 與 rest_field_chend2 的設計都以「六件收集道具都在」解讀這個比較（全部命中才進入 0x241D6 的移除迴圈並給予天空之鑰），所以寫成由同一組名稱導出的運算式，不另取常數名。這是設計上的寫法選擇，不改變判斷式；「同一件道具被兩人各持一件」時計數也會增加，這個邊界行為與原版相同（運算式值仍是 6）。
- 起點、上界、件數三者用同一組名稱 `ITEM_GOLD_BADGE`、`ITEM_FIRE_EYE` 表達，與 rest_field_chend2「交出的事項」的建議相同。

### 欄位註明

`inventory_slot.item_id`（common.h，uint8）加上 `/* enum item_id */`：寫入（0x1BBCB `MOV byte ptr [EAX+1],DL`）與讀取（0x1B74C `MOVZX`）都是 1 byte，Ghidra 的 `item_id` 建立成 1 byte。

函式參數 `uint32 item_id`／`int item_id`（fd2_find_inventory_slot_with_item、fd2_add_item_to_inventory、fd2_give_item_to_first_player_char、fd2_any_char_has_item 等）不加註明：參數是 4 byte，Ghidra 的一個 enum 只有一種大小（1 byte），與 consts_char_id、consts_race_id 對 4 byte 參數的處理相同。`char_spawn_record.item_ids`、`character_base.carried_items` 等其他欄位本單位沒有讀它們的 asm，不加註明。

## 型別、長度、邊界與依據

- 值域 0x00–0xD6，1 byte 放得下；列舉沒有負值成員，Watcom 9.5a 把它的常數當無號（src_conventions.md「列舉、旗標與常數」）。
- 號性逐筆：
  - 推入參數的 9 筆（0x22F9A、0x24222、0x247BC、0x25184、0x33B3D、0x31516、0x3182E、0x34DFC、0x356F4）都是 `PUSH imm`，參數型別是 uint32 或 int，常數換名後推入的值相同，號性不影響指令。callee 對道具編號只做相等比較（0x31898 `CMP EAX,EBP`／`JNZ`）或原樣寫入（0x1BBCB）。
  - 0x2418A、0x241D6 的起點是對 `uint8 item_id` 的賦值，值相同。
  - 0x2419A、0x241E6：`item_id`（uint8）零擴展後與 0xD7 比較，跳躍是有號的 `JGE`（0x2419F、0x241EB）。`ITEM_FIRE_EYE + 1` 是無號常數，不轉型時 int 與無號比較會變成無號跳躍，所以寫 `(int)(ITEM_FIRE_EYE + 1)` 維持有號比較。
  - 0x241CD：`collected` 是 int，`JNZ` 是相等比較，號性不影響指令，不必轉型。
- 邊界：本列舉不另定上界常數；道具個數已有 table.h 的 `ITEM_COUNT`（215）。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項（已 commit 與同批的設計紀錄中以 consts_item_id 搜尋）：

1. rest_field_chend2.md「交出的事項」（I:0002418a:1、I:000241d6:1、I:0002419a:1、I:000241e6:1、I:000241cd:1；0x2418A、0x241D6、0x2419A、0x241E6、0x241CD）：成立。讀過 0x2418A-0x241EB 的 asm，起點寫 `ITEM_GOLD_BADGE`，上界寫 `(int)(ITEM_FIRE_EYE + 1)`（依 0x2419F／0x241EB 的有號 `JGE` 加轉型），件數寫 `ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1`。
2. params_util_misc.md「交出的事項」（I:000247bc:0、I:00025184:0、I:00033b3d:0；0x247BC、0x25184、0x33B3D，callee 0x24B20、0x24B2E-0x24B30）：成立，寫 `ITEM_SKY_KEY`；其建議的 `enum item_id` 名稱沿用。同項提到的 src/field/chinit.c 第 1496 行註解中的 `fd2_any_char_has_item(100)` 一併改寫（「套用」第 6 項）；src/util/misc.c 第 76 行的「item 100」也改寫（「套用」第 7 項）。
3. params_ui_menu_status.md「交出的事項」（I:0003182e:0、I:00031516:0、I:000356f4:0、I:00034dfc:0、I:00022f9a:0、I:00024222:0；0x3182E、0x31516、0x356F4、0x34DFC、0x22F9A、0x24222）：成立，依序寫 `ITEM_SPIRIT_PACT_SEAL`、`ITEM_SPIRIT_PACT_SEAL`、`ITEM_CONTROL_CORE`、`ITEM_HERO_BADGE`、`ITEM_POWER_POTION`、`ITEM_SKY_KEY`，與該單位建議的名稱相同。
4. rest_ui_menu_promote.md（同批未 commit）第 9 項提到 0x5A（0x3182E、0x31516）不在該單位候選中、不改：與本單位認領一致，本單位只換 promote.c 中 `0x5a` 這個值，不動該單位要改的 `0x34`（第 473 行）與 −1 比較。
5. rest_util_misc.md（同批未 commit）把 `fd2_any_char_has_item(...)` 所在三行的 `== -1`／`!= -1` 換成 `PARTY_LACKS_ITEM`，並註明引數不論寫成什麼都不動；本單位只換括號內的 `100`，兩者的替換不重疊、順序無關。
6. rest_util_misc.md 第 17 行說明它的回傳值常數不以 `ITEM_` 開頭以免與本列舉混淆：已確認本列舉沒有 `PARTY_` 開頭的成員，沒有衝突，不需動作。

## 重大翻案

- src/ui_menu/promote.c fd2_run_class_promotion_menu_main 的說明註解把轉職時消耗的道具 0x5A 寫成「Sword」，其實是道具 0x5A 精靈契印，悠妮轉職召喚師（形態 0x34）時消耗（0x3150F-0x31516 目標 0x34 時推 0x5A 給 fd2_find_inventory_slot_with_item）。

## 交出的事項

- **第 36 張（逐函式改寫）**：src/ui_menu/promote.c fd2_run_class_promotion_menu_main 說明註解第 6 步的「class_id==0x34 (劍士/Lord direct path)」說錯了形態：0x34 是悠妮（召喚師）`CHAR_YUNI_SUMMONER`（consts_char_id；0x3150F `CMP dword ptr [ESP+0x40],0x34`）。本單位只把同一行的 `Sword(0x5A)` 換成道具名稱（「套用」第 5 項），括號中的形態說明留給該票改寫。
- **第 36 張（逐函式改寫）**：src/field/chend2.c fd2_chapter_21_end 說明註解的「items 0xD1..0xD6」「item 100 (天空之鑰」可改寫成本列舉的名稱（`ITEM_GOLD_BADGE`..`ITEM_FIRE_EYE`、`ITEM_SKY_KEY`）；並補充 0x241CA 的計數是「道具 × 角色槽」的命中次數，同一件道具被多人持有也會計入（0x241A1-0x241CB 對每個道具掃描角色槽 0～15、每次命中加 1）。
- **tests/**：tests/testglob.c 第 1854-1881 行的假函式以 0xD1..0xD6 當測試資料，本單位不改；測試要不要改用常數由維護 tests/ 的工作決定。

## 套用

只把字面值換成常數名、加註明與改註解；FD2.EXE 應逐 byte 不變。行號以 HEAD 為準，已移動時以「函式名加原文」定位。前置單位：無。

1. `src/include/common.h`：檔中還沒有下面這一段，就插在 HEAD 的 `/* Item id that marks an entry without an item in the item lists units are` 這一行（`enum item_id_marker` 的說明註解第一行）之前，後面留一個空行；已有就確認逐字相同後跳過，不同就停下回報 blocked。

```c
/* Item ids 0x00-0xD6 (ITEM_COUNT ids): the values of inventory_slot.item_id
 * (item name page = item_id + GAME_TEXT_ITEM_NAME_BASE). */
enum item_id {
    ITEM_SHORT_SWORD         = 0x00, /* 短劍 */
    ITEM_BROADSWORD          = 0x01, /* 闊劍 */
    ITEM_LONG_SWORD          = 0x02, /* 長劍 */
    ITEM_GREAT_SWORD         = 0x03, /* 巨劍 */
    ITEM_DARK_SWORD          = 0x04, /* 黑暗劍 */
    ITEM_WARRIOR_SWORD       = 0x05, /* 戰士劍 */
    ITEM_TROLL_SWORD         = 0x06, /* 巨魔劍 */
    ITEM_IRONCUT_SWORD       = 0x07, /* 斬鐵劍 */
    ITEM_FLOWING_WATER_SWORD = 0x08, /* 流水劍 */
    ITEM_EARTH_SWORD         = 0x09, /* 大地之劍 */
    ITEM_DRAGON_GOD_SWORD    = 0x0A, /* 龍神劍 */
    ITEM_FLAME_DRAGON_SWORD  = 0x0B, /* 炎龍劍 */
    ITEM_KNIFE               = 0x0C, /* 小刀 */
    ITEM_DAGGER              = 0x0D, /* 匕首 */
    ITEM_POISON_BLADE        = 0x0E, /* 淬毒刀 */
    ITEM_THIEF_DAGGER        = 0x0F, /* 盜賊匕首 */
    ITEM_ASSASSIN_BLADE      = 0x10, /* 暗殺刀 */
    ITEM_GUARD_BLADE         = 0x11, /* 護手刀 */
    ITEM_NINJA_BLADE         = 0x12, /* 忍者刀 */
    ITEM_HELL_BLADE          = 0x13, /* 地獄刀 */
    ITEM_PIKE                = 0x14, /* 刺矛 */
    ITEM_LANCE               = 0x15, /* 騎槍 */
    ITEM_LONG_HALBERD        = 0x16, /* 長戟 */
    ITEM_VANGUARD_SPEAR      = 0x17, /* 先鋒矛 */
    ITEM_HORSE_SLAYER        = 0x18, /* 斬馬刀 */
    ITEM_DEMON_SPEAR         = 0x19, /* 惡魔之矛 */
    ITEM_GOLDEN_HALBERD      = 0x1A, /* 黃金之戟 */
    ITEM_DRAGON_LANCE        = 0x1B, /* 龍之槍 */
    ITEM_EVILBANE_LANCE      = 0x1C, /* 破魔槍 */
    ITEM_WAR_GOD_HALBERD     = 0x1D, /* 戰神戟 */
    ITEM_HOLY_LANCE          = 0x1E, /* 聖之槍 */
    ITEM_TITAN_HALBERD       = 0x1F, /* 巨神戟 */
    ITEM_HAND_AXE            = 0x20, /* 手斧 */
    ITEM_BOOMERANG_AXE       = 0x21, /* 迴旋斧 */
    ITEM_BATTLE_AXE          = 0x22, /* 戰斧 */
    ITEM_WAR_HAMMER          = 0x23, /* 戰鎚 */
    ITEM_GREAT_AXE           = 0x24, /* 巨斧 */
    ITEM_BLOOD_AXE           = 0x25, /* 血之斧 */
    ITEM_LIGHTNING_HAMMER    = 0x26, /* 閃電鎚 */
    ITEM_BERSERK_AXE         = 0x27, /* 狂暴之斧 */
    ITEM_LIGHT_AXE           = 0x28, /* 光之斧 */
    ITEM_POWER_AXE           = 0x29, /* 力量之斧 */
    ITEM_EARTH_HAMMER        = 0x2A, /* 大地之鎚 */
    ITEM_FIEND_AXE           = 0x2B, /* 魔神斧 */
    ITEM_SHORT_BOW           = 0x2C, /* 短弓 */
    ITEM_LONG_BOW            = 0x2D, /* 長弓 */
    ITEM_DARK_BOW            = 0x2E, /* 黑暗弓 */
    ITEM_GREAT_BOW           = 0x2F, /* 巨弓 */
    ITEM_ELVEN_BOW           = 0x30, /* 精靈弓 */
    ITEM_SNIPER_BOW          = 0x31, /* 狙擊弓 */
    ITEM_SEALING_BOW         = 0x32, /* 封魔弓 */
    ITEM_WIND_GOD_BOW        = 0x33, /* 風神弓 */
    ITEM_QUARTERSTAFF        = 0x34, /* 長棍 */
    ITEM_SPIKED_MACE         = 0x35, /* 釘頭鎚 */
    ITEM_GREAT_MACE          = 0x36, /* 巨鎚 */
    ITEM_FLAIL               = 0x37, /* 槤枷 */
    ITEM_MAGIC_STAFF         = 0x38, /* 魔法杖 */
    ITEM_SILENCE_STAFF       = 0x39, /* 封咒杖 */
    ITEM_POWER_STAFF         = 0x3A, /* 力之杖 */
    ITEM_DARK_STAFF          = 0x3B, /* 黑暗杖 */
    ITEM_DRAGON_STAFF        = 0x3C, /* 龍之杖 */
    ITEM_LIGHT_STAFF         = 0x3D, /* 光之杖 */
    ITEM_IRON_KNUCKLES       = 0x3E, /* 鐵指套 */
    ITEM_IRON_CLAW           = 0x3F, /* 鐵爪 */
    ITEM_EMPEROR_KNUCKLE     = 0x40, /* 皇帝指環 */
    ITEM_POISON_CLAW         = 0x41, /* 毒爪 */
    ITEM_ZOMBIE_CLAW         = 0x42, /* 殭屍爪 */
    ITEM_ROCKBREAKER_CLAW    = 0x43, /* 碎岩爪 */
    ITEM_ADAMANT_KNUCKLE     = 0x44, /* 金鋼指環 */
    ITEM_RENDING_CLAW        = 0x45, /* 裂刃爪 */
    ITEM_TITAN_KNUCKLE       = 0x46, /* 巨神指環 */
    ITEM_DEMON_DRAGON_CLAW   = 0x47, /* 魔龍爪 */
    ITEM_POWER_ARM           = 0x48, /* 威力手臂 */
    ITEM_ADAMANT_ARM         = 0x49, /* 金鋼手臂 */
    ITEM_THUNDER_GOD_ARM     = 0x4A, /* 雷神手臂 */
    ITEM_IMPACT_ARM          = 0x4B, /* 衝擊手臂 */
    ITEM_BEAM_SWORD          = 0x4C, /* 光束劍 */
    ITEM_SNIPER_RIFLE        = 0x4D, /* 狙擊槍 */
    ITEM_BEAM_GUN            = 0x4E, /* 光束槍 */
    ITEM_BEAM_CANNON         = 0x4F, /* 光束炮 */
    ITEM_FIST                = 0x50, /* 拳頭 */
    ITEM_TALON               = 0x51, /* 利爪 */
    ITEM_TENTACLE            = 0x52, /* 觸手 */
    ITEM_BOULDER_ARM         = 0x53, /* 巨岩手臂 */
    ITEM_WATER_CANNON        = 0x54, /* 激水炮 */
    ITEM_WIND_FANG           = 0x55, /* 風牙斬 */
    ITEM_DEMON_FLAME_WAVE    = 0x56, /* 魔燄波 */
    ITEM_SKY_THUNDER_QUAKE   = 0x57, /* 空雷震 */
    ITEM_SAINTS_RING         = 0x58, /* 聖者之戒 */
    ITEM_HERO_BADGE          = 0x59, /* 勇者徽章 */
    ITEM_SPIRIT_PACT_SEAL    = 0x5A, /* 精靈契印 */
    ITEM_BOOK_OF_INSIGHT     = 0x5B, /* 領悟之書 */
    ITEM_MIND_EYE_BOOK       = 0x5C, /* 心眼之書 */
    ITEM_PLATINUM_BADGE      = 0x5D, /* 白金徽章 */
    ITEM_LIFE_FRUIT          = 0x5E, /* 生命之實 */
    ITEM_MANA_CRYSTAL        = 0x5F, /* 魔力水晶 */
    ITEM_WIND_SPIRIT_FEATHER = 0x60, /* 風精之羽 */
    ITEM_CROSSBOW            = 0x61, /* 十字弓 */
    ITEM_CRYSTAL_BOW         = 0x62, /* 水晶弓 */
    ITEM_THUNDER_GOD_WHIP    = 0x63, /* 雷神鞭 */
    ITEM_SKY_KEY             = 0x64, /* 天空之鑰 */
    ITEM_TELEPORT_STAFF      = 0x65, /* 傳送法杖 */
    ITEM_REPAIR_KIT          = 0x66, /* 修理套件 */
    ITEM_FLAME               = 0x67, /* 火燄 */
    ITEM_FIRE_GOD_BOW        = 0x68, /* 火神弓 */
    ITEM_BATTLE_GOD_KNUCKLE  = 0x69, /* 鬥神指環 */
    ITEM_ICE_FLAME           = 0x6A, /* 冰燄 */
    ITEM_DARK_WAVE           = 0x6B, /* 黑暗波 */
    ITEM_UNUSED_6C           = 0x6C, /* blank name page */
    ITEM_UNUSED_6D           = 0x6D, /* blank name page */
    ITEM_UNUSED_6E           = 0x6E, /* blank name page */
    ITEM_UNUSED_6F           = 0x6F, /* blank name page */
    ITEM_UNUSED_70           = 0x70, /* blank name page */
    ITEM_UNUSED_71           = 0x71, /* blank name page */
    ITEM_UNUSED_72           = 0x72, /* blank name page */
    ITEM_UNUSED_73           = 0x73, /* blank name page */
    ITEM_UNUSED_74           = 0x74, /* blank name page */
    ITEM_UNUSED_75           = 0x75, /* blank name page */
    ITEM_UNUSED_76           = 0x76, /* blank name page */
    ITEM_UNUSED_77           = 0x77, /* blank name page */
    ITEM_UNUSED_78           = 0x78, /* blank name page */
    ITEM_UNUSED_79           = 0x79, /* blank name page */
    ITEM_UNUSED_7A           = 0x7A, /* blank name page */
    ITEM_BOULDER_ARMOR       = 0x7B, /* 巨岩鎧 */
    ITEM_FIEND_ARMOR         = 0x7C, /* 魔神甲 */
    ITEM_PLACEHOLDER_7D      = 0x7D, /* placeholder name page "11" */
    ITEM_PLACEHOLDER_7E      = 0x7E, /* placeholder name page "22" */
    ITEM_DEMON_ROCK_ARMOR    = 0x7F, /* 魔岩鎧 */
    ITEM_CLOTHES             = 0x80, /* 布衣 */
    ITEM_TRAVEL_CLOTHES      = 0x81, /* 旅行裝 */
    ITEM_ELVEN_CLOAK         = 0x82, /* 精靈披風 */
    ITEM_ELEMENTAL_WARD      = 0x83, /* 元素護體 */
    ITEM_LEATHER_ARMOR       = 0x84, /* 皮甲 */
    ITEM_HARD_LEATHER_ARMOR  = 0x85, /* 硬皮甲 */
    ITEM_NIGHT_SUIT          = 0x86, /* 夜行裝 */
    ITEM_MAGIC_LEATHER_ARMOR = 0x87, /* 魔法皮甲 */
    ITEM_THIEF_GARB          = 0x88, /* 盜賊之衣 */
    ITEM_NINJA_GARB          = 0x89, /* 忍者裝 */
    ITEM_STEALTH_SUIT        = 0x8A, /* 潛行服 */
    ITEM_MYSTIC_GARB         = 0x8B, /* 神祕裝 */
    ITEM_ASSASSIN_GARB       = 0x8C, /* 暗殺服 */
    ITEM_DARK_GARB           = 0x8D, /* 黑暗之衣 */
    ITEM_DEMON_LEATHER_ARMOR = 0x8E, /* 惡魔皮甲 */
    ITEM_THUNDER_GOD_GARB    = 0x8F, /* 雷神服 */
    ITEM_RING_MAIL           = 0x90, /* 環狀甲 */
    ITEM_CHAIN_MAIL          = 0x91, /* 鎖子甲 */
    ITEM_SCALE_MAIL          = 0x92, /* 鱗甲 */
    ITEM_LINKED_STEEL_MAIL   = 0x93, /* 連環鋼甲 */
    ITEM_ALLOY_CHAIN_MAIL    = 0x94, /* 合金鎖甲 */
    ITEM_MAGIC_SCALE_MAIL    = 0x95, /* 魔法鱗甲 */
    ITEM_BLOOD_RING_MAIL     = 0x96, /* 血環甲 */
    ITEM_ADAMANT_CHAIN_MAIL  = 0x97, /* 金鋼鎖甲 */
    ITEM_DARK_SCALE_MAIL     = 0x98, /* 黑暗鱗甲 */
    ITEM_POWER_CHAIN_MAIL    = 0x99, /* 力量鎖甲 */
    ITEM_DEMON_SCALE_MAIL    = 0x9A, /* 惡魔鱗甲 */
    ITEM_DRAGON_SCALE_MAIL   = 0x9B, /* 龍鱗甲 */
    ITEM_PLATE_ARMOR         = 0x9C, /* 鎧甲 */
    ITEM_SILVER_PLATE        = 0x9D, /* 銀鎧甲 */
    ITEM_MAGIC_PLATE         = 0x9E, /* 魔法鎧甲 */
    ITEM_HEAVY_PLATE         = 0x9F, /* 重鎧甲 */
    ITEM_HELL_PLATE          = 0xA0, /* 地獄鎧甲 */
    ITEM_HOLY_PLATE          = 0xA1, /* 聖鎧甲 */
    ITEM_EARTH_PLATE         = 0xA2, /* 大地鎧甲 */
    ITEM_DRAGON_GOD_PLATE    = 0xA3, /* 龍神鎧甲 */
    ITEM_ROBE                = 0xA4, /* 長袍 */
    ITEM_MAGE_ROBE           = 0xA5, /* 法師袍 */
    ITEM_CLERIC_ROBE         = 0xA6, /* 僧侶袍 */
    ITEM_PRIEST_ROBE         = 0xA7, /* 祭司袍 */
    ITEM_SAINT_ROBE          = 0xA8, /* 聖者袍 */
    ITEM_MIST_ROBE           = 0xA9, /* 霧之袍 */
    ITEM_DARK_ROBE           = 0xAA, /* 黑暗之袍 */
    ITEM_HEAVEN_ROBE         = 0xAB, /* 天之袍 */
    ITEM_MARTIAL_ARTS_GI     = 0xAC, /* 武道服 */
    ITEM_FIGHTING_GARB       = 0xAD, /* 武鬥裝 */
    ITEM_GLADIATOR_GARB      = 0xAE, /* 鬥士服 */
    ITEM_FIGHTER_ARMOR       = 0xAF, /* 武者鎧甲 */
    ITEM_DEMONIC_BATTLE_GARB = 0xB0, /* 妖魔鬥服 */
    ITEM_MARTIAL_GOD_ARMOR   = 0xB1, /* 武神護甲 */
    ITEM_COMBAT_ARMOR        = 0xB2, /* 戰鬥裝甲 */
    ITEM_ASSAULT_ARMOR       = 0xB3, /* 突擊裝甲 */
    ITEM_HEAVY_ARMOR         = 0xB4, /* 重裝甲 */
    ITEM_SPECIAL_ARMOR       = 0xB5, /* 特殊裝甲 */
    ITEM_HARD_HIDE           = 0xB6, /* 硬皮 */
    ITEM_BLUE_HIDE           = 0xB7, /* 青色硬皮 */
    ITEM_DRAGON_SCALES       = 0xB8, /* 龍鱗 */
    ITEM_TANNED_HIDE         = 0xB9, /* 勒皮 */
    ITEM_VOID_ARMOR          = 0xBA, /* 虛無護甲 */
    ITEM_ROYAL_ROBE          = 0xBB, /* 王袍 */
    ITEM_GLADIATOR_ARMOR     = 0xBC, /* 鬥士護甲 */
    ITEM_EARTH_ROBE          = 0xBD, /* 地之袍 */
    ITEM_WATER_ROBE          = 0xBE, /* 水之袍 */
    ITEM_EARTH_ARMOR         = 0xBF, /* 大地裝甲 */
    ITEM_HERB                = 0xC0, /* 藥草 */
    ITEM_RESTORATIVE         = 0xC1, /* 回復劑 */
    ITEM_REGEN_MEDICINE      = 0xC2, /* 再生藥 */
    ITEM_HOLY_WATER          = 0xC3, /* 神聖之水 */
    ITEM_ANTIDOTE            = 0xC4, /* 解毒劑 */
    ITEM_ANTI_PARALYTIC      = 0xC5, /* 退麻劑 */
    ITEM_POWER_POTION        = 0xC6, /* 力量藥水 */
    ITEM_STAMINA_POTION      = 0xC7, /* 耐力藥水 */
    ITEM_SPEED_POTION        = 0xC8, /* 速度藥水 */
    ITEM_EMERALD             = 0xC9, /* 綠寶石 */
    ITEM_RUBY                = 0xCA, /* 紅寶石 */
    ITEM_SAPPHIRE            = 0xCB, /* 藍寶石 */
    ITEM_DIAMOND             = 0xCC, /* 鑽石 */
    ITEM_WYVERN_EGG          = 0xCD, /* 飛龍卵 */
    ITEM_MAGIC_WATER         = 0xCE, /* 魔法水 */
    ITEM_CRYSTAL_SHARD       = 0xCF, /* 水晶粒 */
    ITEM_CONTROL_CORE        = 0xD0, /* 控制中樞 */
    ITEM_GOLD_BADGE          = 0xD1, /* 黃金徽章 */
    ITEM_STAR_EYE            = 0xD2, /* 星之眼 */
    ITEM_LIGHT_EYE           = 0xD3, /* 光之眼 */
    ITEM_DARK_EYE            = 0xD4, /* 暗之眼 */
    ITEM_ICE_EYE             = 0xD5, /* 冰之眼 */
    ITEM_FIRE_EYE            = 0xD6  /* 火之眼 */
};
```

2. `src/include/common.h` `inventory_slot`：`    uint8  item_id;             /* +0x01 */` 這一行的行尾加上 ` /* enum item_id */`，成為 `    uint8  item_id;             /* +0x01 */ /* enum item_id */`。
3. `src/field/chend1.c` fd2_chapter_02_end（第 67 行）：`fd2_give_item_to_first_player_char(0xc6);` → `fd2_give_item_to_first_player_char(ITEM_POWER_POTION);`（0x22F9A）。
4. `src/field/chend2.c`：
   - fd2_chapter_21_end 第 215 行與第 224 行（兩處相同）：`for (item_id = 0xD1; item_id < 0xD7; item_id++) {` → `for (item_id = ITEM_GOLD_BADGE; item_id < (int)(ITEM_FIRE_EYE + 1); item_id++) {`（0x2418A／0x2419A、0x241D6／0x241E6）。
   - 第 223 行：`if (collected == 6) {` → `if (collected == ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1) {`（0x241CD）。
   - 第 232 行：`fd2_give_item_to_first_player_char(100);` → `fd2_give_item_to_first_player_char(ITEM_SKY_KEY);`（0x24222）。
   - 第 406 行（fd2_chapter_23_end）與第 748 行（fd2_chapter_27_end）：只把 `fd2_any_char_has_item(100)` 換成 `fd2_any_char_has_item(ITEM_SKY_KEY)`，同一行的比較運算子與右邊的值不論是 `-1` 或其他單位改寫後的名稱都不動（0x247BC、0x25184）。
5. `src/ui_menu/promote.c`：
   - fd2_build_promotion_candidates_with_targets（第 472 行）：只把 `fd2_find_inventory_slot_with_item(char_idx, 0x5a)` 換成 `fd2_find_inventory_slot_with_item(char_idx, ITEM_SPIRIT_PACT_SEAL)`，同一行的其他部分不動（0x3182E）。
   - fd2_run_class_promotion_menu_main（第 607 行）：`item_id = 0x5a;` → `item_id = ITEM_SPIRIT_PACT_SEAL;`（0x31516）。
   - 同函式說明註解第 505 行：只把 `consumes Sword(0x5A);` 換成 `consumes 精靈契印 (ITEM_SPIRIT_PACT_SEAL);`，同一行其他文字不動。
6. `src/field/chinit.c`：
   - fd2_chapter_27_init 第 1541 行：只把 `fd2_any_char_has_item(100)` 換成 `fd2_any_char_has_item(ITEM_SKY_KEY)`，同一行的比較不動（0x33B3D）。
   - 同函式說明註解第 1496 行：只把 `fd2_any_char_has_item(100)` 換成 `fd2_any_char_has_item(ITEM_SKY_KEY)`。
7. `src/util/misc.c` fd2_any_char_has_item 說明註解第 76 行：只把 `(e.g. 天空之鑰 / item 100)` 換成 `(e.g. 天空之鑰 / ITEM_SKY_KEY)`。
8. `src/field/chevt1.c` fd2_chapter_event_handler_08__ch13_first_time（第 442 行）：`fd2_add_item_to_inventory(stepping_char_id, 0x59);` → `fd2_add_item_to_inventory(stepping_char_id, ITEM_HERO_BADGE);`（0x34DFC）。
9. `src/field/chevt2.c` fd2_chapter_event_handler_3d__ch26_wode_recruit（第 669 行）：只把 `fd2_find_inventory_slot_with_item(stepping_char_id, 0xD0)` 換成 `fd2_find_inventory_slot_with_item(stepping_char_id, ITEM_CONTROL_CORE)`（0x356F4）。
10. tests/ 不改（見「交出的事項」）。建置後 FD2.EXE 應與套用前逐 byte 相同；0x2419A、0x241E6 的比較以關卡確認仍是有號跳躍。

### 手動

無（`enum item_id` 由 ghidra_apply.py 依 header 在 `/fd2/common` 建立成 1 byte，並套用到 `inventory_slot.item_id`；沒有參數改名或欄位註解）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_any_char_has_item#0 | 0x64 | 3 | ITEM_SKY_KEY | 000247bc, 00025184, 00033b3d, 00024b20, 00024b2e-00024b30 | 道具天空之鑰，要找的道具 |
| local:fd2_chapter_21_end:var_14 | 0xd1 | 2 | ITEM_GOLD_BADGE | 0002418a, 000241b6-000241bd, 000241d6, 00024202-00024209 | 道具黃金徽章，收集道具範圍的起點 |
| local:fd2_chapter_21_end:var_14 | 0xd7 | 2 | (int)(ITEM_FIRE_EYE + 1) | 00024195-0002419f, 000241e1-000241eb | 收集道具範圍 0xD1～0xD6 的上界（不含）；有號 JGE，轉型維持有號比較 |
| param:fd2_find_inventory_slot_with_item#1 | 0x5a | 2 | ITEM_SPIRIT_PACT_SEAL | 0003182e, 00031834, 00031516, 0003152d, 00031898 | 道具精靈契印，悠妮轉職召喚師的道具 |
| local:fd2_chapter_21_end:iVar2 | 0x6 | 1 | ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1 | 0002413b, 000241ca, 000241cd-000241d0 | 收集道具範圍 0xD1～0xD6 的件數，全部命中才移除並給予天空之鑰 |
| param:fd2_add_item_to_inventory#1 | 0x59 | 1 | ITEM_HERO_BADGE | 00034dfc, 00034e02, 0001bbcb | 道具勇者徽章，放進背包的道具 |
| param:fd2_find_inventory_slot_with_item#1 | 0xd0 | 1 | ITEM_CONTROL_CORE | 000356f4, 000356fd, 00031898 | 道具控制中樞，要找的道具 |
| param:fd2_give_item_to_first_player_char#0 | 0x64 | 1 | ITEM_SKY_KEY | 00024222, 00024224, 0001c259 | 道具天空之鑰，給予的道具 |
| param:fd2_give_item_to_first_player_char#0 | 0xc6 | 1 | ITEM_POWER_POTION | 00022f9a, 00022f9f, 0001c259 | 道具力量藥水，給予的道具 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00022f9a:0 | ITEM_POWER_POTION | 道具力量藥水，給予的道具 |
| I:0002418a:1 | ITEM_GOLD_BADGE | 道具黃金徽章，收集道具範圍的起點 |
| I:0002419a:1 | (int)(ITEM_FIRE_EYE + 1) | 收集道具範圍 0xD1～0xD6 的上界（不含）；有號 JGE，轉型維持有號比較 |
| I:000241cd:1 | ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1 | 收集道具範圍 0xD1～0xD6 的件數，全部命中才移除並給予天空之鑰 |
| I:000241d6:1 | ITEM_GOLD_BADGE | 道具黃金徽章，收集道具範圍的起點 |
| I:000241e6:1 | (int)(ITEM_FIRE_EYE + 1) | 收集道具範圍 0xD1～0xD6 的上界（不含）；有號 JGE，轉型維持有號比較 |
| I:00024222:0 | ITEM_SKY_KEY | 道具天空之鑰，給予的道具 |
| I:000247bc:0 | ITEM_SKY_KEY | 道具天空之鑰，要找的道具 |
| I:00025184:0 | ITEM_SKY_KEY | 道具天空之鑰，要找的道具 |
| I:00031516:0 | ITEM_SPIRIT_PACT_SEAL | 道具精靈契印，悠妮轉職召喚師的道具 |
| I:0003182e:0 | ITEM_SPIRIT_PACT_SEAL | 道具精靈契印，悠妮轉職召喚師的道具 |
| I:00033b3d:0 | ITEM_SKY_KEY | 道具天空之鑰，要找的道具 |
| I:00034dfc:0 | ITEM_HERO_BADGE | 道具勇者徽章，放進背包的道具 |
| I:000356f4:0 | ITEM_CONTROL_CORE | 道具控制中樞，要找的道具 |
