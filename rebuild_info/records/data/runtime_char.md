# runtime_char
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`runtime_char` 是每個戰場單位（我方、友軍、敵方）的 0x50 byte 紀錄。戰場陣列由 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）指向（malloc 0x1E00 = 0x60 筆，0x102B6、0x109CE）；我方名冊緩衝區（0x53BF7 指向，0x20 筆、0xA00 byte，0x1010F、0x300C8）與對白說話者指標（0x53C1B）指向的紀錄也是同一個版面（0x11572 以 0x50 byte 整筆在兩者之間複製）。

### 版面（定案）

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0x00 | 1 | `pos_x` | uint8 | 戰場格 x（0x10EC5 寫、0x13EDA 讀） |
| +0x01 | 1 | `pos_y` | uint8 | 戰場格 y（0x10ECB 寫、0x13EE1 讀） |
| +0x02 | 1 | `sprite_slot` | uint8 | fd2_load_portrait_to_cache 回傳的肖像快取槽（0x10EE2、0x10391）；讀出後乘 0xC 當 sprite 位移表索引（0x1C38B、0x1CE2D） |
| +0x03 | 1 | `facing` | uint8 `/* enum facing */` | 面向：四個走步函式各寫 0、1、2、3（0x12EDF、0x13040、0x131BA、0x13349），fd2_face_char_toward_target 依目標方位寫同一組值（0x1F0B0-0x1F0D4） |
| +0x04 | 1 | `walk_phase` | uint8 | 走步動畫相位（0x12F7C 寫、0x12A73 讀；0x1394C 清 0） |
| +0x05 | 1 | `flags` | uint8 `/* enum char_flag */` | 位元 0 死亡（0x3455F AND 1 回傳、0x32993 寫 1）、位元 2 不能行動（只被測試：0x11832、0x13ACA、0x170E4，沒有任何指令設它）、位元 7 本回合已行動（0x13530 OR 0x80、0x13555 AND 0x7F） |
| +0x06 | 1 | `team` | uint8 `/* enum team */` | 0 敵方、1 友軍 NPC、2 我方（0x10AAD 名冊角色一律寫 2；0x1D861 只讓 1 行動；0x1A35C 只讓 2 休息） |
| +0x07 | 1 | `form_id` | uint8 | 目前形態的角色編號（與 `char_id` 同一個編號空間：0x00–0x1F 角色、0x20–0x43 轉職後形態、0x44–0x87 單位）。出場時與 +0x08 寫同值（0x10EFC／0x10EFF、0x11343／0x11346），轉職時只改這一欄（0x3157A 寫入轉職目標，+0x08 不動）；用來選肖像（0x1A8F1 傳給 0x1956B）、`enemy_data` 索引（0x1EFDB-0x1EFE8 減 0x44）、等級上限判定（0x1E2E0-0x1E2E5） |
| +0x08 | 1 | `char_id` | uint8 | 不隨轉職改變的角色編號：名稱文字頁 = char_id + 1（0x181CE、0x30ED3），名冊比對（0x12C91、0x334C5） |
| +0x09 | 1 | `reserved_09` | uint8 | 只有兩個初始化函式寫 0（0x10F02、0x11349），沒有讀取 |
| +0x0A | 16 | `inventory` | `inventory_slot[INVENTORY_SLOT_COUNT]` | 8 格 ×（旗標、道具編號）：每格 2 byte，以「元素位址 + 格號×2 + 0xA」存取（0x1B7AC-0x1B7B9、0x1BBBA-0x1BBCB），旗標位元 0x40 已裝備（0x1B7B4）、0x80 空格（0x1BBBF） |
| +0x1A | 5 | `spells_known_bitmap` | uint8[SPELLS_KNOWN_BITMAP_SIZE] | 40 個法術各 1 bit；外層迴圈上限 5（0x1C29E），出場時複製 4 byte 後清 +0x1E（0x10F7F-0x10F99） |
| +0x1F | 1 | `race_id` | uint8 | 種族編號：我方寫入 character_base +0（0x10E7E）、敵方寫入 enemy_data +0（0x10DD8）；種族名稱文字頁 = 值 + 0x8C（0x181FB-0x181FF）；與種族值 0xA（龍）、4（龍人）、5（魔族）比較（0x11909、0x1F1B9、0x1F1BE） |
| +0x20 | 1 | `job_id` | uint8 | 職業編號（0x10E84 寫、0x31573 轉職寫入） |
| +0x21 | 1 | `level` | uint8 | 等級（0x10FA5 寫入出場紀錄等級、0x1E440 升級 INC） |
| +0x22 | 6 | `status_turns` | uint8[STATUS_SLOT_COUNT]，索引 `/* enum status_slot */` | 六個狀態的剩餘回合：fd2_tick_status_effects_and_show_messages 以迴圈索引 0～5 遞減 [+0x22+i]（0x1A97A-0x1A9A8），歸 0 時顯示文字頁 0x1E1+i（0x1A9E6）：攻擊力、防禦力、速度增益消失，毒性、痲痺消退，封咒消失；出場時整段 6 byte 清 0（0x10F6B-0x10F77） |
| +0x28 | 9 | `reserved_28` | uint8[9] | 候選紀錄中沒有任何指令以固定位移或欄位選擇器存取 +0x28～+0x30；只隨整筆 0x50 byte 複製 |
| +0x31 | 3 | `drop` | `drop_record` | 陣亡掉落紀錄（種類 byte + 16 bit 參數）：出場時寫入出場紀錄 +0x16／+0x17（0x10FA8-0x10FB2），陣亡時整段 3 byte 複製出去（0x1B69E、0x1B709），由 fd2_process_battle_drop_entries 依種類分派（0x1AC6C-0x1AC75） |
| +0x34 | 1 | `ai_class` | uint8 `/* enum ai_class */` | 低 4 bit 是 AI 行為類別（0x13AD4-0x13AD7 取出後分派，0x341C8-0x341D0 只換低 4 bit），位元 6 同分時偏向物理攻擊（0x14F4C-0x14F4F），位元 7 道具回復的目標優先（0x158D1） |
| +0x35 | 1 | `ai_param1` | uint8 | AI 參數 1：類別 3／9 的目標角色編號（0x13B7D、0x13DA5 傳給 fd2_find_char_by_id_or_template），類別 4／7／10 的目的格 x（0x13BFA、0x13D47） |
| +0x36 | 1 | `ai_param2` | uint8 | AI 參數 2：類別 4／7／10 的目的格 y（0x13BF6、0x13D43） |
| +0x37 | 2 | `base_ap` | int16 | 不含裝備與增益的攻擊力（0x1B776 MOVSX；升級成長 0x1E45B） |
| +0x39 | 2 | `base_dp` | int16 | 不含裝備與增益的防禦力（0x1B77E MOVSX；0x1E475） |
| +0x3B | 1 | `move_range` | uint8 | 移動力（0x10E20 寫入；0x142C2 讀；轉職加成 0x3175E） |
| +0x3C | 1 | `exp` | uint8 | 經驗值（每滿 100 升一級）：我方出場清 0、其他寫 0xFF（0x10FD7、0x10FDD），升級流程讀出加上待入帳經驗值（0x1E309）並寫回餘數（0x1E517） |
| +0x3D | 1 | `ai_tile_event` | uint8 | AI 類別 5 要去撿的格事件編號：以它索引格事件已觸發旗標（0x13C42-0x13C47、0x13D00-0x13D05）與格事件表（0x13CBF-0x13CD6），並傳給 fd2_find_tile_with_attribute_match（0x13C58-0x13C59） |
| +0x3E | 2 | `base_dx` | int16 | 不含裝備與增益的 DX（0x1B786 MOVSX），同時是命中與迴避合計的基值 |
| +0x40 | 2 | `hp_current` | uint16 | 目前 HP |
| +0x42 | 2 | `hp_max` | uint16 | HP 上限 |
| +0x44 | 2 | `mp_current` | uint16 | 目前 MP |
| +0x46 | 2 | `mp_max` | uint16 | MP 上限 |
| +0x48 | 2 | `ap` | uint16 | 含裝備與增益的攻擊力：base_ap + 每件已裝備道具的 `item_effect.ap`（0x1B7C6 讀回傳指標 +1 的 word），AP 增益中再 ×1.15（0x1B7EF-0x1B7FE、0x1B821） |
| +0x4A | 2 | `dp` | uint16 | 含裝備與增益的防禦力：base_dp + 每件已裝備道具的 `item_effect.dp`（0x1B7CE 讀回傳指標 +5 的 word），DP 增益中再 ×1.15（0x1B80A-0x1B819、0x1B829） |
| +0x4C | 2 | `hit` | uint16 | 命中：base_dx（速度增益中 +15，0x1B78E-0x1B7A2）+ 每件已裝備道具的 `item_effect.ht`（0x1B7D6 讀回傳指標 +3 的 word）（0x1B830） |
| +0x4E | 2 | `evade` | uint16 | 迴避：同一個基值 + 每件已裝備道具的 `item_effect.ev`（0x1B7DD 讀回傳指標 +7 的 word）（0x1B834-0x1B838 → 0x114FB） |

```c
typedef struct {
    uint8  flags;               /* +0x00 */ /* enum inventory_slot_flag */
    uint8  item_id;             /* +0x01 */
} inventory_slot;

typedef struct {
    uint8  kind;                /* +0x00 */ /* enum drop_kind */
    uint16 param;               /* +0x01  item_id, gold, drop event index or text page */
} drop_record;
```

### 列舉與常數

ADR 0002：全部是 enum 常數，儲存型別一律固定寬度整數。

| enum | 成員 | 依據 |
| --- | --- | --- |
| `facing` | `FACING_DOWN` 0、`FACING_LEFT` 1、`FACING_UP` 2、`FACING_RIGHT` 3、`FACING_COUNT` 4 | 0x12EDF、0x13040、0x131BA、0x13349；個數 4：0x1DD09-0x1DD17（畫格索引除以 4 的餘數寫進 +0x03）、0x23412-0x2341D（無號小於 4 的參數當面向值寫進 +0x03） |
| `char_flag` | `CHARFLAG_DEAD` 0x01、`CHARFLAG_CANNOT_ACT` 0x04、`CHARFLAG_ACTED` 0x80 | 0x3455F、0x13ACA、0x13530 |
| `team` | `TEAM_ENEMY` 0、`TEAM_NPC` 1、`TEAM_PLAYER` 2 | 0x14AE4、0x1D861、0x1A35C |
| `inventory_slot_flag` | `SLOT_EQUIPPED` 0x40、`SLOT_EMPTY` 0x80 | 0x1B7B4、0x1BBBF |
| `status_slot` | `STATUS_AP_UP` 0、`STATUS_DP_UP` 1、`STATUS_DX_UP` 2、`STATUS_POISON` 3、`STATUS_PARALYSIS` 4、`STATUS_SILENCE` 5、`STATUS_SLOT_COUNT` 6 | 0x1A97F、0x1A9E6（文字頁 0x1E1+i 依序是攻擊力、防禦力、速度增益消失，毒性、痲痺消退，封咒消失） |
| `drop_kind` | `DROP_ITEM` 0、`DROP_GOLD` 1、`DROP_EVENT` 2、`DROP_DIALOG` 3、`DROP_NONE` 0xFF | 0x1AC75（0：交給 fd2_add_item_to_inventory，0x1AB12）、0x1AB90（1：加到 0x53BF3 金錢，0x1ABFD）、0x1AC05（2：以參數索引 0x51B91 函式表呼叫，0x1AC1A）、0x1AC26（3：以參數當文字頁顯示，0x1AC49）、0x1B6F7（0xFF：沒有掉落） |
| `ai_class` | `AI_CLASS_ATTACK_SEEK_ADVANCE` 0、`AI_CLASS_ATTACK_SEEK` 1、`AI_CLASS_ATTACK_ONLY` 2、`AI_CLASS_ATTACK_CHASE_CHAR` 3、`AI_CLASS_MOVE_TO_TILE` 4、`AI_CLASS_ATTACK_LOOT_TILE` 5、`AI_CLASS_END_TURN` 6、`AI_CLASS_ESCAPE_AT_TILE` 7、`AI_CLASS_SKIP_TURN` 8、`AI_CLASS_FOLLOW_CHAR` 9、`AI_CLASS_ATTACK_MOVE_TO_TILE` 10、`AI_CLASS_SCORED_ACTION` 11、`AI_CLASS_MASK` 0x0F、`AI_FLAG_PREFER_PHYSICAL` 0x40、`AI_FLAG_HEAL_ITEM_PRIORITY` 0x80 | 見下方 AI 行為類別一節 |
| `runtime_char_const` | `RUNTIME_CHAR_SIZE` 0x50、`INVENTORY_SLOT_COUNT` 8、`SPELLS_KNOWN_BITMAP_SIZE` 5、`BATTLE_CHAR_CAPACITY` 0x60、`ROSTER_CHAR_CAPACITY` 0x20 | 0x1BBA2（idx×0x50）、0x1B7A7（8 格）、0x1C29E（5 byte）、0x102B6（0x1E00 = 0x60×0x50）、0x1010F（0xA00 = 0x20×0x50） |

### AI 行為類別（+0x34 低 4 bit）

fd2_enemy_turn_action_dispatcher 取出低 4 bit（0x13AD4-0x13AD9）後依序比較分派：

| 值 | 名稱 | 行為（asm） |
| --- | --- | --- |
| 0 | `AI_CLASS_ATTACK_SEEK_ADVANCE` | fd2_attack_action_dispatch（0x13AF5）沒有行動就 fd2_ai_seek_optimal_position（0x13B07），再沒有就 fd2_ai_advance_to_nearest_team_target（0x13B19）；它也回傳 0 時（0x13B1E-0x13B21 跳到 0x13C06 TEST EAX,EAX／0x13C08 JNE）呼叫 fd2_ai_pass_turn_with_heal 休息（0x13C0E-0x13C0F） |
| 1 | `AI_CLASS_ATTACK_SEEK` | 攻擊，沒有行動就 fd2_ai_seek_optimal_position（0x13B3F），它回傳 0 時休息（0x13B44 跳到 0x13B1E，同樣經 0x13C06-0x13C0F） |
| 2 | `AI_CLASS_ATTACK_ONLY` | 攻擊，沒有行動就呼叫 fd2_ai_score_physical_attack（0x13B5F）；它回傳 0 才休息，回傳非 0 就直接收尾（0x13B64 跳到 0x13B1E，再經 0x13C06 TEST EAX,EAX／0x13C08 JNE 0x13E5A；0x13C0E-0x13C0F 休息） |
| 3 | `AI_CLASS_ATTACK_CHASE_CHAR` | 攻擊，沒有行動就走向編號 = ai_param1 的角色；找不到時改走類別 0 的移動段（0x13B66-0x13BD7） |
| 4 | `AI_CLASS_MOVE_TO_TILE` | 不攻擊，走向（ai_param1, ai_param2）（0x13BDC-0x13C14） |
| 5 | `AI_CLASS_ATTACK_LOOT_TILE` | 攻擊，沒有行動就走向 ai_tile_event 的格；到達時取得寶物、把 +0x34 改成 7（0x13C19-0x13D24） |
| 6 | `AI_CLASS_END_TURN` | 不在比較鏈中，直接到收尾（0x13E05 JNZ 0x13E5A）：不行動但照常結束回合；12～15 相同 |
| 7 | `AI_CLASS_ESCAPE_AT_TILE` | 走向（ai_param1, ai_param2），到達時 fd2_mark_char_as_dead 移出戰場（0x13D29-0x13D92） |
| 8 | `AI_CLASS_SKIP_TURN` | 直接跳到 0x1317D 返回，連收尾（格事件、已行動標記、重繪）都不做（0x13D97-0x13D9A） |
| 9 | `AI_CLASS_FOLLOW_CHAR` | 不先攻擊，走向編號 = ai_param1 的角色；找不到時改走類別 0（0x13DA0-0x13DE0） |
| 10 | `AI_CLASS_ATTACK_MOVE_TO_TILE` | 攻擊，沒有行動就走類別 4 的移動（0x13DE5-0x13DFD） |
| 11 | `AI_CLASS_SCORED_ACTION` | 依序做兩段：先評估法術（0x13E09 CALL 0x1598A），法術分數 [0x53C23] ≥ 6 就施放（0x13E11-0x13E1C CALL 0x15311），施放後沒有跳躍、直接落到 0x13E24；接著不論有沒有施放都評估物理攻擊（0x13E26 fd2_ai_score_physical_attack），物理分數 [0x53C4F] ≥ 6 就執行並收尾（0x13E2E-0x13E41 CALL 0x1548E、JMP 0x13E5A），否則 fd2_ai_seek_optimal_position（0x13E45），它回傳 0 才休息（0x13E4D-0x13E52）。找位置的條件只是物理分數 < 6，與法術有沒有施放無關 |

位元 0x40（`AI_FLAG_PREFER_PHYSICAL`）：行動角色本身的旗標，同分時改採物理攻擊（0x14F4C-0x14F4F、0x14FE5、0x15000）。位元 0x80（`AI_FLAG_HEAL_ITEM_PRIORITY`）：被評估為道具回復對象的角色帶這個位元時，該目標的分數 ×3（0x158D1-0x158DC）；章節事件以 AND 0x80 保留它、清掉類別（0x34A2F）。0x15C53 回復法術測試的位元 0x01 在類別欄位之內（0x13AD7 的遮罩 0x0F、0x341CB 的 0xF0 都把它當類別的一部分），所以它是「類別值為奇數」，不是獨立旗標；src/ 保留字面 0x01，註解寫明是類別值的位元 0，不另訂旗標常數。

### 欄位爭議的裁決

- **+0x3C**：Ghidra 叫 `bMovement_order`，src/ 叫 `exp_carry`。全部 9 筆引用（0x10FD7、0x10FDD、0x1140A、0x1E309、0x1E517、0x20F25、0x20F57、0x31776、0x180BF）都是經驗值：升級流程讀出加上待入帳經驗值、寫回餘數，轉職時清 0，狀態面板當 EX 顯示，非我方寫 0xFF；沒有任何一筆是移動順序。定名 `exp`（uint8）。Ghidra 的名稱是**重大翻案**。0x20F25／0x20F57 的保存還原是因為欄位選擇器對 +0x3B 做 16 bit 加法（0x210D8）會進位到 +0x3C。
- **+0x4E**：全部引用（0x114FB 寫、0x1819C、0x1ED30、0x2A007、0x22A4C、0x2EC74）是迴避：值 = base_dx + 已裝備道具的 `item_effect.ev`，在命中判定中讀防守方的這一欄；+0x4C 是同一個基值 + 已裝備道具的 `item_effect.ht`，讀攻擊方的這一欄（0x1ED28、0x29FFF）。道具位移的基準：fd2_recalculate_combat_stats 在 0x1B7BE 呼叫 fd2_get_item_effect_entry，它回傳 0x602AD + 道具編號×0x17（0x4E572-0x4E57F），即該筆 `item_effect`（表在 0x602AD）的起點，所以 asm 的回傳指標 +1、+3、+5、+7（0x1B7C6、0x1B7D6、0x1B7CE、0x1B7DD，都是 MOVSX word）分別是 src/include/table.h `item_effect` 的 `ap`（+1）、`ht`（+3）、`dp`（+5）、`ev`（+7）。定名 `hit`（+0x4C）與 `evade`（+0x4E）。
- **+0x1F**：src/ 叫 `archetype_flag`、知識庫寫「boss/NPC 種類」。兩個初始化寫入的都是 race_id（0x10E7E、0x10DD8），顯示時加 0x8C 取種族名稱頁（0x181FF），比較的值 4、5、0xA 是種族龍人、魔族、龍。定名 `race_id`，屬**重大翻案**。
- **+0x3D**：知識庫叫 AI 目標角色編號。唯一的讀取（0x13AEB）只在類別 5 使用，當格事件編號索引兩張格事件表；定名 `ai_tile_event`，屬**重大翻案**。
- **+0x34 位元 0**：知識庫寫成「heal-boost 旗標」，依上一節是類別值的位元 0，屬**重大翻案**（第 370 則後續事項）。
- **+0x22～+0x27**：知識庫的三段劃分（`status_flags_block`[1..4]、`status_paralysis_flag`、`combat_aux_block`[0]）不成立；依 0x1A97A-0x1A9A8 的索引迴圈與 0x10F6B 的 6 byte 清除，它是一個 6 項陣列；+0x21 是等級，不屬狀態。屬**重大翻案**。
- **+0x26**：是麻痺（不是睡眠）：麻庳術 0x1B 寫入（0x22E4B）、袪麻術 0x15 清除（0x22BD0），歸 0 的訊息是「痲痺消退」（文字頁 0x1E5 = 0x1E1+4），帶這個狀態的角色 sprite 左右抖動、畫格固定（0x128E7、0x12914），不能行動（0x1D910）。
- **+0x07／+0x08**：見版面表；+0x07 改名 `form_id`，解決第 339 則後續事項。

## 型別、長度、邊界與依據

- 結構長度 0x50：陣列索引一律 idx×5×16（0x1BB9B-0x1BBA2），整筆複製長度 0x50（0x11572、0x10A77、0x3214B），清空長度 0x50（0x10B06）。`ASSERT_SIZE(runtime_char, RUNTIME_CHAR_SIZE)`。
- 我方角色槽數不是常數：fd2_load_chapter_battle_data 把該章出場資料檔頭 +1 的 byte 載入 0x53BE7（0x10987-0x1098B），以它當「名冊→戰場陣列」填入迴圈的上限（0x10AD9），我方佔戰場陣列的前幾個角色槽；FDFIELD.DAT 各章的值是 4～16（第 1～27 章）與 20（第 28～30 章）。劇情函式中掃描「角色槽 0～15」的 0x10（0x241B1、0x241FD、0x24B29、0x25120、0x336BE、0x336F2）出現在第 21、23、27 章，該章的值都是 16；第 28 章同一段流程用 0x14（0x33CBB、0x33CEF），該章的值是 20。fd2_any_char_has_item 只被第 23、27 章的函式呼叫（0x247BE、0x25186、0x33B3F）。所以這些數是各章出場資料的值寫死在劇情程式裡，`runtime_char_const` 不設「我方角色槽數」常數，逐筆保留字面。
- 戰場陣列 0x60 筆（malloc 0x1E00，0x102B6、0x109CE），標題畫面另配 2 筆（0xA0，0x1FA73）；名冊 0x20 筆（0xA00，0x1010F、0x2604A、0x302F9、0x300C8、0x19FFD）。
- `inventory_slot` 長度 2、`inventory` 8 格：迴圈上限 8（0x1B7A7），格位址 = 元素 + 格號×2 + 0xA（0x1B7AC-0x1B7B1）；移除時以 memmove 把下一格（+0xC 起）往前搬（0x1B91C、0x1B920）。
- `drop_record` 長度 3（pack(1)，`param` 在奇數位移 +0x32，以 word 存取 0x10FB2、0x13CEC）：陣亡時 memmove 3 byte（0x1B69E、0x1B709）。
- `status_turns` 6 項：0x1A97F 的上限 6、0x10F6B 的 6 byte memset；召喚術一次清 +0x25 起 3 byte（0x285C5-0x285CD，即毒、麻痺、封咒）；狀態面板以 3 項迴圈讀 +0x25+i（0x18276-0x1827F），3 = `STATUS_SLOT_COUNT - STATUS_POISON`。
- `reserved_28` 9 byte：+0x28～+0x30 沒有被任何候選紀錄引用。
- 號性：`base_ap`、`base_dp`、`base_dx` 的每個讀取都是 MOVSX（0x11480、0x1B776、0x2EFF4 等），宣告 int16；HP、MP、ap、dp、hit、evade 多數讀取是 MOVZX（例如 0x13FF6、0x1ED08、0x1ED28、0x1ED30），宣告 uint16，兩個狀態面板與必殺技的 MOVSX 讀取（0x17FEB-0x1819C、0x18C98-0x18CAC、0x2781E、0x27C14、0x27C26、0x2B107、0x2B128）在使用處轉成 int16；byte 欄位全部以 MOVZX 讀取或與無號值比較，宣告 uint8。
- `#pragma pack(1)` 下 `base_ap`（+0x37）、`base_dp`（+0x39）、`base_dx`（+0x3E）、`drop.param`（+0x32）是奇數或未對齊位移的 word，照宣告順序擺放、以 word 存取。
- 所有型別放在 `common.h`（我方、敵方、戰場、選單、存檔、劇情多個子系統共用），Ghidra category `/fd2/common`。

## 後續事項

- 223：成立。fd2_chapter_event_handler_1a__ch7_char_cond 在 0x349C1 推入的 0 是寫進 +0x34 低 4 bit（0x341CB-0x341D0）的 AI 行為類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`，dispatcher 在 0x13AEF 把類別 0 分派到 0x13AF3 的攻擊／找位置／前進行為，不是解除旗標；該值在 src/ 寫成 `AI_CLASS_ATTACK_SEEK_ADVANCE`，src/field/chevt1.c 的註解交給第 36 張逐函式改寫時改成「AI 行為類別設為 0」。
- 224：成立。fd2_chapter_event_handler_30__ch21_ai_ctrl 在 0x351D0、0x351DE 推入的 3 是類別 `AI_CLASS_ATTACK_CHASE_CHAR`（dispatcher 0x13B66 的 CMP EAX,0x3），不是旗標；0x351E4 的 JMP 目標是 0x34F39（fd2_chapter_event_handler_12__ch15_dialog_with_state 裡的 CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range），不是函式入口 0x34F02。兩處註解交給第 36 張改寫 src/field/chevt2.c 時修正。
- 225：成立。fd2_chapter_event_handler_3c__ch26_ai_ctrl 在 0x3569A、0x356A8 推入的 0 是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0x13AEF），不是解除旗標；註解交給第 36 張。
- 267：+0x26 是麻痺：麻庳術 0x1B 經 0x22E4B 推入 0x26 附加、袪麻術 0x15 經 0x22BD0 推入 0x26 清除，歸 0 時顯示文字頁 0x1E5（0x1A9E6 的 0x1E1+4，「痲痺消退」）。本設計定名 `status_turns[STATUS_PARALYSIS]`，types.h 的舊名與 spelleff.c 註解的 bStatus_sleep_flag 都不再使用；fd2_cast_status_cure_spell 的註解交給第 36 張改成新名稱。
- 280：成立。fd2_chapter_event_handler_0a__ch14_first_time 在 0x34E52 推入的 EAX 經 0x34E4E-0x34E50 確定為 0，是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`（PUSH EAX 沒有立即數 key，屬寫法層級）；註解交給第 36 張。
- 283：成立。fd2_chapter_event_handler_12（0x34F33 推 0）、2b（0x3509B 推 3）、2c（0x350AE 推 3）、2d（0x350C3 推 3）、54（0x360CA 推 0）推入的都是 AI 行為類別值，dispatcher 以 0x13AD4-0x13AD7 取低 4 bit、0x13AEF／0x13B66 分派，0 與 3 都是列舉值；本設計寫成 `AI_CLASS_ATTACK_SEEK_ADVANCE`／`AI_CLASS_ATTACK_CHASE_CHAR`，src/field/chevt1.c、chevt2.c 的「per-event AI/dialog control flag」「disarm」註解交給第 36 張。
- 284：成立。fd2_chapter_event_handler_0d__ch15_dialog_with_state 在 0x34ED9 寫進 +0x35 的 0 是角色編號 0（索爾）：同一函式隨即在 0x34EE4 把角色槽 0x40～0x49 設成類別 3，dispatcher 在 0x13B7D 把 +0x35 傳給 fd2_find_char_by_id_or_template。+0x35 定名 `ai_param1`；值 0 屬角色編號列舉（`CHAR_` 常數，見本紀錄「紀錄對應」I:00034ed9:1 的說明）。0x34EF2 推入的 0 是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`。註解交給第 36 張。
- 314：成立。+0x35／+0x36 定名 `ai_param1`／`ai_param2`，header 註解寫出兩種用途（類別 3／9 的目標角色編號：0x13B7D、0x13DA5；類別 4／7／10 的目的格：0x13BF6-0x13BFA、0x13D43-0x13D47）。resource_info/fdfield.md 出場紀錄 +0x12／+0x13 的說法（「class 1/9/11 的目標」「class 7 的目的格」）與 asm 不符：類別 1、11 不讀 +0x35，類別 3 讀；類別 4、10 也讀目的格。交給知識庫翻新（第 39 張，resource_info 的出場紀錄格式）依本紀錄核對。
- 339：+0x07 與 +0x08 在出場時寫同值（0x10EFC／0x10EFF），轉職只改 +0x07（0x3157A）；+0x07 減 0x44 當 `enemy_data` 索引（0x1EFDB-0x1EFE8，攻擊方是我方、防守方 +0x07 ≥ 0x44 時），也用來選肖像、判斷等級上限。兩個欄位都屬角色編號空間，+0x07 是目前形態、+0x08 是不變的身分；本設計把 +0x07 定名 `form_id`、保留 +0x08 `char_id`。fd2_get_enemy_data_entry 紀錄稱參數為「角色 ID − 0x44」與此一致。
- 370：TEST byte ptr [EBX+0x34],0x1（0x15C53）測的是被回復目標 +0x34 的位元 0。這個位元落在 AI 行為類別的低 4 bit 之內（0x13AD7 以 0x0F 取類別、0x341CB 以 0xF0 保留高 4 bit 再 OR 新類別），所以它等於「目標的 AI 類別值是奇數」（1、3、5、7、9、11），沒有獨立旗標可言；是否為原作者有意的設計無法從 asm 判定（推論：可能是把旗標位元與類別重疊的疏失）。src/ 保留字面 0x01，src/battle/btl_aisc.c 的「heal-boost doubles」註解交給第 36 張改成「target AI class value has bit 0 set」。
- 317：成立，兩個值都屬本物件。0x1B6F7 的 0xFF 與 +0x31（`drop.kind`，0x1B6F3 MOVZX）比較，相等就跳過（0x1B6FD），是掉落種類的「沒有掉落」值，具名為 `DROP_NONE`（`drop_kind` 的成員）；同一個值也在出場與劇情中寫進 +0x31（0x10AB1、0x34AE2）。0x1B707 的 PUSH 0x3 是 memmove 的長度，來源位址是 0x1B709 ADD EAX,0x31 得到的 `&drop`，目的位址是輸出緩衝區第 ESI 筆（0x1B70D-0x1B714 的 ESI×3），所以 3 就是整筆 `drop_record` 的長度；fd2_collect_dead_char_drops 的 0x1B69C 是同一個寫法（來源 0x1B69E、目的 0x1B6A2-0x1B6A9）。這個長度不另設常數：`drop_record` 已有 `ASSERT_SIZE(drop_record, 3)`，依 src_conventions.md「緩衝區大小盡量寫成 sizeof」寫成 `sizeof(drop_record)`，兩筆 key（I:0001b69c:0、I:0001b707:0）是單位 param_memmove 的必要候選，本紀錄在「個別決定」寫出寫法，改派的請求見「交出的事項」。src/ 的 hp_current 條件與 asm 行為相同（0x1B6FF MOVZX、0x1B703 TEST、0x1B705 JG：無號擴展後大於 0 才跳過，等於 `== 0` 才收集），不必改。
- 527：成立。+0x22～+0x27 是連續 6 個狀態剩餘回合數，設計為 `uint8 status_turns[STATUS_SLOT_COUNT]`（`STATUS_SLOT_COUNT` = 6，以 `status_slot` 列舉為索引）：0x1A97A-0x1A982 的迴圈 EDI 從 0 數到 5（CMP EDI,0x6），0x1A994-0x1A9A2 以 [ESI+EDI+0x22] 讀取、遞減、再讀回，歸 0 時顯示文字頁 0x1E1+EDI（0x1A9E6）；出場時 0x10F6B-0x10F77 以 memset 從 +0x22 起清 6 byte。三段劃分（`status_flags_block`[1..4]、`status_paralysis_flag`、`combat_aux_block`[0]）不成立。HP_max/10 的註解與 asm 一致，不必改。0x1A97F 的迴圈上限 6 與 0x10F6B 的 memset 長度 6 在第 1 階段歸為 plain_value，不在本單位的候選中，去處見「交出的事項」。

## 重大翻案

- +0x3C 是經驗值（每滿 100 升一級後剩下的餘數），不是 Ghidra 舊欄位名 `bMovement_order` 說的移動順序；src/ 與知識庫的 `exp_carry` 意思相同，定名 `exp`：我方出場清 0、其他寫 0xFF（0x10FD7、0x10FDD），升級流程讀出後加上待入帳經驗值（0x1E309）、寫回餘數（0x1E517）。
- +0x1F 是種族編號 `race_id`，不是 src/ 註解與知識庫（program_info/overview.md、battle.md、ui_menu.md、assets/races.md 的 `archetype_flag`「boss/NPC 種類」）說的原型旗標：我方寫入 character_base +0（0x10E7E）、敵方寫入 enemy_data +0（0x10DD8），顯示時加 0x8C 取種族名稱文字頁（0x181FF）。
- +0x3D 是 AI 類別 5 要去撿的格事件編號 `ai_tile_event`，不是知識庫（program_info/overview.md 的 `bAi_target_id`）說的 AI 目標角色編號：唯一的讀取在類別 5 的分支（0x13AEB），用來索引格事件已觸發旗標（0x13C42-0x13C47）。
- +0x34 的位元 0 不是獨立的「heal-boost 旗標」（program_info/overview.md、battle.md 與 src/battle/btl_aisc.c 註解的說法），而是 AI 行為類別值本身的位元 0：回復法術評分測的位元（0x15C53）落在類別的低 4 bit 之內（0x13AD7 以 0x0F 取類別、0x341CB 以 0xF0 保留其餘位元），等於「目標的類別值是奇數」。
- 章節事件寫進 +0x34 低 4 bit 的 0 與 3 是 AI 行為類別（0 = 攻擊、找位置、前進；3 = 攻擊並追指定角色），不是 src/field/chevt1.c（第 573、605、644、750、956、1125、1721 行）與 chevt2.c（第 587、607、1006、1602 行）註解說的「解除（disarm）AI 控制旗標」：寫入在 0x341CB-0x341D0，dispatcher 在 0x13AEF 把 0、在 0x13B66 把 3 分派到各自的行為；推入這些值的位置是 0x349C1、0x351D0、0x351DE、0x3569A、0x356A8、0x34E52、0x34F33、0x3509B、0x350AE、0x350C3、0x360CA、0x34EF2。
- fd2_chapter_event_handler_30__ch21_ai_ctrl 結尾的 JMP（0x351E4）跳到 0x34F39（fd2_chapter_event_handler_12__ch15_dialog_with_state 裡的 CALL），不是 src/field/chevt2.c 註解說的函式入口 0x34F02。
- 第 15 章事件寫進 +0x35 的 0 是「要追的角色編號 0」，不是 src/field/chevt1.c 註解說的旗標值：寫入在 0x34ED9，同一函式隨即把角色槽 0x40～0x49 設成類別 3（0x34EE4），dispatcher 把 +0x35 當角色編號傳給 fd2_find_char_by_id_or_template（0x13B7D）。
- +0x35／+0x36 的用途與 resource_info/fdfield.md 第 167-168 行（出場紀錄 +0x12 是「class 1/9/11 的目標」、+0x13 是「class 7 的目的格」）不同：+0x35 在類別 3、9 是目標角色編號（0x13B7D、0x13DA5），類別 1、11 不讀它；+0x35／+0x36 在類別 4、7、10 是目的格的 x、y（0x13BF6-0x13BFA、0x13D43-0x13D47）。
- +0x26 是麻痺的剩餘回合數，不是 src/spell/spelleff.c 註解的 `bStatus_sleep_flag`（睡眠）：麻庳術寫入（0x22E4B）、袪麻術清除（0x22BD0），歸 0 時顯示「痲痺消退」（0x1A9E6 的文字頁 0x1E1+4）。
- +0x22～+0x27 是連續 6 個狀態的剩餘回合數（一個 6 項陣列 `status_turns`），不是 program_info/overview.md 與 known_bugs.md 說的三段（`status_flags_block`[1..4] 的增益「旗標」、`status_paralysis_flag`、`combat_aux_block`[0] 的 `bSilence_flag`），+0x21 等級也不屬於狀態區塊：迴圈索引 0～5 逐項遞減 [+0x22+i]（0x1A97A-0x1A9A8），出場時整段 6 byte 一次清 0（0x10F6B-0x10F77）。
- 第 1 階段紀錄 I:0001a97f:1（0x1A97F 的迴圈上限 6）與 I:00010f6b:0（0x10F6B 的 memset 長度 6）寫的「跨三個區塊、不等於任何陣列或結構長度」不成立：兩個 6 都是 `status_turns` 的項數（0x1A994-0x1A9A2 以 [ESI+EDI+0x22] 索引、0x10F73 的 memset 從 +0x22 起）。
- +0x07 是「目前形態的角色編號」`form_id`，不只是 program_info/overview.md 說的肖像索引 `bPortrait_id`：出場時與 +0x08 寫同值（0x10EFC／0x10EFF），轉職只改 +0x07（0x3157A），它減 0x44 當 `enemy_data` 的索引（0x1EFDB-0x1EFE8），也用來判定等級上限（0x1E2E0-0x1E2E5）。
- 戰場陣列中我方角色槽的數量不是第 1 階段紀錄（I:00024b29:1、I:000241b1:1、I:000336be:1、I:000336f2:1、I:00025120:1）說的「遊戲規則決定的 16」：它是每章出場資料檔頭 +1 的值（0x1098B 載入、0x10AD9 當我方填入迴圈的上限），各章 4～20；劇情函式裡的 0x10、0x14 是該章的值寫死在程式裡（第 28 章用 0x14：0x33CBB）。

## 交出的事項

- **不在候選中、由本紀錄認領的 key（請編排者加進 runtime_char 的 key 清單）**，共 4 筆：
  - I:00010ab1:1（fd2_load_chapter_battle_data，0x10AB1 MOV byte ptr [EBX+0x31],0xFF）：`DROP_NONE`。
  - I:0001b68f:1（fd2_collect_dead_char_drops，0x1B68F CMP EDX,0x3，EDX 來自 0x1B68B 的 +0x31）：`DROP_DIALOG`。
  - I:0001b6f7:1（fd2_collect_pending_death_drops，0x1B6F7 CMP EDX,0xFF，EDX 來自 0x1B6F3 的 +0x31）：`DROP_NONE`。
  - I:00034ae2:1（fd2_chapter_event_handler_1e，0x34AE2 MOV byte ptr [EAX+0x31],0xFF）：`DROP_NONE`。
- **本物件定義的列舉值與長度被派給別的單位**（請編排者改派給 runtime_char，或讓那些單位沿用本紀錄的寫法，不另取一套）：
  - I:000113d1:1（rest_battle_btl_init；fd2_init_runtime_char_from_base_growth，0x113D1 MOV byte ptr [ESI+0x31],0xFF）：`DROP_NONE`。
  - I:0001ab90:1、I:0001ac05:1、I:0001ac26:1（rest_battle_btl_turn；fd2_process_battle_drop_entries，0x1AB90 CMP EAX,0x1、0x1AC05 CMP EAX,0x2、0x1AC26 CMP EAX,0x3，EAX 是 0x1AC70 讀出的掉落種類 byte）：`DROP_GOLD`、`DROP_EVENT`、`DROP_DIALOG`。
  - I:0001158e:1（rest_save_save；fd2_save_runtime_char_to_template，0x1158E AND byte ptr [EBX+0x5],0x1）：`CHARFLAG_DEAD`。
  - I:0001b69c:0、I:0001b707:0（param_memmove 的必要候選；fd2_collect_dead_char_drops 的 0x1B69C PUSH 0x3 與 fd2_collect_pending_death_drops 的 0x1B707 PUSH 0x3，都是 memmove 的長度，來源位址是 0x1B69E／0x1B709 ADD EAX,0x31 得到的 `&drop`，目的位址的間距是 0x1B6A2-0x1B6A9／0x1B70D-0x1B714 的 ESI×3）：`sizeof(drop_record)`。本紀錄的「個別決定」與「套用」已照這個寫法處理這兩筆；若不改派，param_memmove 設計時以「→ runtime_char」退回，不另設長度常數。
- **`enum facing` 的值在其他單位的使用處**（本物件定義的列舉；請那些單位沿用下列寫法，或由編排者改派給 runtime_char），共 23 筆，每筆都已讀 asm：
  - rest_gfx_rndscene，fd2_paint_char_sprite_at_world_pos（ESI 是 0x12835 MOVZX 讀出的 +0x03）：I:0001289a:1（0x1289A CMP ESI,0x1，成立時行走位移 −4）寫 `FACING_LEFT`；I:000128a6:1（0x128A6 CMP ESI,0x2，成立時 −0x720）寫 `FACING_UP`。
  - rest_gfx_rndscene，fd2_paint_char_sprite_at_world_with_mode：I:0001daa3:1（0x1DAA3 CMP EDX,0x1，成立時 −4）寫 `FACING_LEFT`；I:0001daaf:1（0x1DAAF CMP EDX,0x2，成立時列距取負再 ×4）寫 `FACING_UP`。
  - rest_gfx_rndscene，fd2_redraw_terrain_tiles_under_chars（EBP 是 0x12A6F MOVZX 讀出的 +0x03；0x12AA7 TEST EBP,EBP 為 0 時重畫 y+1 的格）：I:00012a01:1（0x12A01 CMP EBP,0x1，成立時 0x12A0B SUB ESI,EBP 得 x−1，重畫左邊兩格）寫 `FACING_LEFT`；I:00012ab6:1（0x12AB6 CMP EBP,0x2，成立時 0x12ABB SUB EBX,EBP 得 y−2；不成立走 0x12ABF-0x12AC0 的 x+1）寫 `FACING_UP`。
  - rest_battle_battle，fd2_compute_combat_bubble_screen_pos：I:0001ec74:1（0x1EC70 MOVZX 讀 +0x03、0x1EC74 CMP EAX,0x2、0x1EC77 JGE）寫 `FACING_UP`（條件是 `facing < FACING_UP`，即向下或向左）。
  - params_field_chtrans，傳給 fd2_setup_chars_and_camera_for_intro 第 9 個參數（額外角色的面向，callee 0x23454-0x23458 取低 byte 寫進 +0x03；每筆都是該次呼叫第 3 個 PUSH，之後還有 8 個 PUSH 才到 CALL）：I:00023231:0（0x23231 PUSH 0x0，CALL 0x2324C）`FACING_DOWN`；I:0002333e:0（0x2333E PUSH 0x2，CALL 0x23358）`FACING_UP`；I:000234e6:0（0x234E6 PUSH 0x0，CALL 0x234FE）`FACING_DOWN`；I:00023810:0（0x23810 PUSH 0x0，CALL 0x2382B）`FACING_DOWN`；I:00023a46:0（0x23A46 PUSH 0x2，CALL 0x23A5E）`FACING_UP`；I:00023bee:0（0x23BEE PUSH 0x2，CALL 0x23C04）`FACING_UP`；I:00023d1e:0（0x23D1E PUSH 0x1，CALL 0x23D39）`FACING_LEFT`；I:00024141:0（0x24141 PUSH 0x1，CALL 0x2415B）`FACING_LEFT`；I:000244f7:0（0x244F7 PUSH 0x2，CALL 0x24512）`FACING_UP`；I:00024799:0（0x24799 PUSH 0x2，CALL 0x247B4）`FACING_UP`；I:00025799:0（0x25799 PUSH 0x0，CALL 0x257B4）`FACING_DOWN`（這次呼叫第 6 個參數是 0x2579D 推入的 0，callee 在 0x2342B-0x23430 判定沒有額外角色，這個面向值沒有被用到；它仍在面向參數的位置，照面向值寫）。
  - params_field_chtrans，傳給同一個函式第 3 個參數（全部角色共用的面向，callee 0x23412 無號小於 4 時由 0x23419-0x2341D 取低 byte 寫進 +0x03；每筆之後還有 2 個 PUSH 才到 CALL）：I:000234f2:0（0x234F2 PUSH 0x2，CALL 0x234FE）`FACING_UP`；I:00023a52:0（0x23A52 PUSH 0x0，CALL 0x23A5E）`FACING_DOWN`；I:00025135:0（0x25135 PUSH 0x2，CALL 0x25141）`FACING_UP`。
  - 面向值的個數 4，寫 `FACING_COUNT`（本次在 `enum facing` 新增的成員，見「套用」）：params_field_chtrans 的 I:00023412:1（fd2_setup_chars_and_camera_for_intro，0x23412 CMP dword ptr [ESP+0x1C],0x4／0x23417 JNC：第 3 個參數無號小於 4 是面向值，否則是每個角色一個面向 byte 的陣列位址，0x23422-0x23426）；rest_anim_anicombt 的 I:0001dd09:1（fd2_play_death_animation_and_mark_dead，0x1DD09 MOV ECX,0x4、0x1DD0E-0x1DD15 以 EDI 的畫格索引 IDIV ECX、0x1DD17 把餘數 DL 寫進 +0x03，讓陣亡角色輪流轉四個方向）。
- **`enum drop_kind` 的值在 rest_battle_btl_ai 的使用處**：I:00013cdd:1（fd2_enemy_turn_action_dispatcher，0x13CDD CMP EDX,0x2／0x13CE0 JGE 0x13D00）。EDX 是 0x13CCE 從格事件表（[0x53A55] + 格事件編號×3 + 0x53）讀出的種類 byte；有號小於 2 時 0x13CE2-0x13CE6 把它原樣寫進 +0x31 `drop.kind`、0x13CE9-0x13CEC 把同一筆的 word 寫進 +0x32 `drop.param`，種類 0 再由 0x13CF0-0x13CF8 交給 fd2_add_item_to_inventory。所以這個 2 是掉落種類的界限「道具或金錢才撿起」，建議寫成 `DROP_EVENT`（條件 `kind < DROP_EVENT`）；請 rest_battle_btl_ai 沿用，或由編排者改派給 runtime_char。
- **`inventory_slot` 的分工**：單位清單另有單位 inventory_slot（種子 struct:inventory_slot，必要候選 18 筆，都是立即數，例如 I:0001b7b4:1、I:0001bbbf:1 的 `SLOT_EQUIPPED`／`SLOT_EMPTY`）。本紀錄只定 `runtime_char.inventory` 欄位（+0x0A、`inventory_slot[INVENTORY_SLOT_COUNT]`）與格數 `INVENTORY_SLOT_COUNT`（0x1B7A7 的迴圈上限 8）；`struct inventory_slot` 的版面（`flags`、`item_id`）與 `enum inventory_slot_flag`（`SLOT_EQUIPPED`、`SLOT_EMPTY`）由 inventory_slot 單位定案。本紀錄「設計」列出的這個 struct 與列舉只是照抄 src/include/common.h 現有的宣告、說明 +0x0A 欄位的元素型別，沒有改動，也不在「套用」中。「個別決定」寫成 `inventory_slot.flags`／`inventory_slot.item_id` 的 25 筆 array_elem 存取紀錄（例如 M:0001b7b4:R、M:0001bbbf:R、M:00010f39:W）只出現在 runtime_char 的候選中（inventory_slot 單位的候選沒有記憶體存取紀錄），而且每一筆都是經 `runtime_char.inventory` 的某一格存取（格位址 = 紀錄位址 + 格號×2 + 0xA，0x1B7AC-0x1B7B4、0x1BBB7-0x1BBBF、0x10F51-0x10F59），所以由本紀錄認領；inventory_slot 單位若改了欄位名稱，這 25 筆的寫法跟著改。
- **`status_turns[STATUS_SLOT_COUNT]` 成立後失效的 plain_value 紀錄**（第 1 階段歸為 plain_value，不在任何單位的候選中；交給第 36 張逐函式改寫時改成與陣列長度相連的寫法），共 6 筆：
  - I:0001a97f:1（fd2_tick_status_effects_and_show_messages，src/battle/btl_turn.c；0x1A97F CMP EDI,0x6，0x1A994-0x1A9A2 以 [ESI+EDI+0x22] 索引）：寫成 `STATUS_SLOT_COUNT`。
  - I:00010f6b:0（fd2_init_runtime_char_for_battle，src/battle/btl_init.c；0x10F6B PUSH 0x6，memset 從 0x10F73 的 +0x22 起）：寫成 `sizeof` 該陣列。
  - I:000113c1:0（fd2_init_runtime_char_from_base_growth，src/battle/btl_init.c；0x113C1 PUSH 0x6，memset 從 0x113C5 的 +0x22 起）：寫成 `sizeof` 該陣列。
  - I:00010ab5:0（fd2_load_chapter_battle_data，src/rsrc/rsrc.c；0x10AB5 PUSH 0x6，memset 從 0x10AB9 的 +0x22 起）：寫成 `sizeof` 該陣列。
  - I:0001157e:0（fd2_save_runtime_char_to_template，src/save/save.c；0x1157E PUSH 0x6，memset 從 0x11582 的 +0x22 起）：寫成 `sizeof` 該陣列。
  - I:000285c5:0（fd2_execute_summon_spell_cast，src/spell/spellcin.c；0x285C5 PUSH 0x3，memset 從 0x285C9 的 +0x25 起，清毒、麻痺、封咒三項）：寫成 `STATUS_SLOT_COUNT - STATUS_POISON`，與本紀錄對 I:00018276:1 的寫法同義。
- **法術編號基準 0x11**：I:00015cbd:1（fd2_score_spell_candidate，0x15CBD ADD EAX,0x11）的寫法 `offsetof(runtime_char, status_turns) - 0x11` 中，字面 0x11 是第一個增益法術的編號（0x15C21 的下界 0x11、0x15CB0 的上界 0x14 限定法術 0x11～0x13）。法術編號常數定案後（I:00015c21:1、I:00015cb0:1 在 params_battle_btl_aisc）這個 0x11 要改用同一個常數。
- **退回的 106 筆**已在「紀錄對應」逐筆寫明去處（14 個 `consts_*` 單位與 object2_000521b3），沒有需要新增的單位：
  - 進階職業範圍的邊界 8 與 0x19（0x1C9A4／0x1C9A9 等 8 個函式共 16 筆，加上 0x19031 的 8）退給 `consts_job_id`：它們是與 +0x20 `job_id` 比較的職業編號；同一段指令加上去的 30（0x1C9AE 等）退給 `consts_exp_level_rule`。兩個單位設計時要互相對照，讓「職業 9～0x18 的等級加 30」這條規則的寫法一致。
  - 轉職候選（0x317EB-0x31829）中，基本形態上限 0x12、形態位移 0x20／0x32 退給 `consts_promotion`，排除的 7（蘭斯洛特）與另查道具的 9（悠妮）退給 `consts_char_id`；兩者都是與 +0x07 `form_id` 比較或相加的值。
  - I:00023eec:1（0x23EEC CMP EAX,0x10）與 I:00023f1c:1（0x23F1C CMP EAX,0x9）退給 object2_000521b3：兩個迴圈上限是第 20 章結尾兩景座標表的長度 16 與 9（0x23EDB／0x23EE0、0x23F0A／0x23F10 以迴圈索引取區域陣列，陣列由 0x521F6、0x52206、0x52216、0x5221F 的表複製而來）。
- **0x53BE7 的 src/ 名稱與用途不符**：src/include/rsrc.h 把它叫 `data_fd2_resource_portrait_cache_total_size`，但它存的是該章出場資料檔頭 +1 的我方角色槽數（0x10283-0x10287、0x10987-0x1098B 寫入，0x10AD9 當我方填入迴圈的上限）。交給擁有 0x53BE7 的單位（object2_00053a81）核對後改名。
- **0x53BEB 的 src/ 名稱與用途不符**：src/include/battle.h 把它叫 `data_fd2_battle_party_member_count`，但它是戰場陣列已使用的角色總數（我方、友軍、敵方都算），不是我方人數：fd2_init_runtime_char_for_battle 以它當新角色在戰場陣列的索引（0x10C69-0x10C7F 的 idx×0x50 加 [0x53A45]），建立完就遞增（0x1100B INC）；fd2_collect_dead_char_drops（0x1B66B）、fd2_collect_pending_death_drops（0x1B6CF）、fd2_kill_runtime_chars_from_index_to_end（0x35BE3）都拿它當掃描整個戰場陣列的上限。本紀錄各處寫的「角色總數」指的就是它，「我方角色槽數」是上一項的 0x53BE7。交給擁有 0x53BEB 的單位（object2_00053a81）核對後改名。
- **知識庫與 src/ 註解要跟著改的地方**（「重大翻案」各項的舊說法）：src/field/chevt1.c、chevt2.c 的 disarm 註解、src/battle/btl_aisc.c 的 heal-boost 註解、src/spell/spelleff.c 的 `bStatus_sleep_flag` 註解交給第 36 張逐函式改寫；program_info/overview.md 的 runtime_char 版面，以及 battle.md、ui_menu.md、known_bugs.md、spell.md、assets/races.md、assets/text/global_text.md 的舊欄位名（`archetype_flag`、`exp_carry`、`status_flags_block`、`combat_aux_block`、heal-boost）與 resource_info/fdfield.md 第 167-168 行交給知識庫翻新（第 39 張）。

## 套用

struct 版面與既有名稱已與 src/include/common.h 一致，不改；這次相對於已套用狀態要改的是下列兩個檔案。`enum facing` 新增成員後，Ghidra 的 `/fd2/common/facing` 由 ghidra_apply.py 依 header 加上同一個成員，沒有手動項目。0x1B69C 與 0x1B707 的立即數 3 是 `drop_record` 的長度（見第 317 則後續事項），在 src/ 寫成與長度相連的寫法；`sizeof(drop_record)` 是編譯期常數 3，FD2.EXE 不變。

### 1. src/battle/btl_turn.c

fd2_collect_dead_char_drops 與 fd2_collect_pending_death_drops 各有一個 memmove 呼叫，兩處都照下面改（兩個函式的寫法相同）：

- 第 3 個參數 `3` 改成 `sizeof(drop_record)`。
- 第 1 個參數中的 `drop_count * 3` 改成 `drop_count * (int)sizeof(drop_record)`（asm 0x1B6A2-0x1B6A9、0x1B70D-0x1B714 的 ESI×3 是輸出緩衝區每筆的間距，同樣是 `drop_record` 的長度；加 `(int)` 讓運算式型別與原本相同）。

改完後的呼叫：

```c
            memmove((void *)(out_buffer + drop_count * (int)sizeof(drop_record)),
                    pChar + offsetof(runtime_char, drop), sizeof(drop_record));
```

### 2. src/include/common.h

- `enum facing` 新增成員 `FACING_COUNT = 4`，放在 `FACING_RIGHT = 3` 之後（`FACING_RIGHT = 3` 後面補逗號），註解 `/* number of facing values */`。理由：0x1DD09-0x1DD17 以 4 為除數取餘數當面向值、0x23412 以無號小於 4 判定參數是面向值，兩處的 4 都是面向值的個數；比照同檔 `enum status_slot` 把 `STATUS_SLOT_COUNT` 放在列舉裡的寫法。只加列舉常數，沒有任何 .c 使用它（使用處 I:00023412:1、I:0001dd09:1 屬其他單位，見「交出的事項」），FD2.EXE 不變。

```c
/* runtime_char.facing */
enum facing {
    FACING_DOWN  = 0,
    FACING_LEFT  = 1,
    FACING_UP    = 2,
    FACING_RIGHT = 3,
    FACING_COUNT = 4    /* number of facing values */
};
```

- `enum ai_class` 四個成員的行尾註解改成與 asm 一致（名稱與值不變）：

```c
    AI_CLASS_ATTACK_SEEK_ADVANCE = 0,   /* attack, else reposition, else advance, else rest */
    AI_CLASS_ATTACK_SEEK         = 1,   /* attack, else reposition, else rest */
    AI_CLASS_ATTACK_ONLY         = 2,   /* attack, else physical attack scoring; rest if that returns 0 */
    AI_CLASS_SCORED_ACTION       = 11,  /* cast if spell score >= 6; then attack if physical score >= 6, else reposition, else rest */
```

  其中 `AI_CLASS_ATTACK_SEEK` 一行現在的內容已經相同，不必動；改的是 0、2 與 11 三行（依據 0x13B19-0x13B21 → 0x13C06-0x13C0F、0x13B5F-0x13B64 → 0x13B1E → 0x13C06-0x13C0F、0x13E07-0x13E52：施放法術的 0x13E1C 之後沒有跳躍，物理攻擊評分與找位置都照常進行）。

### 3. 驗證

建置後以 `tools/data_design/apply.py gate` 判定：預期 `identical`。任何一處改寫後 codegen 不同，套用者把該處恢復原狀並回報受阻，不自行換寫法。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0xa | 1 | offsetof(runtime_char, inventory) | 000114a8,000114aa,000114ad,000114b2 |  |
| local:fd2_any_char_has_item:char_idx | 0x10 | 1 | 0x10 | 00024b24,00024b28,00024b29,00024b2c,00024b2f | 保留字面：fd2_any_char_has_item 掃描的角色槽 0～15 的上限（0x24B2F 把索引傳給 fd2_find_inventory_slot_with_item）。這個函式只有三個呼叫者，都在第 23、27 章（0x247BE fd2_chapter_23_end、0x25186 fd2_chapter_27_end、0x33B3F fd2_chapter_27_init），兩章出場資料檔頭 +1 的我方角色槽數都是 16（FDFIELD.DAT 的值）；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限（各章的值 4～20，第 28～30 章是 20），所以 16 不是戰場陣列的規則常數，不設全域常數 |
| local:fd2_build_usable_spell_list:byte_iter | 0x5 | 1 | SPELLS_KNOWN_BITMAP_SIZE | 0001c29e,0001c2a2,0001c2a7 |  |
| local:fd2_chapter_02_end:iVar2 | 0x5 | 1 | 0x5 | 00022f44,00022f52,00022f57-00022f61 | 保留字面：第 2 章受檢查的角色槽範圍 5～0xA 的起點，即我方之後的第一個角色槽（0x22F57-0x22F5E 乘 0x50 取元素）。5 是第 2 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_02_end:iVar2 | 0xb | 1 | 0xB | 00022f51,00022f52,00022f55 | 保留字面：第 2 章受檢查的角色槽範圍 5～0xA 的終點（不含），即起點 5 加出場資料中接在我方之後的 6 個單位；由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_02_post_action:iVar1 | 0x5 | 1 | 0x5 | 000206d5,000206da,000206dd,000206e2-000206f2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_02_post_action:iVar1 | 0xb | 1 | 0xB | 000206dc,000206dd,000206e0,000206fb | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_09_init:iVar1 | 0xb | 1 | 0xB | 0003328d,0003328f,000332a6,000332a7,000332aa | 保留字面：第 9 章開場設成朝上的角色槽 0～0xA 的上限（0x332A1 寫 +0x03）。11 是第 9 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_16_end:iVar2 | 0x8 | 1 | 0x8 | 00023a66,00023a6a-00023a6e,00023a70 | 保留字面：第 16 章劇情指定的角色槽範圍 0x42～0x49 的個數（0x23A70 的 LEA EAX,[EBX+0x42] 換成角色槽），由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_20_end:iVar1 | 0x9 | 1 | - | 00023ef1,00023f1c,00023f1f | → object2_000521b3：迴圈上限是區域陣列的長度，不是角色槽的詞彙：0x23F0A／0x23F10 以 [ESP+EAX+0x20]、[ESP+EAX+0x2C] 索引第 2 景的 X／Y 座標陣列，兩者是 0x23EA6-0x23EB9 從 0x52216、0x5221F 複製來的 9 byte 表（data_fd2_chapter_ch20_end_scene2_char_pos_*_table）；應寫成與該表長度相連的寫法 |
| local:fd2_chapter_20_end:iVar1 | 0x10 | 1 | - | 00023ec4,00023eec,00023eef | → object2_000521b3：迴圈上限是區域陣列的長度，不是角色槽的詞彙：0x23EDB／0x23EE0 以 [ESP+EAX]、[ESP+EAX+0x10] 索引第 1 景的 X／Y 座標陣列，兩者是 0x23E90／0x23EA0 從 0x521F6、0x52206 複製來的 16 byte 表（data_fd2_chapter_ch20_end_scene1_char_pos_*_table）；應寫成與該表長度相連的寫法 |
| local:fd2_chapter_20_post_action:iVar3 | 0x15 | 1 | 0x15 | 000209f4,000209f9,000209fc,00020a01 | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x15，0x20A01 加 0xF 後是角色槽 0x24），由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_20_post_action:iVar3 | 0x26 | 1 | 0x26 | 0002096e,00020973,00020976,0002097b | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x26，0x2097B 加 0xF 後是角色槽 0x35），由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_20_post_action:iVar3 | 0x2e | 1 | 0x2E | 00020a17,00020a1c,00020a1f,00020a24 | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x2E，0x20A24 加 0xF 後是角色槽 0x3D），由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_21_end:var_10 | 0x10 | 2 | 0x10 | 000241ac,000241b1,000241b4 | 保留字面：第 21 章掃描的角色槽 0～15 的上限（0x241BC 把索引傳給 fd2_find_inventory_slot_with_item）。16 是第 21 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_23_init:iVar3 | 0x10 | 1 | 0x10 | 000336ed,000336f1,000336f2,000336f5 | 保留字面：第 23 章恢復 +0x05／+0x03 的角色槽 0～15 的上限（0x336F7-0x33714）。16 是第 23 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_23_init:uVar2 | 0x10 | 1 | 0x10 | 000336b0,000336b4,000336b5,000336bd,000336be,000336c1 | 保留字面：第 23 章標成死亡的角色槽 0～15 的上限（0x336B5 把索引傳給 fd2_mark_char_as_dead）。16 是第 23 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_27_end:bVar2 | 0x10 | 1 | 0x10 | 0002511d-00025123 | 保留字面：第 27 章清除 +0x05 的角色槽 0～15 的上限：迴圈本體（0x25107-0x25116）只寫戰場陣列元素的 +0x05，沒有索引場景座標表。16 是第 27 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_28_init:char_iter | 0x14 | 1 | 0x14 | 00033cea,00033cee,00033cef,00033cf2 | 保留字面：第 28 章恢復的角色槽 0～0x13 的上限（0x33CEA-0x33CF2）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_28_init:iter_or_addr | 0x14 | 1 | 0x14 | 00033cad,00033cb1,00033cb2,00033cba,00033cbb,00033cbe | 保留字面：第 28 章標成死亡的角色槽 0～0x13 的上限（0x33CB2 把索引傳給 fd2_mark_char_as_dead）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_event_handler_06__ch2_reinforcement:iVar2 | 0x5 | 1 | 0x5 | 00034499,0003449e,000344a0-000344b0,000344bb,000344be | 保留字面：第 2 章事件改寫的角色槽範圍 5～0xA 的起點，即我方之後的第一個角色槽。5 是第 2 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| local:fd2_chapter_event_handler_06__ch2_reinforcement:iVar2 | 0xb | 1 | 0xB | 000344ba,000344bb,000344be | 保留字面：第 2 章事件改寫的角色槽範圍 5～0xA 的終點（不含），與 0x22F52 同一個範圍；由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_event_handler_0d__ch15_dialog_with_state:iVar1 | 0x40 | 1 | 0x40 | 00034ec2,00034ec7,00034ec9-00034ed9,00034ede,00034edf | 保留字面：第 15 章事件改寫的角色槽範圍 0x40～0x49 的起點，由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_event_handler_0d__ch15_dialog_with_state:iVar1 | 0x49 | 1 | 0x49 | 00034edf,00034ee2 | 保留字面：第 15 章事件改寫的角色槽範圍 0x40～0x49 的終點（含，0x34EE2 JLE），由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_chapter_event_handler_1e__ch9_laiting_defeat:iVar2 | 0xc | 1 | 0xC | 00034a85,00034a8a,00034a8c-00034a9c,00034aa1-00034aa5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| local:fd2_load_chapter_battle_data:pTemplate\|m:g:data_fd2_shared_menu_party_roster_buffer_ptr | 0x50 | 1 | RUNTIME_CHAR_SIZE | 00010ace |  |
| local:fd2_render_full_char_stat_panel:iVar1 | 0x3 | 1 | STATUS_SLOT_COUNT - STATUS_POISON | 00018271,00018275,00018276,00018279 |  |
| local:fd2_tick_summon_anim_variant_c_5slot_radial:var_14\|m:f:runtime_char.team | 0x0 | 2 | TEAM_ENEMY | 00027053,00027058 |  |
| m:b:m:g:data_fd2_battle_runtime_char_array_ptr+0x3 | 0x0 | 1 | FACING_DOWN | 000134f7 |  |
| m:b:m:g:data_fd2_battle_runtime_char_array_ptr+0x5 | 0x1 | 1 | CHARFLAG_DEAD | 00014721,00014725 |  |
| m:b:ptr:f:runtime_char[]+0x3 | 0x0 | 1 | FACING_DOWN | 0001f0ca,0001f0d4 |  |
| m:b:ptr:f:runtime_char[]+0x3 | 0x1 | 2 | FACING_LEFT | 00013040,000134c2-000134c8 |  |
| m:b:ptr:f:runtime_char[]+0x3 | 0x2 | 1 | FACING_UP | 0001f0c8-0001f0cc |  |
| m:b:ptr:f:runtime_char[]+0x5 | 0x1 | 4 | CHARFLAG_DEAD | 000147b0,000147b4 |  |
| m:b:ptr:f:runtime_char[]+0x6 | 0x1 | 1 | TEAM_NPC | 000149bb,000149be |  |
| m:b:ptr:f:runtime_char[]+0x6 | 0x2 | 1 | TEAM_PLAYER | 000149cf,000149d2 |  |
| m:b:ptr:f:runtime_char[]+0x7 | 0x12 | 1 | - | 00018a5f,00018a63,00018a66,00018a7a | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12） |
| m:b:ptr:f:runtime_char[]+0x7 | 0x13 | 1 | - | 00018a68,00018a6b,00018a7a | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x13） |
| m:b:ptr:f:runtime_char[]+0x7 | 0x1c | 3 | - | 000188f9,000188fd,00018900,00018902 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| m:b:ptr:f:runtime_char[]+0x7 | 0x22 | 1 | - | 00018a6d,00018a70,00018a72 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x22，轉職形態） |
| m:b:ptr:f:runtime_char[]+0x7 | 0x79 | 1 | - | 0002023d,00020241,00020244 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x8 | 1 | - | 00020d52,00020d55,00020d72 | → consts_item_use_effect：屬於道具使用效果代碼列舉（item_effect 的 use_effect）的資料物件：比較的是效果代碼 8 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x9 | 1 | - | 00020d7f,00020d82,00020d97 | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 9 |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0xa | 1 | - | 00020d99,00020d9c,00020db1 | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 0xA |
| m:b:ret:fd2_get_item_effect_entry+0xd | 0x13 | 1 | - | 00020f0a,00020f0d,00020f4b | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 0x13 |
| m:f:runtime_char.ai_class | 0x0 | 3 | AI_CLASS_ATTACK_SEEK_ADVANCE | 00034a9c,00013ad4-00013af5 |  |
| m:f:runtime_char.ai_class | 0x1 | 2 | AI_CLASS_ATTACK_SEEK | 00013b26-00013b44,00013b1e-00013b21,00013c06 |  |
| m:f:runtime_char.ai_class | 0x2 | 1 | AI_CLASS_ATTACK_ONLY | 00013b46-00013b64,00013b1e-00013b21,00013c06 |  |
| m:f:runtime_char.ai_class | 0x3 | 1 | AI_CLASS_ATTACK_CHASE_CHAR | 00013b66-00013bd7 |  |
| m:f:runtime_char.ai_class | 0x4 | 1 | AI_CLASS_MOVE_TO_TILE | 00013bdc-00013c14 |  |
| m:f:runtime_char.ai_class | 0x5 | 1 | AI_CLASS_ATTACK_LOOT_TILE | 00013c19-00013d24 |  |
| m:f:runtime_char.ai_class | 0x7 | 2 | AI_CLASS_ESCAPE_AT_TILE | 00013d20 |  |
| m:f:runtime_char.ai_class | 0x8 | 1 | AI_CLASS_SKIP_TURN | 00013d97,00013d9a |  |
| m:f:runtime_char.ai_class | 0x9 | 1 | AI_CLASS_FOLLOW_CHAR | 00013da0-00013de0 |  |
| m:f:runtime_char.ai_class | 0xa | 1 | AI_CLASS_ATTACK_MOVE_TO_TILE | 00013de5-00013dfd |  |
| m:f:runtime_char.ai_class | 0xb | 1 | AI_CLASS_SCORED_ACTION | 00013e02-00013e52 |  |
| m:f:runtime_char.ai_class | 0xf | 1 | AI_CLASS_MASK | 00013ad7 |  |
| m:f:runtime_char.ai_class | 0x40 | 1 | AI_FLAG_PREFER_PHYSICAL | 00014f4c-00014f52,00014fe5-00014fe9,00015000-00015002 |  |
| m:f:runtime_char.ai_class | 0x80 | 3 | AI_FLAG_HEAL_ITEM_PRIORITY | 000158d1,000158d5-000158de |  |
| m:f:runtime_char.ai_class | 0x83 | 1 | AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_CHASE_CHAR | 00034cc7 |  |
| m:f:runtime_char.ai_class | 0xf0 | 1 | ~AI_CLASS_MASK | 000341c8-000341d0 |  |
| m:f:runtime_char.ai_param1 | 0x0 | 1 | - | 00034ed9,00013adc,00013b7d,00013b81,00034ee4 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 ai_param1 的目標角色 0 索爾） |
| m:f:runtime_char.ap | 0xc | 1 | - | 000277ed,00027822,00027834 | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0xC） |
| m:f:runtime_char.ap | 0xf | 1 | - | 000277bf,00027822,00027834 | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0xF） |
| m:f:runtime_char.ap | 0x12 | 1 | - | 000277fa,00027822,00027834 | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0x12） |
| m:f:runtime_char.ap | 0x14 | 1 | - | 000277d6,00027822,00027834 | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0x14） |
| m:f:runtime_char.base_dx | 0xf | 1 | - | 0001b794,0001b796,0001b79b,0001b79f | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（速度增益狀態對 DX 基值 +15，與風行術 0x22A47／0x22A4C 的 +15 同一個值）：是遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
| m:f:runtime_char.char_id | 0x6 | 1 | - | 00034ade | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 6 萊汀） |
| m:f:runtime_char.char_id | 0x9 | 1 | - | 00035cb2,00035cb6,00035cb9 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
| m:f:runtime_char.char_id | 0xc | 1 | - | 0002c8f2,0002c912,0002c915,0002c91c | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（章節文字中角色結局段落的起始頁 0xC） |
| m:f:runtime_char.char_id | 0x18 | 1 | - | 0001bdd0,0001bdd3,0001bdde | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x18 希爾法） |
| m:f:runtime_char.char_id | 0x7e | 1 | - | 000254d8 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 0x7E 空魔神） |
| m:f:runtime_char.evade | 0xf | 1 | - | 00022a47,00022a4c | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（風行術的增益量 15，與 I:00022a47:1 同值） |
| m:f:runtime_char.facing | 0x0 | 1 | FACING_DOWN | 00012edf,000134b3-000134b8 |  |
| m:f:runtime_char.facing | 0x1 | 1 | FACING_LEFT | 00023ee7 |  |
| m:f:runtime_char.facing | 0x2 | 6 | FACING_UP | 000131ba,000134cf-000134d5 |  |
| m:f:runtime_char.facing | 0x3 | 1 | FACING_RIGHT | 00023f17 |  |
| m:f:runtime_char.flags | 0x1 | 23 | CHARFLAG_DEAD | 00010b13 |  |
| m:f:runtime_char.flags | 0x5 | 1 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT | 00013aca,00013ace |  |
| m:f:runtime_char.flags | 0x7f | 2 | ~CHARFLAG_ACTED | 00013555 |  |
| m:f:runtime_char.flags | 0x80 | 4 | CHARFLAG_ACTED | 00011917,0001191b |  |
| m:f:runtime_char.flags | 0x81 | 6 | CHARFLAG_DEAD \| CHARFLAG_ACTED | 00013594,00013598 |  |
| m:f:runtime_char.flags | 0x85 | 2 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT \| CHARFLAG_ACTED | 00011832,00011836 |  |
| m:f:runtime_char.form_id | 0x2 | 1 | - | 00027a04,00027a07,00027a14 | → consts_figani_resource：屬於 FIGANI.DAT 資源編號的資料物件（每個形態 3 筆資源中的第 2 筆）：不是 runtime_char 的欄位值 |
| m:f:runtime_char.form_id | 0x6 | 1 | - | 00034ada | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 6 萊汀） |
| m:f:runtime_char.form_id | 0x7 | 1 | - | 000317f0,000317f3 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（7 蘭斯洛特） |
| m:f:runtime_char.form_id | 0x9 | 1 | - | 00031829,0003182c | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
| m:f:runtime_char.form_id | 0x12 | 1 | - | 000317eb,000317ee,0003180a | → consts_promotion：屬於轉職資料（基本形態編號上限 0x12，等於 data_fd2_ui_per_basic_portrait_class_change_key_item_id_table 的長度）的資料物件 |
| m:f:runtime_char.form_id | 0x1a | 1 | - | 00028c27,00028c2c | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1A） |
| m:f:runtime_char.form_id | 0x1c | 2 | - | 0001f1a3,0001f1a7,0001f1aa,0001f1c9 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| m:f:runtime_char.form_id | 0x1e | 2 | - | 0001e2e0,0001e2e3,0001e2ea | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1E） |
| m:f:runtime_char.form_id | 0x1f | 3 | - | 0001e2e5,0001e2e8,0001e2ea | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1F） |
| m:f:runtime_char.form_id | 0x20 | 1 | - | 00031800-00031808 | → consts_promotion：屬於轉職資料（基本形態到預設轉職形態的編號位移 0x20）的資料物件 |
| m:f:runtime_char.form_id | 0x32 | 1 | - | 00031823-00031827 | → consts_promotion：屬於轉職資料（基本形態到持道具轉職形態的編號位移 0x32）的資料物件：角色編號空間的算術，不是 runtime_char 的版面 |
| m:f:runtime_char.form_id | 0x36 | 1 | - | 00028c2e,00028c33 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x36） |
| m:f:runtime_char.form_id | 0x44 | 2 | - | 0001c8a3,0001c8a7,0001c8aa | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44） |
| m:f:runtime_char.form_id | 0x4b | 2 | - | 0001c9b1,0001c9b5,0001c9b8 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（分界 0x4B） |
| m:f:runtime_char.form_id | 0x79 | 5 | - | 0001160d,00011612,00011615,0001161b,0001161c | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| m:f:runtime_char.form_id | 0x7e | 1 | - | 000254d4,000254d8 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 0x7E 空魔神） |
| m:f:runtime_char.hit | 0xf | 1 | - | 00022a47,00022a4c,00022a57 | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（風行術的 DX 增益量 15）：遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
| m:f:runtime_char.hp_current | 0x45 | 1 | - | 0001e81b,0001e81f,0001e827-0001e832,0001e84c | → consts_hp_bar_geometry：屬於戰鬥 HP 條畫面幾何的資料物件（可填滿段數 0x45）：不是 runtime_char 的欄位值 |
| m:f:runtime_char.hp_current | 0x46 | 1 | - | 0001e8fb-0001e908 | → consts_hp_bar_geometry：屬於戰鬥 HP 條畫面幾何的資料物件（滿格段數 0x46）：不是 runtime_char 的欄位值 |
| m:f:runtime_char.hp_max | 0x140 | 1 | - | 00023ab2,00023ab6,00023abb | → consts_ch16_rule：屬於第 16 章劇情規則數值的資料物件（hp_max 門檻 320）：比較的對象是 runtime_char.hp_max，但值是劇情條件，不是欄位列舉 |
| m:f:runtime_char.job_id | 0x8 | 8 | - | 0001c9a0,0001c9a4,0001c9a7 | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| m:f:runtime_char.job_id | 0x13 | 1 | - | 0001f1ac,0001f1b0,0001f1b3,0001f1c3 | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x13 龍騎士） |
| m:f:runtime_char.job_id | 0x19 | 8 | - | 0001c9a9,0001c9ac | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| m:f:runtime_char.job_id | 0x1a | 1 | - | 00022db5,00022db8 | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x1A ？？？） |
| m:f:runtime_char.job_id | 0x96 | 5 | - | 00018230,00018235,0001823c | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| m:f:runtime_char.level | 0x14 | 1 | - | 000317e2,000317e6,000317e9 | → consts_promotion：屬於轉職規則數值的資料物件（可轉職的最低等級 20） |
| m:f:runtime_char.level | 0x1e | 9 | - | 00019031-00019043 | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| m:f:runtime_char.level | 0x28 | 1 | - | 0001e2ef,0001e2f2 | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級上限 40） |
| m:f:runtime_char.level | 0x63 | 2 | - | 0001e2ea,0001e2ed,0001e2f2 | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（形態 0x1E／0x1F 的等級上限 99） |
| m:f:runtime_char.mp_max | 0x14 | 1 | - | 0001bdd9,0001bddc,0001bdde | → consts_spell_data：屬於法術資料（傳送術 MP 消耗 20）的資料物件：遊戲規則數值 |
| m:f:runtime_char.race_id | 0x4 | 1 | - | 0001f1b5,0001f1b9,0001f1bc,0001f1c3 | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（4 龍人） |
| m:f:runtime_char.race_id | 0x5 | 1 | - | 0001f1b5,0001f1be,0001f1c1,0001f1c3 | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（5 魔族） |
| m:f:runtime_char.race_id | 0xa | 4 | - | 00011909,0001190c,00011aa3 | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| m:f:runtime_char.race_id | 0x8c | 2 | - | 000181ff,00018204,0001820b | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（種族名稱頁基底 0x8C） |
| m:f:runtime_char.status_turns[] | 0x64 | 2 | 100 | 00033350,00022dfe,00022e01 | 保留字面：第 10 章劇情把麻痺回合數設成 100，是劇情指定值，沒有可重用的名稱 |
| m:f:runtime_char.team | 0x0 | 9 | TEAM_ENEMY | 00014ae4,00014ae8 |  |
| m:f:runtime_char.team | 0x1 | 4 | TEAM_NPC | 0001ae40,0001ae44,0001ae47 |  |
| m:f:runtime_char.team | 0x2 | 12 | TEAM_PLAYER | 00010aad |  |
| m:g:data_fd2_battle_current_active_char_idx | 0x0 | 1 | 0x0 | 0001a781 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱；0x1A781 把它寫進 0x53AE9，我方回合從槽 0 開始 |
| m:g:data_fd2_battle_party_member_count | 0x3 | 1 | 0x3 | 00035dd6,00035ddb,00035de3,00035f12,00035f25 | 保留字面：第 29 章劇情的候選角色槽個數（0x35DD6-0x35DE3 把角色總數的低 byte 減 3 存進格事件旗標第 0x15 項，當最後三個角色槽的第一個），是該章劇情的數，不是角色槽編號，也沒有可重用的名稱 |
| m:g:data_fd2_battle_party_member_count | 0x10 | 1 | 0x10 | 00024ebe,00024ec3,00024ec6,00024ecc,00024efe,00024f00 | 保留字面：第 26 章掃描迴圈的起始角色槽，即我方之後的第一個角色槽：迴圈本體（0x24ECE-0x24EF0）只以 EDX×0x50 取戰場陣列元素、比對 +0x07 並寫 +0x00／+0x01，沒有索引 0x24EB7 複製的 16 byte 場景表，所以它是角色槽編號而不是表的長度（兩者同值是因為場景表每個我方角色槽一項）。16 是第 26 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0xb | 1 | offsetof(runtime_char, inventory) + offsetof(inventory_slot, item_id) | 0001b73f,0001b745-0001b74c |  |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 000285be-000285cd |  |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0x50 | 5 | RUNTIME_CHAR_SIZE | 00012c19,00012c23,00012c26 |  |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0xfa0 | 1 | data_fd2_battle_runtime_char_array_ptr + 0x32 | 00023659,0002365e,00023663,00023666,0002366a | 常數索引與元素大小折成的位移；索引保留字面 |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0xff0 | 1 | data_fd2_battle_runtime_char_array_ptr + 0x33 | 0002366e,00023673,00023678,0002367b,0002367f | 常數索引與元素大小折成的位移；索引保留字面 |
| m:g:data_fd2_battle_runtime_char_array_ptr | 0x1040 | 1 | data_fd2_battle_runtime_char_array_ptr + 0x34 | 00023683,00023688,0002368d,00023690,00023694 | 常數索引與元素大小折成的位移；索引保留字面 |
| m:g:data_fd2_battle_runtime_char_array_ptr\|ptr:f:runtime_char[] | 0x50 | 1 | RUNTIME_CHAR_SIZE | 00012c71,00012c85,00012c88 |  |
| m:g:data_fd2_shared_menu_party_roster_buffer_ptr | 0x50 | 2 | RUNTIME_CHAR_SIZE | 00012cbb,00012cc5,00012cc8 |  |
| param:fd2_animate_warp_teleport_char#0 | 0x1 | 1 | 0x1 | 0002541d,0002541f,00025407 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x37 | 1 | offsetof(runtime_char, base_ap) | 00020d68,00020d72 |  |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x39 | 1 | offsetof(runtime_char, base_dp) | 00020d72,00020d95,00020d97 |  |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x3b | 1 | offsetof(runtime_char, move_range) | 00020f3e,00020f4b |  |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x3e | 1 | offsetof(runtime_char, base_dx) | 00020d72,00020daf,00020db1 |  |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x42 | 1 | offsetof(runtime_char, hp_max) | 00020d72,00020ee6,00020ee8 |  |
| param:fd2_apply_item_stat_modifier_with_anim#2 | 0x46 | 1 | offsetof(runtime_char, mp_max) | 00020d72,00020f03,00020f05 |  |
| param:fd2_apply_status_effect_with_anim#4 | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 00022a8f,00022a9f |  |
| param:fd2_apply_status_effect_with_anim#4 | 0x26 | 1 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) | 00022bd0,00022bdc,00022a9f |  |
| param:fd2_cast_status_cure_spell#4 | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 00020cfb,00020d0e |  |
| param:fd2_cast_status_cure_spell#4 | 0x26 | 1 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) | 00020d0e,00020d44,00020d50 |  |
| param:fd2_cast_status_inflict_spell#4 | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 00028654,00028664 |  |
| param:fd2_cast_status_inflict_spell#4 | 0x26 | 2 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) | 00020e74,00020e87 |  |
| param:fd2_cast_status_inflict_spell#4 | 0x27 | 2 | offsetof(runtime_char, status_turns[STATUS_SILENCE]) | 00020e87,0002101a,00021025 |  |
| param:fd2_cast_status_inflict_spell_wrapper#4 | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 00022cc9,00022cd5,00022bfb |  |
| param:fd2_cast_status_inflict_spell_wrapper#4 | 0x26 | 1 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) | 00022e4b,00022e57,00022bfb |  |
| param:fd2_cast_status_inflict_spell_wrapper#4 | 0x27 | 1 | offsetof(runtime_char, status_turns[STATUS_SILENCE]) | 00022beb,00022bfb |  |
| param:fd2_check_char_is_dead#0 | 0x0 | 5 | 0x0 | 000208d9-000208e5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x1 | 5 | 0x1 | 00020a96-00020aa2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x2 | 1 | 0x2 | 00020b59-00020b60,00020b65 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x6 | 2 | 0x6 | 0002312b,0002312d,00023135,00023137 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x8 | 1 | 0x8 | 00034823,00034825,0003482a,0003482d,0003482f | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0xe | 1 | 0xE | 0002074c-00020758 | 保留字面：第 12 章我方之後的第一個角色槽（0x2074E 傳給 fd2_check_char_is_dead）。14 是第 12 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數；槽內的單位由出場資料順序決定 |
| param:fd2_check_char_is_dead#0 | 0x10 | 4 | 0x10 | 000208e7-000208f3 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x11 | 4 | 0x11 | 000208f5-00020901 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x12 | 1 | 0x12 | 00020afb-00020b07 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x14 | 1 | 0x14 | 00020bff-00020c0d | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x2b | 1 | 0x2B | 0002332c,0002332e,00023333,00023336,00023338 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x32 | 1 | 0x32 | 00020716-0002071d | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x33 | 1 | 0x33 | 00020724-0002072b | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x34 | 3 | 0x34 | 0002088f-0002089b | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x3b | 1 | 0x3B | 000207de-000207ea | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x40 | 2 | 0x40 | 00020831-0002083d | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_char_is_dead#0 | 0x41 | 1 | 0x41 | 00020859-00020860 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_check_party_has_char_id#0 | 0x12 | 2 | - | 00020881-0002088d | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x15 | 1 | 0x15 | 00033ea2,00033ea4,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x15（fd2_cinematic_warp_char_to_tile 的第 1 個參數），由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x16 | 1 | 0x16 | 00033eb0,00033eb2,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x16，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x17 | 1 | 0x17 | 00033ebe,00033ec0,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x17，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x18 | 2 | 0x18 | 00033ecc,00033ece,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x18，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x19 | 1 | 0x19 | 00033f51,00033f53,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x19，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_cinematic_warp_char_to_tile#0 | 0x1a | 1 | 0x1A | 00033f5f,00033f61,00033fa2,00033fa6 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x1A，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_find_template_char_by_id#0 | 0x12 | 1 | - | 00024836,00024838,0002483d,00024840,00024842 | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| param:fd2_flash_char_hit_sprite#1 | 0x11 | 1 | 0x11 | 0002a2c5-0002a2cc | 保留字面：第 25 章劇情指定的角色槽 0x11（0x2A2BC 先比對章節 0x18，再把第 2 個參數與它比較），由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_kill_runtime_chars_from_index_to_end#0 | 0x10 | 1 | 0x10 | 00035988,0003598a,0003598f,00035bc5,00035be9 | 保留字面：第 27 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（fd2_kill_runtime_chars_from_index_to_end 的參數，0x35BC5 起清到 [0x53BEB] 為止）。16 是第 27 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| param:fd2_kill_runtime_chars_from_index_to_end#0 | 0x12 | 1 | 0x12 | 00035352,00035354,00035359,00035bc5,00035be9 | 保留字面：第 23 章事件清 HP 的起始角色槽 0x12（fd2_kill_runtime_chars_from_index_to_end 的參數，0x35BC5），由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_kill_runtime_chars_from_index_to_end#0 | 0x14 | 3 | 0x14 | 000254be,000254c0,000254c5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_mark_char_acted_this_turn#0 | 0x1 | 1 | 0x1 | 00035d7d,00035d7f,00035d84 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_mark_char_as_dead#0 | 0x2 | 1 | 0x2 | 00032690,00032692,00032697 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_mark_char_as_dead#0 | 0x9 | 1 | 0x9 | 00032915,00032917,0003291c | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_mark_char_as_dead#0 | 0x11 | 2 | 0x11 | 0002479f,0002487f,00024881,00024886 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_mark_char_as_dead#0 | 0x21 | 1 | 0x21 | 000348ed,000348ef,000348f4,0003297f,00032983-00032993 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_pan_cursor_to_char#0 | 0x0 | 6 | 0x0 | 0003295f,00032961,00032966 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| param:fd2_play_full_combat_cinematic#0 | 0x11 | 1 | 0x11 | 00035433,00035435 | 保留字面：第 25 章劇情指定的角色槽 0x11（fd2_play_full_combat_cinematic 的攻擊方），由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_play_rising_pre_cast_effect#0 | 0x1 | 3 | 0x1 | 00024976,00024978 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_score_spell_candidate#0 | 0x11 | 1 | offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE | 00015cb9,00015cbd,00015cc0,00015d89,00015d8e | 寫法中的字面 0x11 是第一個增益法術的編號：0x15C21 的下界 0x11 與 0x15CB0 的上界 0x14 把法術編號限制在 0x11～0x13，0x15CB9-0x15CBD 把「法術編號 + 0x11」當欄位位移傳給 fd2_tally_chars_with_zero_at_field（0x15DE0 以 [ESI+EAX] 讀該欄位），對到 +0x22～+0x24，即 status_turns[法術編號 − 0x11]；立即數 0x11 = offsetof(status_turns) 0x22 − 第一個增益法術編號 0x11。法術編號常數定案後字面 0x11 改用該常數（見「交出的事項」） |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x7 | 2 | 0x7 | 00034679,0003467b,00034680,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x8 | 1 | 0x8 | 00034852,00034854,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x9 | 1 | 0x9 | 000349c5,000349c7,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0xd | 1 | 0xD | 00034606,00034608,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x10 | 2 | 0x10 | 00034e55,00034e57,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x14 | 2 | 0x14 | 00035f68,00035f6a,000356ae | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x17 | 1 | 0x17 | 0003569e,000356a0,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x18 | 1 | 0x18 | 000345af,000345b1,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x1d | 1 | 0x1D | 000350b2,000350b4,00034f39 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x21 | 1 | 0x21 | 00034687,00034689,0003468e,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x23 | 2 | 0x23 | 00034ef6,00034ef8,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x25 | 1 | 0x25 | 000345f8,000345fa,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x27 | 1 | 0x27 | 0003566a,0003566c,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x29 | 1 | 0x29 | 00035b13,00035b15,00035b1a,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x35 | 1 | 0x35 | 000356ac,000356ae,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x40 | 1 | 0x40 | 00034ee8,00034eea,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x43 | 1 | 0x43 | 000351e2,000351e4,00034f39,000341b0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0xc | 1 | 0xC | 00034677,0003467b,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x10 | 1 | 0x10 | 0003509d,0003509f,00034f37,00034f39,000341a8,000341d4,000341d6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x14 | 2 | 0x14 | 00035f66,00035f6a,000356ae | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x18 | 2 | 0x18 | 00034604,00034608,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x1b | 2 | 0x1B | 000345ad,000345b1,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x1c | 1 | 0x1C | 00034850,00034854,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x1f | 1 | 0x1F | 000350c5,000350c7,00034f37,00034f39,000341a8,000341d4,000341d6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x22 | 1 | 0x22 | 00034f35,00034f39,000341a8,000341d4,000341d6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x23 | 1 | 0x23 | 00034685,00034689,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x24 | 1 | 0x24 | 0003472a,0003472e,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x28 | 1 | 0x28 | 000345f6,000345fa,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x2a | 1 | 0x2A | 000351d2,000351d6,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x2c | 1 | 0x2C | 00035668,0003566c,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x2d | 1 | 0x2D | 00035b11,00035b15,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x31 | 1 | 0x31 | 00034ef4,00034ef8,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x38 | 1 | 0x38 | 000356aa,000356ae,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x3b | 1 | 0x3B | 000350b0,000350b4,00034f39 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x47 | 1 | 0x47 | 00034e53,00034e57,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x49 | 1 | 0x49 | 00034ee6,00034eea,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x4a | 1 | 0x4A | 000351e0,000351e4,00034f39,000341a8,000341d4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#2 | 0x0 | 14 | AI_CLASS_ATTACK_SEEK_ADVANCE | 000345f4,000345fa,000341ac,000341ce,00013aef |  |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#2 | 0x3 | 6 | AI_CLASS_ATTACK_CHASE_CHAR | 00034ee4,00034eea,000341ac,000341ce,00013b66 |  |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#2 | 0x7 | 3 | AI_CLASS_ESCAPE_AT_TILE | 000345ab,000345b1,000341ac,000341ce,00013d29 |  |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#2 | 0xb | 2 | AI_CLASS_SCORED_ACTION | 00035f64,00035f6a,000356ae,00013e02 |  |
| param:fd2_setup_chars_and_camera_for_intro#3 | 0x0 | 2 | 0x0 | 0002323b,0002324c | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#4 | 0x6 | 2 | 0x6 | 00023168-0002316e,0002317e,000233dc,000233f1,000233f3 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#4 | 0x9 | 1 | 0x9 | 000234ee,000234fe | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#4 | 0x13 | 1 | 0x13 | 000257a1,000257b4 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0xe | 1 | 0xE | 00023816,0002382b | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x11 | 2 | 0x11 | 00023d24,00023d39 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x19 | 1 | 0x19 | 00024147,0002415b | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x1c | 1 | 0x1C | 000234ec,000234fe | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x29 | 1 | 0x29 | 00023237,0002324c | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x2b | 1 | 0x2B | 00023344,00023358 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x34 | 1 | 0x34 | 00023bf4,00023c04 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x41 | 1 | 0x41 | 00023a4c,00023a5e | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_setup_chars_and_camera_for_intro#5 | 0x48 | 1 | 0x48 | 000244fd,00024512 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:fd2_tally_chars_with_zero_at_field#2 | 0x25 | 1 | offsetof(runtime_char, status_turns[STATUS_POISON]) | 00015d7a,00015d89,00015d8e |  |
| param:fd2_tally_chars_with_zero_at_field#2 | 0x26 | 1 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) | 00015d87,00015d89,00015d8e |  |
| param:fd2_walk_step_up#0 | 0x2 | 2 | 0x2 | 0003234f,00032351,00032356 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| param:malloc#0 | 0x64 | 3 | - | 0001437a,0001437c,00014384 | → consts_target_candidate_buffer：屬於行動目標候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
| param:malloc#0 | 0xa0 | 1 | 2 * RUNTIME_CHAR_SIZE | 0001fa73,0001fa78,0001fa80 |  |
| param:malloc#0 | 0x1e00 | 2 | BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 000102b6,000102bb,000102c3 |  |
| param:memmove#2 | 0x50 | 6 | RUNTIME_CHAR_SIZE | 00010a77,00010a7b |  |
| param:memmove#2 | 0xa00 | 5 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 0001010f,00010121 |  |
| param:memset#2 | 0x50 | 1 | RUNTIME_CHAR_SIZE | 00010b06,00010b0b |  |
| ptr:f:runtime_char[] | 0x3 | 2 | FACING_RIGHT | 00013349,000134dc-000134dd |  |
| ptr:f:runtime_char[] | 0xa | 8 | offsetof(runtime_char, inventory) | 0001b7af,0001b7b1,0001b7b4,0001b7b9 |  |
| ptr:f:runtime_char[] | 0x1a | 1 | offsetof(runtime_char, spells_known_bitmap) | 00010f89,00010f8c,00010f8d |  |
| ptr:f:runtime_char[] | 0x22 | 1 | offsetof(runtime_char, status_turns) | 00010f73,00010f76,00010f77 |  |
| ptr:f:runtime_char[] | 0x31 | 2 | offsetof(runtime_char, drop) | 0001b69e,0001b6a1,0001b6ac |  |
| ptr:f:runtime_char[]\|ret:malloc | 0x50 | 1 | RUNTIME_CHAR_SIZE | 00010ad5 |  |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0001037c:R | runtime_char.form_id |  |
| M:00010391:W | runtime_char.sprite_slot |  |
| M:00010a8a:W | runtime_char.pos_x |  |
| M:00010a8c:W | runtime_char.pos_y |  |
| M:00010a92:R | runtime_char.form_id |  |
| M:00010aa2:W | runtime_char.sprite_slot |  |
| M:00010aa5:W | runtime_char.facing |  |
| M:00010aa9:W | runtime_char.walk_phase |  |
| M:00010aad:W | runtime_char.team |  |
| I:00010ab1:1 | DROP_NONE |  |
| M:00010ab1:W | runtime_char.drop.kind |  |
| D:00010ab9:1 | offsetof(runtime_char, status_turns) |  |
| M:00010aed:R | runtime_char.char_id |  |
| M:00010b13:W | runtime_char.flags |  |
| M:00010dd8:W | runtime_char.race_id |  |
| M:00010dde:W | runtime_char.job_id |  |
| M:00010df1:W | runtime_char.base_ap |  |
| M:00010e05:W | runtime_char.base_dp |  |
| M:00010e19:W | runtime_char.base_dx |  |
| M:00010e20:W | runtime_char.move_range |  |
| M:00010e7e:W | runtime_char.race_id |  |
| M:00010e84:W | runtime_char.job_id |  |
| M:00010e93:W | runtime_char.base_ap |  |
| M:00010ea3:W | runtime_char.base_dp |  |
| M:00010eaa:W | runtime_char.move_range |  |
| M:00010eb9:W | runtime_char.base_dx |  |
| M:00010ec5:W | runtime_char.pos_x |  |
| M:00010ecb:W | runtime_char.pos_y |  |
| M:00010ee2:W | runtime_char.sprite_slot |  |
| M:00010ee5:W | runtime_char.facing |  |
| M:00010ee9:W | runtime_char.walk_phase |  |
| M:00010eed:W | runtime_char.flags |  |
| M:00010ef5:W | runtime_char.team |  |
| M:00010efc:W | runtime_char.form_id |  |
| M:00010eff:W | runtime_char.char_id |  |
| M:00010f02:W | runtime_char.reserved_09 |  |
| M:00010f11:W | runtime_char.inventory[0].flags |  |
| M:00010f18:W | runtime_char.inventory[0].item_id |  |
| M:00010f1b:W | runtime_char.inventory[1].flags |  |
| M:00010f22:W | runtime_char.inventory[1].item_id |  |
| M:00010f27:W | runtime_char.inventory[0].flags |  |
| M:00010f2e:W | runtime_char.inventory[0].item_id |  |
| M:00010f31:W | runtime_char.inventory[1].flags |  |
| M:00010f39:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00010f48:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:00010f65:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00010f99:W | runtime_char.spells_known_bitmap[4] |  |
| M:00010fa5:W | runtime_char.level |  |
| M:00010fab:W | runtime_char.drop.kind |  |
| M:00010fb2:W | runtime_char.drop.param |  |
| M:00010fb9:W | runtime_char.ai_class |  |
| M:00010fbf:W | runtime_char.ai_param1 |  |
| M:00010fc5:W | runtime_char.ai_param2 |  |
| M:00010fcb:W | runtime_char.ai_tile_event |  |
| M:00010fce:R | runtime_char.team |  |
| M:00010fd7:W | runtime_char.exp |  |
| M:00010fdd:W | runtime_char.exp |  |
| M:00010fe9:W | runtime_char.hp_current |  |
| M:00010fed:W | runtime_char.hp_max |  |
| M:00010ff5:W | runtime_char.mp_current |  |
| M:00010ff9:W | runtime_char.mp_max |  |
| M:00011337:W | runtime_char.flags |  |
| M:0001133b:W | runtime_char.team |  |
| M:00011343:W | runtime_char.form_id |  |
| M:00011346:W | runtime_char.char_id |  |
| M:00011349:W | runtime_char.reserved_09 |  |
| M:0001134d:W | runtime_char.inventory[0].flags |  |
| M:00011354:W | runtime_char.inventory[0].item_id |  |
| M:00011357:W | runtime_char.inventory[1].flags |  |
| M:0001135e:W | runtime_char.inventory[1].item_id |  |
| M:00011365:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001136f:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001138b:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00011391:W | runtime_char.inventory[6].flags |  |
| M:00011395:W | runtime_char.inventory[7].flags |  |
| D:0001139f:1 | offsetof(runtime_char, spells_known_bitmap) |  |
| M:000113ab:W | runtime_char.spells_known_bitmap[4] |  |
| M:000113b1:W | runtime_char.race_id |  |
| M:000113b7:W | runtime_char.job_id |  |
| M:000113be:W | runtime_char.level |  |
| D:000113c5:1 | offsetof(runtime_char, status_turns) |  |
| M:000113d1:W | runtime_char.drop.kind |  |
| M:000113e8:W | runtime_char.base_ap |  |
| M:00011400:W | runtime_char.base_dp |  |
| M:00011407:W | runtime_char.move_range |  |
| M:0001140a:W | runtime_char.exp |  |
| M:00011422:W | runtime_char.base_dx |  |
| M:0001142a:W | runtime_char.hp_current |  |
| M:0001142e:W | runtime_char.hp_max |  |
| M:00011436:W | runtime_char.mp_current |  |
| M:0001143a:W | runtime_char.mp_max |  |
| M:00011480:R | runtime_char.base_ap |  |
| M:00011488:R | runtime_char.base_dp |  |
| M:00011490:R | runtime_char.base_dx |  |
| M:000114e4:W | runtime_char.ap |  |
| M:000114ec:W | runtime_char.dp |  |
| M:000114f3:W | runtime_char.hit |  |
| M:000114fb:W | runtime_char.evade |  |
| M:00011559:R | runtime_char.char_id |  |
| D:00011582:1 | offsetof(runtime_char, status_turns) |  |
| M:0001158e:R | runtime_char.flags |  |
| M:0001158e:W | runtime_char.flags |  |
| M:00011592:R | runtime_char.flags |  |
| M:0001159b:R | runtime_char.hp_max |  |
| M:0001159f:W | runtime_char.hp_current |  |
| M:000115a3:R | runtime_char.mp_max |  |
| M:000115a7:W | runtime_char.mp_current |  |
| M:0001160d:R | runtime_char.form_id |  |
| M:0001166a:R | runtime_char.pos_x |  |
| M:00011675:R | runtime_char.pos_y |  |
| M:000116b6:R | runtime_char.job_id |  |
| M:000116ba:R | runtime_char.form_id |  |
| I:000116bf:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C 達克塞） |
| M:00011832:R | runtime_char.flags |  |
| M:00011838:R | runtime_char.team |  |
| M:000118ea:R | runtime_char.team |  |
| M:000118f8:R | runtime_char.form_id |  |
| M:00011905:R | runtime_char.race_id |  |
| M:00011917:R | runtime_char.flags |  |
| M:0001191d:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000119fc:R | runtime_char.form_id |  |
| M:00011a09:R | runtime_char.race_id |  |
| M:0001282a:R | runtime_char.pos_x |  |
| M:0001282d:R | runtime_char.pos_y |  |
| M:00012831:R | runtime_char.sprite_slot |  |
| M:00012835:R | runtime_char.facing |  |
| M:00012839:R | runtime_char.walk_phase |  |
| M:00012841:R | runtime_char.flags |  |
| M:000128e7:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:00012914:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:00012a68:R | runtime_char.pos_x |  |
| M:00012a6b:R | runtime_char.pos_y |  |
| M:00012a6f:R | runtime_char.facing |  |
| M:00012a73:R | runtime_char.walk_phase |  |
| M:00012c2f:R | runtime_char.pos_x |  |
| M:00012c32:R | runtime_char.pos_y |  |
| M:00012c91:R | runtime_char.char_id |  |
| M:00012cd1:R | runtime_char.char_id |  |
| M:00012d9a:R | runtime_char.pos_x |  |
| M:00012d9d:R | runtime_char.pos_y |  |
| M:00012ed7:R | runtime_char.pos_y |  |
| M:00012edf:W | runtime_char.facing |  |
| M:00012f7c:W | runtime_char.walk_phase |  |
| M:00012fdd:W | runtime_char.pos_y |  |
| M:00012ff0:W | runtime_char.walk_phase |  |
| M:0001303a:R | runtime_char.pos_x |  |
| M:00013040:W | runtime_char.facing |  |
| M:0001309e:W | runtime_char.walk_phase |  |
| M:0001313d:W | runtime_char.pos_x |  |
| M:0001314f:W | runtime_char.walk_phase |  |
| M:000131b2:R | runtime_char.pos_y |  |
| M:000131ba:W | runtime_char.facing |  |
| M:0001328e:W | runtime_char.walk_phase |  |
| M:000132fd:W | runtime_char.pos_y |  |
| M:00013342:R | runtime_char.pos_x |  |
| M:00013349:W | runtime_char.facing |  |
| M:000133e6:W | runtime_char.walk_phase |  |
| M:00013449:W | runtime_char.pos_x |  |
| M:000134f7:W | runtime_char.facing |  |
| M:00013530:R | runtime_char.flags |  |
| M:00013530:W | runtime_char.flags |  |
| M:00013555:R | runtime_char.flags |  |
| M:00013555:W | runtime_char.flags |  |
| M:00013594:R | runtime_char.flags |  |
| M:0001359a:R | runtime_char.team |  |
| M:000135a3:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001373f:W | runtime_char.facing |  |
| M:00013744:R | runtime_char.flags |  |
| M:000137e6:W | runtime_char.facing |  |
| M:0001389a:W | runtime_char.facing |  |
| M:000138a2:W | runtime_char.walk_phase |  |
| M:0001393c:R | runtime_char.pos_x |  |
| M:0001393c:W | runtime_char.pos_x |  |
| M:00013945:R | runtime_char.pos_x |  |
| M:00013945:W | runtime_char.pos_x |  |
| M:00013949:R | runtime_char.pos_y |  |
| M:00013949:W | runtime_char.pos_y |  |
| M:0001394c:W | runtime_char.walk_phase |  |
| M:00013985:R | runtime_char.pos_y |  |
| M:00013985:W | runtime_char.pos_y |  |
| M:00013aca:R | runtime_char.flags |  |
| M:00013ad4:R | runtime_char.ai_class |  |
| M:00013adc:R | runtime_char.ai_param1 |  |
| M:00013ae4:R | runtime_char.ai_param2 |  |
| M:00013aeb:R | runtime_char.ai_tile_event |  |
| M:00013baf:R | runtime_char.pos_y |  |
| M:00013bb4:R | runtime_char.pos_x |  |
| M:00013c9e:R | runtime_char.pos_x |  |
| M:00013cae:R | runtime_char.pos_y |  |
| M:00013ce6:W | runtime_char.drop.kind |  |
| M:00013cec:W | runtime_char.drop.param |  |
| M:00013d20:W | runtime_char.ai_class |  |
| M:00013d72:R | runtime_char.pos_x |  |
| M:00013d7f:R | runtime_char.pos_y |  |
| M:00013dd7:R | runtime_char.pos_y |  |
| M:00013ddc:R | runtime_char.pos_x |  |
| M:00013e6e:R | runtime_char.pos_y |  |
| M:00013e73:R | runtime_char.pos_x |  |
| M:00013eda:R | runtime_char.pos_x |  |
| M:00013ee1:R | runtime_char.pos_y |  |
| M:00013f13:R | runtime_char.team |  |
| M:00013f22:R | runtime_char.team |  |
| M:00013f2a:R | runtime_char.pos_x |  |
| M:00013f2d:R | runtime_char.pos_y |  |
| M:00013ff6:R | runtime_char.hp_current |  |
| M:00013ffa:R | runtime_char.hp_max |  |
| M:00014002:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001400a:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001410a:W | runtime_char.hp_current |  |
| M:00014149:R | runtime_char.pos_x |  |
| M:0001414c:R | runtime_char.pos_y |  |
| M:00014153:R | runtime_char.job_id |  |
| M:0001416c:R | runtime_char.char_id |  |
| M:0001426e:R | runtime_char.ap |  |
| M:00014276:R | runtime_char.dp |  |
| M:000142c2:R | runtime_char.move_range |  |
| M:000142c6:R | runtime_char.pos_x |  |
| M:000142c9:R | runtime_char.pos_y |  |
| M:000142e8:R | runtime_char.job_id |  |
| M:0001447b:R | runtime_char.hp_current |  |
| M:000144ab:R | runtime_char.char_id |  |
| M:0001452a:R | runtime_char.ap |  |
| M:0001452e:R | runtime_char.dp |  |
| M:00014545:R | runtime_char.pos_y |  |
| M:0001454a:R | runtime_char.pos_x |  |
| M:000145f4:R | runtime_char.pos_x |  |
| M:000145f7:R | runtime_char.pos_y |  |
| M:000145fb:R | runtime_char.flags |  |
| M:00014605:R | runtime_char.team |  |
| M:00014611:R | runtime_char.team |  |
| M:00014703:R | runtime_char.pos_y |  |
| M:0001470e:R | runtime_char.pos_x |  |
| M:00014721:R | runtime_char.flags |  |
| M:0001472b:R | runtime_char.team |  |
| M:00014738:R | runtime_char.team |  |
| M:00014785:R | runtime_char.pos_x |  |
| M:00014788:R | runtime_char.pos_y |  |
| M:000147b0:R | runtime_char.flags |  |
| M:000147c0:R | runtime_char.team |  |
| M:000147cd:R | runtime_char.team |  |
| M:000147da:R | runtime_char.team |  |
| M:000147ec:R | runtime_char.team |  |
| M:00014963:R | runtime_char.pos_x |  |
| M:00014966:R | runtime_char.pos_y |  |
| M:00014981:R | runtime_char.flags |  |
| M:00014999:R | runtime_char.team |  |
| M:000149a8:R | runtime_char.team |  |
| M:000149b7:R | runtime_char.team |  |
| M:000149cb:R | runtime_char.team |  |
| M:00014ae4:R | runtime_char.team |  |
| M:00014aee:R | runtime_char.team |  |
| M:00014b9f:R | runtime_char.move_range |  |
| M:00014ba7:R | runtime_char.pos_x |  |
| M:00014bae:R | runtime_char.pos_y |  |
| M:00014bb6:R | runtime_char.job_id |  |
| M:00014bcc:R | runtime_char.char_id |  |
| M:00014f4c:R | runtime_char.ai_class |  |
| M:00014f55:R | runtime_char.ap |  |
| M:00014f59:R | runtime_char.dp |  |
| M:000150d7:R | runtime_char.pos_y |  |
| M:000150dc:R | runtime_char.pos_x |  |
| M:000156bc:R | runtime_char.pos_x |  |
| M:000156c7:R | runtime_char.pos_y |  |
| M:0001571a:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:000158d1:R | runtime_char.ai_class |  |
| M:00015905:R | runtime_char.hp_current |  |
| M:00015909:R | runtime_char.hp_max |  |
| M:00015973:R | runtime_char.hp_current |  |
| M:000159c9:R | runtime_char.pos_x |  |
| M:000159d0:R | runtime_char.pos_y |  |
| M:000159e9:R | runtime_char.mp_current |  |
| M:00015a0e:R | runtime_char.status_turns[STATUS_SILENCE] |  |
| I:00015c53:1 | 0x01 | 保留字面：測的是 AI 類別值的位元 0（見「AI 行為類別」一節），不是獨立旗標 |
| M:00015de0:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 status_turns 各項的位移（0x15CBD、0x15D7A、0x15D87） |
| M:000161ad:R | runtime_char.form_id |  |
| M:000161ce:R | runtime_char.pos_y |  |
| M:000161d3:R | runtime_char.pos_x |  |
| M:00016292:R | runtime_char.form_id |  |
| M:000162b3:R | runtime_char.pos_y |  |
| M:000162b8:R | runtime_char.pos_x |  |
| M:000163b7:R | runtime_char.form_id |  |
| M:00016433:R | runtime_char.form_id |  |
| M:00017006:R | runtime_char.form_id |  |
| M:000170e4:R | runtime_char.flags |  |
| M:000170ea:R | runtime_char.team |  |
| M:000170f3:R | runtime_char.pos_x |  |
| M:000170f6:R | runtime_char.pos_y |  |
| M:00017f17:R | runtime_char.form_id |  |
| M:00017feb:R | runtime_char.hp_current |  |
| M:00017ff3:R | runtime_char.hp_max |  |
| M:00017ff7:R | runtime_char.mp_current |  |
| M:00017ffe:R | runtime_char.mp_max |  |
| M:000180a2:R | runtime_char.level |  |
| M:000180bf:R | runtime_char.exp |  |
| M:000180dc:R | runtime_char.move_range |  |
| M:000180f5:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:00018109:R | runtime_char.ap |  |
| M:00018122:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00018136:R | runtime_char.dp |  |
| M:00018153:R | runtime_char.base_dx |  |
| M:0001816c:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00018180:R | runtime_char.hit |  |
| M:0001819c:R | runtime_char.evade |  |
| M:000181ce:R | runtime_char.char_id |  |
| M:000181fb:R | runtime_char.race_id |  |
| M:0001822c:R | runtime_char.job_id |  |
| M:00018249:R | runtime_char.team |  |
| M:0001827f:R | runtime_char.status_turns | 由迴圈索引選擇 status_turns[STATUS_POISON + i]（i = 0～2） |
| M:000186f4:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00018734:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:000188d9:R | runtime_char.move_range |  |
| M:000188e1:R | runtime_char.job_id |  |
| M:000188f9:R | runtime_char.form_id |  |
| M:00018a5f:R | runtime_char.form_id |  |
| M:00018ac0:W | runtime_char.pos_x |  |
| M:00018ac6:W | runtime_char.pos_y |  |
| M:00018ae6:R | runtime_char.pos_y |  |
| M:00018aeb:R | runtime_char.pos_x |  |
| M:00018b03:R | runtime_char.pos_y |  |
| M:00018b08:R | runtime_char.pos_x |  |
| M:00018b5d:R | runtime_char.pos_y |  |
| M:00018b62:R | runtime_char.pos_x |  |
| M:00018c98:R | runtime_char.hp_current |  |
| M:00018c9c:R | runtime_char.hp_max |  |
| M:00018ca4:R | runtime_char.mp_current |  |
| M:00018cac:R | runtime_char.mp_max |  |
| M:00018d06:R | runtime_char.level |  |
| M:00018d73:R | runtime_char.char_id |  |
| M:00018eb9:R | runtime_char.status_turns[STATUS_SILENCE] |  |
| I:00018f41:0 | - | → consts_target_candidate_buffer：屬於行動目標候選緩衝區（malloc 100 byte、每項 1 byte 角色索引）的常數：緩衝區大小，不是 runtime_char 的版面 |
| M:00019029:R | runtime_char.level |  |
| M:0001902d:R | runtime_char.job_id |  |
| I:00019031:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（界線 8） |
| M:00019118:R | runtime_char.form_id |  |
| M:00019295:R | runtime_char.form_id |  |
| M:00019365:R | runtime_char.form_id |  |
| M:000193ca:R | runtime_char.form_id |  |
| M:00019e98:R | runtime_char.flags |  |
| M:00019e9e:R | runtime_char.flags |  |
| M:0001a350:R | runtime_char.hp_current |  |
| M:0001a354:R | runtime_char.hp_max |  |
| M:0001a358:R | runtime_char.team |  |
| M:0001a361:R | runtime_char.flags |  |
| M:0001a367:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a36f:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001a419:R | runtime_char.hp_current |  |
| M:0001a41d:R | runtime_char.hp_max |  |
| M:0001a421:R | runtime_char.team |  |
| M:0001a42a:R | runtime_char.flags |  |
| M:0001a430:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a438:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001a455:W | runtime_char.hp_current |  |
| I:0001a7a9:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱；0x1A7AB 傳給 fd2_pan_cursor_to_char |
| M:0001a897:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a89f:R | runtime_char.team |  |
| M:0001a8a9:R | runtime_char.flags |  |
| M:0001a8af:R | runtime_char.hp_current |  |
| M:0001a8b3:R | runtime_char.hp_max |  |
| M:0001a8d0:W | runtime_char.hp_current |  |
| M:0001a8f1:R | runtime_char.form_id |  |
| M:0001a984:R | runtime_char.team |  |
| M:0001a98e:R | runtime_char.flags |  |
| M:0001a997:R | runtime_char.status_turns |  |
| M:0001a99f:R | runtime_char.status_turns |  |
| M:0001a99f:W | runtime_char.status_turns |  |
| M:0001a9a2:R | runtime_char.status_turns |  |
| M:0001a9c2:R | runtime_char.form_id |  |
| M:0001aa79:R | runtime_char.form_id |  |
| M:0001ab29:R | runtime_char.form_id |  |
| M:0001ab95:R | runtime_char.team |  |
| M:0001aba2:R | runtime_char.form_id |  |
| M:0001ac7b:R | runtime_char.team |  |
| M:0001ac93:R | runtime_char.form_id |  |
| M:0001ae2a:R | runtime_char.form_id |  |
| M:0001ae37:R | runtime_char.race_id |  |
| M:0001ae40:R | runtime_char.team |  |
| M:0001ae4d:R | runtime_char.sprite_slot |  |
| M:0001ae8e:R | runtime_char.hp_current |  |
| M:0001ae92:R | runtime_char.hp_max |  |
| M:0001b623:R | runtime_char.team |  |
| M:0001b62b:R | runtime_char.form_id |  |
| M:0001b634:R | runtime_char.race_id |  |
| M:0001b685:R | runtime_char.flags |  |
| M:0001b68b:R | runtime_char.drop.kind |  |
| I:0001b68f:1 | DROP_DIALOG |  |
| M:0001b694:R | runtime_char.hp_current |  |
| I:0001b69c:0 | sizeof(drop_record) | memmove 的長度：整筆 drop_record（0x1B69E 的來源位址是 +0x31 的 drop，目的間距是 0x1B6A2-0x1B6A9 的 ESI×3）；單位 param_memmove 的必要候選，依第 317 則後續事項由本物件定寫法，改派見「交出的事項」 |
| M:0001b6ed:R | runtime_char.flags |  |
| M:0001b6f3:R | runtime_char.drop.kind |  |
| I:0001b6f7:1 | DROP_NONE |  |
| M:0001b6ff:R | runtime_char.hp_current |  |
| I:0001b707:0 | sizeof(drop_record) | memmove 的長度：整筆 drop_record（0x1B709 的來源位址是 +0x31 的 drop，目的間距是 0x1B70D-0x1B714 的 ESI×3）；單位 param_memmove 的必要候選，第 317 則後續事項點名的 key，由本物件定寫法，改派見「交出的事項」 |
| M:0001b74c:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001b776:R | runtime_char.base_ap |  |
| M:0001b77e:R | runtime_char.base_dp |  |
| M:0001b786:R | runtime_char.base_dx |  |
| M:0001b78e:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:0001b7b4:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001b7b9:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001b7e7:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:0001b802:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:0001b821:W | runtime_char.ap |  |
| M:0001b829:W | runtime_char.dp |  |
| M:0001b830:W | runtime_char.hit |  |
| M:0001b875:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001b8db:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| D:0001b91c:1 | offsetof(runtime_char, inventory[1]) |  |
| M:0001b92c:W | runtime_char.inventory[7].flags |  |
| M:0001ba26:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bb5e:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001bbbf:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bbc4:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bbcb:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001bdcc:R | runtime_char.char_id |  |
| M:0001bdd5:R | runtime_char.mp_max |  |
| I:0001beb0:0 | - | → consts_target_candidate_buffer：屬於給予對象候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
| M:0001c185:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001c1bb:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001c1e2:R | runtime_char.job_id |  |
| M:0001c24d:R | runtime_char.team |  |
| M:0001c384:R | runtime_char.pos_x |  |
| M:0001c387:R | runtime_char.pos_y |  |
| M:0001c38b:R | runtime_char.sprite_slot |  |
| M:0001c587:R | runtime_char.pos_x |  |
| M:0001c58a:R | runtime_char.pos_y |  |
| M:0001c792:R | runtime_char.job_id |  |
| M:0001c845:R | runtime_char.hp_current |  |
| M:0001c849:R | runtime_char.hp_max |  |
| M:0001c89f:W | runtime_char.hp_current |  |
| M:0001c8a3:R | runtime_char.form_id |  |
| I:0001c8b0:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44，減去後是 enemy_data 索引） |
| M:0001c8c0:R | runtime_char.level |  |
| M:0001c93c:R | runtime_char.hp_current |  |
| M:0001c940:R | runtime_char.hp_max |  |
| M:0001c990:R | runtime_char.hp_current |  |
| M:0001c998:W | runtime_char.hp_current |  |
| M:0001c99c:R | runtime_char.level |  |
| M:0001c9a0:R | runtime_char.job_id |  |
| M:0001c9b1:R | runtime_char.form_id |  |
| M:0001ca04:R | runtime_char.mp_current |  |
| M:0001ca08:R | runtime_char.mp_max |  |
| M:0001ca58:R | runtime_char.mp_current |  |
| M:0001ca62:W | runtime_char.mp_current |  |
| M:0001ca66:R | runtime_char.form_id |  |
| M:0001ca73:R | runtime_char.level |  |
| M:0001cc3b:R | runtime_char.flags |  |
| M:0001cc41:R | runtime_char.pos_x |  |
| M:0001cc44:R | runtime_char.pos_y |  |
| M:0001cc48:R | runtime_char.sprite_slot |  |
| M:0001ce26:R | runtime_char.pos_x |  |
| M:0001ce29:R | runtime_char.pos_y |  |
| M:0001ce2d:R | runtime_char.sprite_slot |  |
| M:0001d68a:R | runtime_char.mp_current |  |
| M:0001d85d:R | runtime_char.team |  |
| M:0001d866:R | runtime_char.flags |  |
| M:0001d86c:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001d902:R | runtime_char.team |  |
| M:0001d90a:R | runtime_char.flags |  |
| M:0001d910:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001d9ba:R | runtime_char.team |  |
| M:0001d9c2:R | runtime_char.flags |  |
| M:0001d9c8:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001da3d:R | runtime_char.pos_x |  |
| M:0001da40:R | runtime_char.pos_y |  |
| M:0001da44:R | runtime_char.sprite_slot |  |
| M:0001da48:R | runtime_char.facing |  |
| M:0001da4c:R | runtime_char.walk_phase |  |
| M:0001db9b:R | runtime_char.pos_x |  |
| M:0001db9e:R | runtime_char.pos_y |  |
| M:0001dba2:R | runtime_char.flags |  |
| M:0001dba8:R | runtime_char.hp_current |  |
| M:0001dc59:R | runtime_char.hp_current |  |
| I:0001dc61:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:0001dc61:W | runtime_char.flags |  |
| M:0001dcfb:R | runtime_char.flags |  |
| M:0001dd01:R | runtime_char.hp_current |  |
| M:0001dd17:W | runtime_char.facing |  |
| M:0001dd44:R | runtime_char.hp_current |  |
| I:0001dd4c:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:0001dd4c:W | runtime_char.flags |  |
| M:0001dee0:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001def0:R | runtime_char.pos_x |  |
| M:0001df04:R | runtime_char.pos_y |  |
| M:0001e036:R | runtime_char.pos_x |  |
| M:0001e039:R | runtime_char.pos_y |  |
| M:0001e2be:R | runtime_char.level |  |
| M:0001e2c2:R | runtime_char.form_id |  |
| M:0001e2d6:R | runtime_char.flags |  |
| M:0001e2f8:R | runtime_char.form_id |  |
| M:0001e309:R | runtime_char.exp |  |
| M:0001e328:R | runtime_char.form_id |  |
| M:0001e37a:R | runtime_char.level |  |
| M:0001e3ea:R | runtime_char.level |  |
| M:0001e440:R | runtime_char.level |  |
| M:0001e440:W | runtime_char.level |  |
| D:0001e45b:1 | offsetof(runtime_char, base_ap) |  |
| D:0001e475:1 | offsetof(runtime_char, base_dp) |  |
| D:0001e48f:1 | offsetof(runtime_char, base_dx) |  |
| D:0001e4a9:1 | offsetof(runtime_char, hp_max) |  |
| D:0001e4c3:1 | offsetof(runtime_char, mp_max) |  |
| I:0001e4f6:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級 30） |
| M:0001e517:W | runtime_char.exp |  |
| M:0001e5b5:R | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e5b5:W | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e81b:R | runtime_char.hp_current |  |
| M:0001e81f:R | runtime_char.hp_max |  |
| M:0001e8ec:R | runtime_char.hp_current |  |
| M:0001e8f4:R | runtime_char.hp_max |  |
| M:0001e9ec:R | runtime_char.pos_x |  |
| M:0001e9ff:R | runtime_char.pos_y |  |
| M:0001ec4f:R | runtime_char.pos_x |  |
| M:0001ec60:R | runtime_char.pos_y |  |
| M:0001ec70:R | runtime_char.facing |  |
| M:0001ed08:R | runtime_char.ap |  |
| M:0001ed10:R | runtime_char.dp |  |
| M:0001ed18:R | runtime_char.hp_current |  |
| M:0001ed20:R | runtime_char.hp_max |  |
| M:0001ed28:R | runtime_char.hit |  |
| M:0001ed30:R | runtime_char.evade |  |
| M:0001ed38:R | runtime_char.job_id |  |
| M:0001ed41:R | runtime_char.level |  |
| M:0001ed48:R | runtime_char.level |  |
| M:0001ed91:R | runtime_char.pos_y |  |
| M:0001ed96:R | runtime_char.pos_x |  |
| M:0001edd6:R | runtime_char.pos_y |  |
| M:0001eddb:R | runtime_char.pos_x |  |
| M:0001ee5d:W | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001efce:W | runtime_char.hp_current |  |
| M:0001efd2:R | runtime_char.team |  |
| M:0001efdb:R | runtime_char.form_id |  |
| M:0001eff0:R | runtime_char.job_id |  |
| M:0001effe:R | runtime_char.char_id |  |
| M:0001f07c:R | runtime_char.pos_x |  |
| M:0001f07f:R | runtime_char.pos_x |  |
| M:0001f08f:R | runtime_char.pos_y |  |
| M:0001f093:R | runtime_char.pos_y |  |
| M:0001f0a6:R | runtime_char.pos_x |  |
| M:0001f0a9:R | runtime_char.pos_x |  |
| M:0001f0b0:W | runtime_char.facing |  |
| M:0001f0b8:W | runtime_char.facing |  |
| M:0001f0c0:R | runtime_char.pos_y |  |
| M:0001f0c4:R | runtime_char.pos_y |  |
| M:0001f0cc:W | runtime_char.facing |  |
| M:0001f0d4:W | runtime_char.facing |  |
| M:0001f10f:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001f120:R | runtime_char.pos_x |  |
| M:0001f123:R | runtime_char.pos_x |  |
| M:0001f133:R | runtime_char.pos_y |  |
| M:0001f137:R | runtime_char.pos_y |  |
| M:0001f1a3:R | runtime_char.form_id |  |
| M:0001f1ac:R | runtime_char.job_id |  |
| M:0001f1b5:R | runtime_char.race_id |  |
| M:00020237:R | runtime_char.flags |  |
| M:0002023d:R | runtime_char.form_id |  |
| M:00020246:R | runtime_char.race_id |  |
| M:00020250:R | runtime_char.team |  |
| M:0002025d:R | runtime_char.pos_y |  |
| M:0002026a:R | runtime_char.pos_x |  |
| M:00020698:R | runtime_char.team |  |
| M:000206a0:R | runtime_char.flags |  |
| M:000206b3:R | runtime_char.flags |  |
| M:000206f2:R | runtime_char.flags |  |
| D:00020786:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| D:0002097b:1 | 0xF | 保留字面：第 20 章三個迴圈共用的「迴圈索引→角色槽」位移（LEA EAX,[EBX+0xF] 後傳給 fd2_check_char_is_dead），只是該函式的寫法，不是欄位位移 |
| D:00020a01:1 | 0xF | 保留字面：同 0x2097B 的「迴圈索引→角色槽」位移 |
| D:00020a24:1 | 0xF | 保留字面：同 0x2097B 的「迴圈索引→角色槽」位移 |
| M:00020e2e:R | runtime_char.mp_max |  |
| M:00020f25:R | runtime_char.exp |  |
| M:00020f57:W | runtime_char.exp |  |
| M:000210d8:R | runtime_char | 欄位選擇器：呼叫者傳 base_ap、base_dp、move_range、base_dx、hp_max、mp_max 的位移（0x20D68、0x20D95、0x20F3E、0x20DAF、0x20EE6、0x20F03） |
| M:000210d8:W | runtime_char | 欄位選擇器：同 M:000210d8:R |
| M:00021732:R | runtime_char.flags |  |
| M:000218c4:R | runtime_char.pos_x |  |
| M:000218d6:R | runtime_char.pos_y |  |
| M:000221c8:R | runtime_char.level |  |
| M:000221cc:R | runtime_char.job_id |  |
| M:000221e6:R | runtime_char.pos_y |  |
| M:000221eb:R | runtime_char.pos_x |  |
| M:00022359:W | runtime_char.pos_x |  |
| M:0002235f:W | runtime_char.pos_y |  |
| M:00022793:R | runtime_char.level |  |
| M:0002279b:R | runtime_char.job_id |  |
| M:000227ae:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d0:W | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d3:R | runtime_char.ap |  |
| M:00022806:R | runtime_char.ap |  |
| M:00022806:W | runtime_char.ap |  |
| M:000228d8:R | runtime_char.level |  |
| M:000228e0:R | runtime_char.job_id |  |
| M:000228f3:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022915:W | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022918:R | runtime_char.dp |  |
| M:0002294b:R | runtime_char.dp |  |
| M:0002294b:W | runtime_char.dp |  |
| M:00022a09:R | runtime_char.level |  |
| M:00022a10:R | runtime_char.job_id |  |
| M:00022a22:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00022a44:W | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00022a47:R | runtime_char.hit |  |
| M:00022a47:W | runtime_char.hit |  |
| M:00022a4c:R | runtime_char.evade |  |
| M:00022a4c:W | runtime_char.evade |  |
| M:00022b64:R | runtime_char.level |  |
| M:00022b68:R | runtime_char.job_id |  |
| M:00022b7f:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 0x25、0x26（0x20CFB、0x20D44、0x22A8F、0x22BD0） |
| M:00022ba9:W | runtime_char.status_turns | 欄位選擇器：同 M:00022b7f:R |
| M:00022c79:R | runtime_char.flags |  |
| M:00022c7f:R | runtime_char.flags |  |
| M:00022c7f:W | runtime_char.flags |  |
| M:00022c83:R | runtime_char.level |  |
| M:00022c87:R | runtime_char.job_id |  |
| M:00022d9c:R | runtime_char.job_id |  |
| M:00022da5:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 0x25、0x26、0x27 |
| I:00022db0:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x19 機兵） |
| M:00022e01:W | runtime_char.status_turns | 欄位選擇器：同 M:00022da5:R |
| M:00022e04:R | runtime_char.level |  |
| M:00022f61:R | runtime_char.flags |  |
| M:0002340a:W | runtime_char.pos_x |  |
| M:0002340f:W | runtime_char.pos_y |  |
| M:0002341d:W | runtime_char.facing |  |
| M:0002344b:W | runtime_char.pos_x |  |
| M:00023451:W | runtime_char.pos_y |  |
| M:00023458:W | runtime_char.facing |  |
| I:000235cb:1 | data_fd2_battle_runtime_char_array_ptr[0xB] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000235d0:W | runtime_char.flags |  |
| M:00023646:W | runtime_char.pos_x |  |
| M:0002364c:W | runtime_char.pos_y |  |
| M:0002364f:W | runtime_char.facing |  |
| M:00023663:W | runtime_char.pos_x |  |
| M:00023666:W | runtime_char.pos_y |  |
| M:0002366a:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:00023678:W | runtime_char.pos_x |  |
| M:0002367b:W | runtime_char.pos_y |  |
| M:0002367f:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0002368d:W | runtime_char.pos_x |  |
| M:00023690:W | runtime_char.pos_y |  |
| M:00023694:W | runtime_char.flags |  |
| I:0002369d:1 | data_fd2_battle_runtime_char_array_ptr + 5 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000236a2:W | runtime_char.flags |  |
| D:00023a70:1 | 0x42 | 保留字面：第 16 章劇情指定的角色槽範圍起點 0x42，由出場資料順序決定，沒有可重用的名稱 |
| M:00023ab2:R | runtime_char.hp_max |  |
| M:00023ede:W | runtime_char.pos_x |  |
| M:00023ee4:W | runtime_char.pos_y |  |
| M:00023ee7:W | runtime_char.facing |  |
| D:00023ef5:1 | 0x34 | 保留字面：第 20 章第 2 景擺放的角色槽範圍起點 0x34（LEA EBX,[EAX+0x34]），由出場資料順序決定，沒有可重用的名稱 |
| M:00023f0e:W | runtime_char.pos_x |  |
| M:00023f14:W | runtime_char.pos_y |  |
| M:00023f17:W | runtime_char.facing |  |
| I:000241fd:1 | 0x10 | 保留字面：第 21 章第二次掃描的角色槽 0～15 的上限（0x241F8-0x24200）。16 是第 21 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00024c0a:R | runtime_char.char_id |  |
| M:00024ee0:R | runtime_char.form_id |  |
| I:00024ee4:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1F 渥德） |
| M:00024ee9:W | runtime_char.pos_x |  |
| M:00024eec:W | runtime_char.pos_y |  |
| M:000250a9:W | runtime_char.flags |  |
| M:000250ad:R | runtime_char.hp_max |  |
| M:000250b1:W | runtime_char.hp_current |  |
| M:000250b5:R | runtime_char.mp_max |  |
| M:000250b9:W | runtime_char.mp_current |  |
| M:00025116:W | runtime_char.flags |  |
| I:00025407:1 | data_fd2_battle_runtime_char_array_ptr[1] | 常數索引 1 與元素大小折成的位移 |
| M:0002540a:R | runtime_char.pos_y |  |
| M:0002540f:R | runtime_char.pos_x |  |
| I:000254ce:1 | data_fd2_battle_runtime_char_array_ptr[0x14] | 常數索引與元素大小折成的位移；索引 0x14 保留字面 |
| M:000254d4:W | runtime_char.form_id |  |
| M:000254d8:W | runtime_char.char_id |  |
| M:000261ae:R | runtime_char.team |  |
| M:0002633e:R | runtime_char.team |  |
| M:0002655f:R | runtime_char.team |  |
| M:000267ec:R | runtime_char.team |  |
| M:00026a07:R | runtime_char.team |  |
| M:00026c31:R | runtime_char.team |  |
| M:00026e8c:R | runtime_char.team |  |
| M:000272ed:R | runtime_char.team |  |
| M:0002781e:R | runtime_char.ap |  |
| M:00027849:R | runtime_char.pos_y |  |
| M:00027855:R | runtime_char.pos_x |  |
| M:000279dc:R | runtime_char.form_id |  |
| M:00027a64:R | runtime_char.form_id |  |
| M:00027c14:R | runtime_char.hp_current |  |
| M:00027c26:R | runtime_char.dp |  |
| M:00027c69:W | runtime_char.hp_current |  |
| M:00027d4d:W | runtime_char.hp_current |  |
| M:0002803d:R | runtime_char.pos_y |  |
| M:00028042:R | runtime_char.pos_x |  |
| M:000280e0:R | runtime_char.form_id |  |
| M:000287b5:R | runtime_char.form_id |  |
| M:00028819:R | runtime_char.pos_y |  |
| M:0002881e:R | runtime_char.pos_x |  |
| M:00028ad6:R | runtime_char.form_id |  |
| M:00028ade:R | runtime_char.form_id |  |
| M:00028b51:R | runtime_char.team |  |
| M:00028b72:R | runtime_char.job_id |  |
| M:00028b7b:R | runtime_char.race_id |  |
| M:00028b90:R | runtime_char.form_id |  |
| M:00028b9c:R | runtime_char.pos_y |  |
| M:00028ba1:R | runtime_char.pos_x |  |
| M:00028bb9:R | runtime_char.pos_y |  |
| M:00028bbe:R | runtime_char.pos_x |  |
| M:00028bda:R | runtime_char.job_id |  |
| M:00028be3:R | runtime_char.race_id |  |
| M:00028bf1:R | runtime_char.form_id |  |
| M:00028dfd:R | runtime_char.team |  |
| M:0002918a:R | runtime_char.team |  |
| M:000294ad:R | runtime_char.hp_current |  |
| M:00029536:R | runtime_char.team |  |
| M:0002975a:W | runtime_char.hp_current |  |
| M:00029a9d:R | runtime_char.team |  |
| M:00029b8d:R | runtime_char.team |  |
| M:00029fdf:R | runtime_char.ap |  |
| M:00029fe7:R | runtime_char.dp |  |
| M:00029fef:R | runtime_char.hp_current |  |
| M:00029ff7:R | runtime_char.hp_max |  |
| M:00029fff:R | runtime_char.hit |  |
| M:0002a007:R | runtime_char.evade |  |
| M:0002a00f:R | runtime_char.job_id |  |
| M:0002a018:R | runtime_char.level |  |
| M:0002a01f:R | runtime_char.level |  |
| M:0002a069:R | runtime_char.pos_y |  |
| M:0002a06e:R | runtime_char.pos_x |  |
| M:0002a0af:R | runtime_char.pos_y |  |
| M:0002a0b4:R | runtime_char.pos_x |  |
| M:0002a12f:W | runtime_char.status_turns[STATUS_POISON] |  |
| M:0002a209:R | runtime_char.team |  |
| M:0002a212:R | runtime_char.form_id |  |
| M:0002a227:R | runtime_char.job_id |  |
| M:0002a235:R | runtime_char.char_id |  |
| M:0002a2a7:R | runtime_char.team |  |
| M:0002a377:R | runtime_char.form_id |  |
| M:0002a8a7:R | runtime_char.pos_y |  |
| M:0002a8ac:R | runtime_char.pos_x |  |
| M:0002a903:R | runtime_char.team |  |
| M:0002a9d6:R | runtime_char.form_id |  |
| M:0002aa87:R | runtime_char.form_id |  |
| M:0002aab9:R | runtime_char.team |  |
| M:0002af09:W | runtime_char.hp_current |  |
| M:0002b107:R | runtime_char.hp_current |  |
| M:0002b128:R | runtime_char.hp_current |  |
| M:0002b13a:W | runtime_char.hp_current |  |
| M:0002b623:R | runtime_char.pos_y |  |
| M:0002b628:R | runtime_char.pos_x |  |
| M:0002b953:R | runtime_char.team |  |
| M:0002ba6c:R | runtime_char.team |  |
| M:0002c25e:W | runtime_char.team |  |
| M:0002c26c:W | runtime_char.form_id |  |
| M:0002c27f:W | runtime_char.team |  |
| M:0002c28b:W | runtime_char.team |  |
| M:0002c299:W | runtime_char.form_id |  |
| M:0002c332:W | runtime_char.team |  |
| M:0002c621:R | runtime_char.form_id |  |
| M:0002c879:R | runtime_char.char_id |  |
| M:0002c8cf:R | runtime_char.job_id |  |
| M:0002c8ef:R | runtime_char.char_id |  |
| M:0002ca57:R | runtime_char.job_id |  |
| M:0002cbd2:R | runtime_char.form_id |  |
| M:0002eb10:R | runtime_char.char_id |  |
| M:0002ec5c:R | runtime_char.ap |  |
| M:0002ec64:R | runtime_char.dp |  |
| M:0002ec6c:R | runtime_char.hit |  |
| M:0002ec74:R | runtime_char.evade |  |
| M:0002ed0b:R | runtime_char.char_id |  |
| M:0002eff4:R | runtime_char.base_ap |  |
| M:0002f005:R | runtime_char.base_dp |  |
| M:0002f012:R | runtime_char.base_dx |  |
| D:0002f03b:1 | offsetof(runtime_char, inventory) |  |
| M:0002f385:R | runtime_char.form_id |  |
| M:0002f67b:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0002f680:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0002f6a2:R | runtime_char.form_id |  |
| M:0002f90d:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0002f912:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0002f932:R | runtime_char.char_id |  |
| M:0002fb12:R | runtime_char.char_id |  |
| M:00030396:R | runtime_char.form_id |  |
| M:00030ab1:R | runtime_char.char_id |  |
| M:00030ada:R | runtime_char.race_id |  |
| M:00030b07:R | runtime_char.job_id |  |
| M:00030ba6:R | runtime_char.job_id |  |
| M:00030baf:R | runtime_char.level |  |
| M:00030ed3:R | runtime_char.char_id |  |
| M:00030edd:R | runtime_char.job_id |  |
| M:00030ee9:R | runtime_char.level |  |
| M:00030f9c:W | runtime_char.flags |  |
| M:00030fa0:R | runtime_char.hp_max |  |
| M:00030fa4:W | runtime_char.hp_current |  |
| M:00031089:R | runtime_char.char_id |  |
| M:000310b5:R | runtime_char.job_id |  |
| M:000314af:R | runtime_char.form_id |  |
| M:00031521:R | runtime_char.form_id |  |
| M:00031573:W | runtime_char.job_id |  |
| M:0003157a:W | runtime_char.form_id |  |
| M:000315c7:R | runtime_char.form_id |  |
| M:00031625:R | runtime_char.form_id |  |
| M:00031639:R | runtime_char.form_id |  |
| M:00031646:R | runtime_char.job_id |  |
| D:00031695:1 | offsetof(runtime_char, base_ap) |  |
| D:000316ab:1 | offsetof(runtime_char, base_dp) |  |
| D:000316c1:1 | offsetof(runtime_char, base_dx) |  |
| D:000316d7:1 | offsetof(runtime_char, hp_max) |  |
| D:000316ed:1 | offsetof(runtime_char, mp_max) |  |
| M:000316fb:R | runtime_char.form_id |  |
| M:0003175e:R | runtime_char.move_range |  |
| M:0003175e:W | runtime_char.move_range |  |
| M:00031772:W | runtime_char.level |  |
| M:00031776:W | runtime_char.exp |  |
| M:0003177a:R | runtime_char.hp_max |  |
| M:0003177e:W | runtime_char.hp_current |  |
| M:00031782:R | runtime_char.mp_max |  |
| M:00031786:W | runtime_char.mp_current |  |
| M:000317de:R | runtime_char.form_id |  |
| M:000317e2:R | runtime_char.level |  |
| M:00031c1d:R | runtime_char.form_id |  |
| M:00031def:R | runtime_char.char_id |  |
| M:00032204:R | runtime_char.char_id |  |
| I:00032253:1 | RUNTIME_CHAR_SIZE | 名冊第 1 筆的位移（1 筆 × 紀錄大小） |
| M:000322f5:R | runtime_char.form_id |  |
| I:00032993:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:00032993:W | runtime_char.flags |  |
| M:00032a36:R | runtime_char.pos_x |  |
| M:00032a39:R | runtime_char.pos_y |  |
| M:00032b29:R | runtime_char.flags |  |
| M:00032b65:R | runtime_char.flags |  |
| M:00032c53:R | runtime_char.flags |  |
| M:00032c8f:R | runtime_char.flags |  |
| M:000332a1:W | runtime_char.facing |  |
| I:0003334b:1 | data_fd2_battle_runtime_char_array_ptr + 0x32 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00033350:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00033359:1 | data_fd2_battle_runtime_char_array_ptr + 0x33 | 常數索引與元素大小折成的位移；索引保留字面 |
| I:0003335e:1 | 100 | 保留字面：同 I:00033350:1 |
| M:0003335e:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000334c5:R | runtime_char.char_id |  |
| M:00033709:R | runtime_char.hp_current |  |
| M:00033710:W | runtime_char.flags |  |
| M:00033714:W | runtime_char.facing |  |
| M:00033880:W | runtime_char.facing |  |
| M:0003388c:W | runtime_char.facing |  |
| M:00033d06:R | runtime_char.hp_current |  |
| M:00033d0d:W | runtime_char.flags |  |
| M:000341c8:R | runtime_char.ai_class |  |
| M:000341d0:W | runtime_char.ai_class |  |
| I:000343f1:1 | data_fd2_battle_runtime_char_array_ptr[0xD] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000343f6:W | runtime_char.team |  |
| M:000344b0:W | runtime_char.ai_param1 |  |
| M:000344b5:W | runtime_char.ai_param2 |  |
| M:0003455b:R | runtime_char.flags |  |
| M:000349b8:R | runtime_char.team |  |
| D:00034a1d:1 | 0xA | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:00034a2f:R | runtime_char.ai_class |  |
| M:00034a2f:W | runtime_char.ai_class |  |
| M:00034a9c:W | runtime_char.ai_class |  |
| I:00034acd:1 | data_fd2_battle_runtime_char_array_ptr[0xB] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00034ad2:W | runtime_char.flags |  |
| M:00034ad6:W | runtime_char.team |  |
| M:00034ada:W | runtime_char.form_id |  |
| M:00034ade:W | runtime_char.char_id |  |
| I:00034ae2:1 | DROP_NONE |  |
| M:00034ae2:W | runtime_char.drop.kind |  |
| I:00034ae6:1 | AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| M:00034ae6:W | runtime_char.ai_class |  |
| M:00034aea:W | runtime_char.hp_current |  |
| I:00034c54:1 | data_fd2_battle_runtime_char_array_ptr[0xC] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00034c59:W | runtime_char.ai_class |  |
| I:00034c62:1 | data_fd2_battle_runtime_char_array_ptr[0xD] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00034c67:W | runtime_char.ai_class |  |
| I:00034cc2:1 | data_fd2_battle_runtime_char_array_ptr[0xE] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00034cc7:W | runtime_char.ai_class |  |
| M:00034ed9:W | runtime_char.ai_param1 |  |
| I:00035442:0 | 0x11 | 保留字面：第 25 章劇情指定的角色槽 0x11（傳給 fd2_check_char_is_dead），與 0x35433 同一個單位 |
| M:00035531:R | runtime_char.form_id |  |
| M:0003565f:R | runtime_char.team |  |
| M:00035693:R | runtime_char.team |  |
| M:000356e6:R | runtime_char.form_id |  |
| M:00035ad5:R | runtime_char.team |  |
| I:00035ba7:0 | 0x14 | 保留字面：第 28 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（fd2_kill_runtime_chars_from_index_to_end 的參數）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00035bdb:W | runtime_char.hp_current |  |
| M:00035c98:R | runtime_char.team |  |
| M:00035cb2:R | runtime_char.char_id |  |
| M:00035cbb:R | runtime_char.form_id |  |
| I:000360b9:0 | 0x14 | 保留字面：第 30 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（0x360BB 跳到 0x35354 呼叫 fd2_kill_runtime_chars_from_index_to_end）。20 是第 30 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001010f:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| I:000102b6:0 | BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| M:0001037c:R | runtime_char.form_id |  |
| M:00010391:W | runtime_char.sprite_slot |  |
| I:000109ce:0 | BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| I:00010a77:0 | RUNTIME_CHAR_SIZE |  |
| M:00010a8a:W | runtime_char.pos_x |  |
| M:00010a8c:W | runtime_char.pos_y |  |
| M:00010a92:R | runtime_char.form_id |  |
| M:00010aa2:W | runtime_char.sprite_slot |  |
| M:00010aa5:W | runtime_char.facing |  |
| M:00010aa9:W | runtime_char.walk_phase |  |
| I:00010aad:1 | TEAM_PLAYER |  |
| M:00010aad:W | runtime_char.team |  |
| I:00010ab1:1 | DROP_NONE |  |
| M:00010ab1:W | runtime_char.drop.kind |  |
| D:00010ab9:1 | offsetof(runtime_char, status_turns) |  |
| I:00010ace:1 | RUNTIME_CHAR_SIZE |  |
| I:00010ad5:1 | RUNTIME_CHAR_SIZE |  |
| M:00010aed:R | runtime_char.char_id |  |
| I:00010b06:0 | RUNTIME_CHAR_SIZE |  |
| I:00010b13:1 | CHARFLAG_DEAD |  |
| M:00010b13:W | runtime_char.flags |  |
| M:00010dd8:W | runtime_char.race_id |  |
| M:00010dde:W | runtime_char.job_id |  |
| M:00010df1:W | runtime_char.base_ap |  |
| M:00010e05:W | runtime_char.base_dp |  |
| M:00010e19:W | runtime_char.base_dx |  |
| M:00010e20:W | runtime_char.move_range |  |
| M:00010e7e:W | runtime_char.race_id |  |
| M:00010e84:W | runtime_char.job_id |  |
| M:00010e93:W | runtime_char.base_ap |  |
| M:00010ea3:W | runtime_char.base_dp |  |
| M:00010eaa:W | runtime_char.move_range |  |
| M:00010eb9:W | runtime_char.base_dx |  |
| M:00010ec5:W | runtime_char.pos_x |  |
| M:00010ecb:W | runtime_char.pos_y |  |
| M:00010ee2:W | runtime_char.sprite_slot |  |
| M:00010ee5:W | runtime_char.facing |  |
| M:00010ee9:W | runtime_char.walk_phase |  |
| M:00010eed:W | runtime_char.flags |  |
| M:00010ef5:W | runtime_char.team |  |
| M:00010efc:W | runtime_char.form_id |  |
| M:00010eff:W | runtime_char.char_id |  |
| M:00010f02:W | runtime_char.reserved_09 |  |
| M:00010f11:W | runtime_char.inventory[0].flags |  |
| M:00010f18:W | runtime_char.inventory[0].item_id |  |
| M:00010f1b:W | runtime_char.inventory[1].flags |  |
| M:00010f22:W | runtime_char.inventory[1].item_id |  |
| M:00010f27:W | runtime_char.inventory[0].flags |  |
| M:00010f2e:W | runtime_char.inventory[0].item_id |  |
| M:00010f31:W | runtime_char.inventory[1].flags |  |
| M:00010f39:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00010f48:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:00010f65:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| I:00010f73:1 | offsetof(runtime_char, status_turns) |  |
| I:00010f89:1 | offsetof(runtime_char, spells_known_bitmap) |  |
| M:00010f99:W | runtime_char.spells_known_bitmap[4] |  |
| M:00010fa5:W | runtime_char.level |  |
| M:00010fab:W | runtime_char.drop.kind |  |
| M:00010fb2:W | runtime_char.drop.param |  |
| M:00010fb9:W | runtime_char.ai_class |  |
| M:00010fbf:W | runtime_char.ai_param1 |  |
| M:00010fc5:W | runtime_char.ai_param2 |  |
| M:00010fcb:W | runtime_char.ai_tile_event |  |
| M:00010fce:R | runtime_char.team |  |
| M:00010fd7:W | runtime_char.exp |  |
| M:00010fdd:W | runtime_char.exp |  |
| M:00010fe9:W | runtime_char.hp_current |  |
| M:00010fed:W | runtime_char.hp_max |  |
| M:00010ff5:W | runtime_char.mp_current |  |
| M:00010ff9:W | runtime_char.mp_max |  |
| M:00011337:W | runtime_char.flags |  |
| M:0001133b:W | runtime_char.team |  |
| M:00011343:W | runtime_char.form_id |  |
| M:00011346:W | runtime_char.char_id |  |
| M:00011349:W | runtime_char.reserved_09 |  |
| M:0001134d:W | runtime_char.inventory[0].flags |  |
| M:00011354:W | runtime_char.inventory[0].item_id |  |
| M:00011357:W | runtime_char.inventory[1].flags |  |
| M:0001135e:W | runtime_char.inventory[1].item_id |  |
| M:00011365:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001136f:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001138b:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00011391:W | runtime_char.inventory[6].flags |  |
| M:00011395:W | runtime_char.inventory[7].flags |  |
| D:0001139f:1 | offsetof(runtime_char, spells_known_bitmap) |  |
| M:000113ab:W | runtime_char.spells_known_bitmap[4] |  |
| M:000113b1:W | runtime_char.race_id |  |
| M:000113b7:W | runtime_char.job_id |  |
| M:000113be:W | runtime_char.level |  |
| D:000113c5:1 | offsetof(runtime_char, status_turns) |  |
| M:000113d1:W | runtime_char.drop.kind |  |
| M:000113e8:W | runtime_char.base_ap |  |
| M:00011400:W | runtime_char.base_dp |  |
| M:00011407:W | runtime_char.move_range |  |
| M:0001140a:W | runtime_char.exp |  |
| M:00011422:W | runtime_char.base_dx |  |
| M:0001142a:W | runtime_char.hp_current |  |
| M:0001142e:W | runtime_char.hp_max |  |
| M:00011436:W | runtime_char.mp_current |  |
| M:0001143a:W | runtime_char.mp_max |  |
| M:00011480:R | runtime_char.base_ap |  |
| M:00011488:R | runtime_char.base_dp |  |
| M:00011490:R | runtime_char.base_dx |  |
| I:000114aa:1 | offsetof(runtime_char, inventory) |  |
| M:000114e4:W | runtime_char.ap |  |
| M:000114ec:W | runtime_char.dp |  |
| M:000114f3:W | runtime_char.hit |  |
| M:000114fb:W | runtime_char.evade |  |
| M:00011559:R | runtime_char.char_id |  |
| I:00011572:0 | RUNTIME_CHAR_SIZE |  |
| D:00011582:1 | offsetof(runtime_char, status_turns) |  |
| M:0001158e:R | runtime_char.flags |  |
| M:0001158e:W | runtime_char.flags |  |
| M:00011592:R | runtime_char.flags |  |
| M:0001159b:R | runtime_char.hp_max |  |
| M:0001159f:W | runtime_char.hp_current |  |
| M:000115a3:R | runtime_char.mp_max |  |
| M:000115a7:W | runtime_char.mp_current |  |
| M:0001160d:R | runtime_char.form_id |  |
| I:00011612:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001166a:R | runtime_char.pos_x |  |
| M:00011675:R | runtime_char.pos_y |  |
| M:000116b6:R | runtime_char.job_id |  |
| M:000116ba:R | runtime_char.form_id |  |
| I:000116bf:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C 達克塞） |
| I:00011832:1 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT \| CHARFLAG_ACTED |  |
| M:00011832:R | runtime_char.flags |  |
| M:00011838:R | runtime_char.team |  |
| I:0001183c:1 | TEAM_PLAYER |  |
| M:000118ea:R | runtime_char.team |  |
| M:000118f8:R | runtime_char.form_id |  |
| I:000118fc:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:00011905:R | runtime_char.race_id |  |
| I:00011909:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| I:00011912:1 | TEAM_PLAYER |  |
| I:00011917:1 | (int)CHARFLAG_ACTED |  |
| M:00011917:R | runtime_char.flags |  |
| M:0001191d:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000119fc:R | runtime_char.form_id |  |
| I:00011a00:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:00011a09:R | runtime_char.race_id |  |
| I:00011a0d:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| M:0001282a:R | runtime_char.pos_x |  |
| M:0001282d:R | runtime_char.pos_y |  |
| M:00012831:R | runtime_char.sprite_slot |  |
| M:00012835:R | runtime_char.facing |  |
| M:00012839:R | runtime_char.walk_phase |  |
| M:00012841:R | runtime_char.flags |  |
| M:000128e7:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:00012914:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:00012a68:R | runtime_char.pos_x |  |
| M:00012a6b:R | runtime_char.pos_y |  |
| M:00012a6f:R | runtime_char.facing |  |
| M:00012a73:R | runtime_char.walk_phase |  |
| I:00012c23:1 | RUNTIME_CHAR_SIZE |  |
| M:00012c2f:R | runtime_char.pos_x |  |
| M:00012c32:R | runtime_char.pos_y |  |
| I:00012c85:1 | RUNTIME_CHAR_SIZE |  |
| M:00012c91:R | runtime_char.char_id |  |
| I:00012cc5:1 | RUNTIME_CHAR_SIZE |  |
| M:00012cd1:R | runtime_char.char_id |  |
| M:00012d9a:R | runtime_char.pos_x |  |
| M:00012d9d:R | runtime_char.pos_y |  |
| M:00012ed7:R | runtime_char.pos_y |  |
| I:00012edf:1 | FACING_DOWN |  |
| M:00012edf:W | runtime_char.facing |  |
| M:00012f7c:W | runtime_char.walk_phase |  |
| M:00012fdd:W | runtime_char.pos_y |  |
| M:00012ff0:W | runtime_char.walk_phase |  |
| M:0001303a:R | runtime_char.pos_x |  |
| I:00013040:1 | FACING_LEFT |  |
| M:00013040:W | runtime_char.facing |  |
| M:0001309e:W | runtime_char.walk_phase |  |
| M:0001313d:W | runtime_char.pos_x |  |
| M:0001314f:W | runtime_char.walk_phase |  |
| M:000131b2:R | runtime_char.pos_y |  |
| I:000131ba:1 | FACING_UP |  |
| M:000131ba:W | runtime_char.facing |  |
| M:0001328e:W | runtime_char.walk_phase |  |
| M:000132fd:W | runtime_char.pos_y |  |
| M:00013342:R | runtime_char.pos_x |  |
| I:00013349:1 | FACING_RIGHT |  |
| M:00013349:W | runtime_char.facing |  |
| M:000133e6:W | runtime_char.walk_phase |  |
| M:00013449:W | runtime_char.pos_x |  |
| I:000134f7:1 | FACING_DOWN |  |
| M:000134f7:W | runtime_char.facing |  |
| I:000134fb:1 | RUNTIME_CHAR_SIZE |  |
| I:00013530:1 | CHARFLAG_ACTED |  |
| M:00013530:R | runtime_char.flags |  |
| M:00013530:W | runtime_char.flags |  |
| I:00013555:1 | ~CHARFLAG_ACTED |  |
| M:00013555:R | runtime_char.flags |  |
| M:00013555:W | runtime_char.flags |  |
| I:00013594:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:00013594:R | runtime_char.flags |  |
| M:0001359a:R | runtime_char.team |  |
| I:0001359e:1 | TEAM_PLAYER |  |
| M:000135a3:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001373f:W | runtime_char.facing |  |
| I:00013744:1 | (int)CHARFLAG_DEAD |  |
| M:00013744:R | runtime_char.flags |  |
| M:000137e6:W | runtime_char.facing |  |
| M:0001389a:W | runtime_char.facing |  |
| M:000138a2:W | runtime_char.walk_phase |  |
| M:0001393c:R | runtime_char.pos_x |  |
| M:0001393c:W | runtime_char.pos_x |  |
| M:00013945:R | runtime_char.pos_x |  |
| M:00013945:W | runtime_char.pos_x |  |
| M:00013949:R | runtime_char.pos_y |  |
| M:00013949:W | runtime_char.pos_y |  |
| M:0001394c:W | runtime_char.walk_phase |  |
| M:00013985:R | runtime_char.pos_y |  |
| M:00013985:W | runtime_char.pos_y |  |
| I:00013aca:1 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT |  |
| M:00013aca:R | runtime_char.flags |  |
| M:00013ad4:R | runtime_char.ai_class |  |
| I:00013ad7:1 | AI_CLASS_MASK |  |
| M:00013adc:R | runtime_char.ai_param1 |  |
| M:00013ae4:R | runtime_char.ai_param2 |  |
| M:00013aeb:R | runtime_char.ai_tile_event |  |
| I:00013b26:1 | AI_CLASS_ATTACK_SEEK |  |
| I:00013b46:1 | AI_CLASS_ATTACK_ONLY |  |
| I:00013b66:1 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| M:00013baf:R | runtime_char.pos_y |  |
| M:00013bb4:R | runtime_char.pos_x |  |
| I:00013bdc:1 | AI_CLASS_MOVE_TO_TILE |  |
| I:00013c19:1 | AI_CLASS_ATTACK_LOOT_TILE |  |
| M:00013c9e:R | runtime_char.pos_x |  |
| M:00013cae:R | runtime_char.pos_y |  |
| M:00013ce6:W | runtime_char.drop.kind |  |
| M:00013cec:W | runtime_char.drop.param |  |
| I:00013d20:1 | AI_CLASS_ESCAPE_AT_TILE |  |
| M:00013d20:W | runtime_char.ai_class |  |
| I:00013d29:1 | AI_CLASS_ESCAPE_AT_TILE |  |
| M:00013d72:R | runtime_char.pos_x |  |
| M:00013d7f:R | runtime_char.pos_y |  |
| I:00013d97:1 | AI_CLASS_SKIP_TURN |  |
| I:00013da0:1 | AI_CLASS_FOLLOW_CHAR |  |
| M:00013dd7:R | runtime_char.pos_y |  |
| M:00013ddc:R | runtime_char.pos_x |  |
| I:00013de5:1 | AI_CLASS_ATTACK_MOVE_TO_TILE |  |
| I:00013e02:1 | AI_CLASS_SCORED_ACTION |  |
| M:00013e6e:R | runtime_char.pos_y |  |
| M:00013e73:R | runtime_char.pos_x |  |
| M:00013eda:R | runtime_char.pos_x |  |
| M:00013ee1:R | runtime_char.pos_y |  |
| M:00013f13:R | runtime_char.team |  |
| M:00013f22:R | runtime_char.team |  |
| M:00013f2a:R | runtime_char.pos_x |  |
| M:00013f2d:R | runtime_char.pos_y |  |
| M:00013ff6:R | runtime_char.hp_current |  |
| M:00013ffa:R | runtime_char.hp_max |  |
| M:00014002:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001400a:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001410a:W | runtime_char.hp_current |  |
| M:00014149:R | runtime_char.pos_x |  |
| M:0001414c:R | runtime_char.pos_y |  |
| M:00014153:R | runtime_char.job_id |  |
| M:0001416c:R | runtime_char.char_id |  |
| M:0001426e:R | runtime_char.ap |  |
| M:00014276:R | runtime_char.dp |  |
| M:000142c2:R | runtime_char.move_range |  |
| M:000142c6:R | runtime_char.pos_x |  |
| M:000142c9:R | runtime_char.pos_y |  |
| M:000142e8:R | runtime_char.job_id |  |
| I:0001437a:0 | - | → consts_target_candidate_buffer：屬於行動目標候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
| M:0001447b:R | runtime_char.hp_current |  |
| M:000144ab:R | runtime_char.char_id |  |
| M:0001452a:R | runtime_char.ap |  |
| M:0001452e:R | runtime_char.dp |  |
| M:00014545:R | runtime_char.pos_y |  |
| M:0001454a:R | runtime_char.pos_x |  |
| I:000145e8:1 | RUNTIME_CHAR_SIZE |  |
| M:000145f4:R | runtime_char.pos_x |  |
| M:000145f7:R | runtime_char.pos_y |  |
| M:000145fb:R | runtime_char.flags |  |
| M:00014605:R | runtime_char.team |  |
| M:00014611:R | runtime_char.team |  |
| I:000146ef:1 | RUNTIME_CHAR_SIZE |  |
| M:00014703:R | runtime_char.pos_y |  |
| M:0001470e:R | runtime_char.pos_x |  |
| I:00014721:1 | CHARFLAG_DEAD |  |
| M:00014721:R | runtime_char.flags |  |
| M:0001472b:R | runtime_char.team |  |
| M:00014738:R | runtime_char.team |  |
| M:00014785:R | runtime_char.pos_x |  |
| M:00014788:R | runtime_char.pos_y |  |
| I:000147b0:1 | CHARFLAG_DEAD |  |
| M:000147b0:R | runtime_char.flags |  |
| M:000147c0:R | runtime_char.team |  |
| M:000147cd:R | runtime_char.team |  |
| M:000147da:R | runtime_char.team |  |
| M:000147ec:R | runtime_char.team |  |
| M:00014963:R | runtime_char.pos_x |  |
| M:00014966:R | runtime_char.pos_y |  |
| I:00014981:1 | CHARFLAG_DEAD |  |
| M:00014981:R | runtime_char.flags |  |
| M:00014999:R | runtime_char.team |  |
| M:000149a8:R | runtime_char.team |  |
| M:000149b7:R | runtime_char.team |  |
| I:000149bb:1 | TEAM_NPC |  |
| M:000149cb:R | runtime_char.team |  |
| I:000149cf:1 | TEAM_PLAYER |  |
| I:00014ae4:1 | TEAM_ENEMY |  |
| M:00014ae4:R | runtime_char.team |  |
| I:00014aee:1 | TEAM_ENEMY |  |
| M:00014aee:R | runtime_char.team |  |
| M:00014b9f:R | runtime_char.move_range |  |
| M:00014ba7:R | runtime_char.pos_x |  |
| M:00014bae:R | runtime_char.pos_y |  |
| M:00014bb6:R | runtime_char.job_id |  |
| M:00014bcc:R | runtime_char.char_id |  |
| M:00014f4c:R | runtime_char.ai_class |  |
| I:00014f4f:1 | AI_FLAG_PREFER_PHYSICAL |  |
| M:00014f55:R | runtime_char.ap |  |
| M:00014f59:R | runtime_char.dp |  |
| M:000150d7:R | runtime_char.pos_y |  |
| M:000150dc:R | runtime_char.pos_x |  |
| M:000156bc:R | runtime_char.pos_x |  |
| M:000156c7:R | runtime_char.pos_y |  |
| M:0001571a:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| I:000158d1:1 | AI_FLAG_HEAL_ITEM_PRIORITY |  |
| M:000158d1:R | runtime_char.ai_class |  |
| M:00015905:R | runtime_char.hp_current |  |
| M:00015909:R | runtime_char.hp_max |  |
| M:00015973:R | runtime_char.hp_current |  |
| M:000159c9:R | runtime_char.pos_x |  |
| M:000159d0:R | runtime_char.pos_y |  |
| M:000159e9:R | runtime_char.mp_current |  |
| M:00015a0e:R | runtime_char.status_turns[STATUS_SILENCE] |  |
| I:00015c53:1 | 0x01 | 保留字面：測的是 AI 類別值的位元 0（見「AI 行為類別」一節），不是獨立旗標 |
| I:00015cbd:1 | offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE | 寫法中的字面 0x11 是第一個增益法術的編號：0x15C21 的下界 0x11 與 0x15CB0 的上界 0x14 把法術編號限制在 0x11～0x13，0x15CB9-0x15CBD 把「法術編號 + 0x11」當欄位位移傳給 fd2_tally_chars_with_zero_at_field（0x15DE0 以 [ESI+EAX] 讀該欄位），對到 +0x22～+0x24，即 status_turns[法術編號 − 0x11]；立即數 0x11 = offsetof(status_turns) 0x22 − 第一個增益法術編號 0x11。法術編號常數定案後字面 0x11 改用該常數（見「交出的事項」） |
| I:00015d7a:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| I:00015d87:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| M:00015de0:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 status_turns 各項的位移（0x15CBD、0x15D7A、0x15D87） |
| M:000161ad:R | runtime_char.form_id |  |
| M:000161ce:R | runtime_char.pos_y |  |
| M:000161d3:R | runtime_char.pos_x |  |
| M:00016292:R | runtime_char.form_id |  |
| M:000162b3:R | runtime_char.pos_y |  |
| M:000162b8:R | runtime_char.pos_x |  |
| M:000163b7:R | runtime_char.form_id |  |
| M:00016433:R | runtime_char.form_id |  |
| M:00017006:R | runtime_char.form_id |  |
| I:000170e4:1 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT \| CHARFLAG_ACTED |  |
| M:000170e4:R | runtime_char.flags |  |
| M:000170ea:R | runtime_char.team |  |
| I:000170ee:1 | TEAM_PLAYER |  |
| M:000170f3:R | runtime_char.pos_x |  |
| M:000170f6:R | runtime_char.pos_y |  |
| M:00017f17:R | runtime_char.form_id |  |
| M:00017feb:R | runtime_char.hp_current |  |
| M:00017ff3:R | runtime_char.hp_max |  |
| M:00017ff7:R | runtime_char.mp_current |  |
| M:00017ffe:R | runtime_char.mp_max |  |
| M:000180a2:R | runtime_char.level |  |
| M:000180bf:R | runtime_char.exp |  |
| M:000180dc:R | runtime_char.move_range |  |
| M:000180f5:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:00018109:R | runtime_char.ap |  |
| M:00018122:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00018136:R | runtime_char.dp |  |
| M:00018153:R | runtime_char.base_dx |  |
| M:0001816c:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00018180:R | runtime_char.hit |  |
| M:0001819c:R | runtime_char.evade |  |
| M:000181ce:R | runtime_char.char_id |  |
| M:000181fb:R | runtime_char.race_id |  |
| I:000181ff:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（種族名稱頁基底 0x8C） |
| M:0001822c:R | runtime_char.job_id |  |
| I:00018230:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:00018249:R | runtime_char.team |  |
| I:00018276:1 | STATUS_SLOT_COUNT - STATUS_POISON |  |
| M:0001827f:R | runtime_char.status_turns | 由迴圈索引選擇 status_turns[STATUS_POISON + i]（i = 0～2） |
| M:000186f4:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00018734:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:000188d9:R | runtime_char.move_range |  |
| M:000188e1:R | runtime_char.job_id |  |
| M:000188f9:R | runtime_char.form_id |  |
| I:000188fd:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:00018a5f:R | runtime_char.form_id |  |
| I:00018a63:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12） |
| I:00018a68:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x13） |
| I:00018a6d:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x22，轉職形態） |
| M:00018ac0:W | runtime_char.pos_x |  |
| M:00018ac6:W | runtime_char.pos_y |  |
| M:00018ae6:R | runtime_char.pos_y |  |
| M:00018aeb:R | runtime_char.pos_x |  |
| M:00018b03:R | runtime_char.pos_y |  |
| M:00018b08:R | runtime_char.pos_x |  |
| M:00018b5d:R | runtime_char.pos_y |  |
| M:00018b62:R | runtime_char.pos_x |  |
| M:00018c98:R | runtime_char.hp_current |  |
| M:00018c9c:R | runtime_char.hp_max |  |
| M:00018ca4:R | runtime_char.mp_current |  |
| M:00018cac:R | runtime_char.mp_max |  |
| M:00018d06:R | runtime_char.level |  |
| M:00018d73:R | runtime_char.char_id |  |
| M:00018eb9:R | runtime_char.status_turns[STATUS_SILENCE] |  |
| I:00018f41:0 | - | → consts_target_candidate_buffer：屬於行動目標候選緩衝區（malloc 100 byte、每項 1 byte 角色索引）的常數：緩衝區大小，不是 runtime_char 的版面 |
| M:00019029:R | runtime_char.level |  |
| M:0001902d:R | runtime_char.job_id |  |
| I:00019031:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（界線 8） |
| I:00019036:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:00019118:R | runtime_char.form_id |  |
| M:00019295:R | runtime_char.form_id |  |
| M:00019365:R | runtime_char.form_id |  |
| M:000193ca:R | runtime_char.form_id |  |
| I:00019e98:1 | CHARFLAG_DEAD |  |
| M:00019e98:R | runtime_char.flags |  |
| I:00019e9e:1 | CHARFLAG_ACTED |  |
| M:00019e9e:R | runtime_char.flags |  |
| I:00019ffd:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| M:0001a350:R | runtime_char.hp_current |  |
| M:0001a354:R | runtime_char.hp_max |  |
| M:0001a358:R | runtime_char.team |  |
| I:0001a35c:1 | TEAM_PLAYER |  |
| I:0001a361:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:0001a361:R | runtime_char.flags |  |
| M:0001a367:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a36f:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001a419:R | runtime_char.hp_current |  |
| M:0001a41d:R | runtime_char.hp_max |  |
| M:0001a421:R | runtime_char.team |  |
| I:0001a425:1 | TEAM_PLAYER |  |
| I:0001a42a:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:0001a42a:R | runtime_char.flags |  |
| M:0001a430:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a438:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001a455:W | runtime_char.hp_current |  |
| I:0001a781:1 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱；0x1A781 把它寫進 0x53AE9，我方回合從槽 0 開始 |
| I:0001a7a9:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱；0x1A7AB 傳給 fd2_pan_cursor_to_char |
| M:0001a897:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a89f:R | runtime_char.team |  |
| I:0001a8a9:1 | CHARFLAG_DEAD |  |
| M:0001a8a9:R | runtime_char.flags |  |
| M:0001a8af:R | runtime_char.hp_current |  |
| M:0001a8b3:R | runtime_char.hp_max |  |
| M:0001a8d0:W | runtime_char.hp_current |  |
| M:0001a8f1:R | runtime_char.form_id |  |
| I:0001a97f:1 | STATUS_SLOT_COUNT |  |
| M:0001a984:R | runtime_char.team |  |
| I:0001a98e:1 | CHARFLAG_DEAD |  |
| M:0001a98e:R | runtime_char.flags |  |
| M:0001a997:R | runtime_char.status_turns |  |
| M:0001a99f:R | runtime_char.status_turns |  |
| M:0001a99f:W | runtime_char.status_turns |  |
| M:0001a9a2:R | runtime_char.status_turns |  |
| M:0001a9c2:R | runtime_char.form_id |  |
| M:0001aa79:R | runtime_char.form_id |  |
| M:0001ab29:R | runtime_char.form_id |  |
| M:0001ab95:R | runtime_char.team |  |
| I:0001ab99:1 | TEAM_PLAYER |  |
| M:0001aba2:R | runtime_char.form_id |  |
| M:0001ac7b:R | runtime_char.team |  |
| I:0001ac7f:1 | TEAM_PLAYER |  |
| M:0001ac93:R | runtime_char.form_id |  |
| M:0001ae2a:R | runtime_char.form_id |  |
| I:0001ae2e:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001ae37:R | runtime_char.race_id |  |
| I:0001ae3b:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| M:0001ae40:R | runtime_char.team |  |
| I:0001ae44:1 | TEAM_NPC |  |
| M:0001ae4d:R | runtime_char.sprite_slot |  |
| M:0001ae8e:R | runtime_char.hp_current |  |
| M:0001ae92:R | runtime_char.hp_max |  |
| M:0001b623:R | runtime_char.team |  |
| M:0001b62b:R | runtime_char.form_id |  |
| I:0001b62f:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001b634:R | runtime_char.race_id |  |
| I:0001b638:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| I:0001b685:1 | CHARFLAG_DEAD |  |
| M:0001b685:R | runtime_char.flags |  |
| M:0001b68b:R | runtime_char.drop.kind |  |
| I:0001b68f:1 | DROP_DIALOG |  |
| M:0001b694:R | runtime_char.hp_current |  |
| I:0001b69c:0 | sizeof(drop_record) | memmove 的長度：整筆 drop_record（0x1B69E 的來源位址是 +0x31 的 drop，目的間距是 0x1B6A2-0x1B6A9 的 ESI×3）；單位 param_memmove 的必要候選，依第 317 則後續事項由本物件定寫法，改派見「交出的事項」 |
| I:0001b69e:1 | offsetof(runtime_char, drop) |  |
| I:0001b6ed:1 | CHARFLAG_DEAD |  |
| M:0001b6ed:R | runtime_char.flags |  |
| M:0001b6f3:R | runtime_char.drop.kind |  |
| I:0001b6f7:1 | DROP_NONE |  |
| M:0001b6ff:R | runtime_char.hp_current |  |
| I:0001b707:0 | sizeof(drop_record) | memmove 的長度：整筆 drop_record（0x1B709 的來源位址是 +0x31 的 drop，目的間距是 0x1B70D-0x1B714 的 ESI×3）；單位 param_memmove 的必要候選，第 317 則後續事項點名的 key，由本物件定寫法，改派見「交出的事項」 |
| I:0001b709:1 | offsetof(runtime_char, drop) |  |
| I:0001b749:1 | offsetof(runtime_char, inventory) + offsetof(inventory_slot, item_id) |  |
| M:0001b74c:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001b776:R | runtime_char.base_ap |  |
| M:0001b77e:R | runtime_char.base_dp |  |
| M:0001b786:R | runtime_char.base_dx |  |
| M:0001b78e:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| I:0001b796:1 | - | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（速度增益狀態對 DX 基值 +15，與風行術 0x22A47／0x22A4C 的 +15 同一個值）：是遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
| I:0001b7b1:1 | offsetof(runtime_char, inventory) |  |
| M:0001b7b4:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001b7b9:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001b7e7:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:0001b802:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:0001b821:W | runtime_char.ap |  |
| M:0001b829:W | runtime_char.dp |  |
| M:0001b830:W | runtime_char.hit |  |
| I:0001b872:1 | offsetof(runtime_char, inventory) |  |
| M:0001b875:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| I:0001b8d8:1 | offsetof(runtime_char, inventory) |  |
| M:0001b8db:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| D:0001b91c:1 | offsetof(runtime_char, inventory[1]) |  |
| I:0001b920:1 | offsetof(runtime_char, inventory) |  |
| M:0001b92c:W | runtime_char.inventory[7].flags |  |
| M:0001ba26:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bb5e:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| I:0001bbbc:1 | offsetof(runtime_char, inventory) |  |
| M:0001bbbf:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bbc4:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001bbcb:W | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001bdcc:R | runtime_char.char_id |  |
| I:0001bdd0:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x18 希爾法） |
| M:0001bdd5:R | runtime_char.mp_max |  |
| I:0001bdd9:1 | - | → consts_spell_data：屬於法術資料（傳送術 MP 消耗 20）的資料物件：遊戲規則數值 |
| I:0001beb0:0 | - | → consts_target_candidate_buffer：屬於給予對象候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
| I:0001c182:1 | offsetof(runtime_char, inventory) |  |
| M:0001c185:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001c1bb:W | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0001c1e2:R | runtime_char.job_id |  |
| M:0001c24d:R | runtime_char.team |  |
| I:0001c252:1 | TEAM_PLAYER |  |
| I:0001c29e:1 | SPELLS_KNOWN_BITMAP_SIZE |  |
| M:0001c384:R | runtime_char.pos_x |  |
| M:0001c387:R | runtime_char.pos_y |  |
| M:0001c38b:R | runtime_char.sprite_slot |  |
| M:0001c587:R | runtime_char.pos_x |  |
| M:0001c58a:R | runtime_char.pos_y |  |
| M:0001c792:R | runtime_char.job_id |  |
| M:0001c845:R | runtime_char.hp_current |  |
| M:0001c849:R | runtime_char.hp_max |  |
| M:0001c89f:W | runtime_char.hp_current |  |
| M:0001c8a3:R | runtime_char.form_id |  |
| I:0001c8a7:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44） |
| I:0001c8b0:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44，減去後是 enemy_data 索引） |
| M:0001c8c0:R | runtime_char.level |  |
| M:0001c93c:R | runtime_char.hp_current |  |
| M:0001c940:R | runtime_char.hp_max |  |
| M:0001c990:R | runtime_char.hp_current |  |
| M:0001c998:W | runtime_char.hp_current |  |
| M:0001c99c:R | runtime_char.level |  |
| M:0001c9a0:R | runtime_char.job_id |  |
| I:0001c9a4:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:0001c9a9:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:0001c9ae:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:0001c9b1:R | runtime_char.form_id |  |
| I:0001c9b5:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（分界 0x4B） |
| M:0001ca04:R | runtime_char.mp_current |  |
| M:0001ca08:R | runtime_char.mp_max |  |
| M:0001ca58:R | runtime_char.mp_current |  |
| M:0001ca62:W | runtime_char.mp_current |  |
| M:0001ca66:R | runtime_char.form_id |  |
| I:0001ca6a:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（分界 0x4B） |
| M:0001ca73:R | runtime_char.level |  |
| I:0001cc3b:1 | CHARFLAG_DEAD |  |
| M:0001cc3b:R | runtime_char.flags |  |
| M:0001cc41:R | runtime_char.pos_x |  |
| M:0001cc44:R | runtime_char.pos_y |  |
| M:0001cc48:R | runtime_char.sprite_slot |  |
| M:0001ce26:R | runtime_char.pos_x |  |
| M:0001ce29:R | runtime_char.pos_y |  |
| M:0001ce2d:R | runtime_char.sprite_slot |  |
| M:0001d68a:R | runtime_char.mp_current |  |
| M:0001d85d:R | runtime_char.team |  |
| I:0001d861:1 | TEAM_NPC |  |
| I:0001d866:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:0001d866:R | runtime_char.flags |  |
| M:0001d86c:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001d902:R | runtime_char.team |  |
| I:0001d90a:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:0001d90a:R | runtime_char.flags |  |
| M:0001d910:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001d9ba:R | runtime_char.team |  |
| I:0001d9c2:1 | CHARFLAG_DEAD \| CHARFLAG_ACTED |  |
| M:0001d9c2:R | runtime_char.flags |  |
| M:0001d9c8:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001da3d:R | runtime_char.pos_x |  |
| M:0001da40:R | runtime_char.pos_y |  |
| M:0001da44:R | runtime_char.sprite_slot |  |
| M:0001da48:R | runtime_char.facing |  |
| M:0001da4c:R | runtime_char.walk_phase |  |
| M:0001db9b:R | runtime_char.pos_x |  |
| M:0001db9e:R | runtime_char.pos_y |  |
| I:0001dba2:1 | CHARFLAG_DEAD |  |
| M:0001dba2:R | runtime_char.flags |  |
| M:0001dba8:R | runtime_char.hp_current |  |
| M:0001dc59:R | runtime_char.hp_current |  |
| I:0001dc61:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:0001dc61:W | runtime_char.flags |  |
| I:0001dcfb:1 | CHARFLAG_DEAD |  |
| M:0001dcfb:R | runtime_char.flags |  |
| M:0001dd01:R | runtime_char.hp_current |  |
| M:0001dd17:W | runtime_char.facing |  |
| M:0001dd44:R | runtime_char.hp_current |  |
| I:0001dd4c:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:0001dd4c:W | runtime_char.flags |  |
| M:0001dee0:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001def0:R | runtime_char.pos_x |  |
| M:0001df04:R | runtime_char.pos_y |  |
| M:0001e036:R | runtime_char.pos_x |  |
| M:0001e039:R | runtime_char.pos_y |  |
| M:0001e2be:R | runtime_char.level |  |
| M:0001e2c2:R | runtime_char.form_id |  |
| I:0001e2d6:1 | CHARFLAG_DEAD |  |
| M:0001e2d6:R | runtime_char.flags |  |
| I:0001e2e0:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1E） |
| I:0001e2e5:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1F） |
| I:0001e2ea:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（形態 0x1E／0x1F 的等級上限 99） |
| I:0001e2ef:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級上限 40） |
| M:0001e2f8:R | runtime_char.form_id |  |
| M:0001e309:R | runtime_char.exp |  |
| M:0001e328:R | runtime_char.form_id |  |
| M:0001e37a:R | runtime_char.level |  |
| M:0001e3ea:R | runtime_char.level |  |
| I:0001e3f3:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1E） |
| I:0001e3f9:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1F） |
| I:0001e403:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（形態 0x1E／0x1F 的等級上限 99） |
| M:0001e440:R | runtime_char.level |  |
| M:0001e440:W | runtime_char.level |  |
| D:0001e45b:1 | offsetof(runtime_char, base_ap) |  |
| D:0001e475:1 | offsetof(runtime_char, base_dp) |  |
| D:0001e48f:1 | offsetof(runtime_char, base_dx) |  |
| D:0001e4a9:1 | offsetof(runtime_char, hp_max) |  |
| D:0001e4c3:1 | offsetof(runtime_char, mp_max) |  |
| I:0001e4f6:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級 30） |
| M:0001e517:W | runtime_char.exp |  |
| M:0001e5b5:R | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e5b5:W | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e81b:R | runtime_char.hp_current |  |
| M:0001e81f:R | runtime_char.hp_max |  |
| I:0001e827:2 | - | → consts_hp_bar_geometry：屬於戰鬥 HP 條畫面幾何的資料物件（可填滿段數 0x45）：不是 runtime_char 的欄位值 |
| M:0001e8ec:R | runtime_char.hp_current |  |
| M:0001e8f4:R | runtime_char.hp_max |  |
| I:0001e8fb:2 | - | → consts_hp_bar_geometry：屬於戰鬥 HP 條畫面幾何的資料物件（滿格段數 0x46）：不是 runtime_char 的欄位值 |
| M:0001e9ec:R | runtime_char.pos_x |  |
| M:0001e9ff:R | runtime_char.pos_y |  |
| M:0001ec4f:R | runtime_char.pos_x |  |
| M:0001ec60:R | runtime_char.pos_y |  |
| M:0001ec70:R | runtime_char.facing |  |
| M:0001ed08:R | runtime_char.ap |  |
| M:0001ed10:R | runtime_char.dp |  |
| M:0001ed18:R | runtime_char.hp_current |  |
| M:0001ed20:R | runtime_char.hp_max |  |
| M:0001ed28:R | runtime_char.hit |  |
| M:0001ed30:R | runtime_char.evade |  |
| M:0001ed38:R | runtime_char.job_id |  |
| M:0001ed41:R | runtime_char.level |  |
| M:0001ed48:R | runtime_char.level |  |
| M:0001ed91:R | runtime_char.pos_y |  |
| M:0001ed96:R | runtime_char.pos_x |  |
| M:0001edd6:R | runtime_char.pos_y |  |
| M:0001eddb:R | runtime_char.pos_x |  |
| M:0001ee5d:W | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001efce:W | runtime_char.hp_current |  |
| M:0001efd2:R | runtime_char.team |  |
| M:0001efdb:R | runtime_char.form_id |  |
| M:0001eff0:R | runtime_char.job_id |  |
| M:0001effe:R | runtime_char.char_id |  |
| M:0001f07c:R | runtime_char.pos_x |  |
| M:0001f07f:R | runtime_char.pos_x |  |
| M:0001f08f:R | runtime_char.pos_y |  |
| M:0001f093:R | runtime_char.pos_y |  |
| M:0001f0a6:R | runtime_char.pos_x |  |
| M:0001f0a9:R | runtime_char.pos_x |  |
| I:0001f0b0:1 | FACING_LEFT |  |
| M:0001f0b0:W | runtime_char.facing |  |
| I:0001f0b8:1 | FACING_RIGHT |  |
| M:0001f0b8:W | runtime_char.facing |  |
| M:0001f0c0:R | runtime_char.pos_y |  |
| M:0001f0c4:R | runtime_char.pos_y |  |
| I:0001f0cc:1 | FACING_UP |  |
| M:0001f0cc:W | runtime_char.facing |  |
| I:0001f0d4:1 | FACING_DOWN |  |
| M:0001f0d4:W | runtime_char.facing |  |
| M:0001f10f:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:0001f120:R | runtime_char.pos_x |  |
| M:0001f123:R | runtime_char.pos_x |  |
| M:0001f133:R | runtime_char.pos_y |  |
| M:0001f137:R | runtime_char.pos_y |  |
| M:0001f1a3:R | runtime_char.form_id |  |
| I:0001f1a7:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:0001f1ac:R | runtime_char.job_id |  |
| I:0001f1b0:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x13 龍騎士） |
| M:0001f1b5:R | runtime_char.race_id |  |
| I:0001f1b9:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（4 龍人） |
| I:0001f1be:1 | - | → consts_race_id：屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（5 魔族） |
| I:0001fa73:0 | 2 * RUNTIME_CHAR_SIZE |  |
| I:00020237:1 | CHARFLAG_DEAD |  |
| M:00020237:R | runtime_char.flags |  |
| M:0002023d:R | runtime_char.form_id |  |
| I:00020241:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:00020246:R | runtime_char.race_id |  |
| M:00020250:R | runtime_char.team |  |
| M:0002025d:R | runtime_char.pos_y |  |
| M:0002026a:R | runtime_char.pos_x |  |
| M:00020698:R | runtime_char.team |  |
| I:000206a0:1 | CHARFLAG_DEAD |  |
| M:000206a0:R | runtime_char.flags |  |
| I:000206b3:1 | CHARFLAG_DEAD |  |
| M:000206b3:R | runtime_char.flags |  |
| I:000206d5:1 | 0x5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000206dd:1 | 0xB | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000206f2:1 | CHARFLAG_DEAD |  |
| M:000206f2:R | runtime_char.flags |  |
| I:00020716:0 | 0x32 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020724:0 | 0x33 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002074c:0 | 0xE | 保留字面：第 12 章我方之後的第一個角色槽（0x2074E 傳給 fd2_check_char_is_dead）。14 是第 12 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數；槽內的單位由出場資料順序決定 |
| D:00020786:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000207de:0 | 0x3B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020831:0 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020859:0 | 0x41 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020881:0 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:0002088f:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208d9:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208e7:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208f5:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002090d:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002093e:0 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002096e:1 | 0x26 | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x26，0x2097B 加 0xF 後是角色槽 0x35），由出場資料順序決定，沒有可重用的名稱 |
| D:0002097b:1 | 0xF | 保留字面：第 20 章三個迴圈共用的「迴圈索引→角色槽」位移（LEA EAX,[EBX+0xF] 後傳給 fd2_check_char_is_dead），只是該函式的寫法，不是欄位位移 |
| I:000209ca:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000209d8:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000209f4:1 | 0x15 | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x15，0x20A01 加 0xF 後是角色槽 0x24），由出場資料順序決定，沒有可重用的名稱 |
| D:00020a01:1 | 0xF | 保留字面：同 0x2097B 的「迴圈索引→角色槽」位移 |
| I:00020a17:1 | 0x2E | 保留字面：第 20 章劇情指定的角色槽範圍起點（迴圈索引 0x2E，0x20A24 加 0xF 後是角色槽 0x3D），由出場資料順序決定，沒有可重用的名稱 |
| D:00020a24:1 | 0xF | 保留字面：同 0x2097B 的「迴圈索引→角色槽」位移 |
| I:00020a60:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020a6e:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020a96:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020ab9:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020ac7:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020ad5:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020ae3:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020afb:0 | 0x12 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020b23:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020b4b:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020b59:0 | 0x2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020b9d:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020bb5:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020bff:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020c17:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020c2f:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020cfb:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| I:00020d44:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00020d52:1 | - | → consts_item_use_effect：屬於道具使用效果代碼列舉（item_effect 的 use_effect）的資料物件：比較的是效果代碼 8 |
| I:00020d68:0 | offsetof(runtime_char, base_ap) |  |
| I:00020d7f:1 | - | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 9 |
| I:00020d95:0 | offsetof(runtime_char, base_dp) |  |
| I:00020d99:1 | - | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 0xA |
| I:00020daf:0 | offsetof(runtime_char, base_dx) |  |
| M:00020e2e:R | runtime_char.mp_max |  |
| I:00020e74:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00020ee6:0 | offsetof(runtime_char, hp_max) |  |
| I:00020f03:0 | offsetof(runtime_char, mp_max) |  |
| I:00020f0a:1 | - | → consts_item_use_effect：屬於道具使用效果代碼列舉的資料物件：效果代碼 0x13 |
| M:00020f25:R | runtime_char.exp |  |
| I:00020f3e:0 | offsetof(runtime_char, move_range) |  |
| M:00020f57:W | runtime_char.exp |  |
| I:0002101a:0 | offsetof(runtime_char, status_turns[STATUS_SILENCE]) |  |
| M:000210d8:R | runtime_char | 欄位選擇器：呼叫者傳 base_ap、base_dp、move_range、base_dx、hp_max、mp_max 的位移（0x20D68、0x20D95、0x20F3E、0x20DAF、0x20EE6、0x20F03） |
| M:000210d8:W | runtime_char | 欄位選擇器：同 M:000210d8:R |
| I:00021732:1 | CHARFLAG_DEAD |  |
| M:00021732:R | runtime_char.flags |  |
| M:000218c4:R | runtime_char.pos_x |  |
| M:000218d6:R | runtime_char.pos_y |  |
| M:000221c8:R | runtime_char.level |  |
| M:000221cc:R | runtime_char.job_id |  |
| I:000221d0:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000221d5:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000221da:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000221e6:R | runtime_char.pos_y |  |
| M:000221eb:R | runtime_char.pos_x |  |
| M:00022359:W | runtime_char.pos_x |  |
| M:0002235f:W | runtime_char.pos_y |  |
| M:00022793:R | runtime_char.level |  |
| M:0002279b:R | runtime_char.job_id |  |
| I:0002279f:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000227a4:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000227a9:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000227ae:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d0:W | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d3:R | runtime_char.ap |  |
| M:00022806:R | runtime_char.ap |  |
| M:00022806:W | runtime_char.ap |  |
| M:000228d8:R | runtime_char.level |  |
| M:000228e0:R | runtime_char.job_id |  |
| I:000228e4:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000228e9:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000228ee:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000228f3:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022915:W | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022918:R | runtime_char.dp |  |
| M:0002294b:R | runtime_char.dp |  |
| M:0002294b:W | runtime_char.dp |  |
| M:00022a09:R | runtime_char.level |  |
| M:00022a10:R | runtime_char.job_id |  |
| I:00022a14:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022a19:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022a1e:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:00022a22:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00022a44:W | runtime_char.status_turns[STATUS_DX_UP] |  |
| I:00022a47:1 | - | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（風行術的 DX 增益量 15）：遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
| M:00022a47:R | runtime_char.hit |  |
| M:00022a47:W | runtime_char.hit |  |
| I:00022a4c:1 | - | → consts_status_effect_rule：屬於狀態效果規則數值的資料物件（風行術的增益量 15，與 I:00022a47:1 同值） |
| M:00022a4c:R | runtime_char.evade |  |
| M:00022a4c:W | runtime_char.evade |  |
| I:00022a8f:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| M:00022b64:R | runtime_char.level |  |
| M:00022b68:R | runtime_char.job_id |  |
| I:00022b6c:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022b71:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022b76:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:00022b7f:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 0x25、0x26（0x20CFB、0x20D44、0x22A8F、0x22BD0） |
| M:00022ba9:W | runtime_char.status_turns | 欄位選擇器：同 M:00022b7f:R |
| I:00022bd0:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00022beb:0 | offsetof(runtime_char, status_turns[STATUS_SILENCE]) |  |
| I:00022c79:1 | CHARFLAG_ACTED |  |
| M:00022c79:R | runtime_char.flags |  |
| I:00022c7f:1 | ~CHARFLAG_ACTED |  |
| M:00022c7f:R | runtime_char.flags |  |
| M:00022c7f:W | runtime_char.flags |  |
| M:00022c83:R | runtime_char.level |  |
| M:00022c87:R | runtime_char.job_id |  |
| I:00022c8b:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022c90:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022c95:1 | - | → consts_exp_level_rule：屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| I:00022cc9:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| M:00022d9c:R | runtime_char.job_id |  |
| M:00022da5:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 0x25、0x26、0x27 |
| I:00022db0:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x19 機兵） |
| I:00022db5:1 | - | → consts_job_id：屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x1A ？？？） |
| M:00022e01:W | runtime_char.status_turns | 欄位選擇器：同 M:00022da5:R |
| M:00022e04:R | runtime_char.level |  |
| I:00022e4b:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00022f44:1 | 0x5 | 保留字面：第 2 章受檢查的角色槽範圍 5～0xA 的起點，即我方之後的第一個角色槽（0x22F57-0x22F5E 乘 0x50 取元素）。5 是第 2 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:00022f52:1 | 0xB | 保留字面：第 2 章受檢查的角色槽範圍 5～0xA 的終點（不含），即起點 5 加出場資料中接在我方之後的 6 個單位；由出場資料順序決定，沒有可重用的名稱 |
| I:00022f61:1 | CHARFLAG_DEAD |  |
| M:00022f61:R | runtime_char.flags |  |
| I:0002312b:0 | 0x6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002316c:0 | 0x6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023237:0 | 0x29 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023239:0 | 0x6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002323b:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002332c:0 | 0x2B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023344:0 | 0x2B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:0002340a:W | runtime_char.pos_x |  |
| M:0002340f:W | runtime_char.pos_y |  |
| M:0002341d:W | runtime_char.facing |  |
| M:0002344b:W | runtime_char.pos_x |  |
| M:00023451:W | runtime_char.pos_y |  |
| M:00023458:W | runtime_char.facing |  |
| I:000234ec:0 | 0x1C | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000234ee:0 | 0x9 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000234f0:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000235cb:1 | data_fd2_battle_runtime_char_array_ptr[0xB] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000235d0:W | runtime_char.flags |  |
| M:00023646:W | runtime_char.pos_x |  |
| M:0002364c:W | runtime_char.pos_y |  |
| I:0002364f:1 | FACING_UP |  |
| M:0002364f:W | runtime_char.facing |  |
| I:0002365e:1 | data_fd2_battle_runtime_char_array_ptr + 0x32 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00023663:W | runtime_char.pos_x |  |
| M:00023666:W | runtime_char.pos_y |  |
| M:0002366a:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00023673:1 | data_fd2_battle_runtime_char_array_ptr + 0x33 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00023678:W | runtime_char.pos_x |  |
| M:0002367b:W | runtime_char.pos_y |  |
| M:0002367f:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00023688:1 | data_fd2_battle_runtime_char_array_ptr + 0x34 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:0002368d:W | runtime_char.pos_x |  |
| M:00023690:W | runtime_char.pos_y |  |
| M:00023694:W | runtime_char.flags |  |
| I:0002369d:1 | data_fd2_battle_runtime_char_array_ptr + 5 | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000236a2:W | runtime_char.flags |  |
| I:00023816:0 | 0xE | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023a4c:0 | 0x41 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023a6b:1 | 0x8 | 保留字面：第 16 章劇情指定的角色槽範圍 0x42～0x49 的個數（0x23A70 的 LEA EAX,[EBX+0x42] 換成角色槽），由出場資料順序決定，沒有可重用的名稱 |
| D:00023a70:1 | 0x42 | 保留字面：第 16 章劇情指定的角色槽範圍起點 0x42，由出場資料順序決定，沒有可重用的名稱 |
| M:00023ab2:R | runtime_char.hp_max |  |
| I:00023ab6:1 | - | → consts_ch16_rule：屬於第 16 章劇情規則數值的資料物件（hp_max 門檻 320）：比較的對象是 runtime_char.hp_max，但值是劇情條件，不是欄位列舉 |
| I:00023b91:0 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:00023bf4:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023d24:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:00023ede:W | runtime_char.pos_x |  |
| M:00023ee4:W | runtime_char.pos_y |  |
| I:00023ee7:1 | FACING_LEFT |  |
| M:00023ee7:W | runtime_char.facing |  |
| I:00023eec:1 | - | → object2_000521b3：迴圈上限是區域陣列的長度，不是角色槽的詞彙：0x23EDB／0x23EE0 以 [ESP+EAX]、[ESP+EAX+0x10] 索引第 1 景的 X／Y 座標陣列，兩者是 0x23E90／0x23EA0 從 0x521F6、0x52206 複製來的 16 byte 表（data_fd2_chapter_ch20_end_scene1_char_pos_*_table）；應寫成與該表長度相連的寫法 |
| D:00023ef5:1 | 0x34 | 保留字面：第 20 章第 2 景擺放的角色槽範圍起點 0x34（LEA EBX,[EAX+0x34]），由出場資料順序決定，沒有可重用的名稱 |
| M:00023f0e:W | runtime_char.pos_x |  |
| M:00023f14:W | runtime_char.pos_y |  |
| I:00023f17:1 | FACING_RIGHT |  |
| M:00023f17:W | runtime_char.facing |  |
| I:00023f1c:1 | - | → object2_000521b3：迴圈上限是區域陣列的長度，不是角色槽的詞彙：0x23F0A／0x23F10 以 [ESP+EAX+0x20]、[ESP+EAX+0x2C] 索引第 2 景的 X／Y 座標陣列，兩者是 0x23EA6-0x23EB9 從 0x52216、0x5221F 複製來的 9 byte 表（data_fd2_chapter_ch20_end_scene2_char_pos_*_table）；應寫成與該表長度相連的寫法 |
| I:00024147:0 | 0x19 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000241b1:1 | 0x10 | 保留字面：第 21 章掃描的角色槽 0～15 的上限（0x241BC 把索引傳給 fd2_find_inventory_slot_with_item）。16 是第 21 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:000241fd:1 | 0x10 | 保留字面：第 21 章第二次掃描的角色槽 0～15 的上限（0x241F8-0x24200）。16 是第 21 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:000244fd:0 | 0x48 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002479f:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024836:0 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:0002487f:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000248f9:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024976:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000249c2:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024a0e:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024b29:1 | 0x10 | 保留字面：fd2_any_char_has_item 掃描的角色槽 0～15 的上限（0x24B2F 把索引傳給 fd2_find_inventory_slot_with_item）。這個函式只有三個呼叫者，都在第 23、27 章（0x247BE fd2_chapter_23_end、0x25186 fd2_chapter_27_end、0x33B3F fd2_chapter_27_init），兩章出場資料檔頭 +1 的我方角色槽數都是 16（FDFIELD.DAT 的值）；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限（各章的值 4～20，第 28～30 章是 20），所以 16 不是戰場陣列的規則常數，不設全域常數 |
| M:00024c0a:R | runtime_char.char_id |  |
| I:00024ebe:1 | 0x10 | 保留字面：第 26 章掃描迴圈的起始角色槽，即我方之後的第一個角色槽：迴圈本體（0x24ECE-0x24EF0）只以 EDX×0x50 取戰場陣列元素、比對 +0x07 並寫 +0x00／+0x01，沒有索引 0x24EB7 複製的 16 byte 場景表，所以它是角色槽編號而不是表的長度（兩者同值是因為場景表每個我方角色槽一項）。16 是第 26 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00024ee0:R | runtime_char.form_id |  |
| I:00024ee4:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1F 渥德） |
| M:00024ee9:W | runtime_char.pos_x |  |
| M:00024eec:W | runtime_char.pos_y |  |
| M:000250a9:W | runtime_char.flags |  |
| M:000250ad:R | runtime_char.hp_max |  |
| M:000250b1:W | runtime_char.hp_current |  |
| M:000250b5:R | runtime_char.mp_max |  |
| M:000250b9:W | runtime_char.mp_current |  |
| M:00025116:W | runtime_char.flags |  |
| I:00025120:1 | 0x10 | 保留字面：第 27 章清除 +0x05 的角色槽 0～15 的上限：迴圈本體（0x25107-0x25116）只寫戰場陣列元素的 +0x05，沒有索引場景座標表。16 是第 27 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:00025407:1 | data_fd2_battle_runtime_char_array_ptr[1] | 常數索引 1 與元素大小折成的位移 |
| M:0002540a:R | runtime_char.pos_y |  |
| M:0002540f:R | runtime_char.pos_x |  |
| I:0002541d:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000254be:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000254ce:1 | data_fd2_battle_runtime_char_array_ptr[0x14] | 常數索引與元素大小折成的位移；索引 0x14 保留字面 |
| I:000254d4:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 0x7E 空魔神） |
| M:000254d4:W | runtime_char.form_id |  |
| I:000254d8:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 0x7E 空魔神） |
| M:000254d8:W | runtime_char.char_id |  |
| I:000257a1:0 | 0x13 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002604a:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| M:000261ae:R | runtime_char.team |  |
| M:0002633e:R | runtime_char.team |  |
| M:0002655f:R | runtime_char.team |  |
| I:000267ec:1 | TEAM_ENEMY |  |
| M:000267ec:R | runtime_char.team |  |
| M:00026a07:R | runtime_char.team |  |
| M:00026c31:R | runtime_char.team |  |
| M:00026e8c:R | runtime_char.team |  |
| I:00027053:1 | TEAM_ENEMY |  |
| I:0002713a:1 | TEAM_ENEMY |  |
| M:000272ed:R | runtime_char.team |  |
| I:000277bf:1 | - | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0xF） |
| I:000277d6:1 | - | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0x14） |
| I:000277ed:1 | - | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0xC） |
| I:000277fa:1 | - | → consts_special_attack_multiplier：屬於必殺技傷害倍率規則數值的資料物件（0x12） |
| M:0002781e:R | runtime_char.ap |  |
| M:00027849:R | runtime_char.pos_y |  |
| M:00027855:R | runtime_char.pos_x |  |
| M:000279dc:R | runtime_char.form_id |  |
| I:00027a04:1 | - | → consts_figani_resource：屬於 FIGANI.DAT 資源編號的資料物件（每個形態 3 筆資源中的第 2 筆）：不是 runtime_char 的欄位值 |
| M:00027a64:R | runtime_char.form_id |  |
| M:00027c14:R | runtime_char.hp_current |  |
| M:00027c26:R | runtime_char.dp |  |
| M:00027c69:W | runtime_char.hp_current |  |
| M:00027d4d:W | runtime_char.hp_current |  |
| M:0002803d:R | runtime_char.pos_y |  |
| M:00028042:R | runtime_char.pos_x |  |
| M:000280e0:R | runtime_char.form_id |  |
| I:000285c5:0 | STATUS_SLOT_COUNT - STATUS_POISON |  |
| I:000285c9:1 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| I:00028654:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| I:00028676:0 | offsetof(runtime_char, status_turns[STATUS_SILENCE]) |  |
| I:00028698:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| M:000287b5:R | runtime_char.form_id |  |
| M:00028819:R | runtime_char.pos_y |  |
| M:0002881e:R | runtime_char.pos_x |  |
| M:00028ad6:R | runtime_char.form_id |  |
| M:00028ade:R | runtime_char.form_id |  |
| M:00028b51:R | runtime_char.team |  |
| M:00028b72:R | runtime_char.job_id |  |
| M:00028b7b:R | runtime_char.race_id |  |
| M:00028b90:R | runtime_char.form_id |  |
| I:00028b94:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:00028b9c:R | runtime_char.pos_y |  |
| M:00028ba1:R | runtime_char.pos_x |  |
| M:00028bb9:R | runtime_char.pos_y |  |
| M:00028bbe:R | runtime_char.pos_x |  |
| M:00028bda:R | runtime_char.job_id |  |
| M:00028be3:R | runtime_char.race_id |  |
| M:00028bf1:R | runtime_char.form_id |  |
| I:00028bf5:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| I:00028c27:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1A） |
| I:00028c2e:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x36） |
| M:00028dfd:R | runtime_char.team |  |
| M:0002918a:R | runtime_char.team |  |
| M:000294ad:R | runtime_char.hp_current |  |
| M:00029536:R | runtime_char.team |  |
| M:0002975a:W | runtime_char.hp_current |  |
| M:00029a9d:R | runtime_char.team |  |
| M:00029b8d:R | runtime_char.team |  |
| M:00029fdf:R | runtime_char.ap |  |
| M:00029fe7:R | runtime_char.dp |  |
| M:00029fef:R | runtime_char.hp_current |  |
| M:00029ff7:R | runtime_char.hp_max |  |
| M:00029fff:R | runtime_char.hit |  |
| M:0002a007:R | runtime_char.evade |  |
| M:0002a00f:R | runtime_char.job_id |  |
| M:0002a018:R | runtime_char.level |  |
| M:0002a01f:R | runtime_char.level |  |
| M:0002a069:R | runtime_char.pos_y |  |
| M:0002a06e:R | runtime_char.pos_x |  |
| M:0002a0af:R | runtime_char.pos_y |  |
| M:0002a0b4:R | runtime_char.pos_x |  |
| M:0002a12f:W | runtime_char.status_turns[STATUS_POISON] |  |
| M:0002a209:R | runtime_char.team |  |
| M:0002a212:R | runtime_char.form_id |  |
| M:0002a227:R | runtime_char.job_id |  |
| M:0002a235:R | runtime_char.char_id |  |
| M:0002a2a7:R | runtime_char.team |  |
| I:0002a2c5:1 | 0x11 | 保留字面：第 25 章劇情指定的角色槽 0x11（0x2A2BC 先比對章節 0x18，再把第 2 個參數與它比較），由出場資料順序決定，沒有可重用的名稱 |
| M:0002a377:R | runtime_char.form_id |  |
| M:0002a8a7:R | runtime_char.pos_y |  |
| M:0002a8ac:R | runtime_char.pos_x |  |
| M:0002a903:R | runtime_char.team |  |
| M:0002a9d6:R | runtime_char.form_id |  |
| M:0002aa87:R | runtime_char.form_id |  |
| M:0002aab9:R | runtime_char.team |  |
| M:0002af09:W | runtime_char.hp_current |  |
| M:0002b107:R | runtime_char.hp_current |  |
| M:0002b128:R | runtime_char.hp_current |  |
| M:0002b13a:W | runtime_char.hp_current |  |
| M:0002b623:R | runtime_char.pos_y |  |
| M:0002b628:R | runtime_char.pos_x |  |
| M:0002b953:R | runtime_char.team |  |
| M:0002ba6c:R | runtime_char.team |  |
| I:0002c25e:1 | TEAM_ENEMY |  |
| M:0002c25e:W | runtime_char.team |  |
| M:0002c26c:W | runtime_char.form_id |  |
| I:0002c27f:1 | TEAM_PLAYER |  |
| M:0002c27f:W | runtime_char.team |  |
| I:0002c28b:1 | TEAM_ENEMY |  |
| M:0002c28b:W | runtime_char.team |  |
| M:0002c299:W | runtime_char.form_id |  |
| I:0002c332:1 | TEAM_PLAYER |  |
| M:0002c332:W | runtime_char.team |  |
| M:0002c621:R | runtime_char.form_id |  |
| M:0002c879:R | runtime_char.char_id |  |
| M:0002c8cf:R | runtime_char.job_id |  |
| I:0002c8d3:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:0002c8ef:R | runtime_char.char_id |  |
| I:0002c8f2:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（章節文字中角色結局段落的起始頁 0xC） |
| M:0002ca57:R | runtime_char.job_id |  |
| M:0002cbd2:R | runtime_char.form_id |  |
| M:0002eb10:R | runtime_char.char_id |  |
| M:0002ec5c:R | runtime_char.ap |  |
| M:0002ec64:R | runtime_char.dp |  |
| M:0002ec6c:R | runtime_char.hit |  |
| M:0002ec74:R | runtime_char.evade |  |
| M:0002ed0b:R | runtime_char.char_id |  |
| M:0002eff4:R | runtime_char.base_ap |  |
| M:0002f005:R | runtime_char.base_dp |  |
| M:0002f012:R | runtime_char.base_dx |  |
| D:0002f03b:1 | offsetof(runtime_char, inventory) |  |
| M:0002f385:R | runtime_char.form_id |  |
| I:0002f678:1 | offsetof(runtime_char, inventory) |  |
| M:0002f67b:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0002f680:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0002f6a2:R | runtime_char.form_id |  |
| I:0002f90a:1 | offsetof(runtime_char, inventory) |  |
| M:0002f90d:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:0002f912:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0002f932:R | runtime_char.char_id |  |
| M:0002fb12:R | runtime_char.char_id |  |
| I:000300c8:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| I:000302f9:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE |  |
| M:00030396:R | runtime_char.form_id |  |
| M:00030ab1:R | runtime_char.char_id |  |
| M:00030ada:R | runtime_char.race_id |  |
| I:00030ade:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（種族名稱頁基底 0x8C） |
| M:00030b07:R | runtime_char.job_id |  |
| I:00030b0b:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:00030ba6:R | runtime_char.job_id |  |
| M:00030baf:R | runtime_char.level |  |
| M:00030ed3:R | runtime_char.char_id |  |
| M:00030edd:R | runtime_char.job_id |  |
| M:00030ee9:R | runtime_char.level |  |
| M:00030f9c:W | runtime_char.flags |  |
| M:00030fa0:R | runtime_char.hp_max |  |
| M:00030fa4:W | runtime_char.hp_current |  |
| M:00031089:R | runtime_char.char_id |  |
| M:000310b5:R | runtime_char.job_id |  |
| I:000310b9:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:000314af:R | runtime_char.form_id |  |
| M:00031521:R | runtime_char.form_id |  |
| M:00031573:W | runtime_char.job_id |  |
| M:0003157a:W | runtime_char.form_id |  |
| M:000315c7:R | runtime_char.form_id |  |
| M:00031625:R | runtime_char.form_id |  |
| M:00031639:R | runtime_char.form_id |  |
| M:00031646:R | runtime_char.job_id |  |
| I:0003164a:1 | - | → consts_fdtxt_page：屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| D:00031695:1 | offsetof(runtime_char, base_ap) |  |
| D:000316ab:1 | offsetof(runtime_char, base_dp) |  |
| D:000316c1:1 | offsetof(runtime_char, base_dx) |  |
| D:000316d7:1 | offsetof(runtime_char, hp_max) |  |
| D:000316ed:1 | offsetof(runtime_char, mp_max) |  |
| M:000316fb:R | runtime_char.form_id |  |
| M:0003175e:R | runtime_char.move_range |  |
| M:0003175e:W | runtime_char.move_range |  |
| M:00031772:W | runtime_char.level |  |
| M:00031776:W | runtime_char.exp |  |
| M:0003177a:R | runtime_char.hp_max |  |
| M:0003177e:W | runtime_char.hp_current |  |
| M:00031782:R | runtime_char.mp_max |  |
| M:00031786:W | runtime_char.mp_current |  |
| M:000317de:R | runtime_char.form_id |  |
| M:000317e2:R | runtime_char.level |  |
| I:000317e6:1 | - | → consts_promotion：屬於轉職規則數值的資料物件（可轉職的最低等級 20） |
| I:000317eb:1 | - | → consts_promotion：屬於轉職資料（基本形態編號上限 0x12，等於 data_fd2_ui_per_basic_portrait_class_change_key_item_id_table 的長度）的資料物件 |
| I:000317f0:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（7 蘭斯洛特） |
| I:00031802:1 | - | → consts_promotion：屬於轉職資料（基本形態到預設轉職形態的編號位移 0x20）的資料物件 |
| I:00031825:1 | - | → consts_promotion：屬於轉職資料（基本形態到持道具轉職形態的編號位移 0x32）的資料物件：角色編號空間的算術，不是 runtime_char 的版面 |
| I:00031829:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
| M:00031c1d:R | runtime_char.form_id |  |
| M:00031def:R | runtime_char.char_id |  |
| I:0003214b:0 | RUNTIME_CHAR_SIZE |  |
| I:00032192:0 | RUNTIME_CHAR_SIZE |  |
| M:00032204:R | runtime_char.char_id |  |
| I:0003223a:0 | RUNTIME_CHAR_SIZE |  |
| I:00032253:1 | RUNTIME_CHAR_SIZE | 名冊第 1 筆的位移（1 筆 × 紀錄大小） |
| I:00032277:0 | RUNTIME_CHAR_SIZE |  |
| M:000322f5:R | runtime_char.form_id |  |
| I:0003234f:0 | 0x2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00032398:0 | 0x2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00032690:0 | 0x2 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00032915:0 | 0x9 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003295f:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| I:00032993:1 | CHARFLAG_DEAD | 整個 flags byte 寫成只有死亡位元 |
| M:00032993:W | runtime_char.flags |  |
| M:00032a36:R | runtime_char.pos_x |  |
| M:00032a39:R | runtime_char.pos_y |  |
| I:00032b29:1 | CHARFLAG_DEAD |  |
| M:00032b29:R | runtime_char.flags |  |
| I:00032b65:1 | CHARFLAG_DEAD |  |
| M:00032b65:R | runtime_char.flags |  |
| I:00032c53:1 | CHARFLAG_DEAD |  |
| M:00032c53:R | runtime_char.flags |  |
| I:00032c8f:1 | CHARFLAG_DEAD |  |
| M:00032c8f:R | runtime_char.flags |  |
| I:00033140:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| I:000332a1:1 | FACING_UP |  |
| M:000332a1:W | runtime_char.facing |  |
| I:000332a7:1 | 0xB | 保留字面：第 9 章開場設成朝上的角色槽 0～0xA 的上限（0x332A1 寫 +0x03）。11 是第 9 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:0003331a:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| I:0003334b:1 | data_fd2_battle_runtime_char_array_ptr + 0x32 | 常數索引與元素大小折成的位移；索引保留字面 |
| I:00033350:1 | 100 | 保留字面：第 10 章劇情把麻痺回合數設成 100，是劇情指定值，沒有可重用的名稱 |
| M:00033350:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00033359:1 | data_fd2_battle_runtime_char_array_ptr + 0x33 | 常數索引與元素大小折成的位移；索引保留字面 |
| I:0003335e:1 | 100 | 保留字面：同 I:00033350:1 |
| M:0003335e:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000334c5:R | runtime_char.char_id |  |
| I:00033594:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| I:000336be:1 | 0x10 | 保留字面：第 23 章標成死亡的角色槽 0～15 的上限（0x336B5 把索引傳給 fd2_mark_char_as_dead）。16 是第 23 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:000336f2:1 | 0x10 | 保留字面：第 23 章恢復 +0x05／+0x03 的角色槽 0～15 的上限（0x336F7-0x33714）。16 是第 23 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00033709:R | runtime_char.hp_current |  |
| M:00033710:W | runtime_char.flags |  |
| I:00033714:1 | FACING_UP |  |
| M:00033714:W | runtime_char.facing |  |
| I:00033880:1 | FACING_UP |  |
| M:00033880:W | runtime_char.facing |  |
| I:0003388c:1 | FACING_UP |  |
| M:0003388c:W | runtime_char.facing |  |
| I:00033a9f:0 | 0x0 | 保留字面：戰場陣列的第 0 個角色槽（0x10A6D-0x10A7B 從名冊第 0 筆複製而來；推論：就是主角），是陣列索引 0，沒有可重用的名稱 |
| I:00033cbb:1 | 0x14 | 保留字面：第 28 章標成死亡的角色槽 0～0x13 的上限（0x33CB2 把索引傳給 fd2_mark_char_as_dead）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:00033cef:1 | 0x14 | 保留字面：第 28 章恢復的角色槽 0～0x13 的上限（0x33CEA-0x33CF2）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00033d06:R | runtime_char.hp_current |  |
| M:00033d0d:W | runtime_char.flags |  |
| I:00033ea2:0 | 0x15 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x15（fd2_cinematic_warp_char_to_tile 的第 1 個參數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033eb0:0 | 0x16 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x16，由出場資料順序決定，沒有可重用的名稱 |
| I:00033ebe:0 | 0x17 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x17，由出場資料順序決定，沒有可重用的名稱 |
| I:00033ecc:0 | 0x18 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x18，由出場資料順序決定，沒有可重用的名稱 |
| I:00033f43:0 | 0x18 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x18，由出場資料順序決定，沒有可重用的名稱 |
| I:00033f51:0 | 0x19 | 保留字面：第 30 章劇情指定要傳送的角色槽 0x19，由出場資料順序決定，沒有可重用的名稱 |
| I:00033f5f:0 | 0x1A | 保留字面：第 30 章劇情指定要傳送的角色槽 0x1A，由出場資料順序決定，沒有可重用的名稱 |
| M:000341c8:R | runtime_char.ai_class |  |
| I:000341cb:1 | ~AI_CLASS_MASK |  |
| M:000341d0:W | runtime_char.ai_class |  |
| I:000343f1:1 | data_fd2_battle_runtime_char_array_ptr[0xD] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:000343f6:1 | TEAM_NPC |  |
| M:000343f6:W | runtime_char.team |  |
| I:00034499:1 | 0x5 | 保留字面：第 2 章事件改寫的角色槽範圍 5～0xA 的起點，即我方之後的第一個角色槽。5 是第 2 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:000344b0:W | runtime_char.ai_param1 |  |
| M:000344b5:W | runtime_char.ai_param2 |  |
| I:000344bb:1 | 0xB | 保留字面：第 2 章事件改寫的角色槽範圍 5～0xA 的終點（不含），與 0x22F52 同一個範圍；由出場資料順序決定，沒有可重用的名稱 |
| I:000344cc:0 | 0x6 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:0003455b:R | runtime_char.flags |  |
| I:0003455f:1 | CHARFLAG_DEAD |  |
| I:000345ab:0 | AI_CLASS_ESCAPE_AT_TILE |  |
| I:000345ad:0 | 0x1B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000345af:0 | 0x18 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000345f4:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:000345f6:0 | 0x28 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000345f8:0 | 0x25 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034602:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034604:0 | 0x18 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034606:0 | 0xD | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034675:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034677:0 | 0xC | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034679:0 | 0x7 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034683:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034685:0 | 0x23 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034687:0 | 0x21 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000346d2:0 | AI_CLASS_ESCAPE_AT_TILE |  |
| I:00034728:0 | AI_CLASS_ESCAPE_AT_TILE |  |
| I:0003472a:0 | 0x24 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003472c:0 | 0x7 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034823:0 | 0x8 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003484e:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034850:0 | 0x1C | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034852:0 | 0x8 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000348ed:0 | 0x21 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:000349b8:R | runtime_char.team |  |
| I:000349c1:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:000349c3:0 | 0x1B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000349c5:0 | 0x9 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| D:00034a1d:1 | 0xA | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034a2f:1 | AI_FLAG_HEAL_ITEM_PRIORITY |  |
| M:00034a2f:R | runtime_char.ai_class |  |
| M:00034a2f:W | runtime_char.ai_class |  |
| I:00034a85:1 | 0xC | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034a9c:1 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| M:00034a9c:W | runtime_char.ai_class |  |
| I:00034acd:1 | data_fd2_battle_runtime_char_array_ptr[0xB] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00034ad2:W | runtime_char.flags |  |
| I:00034ad6:1 | TEAM_NPC |  |
| M:00034ad6:W | runtime_char.team |  |
| I:00034ada:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 6 萊汀） |
| M:00034ada:W | runtime_char.form_id |  |
| I:00034ade:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 6 萊汀） |
| M:00034ade:W | runtime_char.char_id |  |
| I:00034ae2:1 | DROP_NONE |  |
| M:00034ae2:W | runtime_char.drop.kind |  |
| I:00034ae6:1 | AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| M:00034ae6:W | runtime_char.ai_class |  |
| M:00034aea:W | runtime_char.hp_current |  |
| I:00034c54:1 | data_fd2_battle_runtime_char_array_ptr[0xC] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:00034c59:1 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| M:00034c59:W | runtime_char.ai_class |  |
| I:00034c62:1 | data_fd2_battle_runtime_char_array_ptr[0xD] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:00034c67:1 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| M:00034c67:W | runtime_char.ai_class |  |
| I:00034cc2:1 | data_fd2_battle_runtime_char_array_ptr[0xE] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:00034cc7:1 | AI_FLAG_HEAL_ITEM_PRIORITY \| AI_CLASS_ATTACK_CHASE_CHAR |  |
| M:00034cc7:W | runtime_char.ai_class |  |
| I:00034e53:0 | 0x47 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034e55:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034ec2:1 | 0x40 | 保留字面：第 15 章事件改寫的角色槽範圍 0x40～0x49 的起點，由出場資料順序決定，沒有可重用的名稱 |
| I:00034ed9:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 ai_param1 的目標角色 0 索爾） |
| M:00034ed9:W | runtime_char.ai_param1 |  |
| I:00034edf:1 | 0x49 | 保留字面：第 15 章事件改寫的角色槽範圍 0x40～0x49 的終點（含，0x34EE2 JLE），由出場資料順序決定，沒有可重用的名稱 |
| I:00034ee4:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:00034ee6:0 | 0x49 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034ee8:0 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034ef2:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034ef4:0 | 0x31 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034ef6:0 | 0x23 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034f33:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00034f35:0 | 0x22 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00034f37:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003509b:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:0003509d:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000350ae:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:000350b0:0 | 0x3B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000350b2:0 | 0x1D | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000350c3:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:000350c5:0 | 0x1F | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000351d0:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:000351d2:0 | 0x2A | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000351d4:0 | 0x23 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000351de:0 | AI_CLASS_ATTACK_CHASE_CHAR |  |
| I:000351e0:0 | 0x4A | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000351e2:0 | 0x43 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035352:0 | 0x12 | 保留字面：第 23 章事件清 HP 的起始角色槽 0x12（fd2_kill_runtime_chars_from_index_to_end 的參數，0x35BC5），由出場資料順序決定，沒有可重用的名稱 |
| I:00035433:0 | 0x11 | 保留字面：第 25 章劇情指定的角色槽 0x11（fd2_play_full_combat_cinematic 的攻擊方），由出場資料順序決定，沒有可重用的名稱 |
| I:00035442:0 | 0x11 | 保留字面：第 25 章劇情指定的角色槽 0x11（傳給 fd2_check_char_is_dead），與 0x35433 同一個單位 |
| M:00035531:R | runtime_char.form_id |  |
| I:0003565f:1 | TEAM_ENEMY |  |
| M:0003565f:R | runtime_char.team |  |
| I:00035666:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00035668:0 | 0x2C | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003566a:0 | 0x27 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035693:1 | TEAM_ENEMY |  |
| M:00035693:R | runtime_char.team |  |
| I:0003569a:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:0003569c:0 | 0x18 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003569e:0 | 0x17 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000356a8:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:000356aa:0 | 0x38 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000356ac:0 | 0x35 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:000356e6:R | runtime_char.form_id |  |
| I:00035988:0 | 0x10 | 保留字面：第 27 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（fd2_kill_runtime_chars_from_index_to_end 的參數，0x35BC5 起清到 [0x53BEB] 為止）。16 是第 27 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:00035ad5:1 | TEAM_ENEMY |  |
| M:00035ad5:R | runtime_char.team |  |
| I:00035b0f:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00035b11:0 | 0x2D | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035b13:0 | 0x29 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035ba7:0 | 0x14 | 保留字面：第 28 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（fd2_kill_runtime_chars_from_index_to_end 的參數）。20 是第 28 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| M:00035bdb:W | runtime_char.hp_current |  |
| I:00035c98:1 | TEAM_ENEMY |  |
| M:00035c98:R | runtime_char.team |  |
| M:00035cb2:R | runtime_char.char_id |  |
| I:00035cb6:1 | - | → consts_char_id：屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
| M:00035cbb:R | runtime_char.form_id |  |
| I:00035d7d:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035ddb:1 | 0x3 | 保留字面：第 29 章劇情的候選角色槽個數（0x35DD6-0x35DE3 把角色總數的低 byte 減 3 存進格事件旗標第 0x15 項，當最後三個角色槽的第一個），是該章劇情的數，不是角色槽編號，也沒有可重用的名稱 |
| I:00035f64:0 | AI_CLASS_SCORED_ACTION |  |
| I:00035f66:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035f68:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00036024:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00036078:0 | AI_CLASS_SCORED_ACTION |  |
| I:0003607a:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003607c:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000360b9:0 | 0x14 | 保留字面：第 30 章事件清 HP 的起始角色槽，即我方之後的第一個角色槽（0x360BB 跳到 0x35354 呼叫 fd2_kill_runtime_chars_from_index_to_end）。20 是第 30 章出場資料檔頭 +1 的我方角色槽數（FDFIELD.DAT 的值；我方角色槽數不是固定常數：0x1098B 把該章出場資料檔頭 +1 載入 0x53BE7，0x10AD9 以它當我方填入迴圈的上限），是該章劇情寫死的數，不設全域常數 |
| I:000360ca:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
