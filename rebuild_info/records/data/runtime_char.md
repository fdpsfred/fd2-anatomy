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
| +0x48 | 2 | `ap` | uint16 | 含裝備與增益的攻擊力：base_ap + 裝備道具 +2 的 word，AP 增益中再 ×1.15（0x1B7C6、0x1B7EF-0x1B7FE、0x1B821） |
| +0x4A | 2 | `dp` | uint16 | 含裝備與增益的防禦力（0x1B7CE、0x1B80A-0x1B819、0x1B829） |
| +0x4C | 2 | `hit` | uint16 | 命中：base_dx（速度增益中 +15）+ 裝備道具 +4 的 word（HT）（0x1B78E-0x1B7A2、0x1B7D6、0x1B830） |
| +0x4E | 2 | `evade` | uint16 | 迴避：同一個基值 + 裝備道具 +8 的 word（EV）（0x1B7DD、0x1B834-0x1B838 → 0x114FB） |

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
| `facing` | `FACING_DOWN` 0、`FACING_LEFT` 1、`FACING_UP` 2、`FACING_RIGHT` 3 | 0x12EDF、0x13040、0x131BA、0x13349 |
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
| 0 | `AI_CLASS_ATTACK_SEEK_ADVANCE` | fd2_attack_action_dispatch 沒有行動就 fd2_ai_seek_optimal_position，再沒有就 fd2_ai_advance_to_nearest_team_target（0x13AEF-0x13B21） |
| 1 | `AI_CLASS_ATTACK_SEEK` | 攻擊，沒有行動就 fd2_ai_seek_optimal_position，再沒有就休息（0x13B26-0x13B44） |
| 2 | `AI_CLASS_ATTACK_ONLY` | 攻擊，沒有行動就呼叫 fd2_ai_score_physical_attack 後休息（0x13B46-0x13B64） |
| 3 | `AI_CLASS_ATTACK_CHASE_CHAR` | 攻擊，沒有行動就走向編號 = ai_param1 的角色；找不到時改走類別 0 的移動段（0x13B66-0x13BD7） |
| 4 | `AI_CLASS_MOVE_TO_TILE` | 不攻擊，走向（ai_param1, ai_param2）（0x13BDC-0x13C14） |
| 5 | `AI_CLASS_ATTACK_LOOT_TILE` | 攻擊，沒有行動就走向 ai_tile_event 的格；到達時取得寶物、把 +0x34 改成 7（0x13C19-0x13D24） |
| 6 | `AI_CLASS_END_TURN` | 不在比較鏈中，直接到收尾（0x13E05 JNZ 0x13E5A）：不行動但照常結束回合；12～15 相同 |
| 7 | `AI_CLASS_ESCAPE_AT_TILE` | 走向（ai_param1, ai_param2），到達時 fd2_mark_char_as_dead 移出戰場（0x13D29-0x13D92） |
| 8 | `AI_CLASS_SKIP_TURN` | 直接跳到 0x1317D 返回，連收尾（格事件、已行動標記、重繪）都不做（0x13D97-0x13D9A） |
| 9 | `AI_CLASS_FOLLOW_CHAR` | 不先攻擊，走向編號 = ai_param1 的角色；找不到時改走類別 0（0x13DA0-0x13DE0） |
| 10 | `AI_CLASS_ATTACK_MOVE_TO_TILE` | 攻擊，沒有行動就走類別 4 的移動（0x13DE5-0x13DFD） |
| 11 | `AI_CLASS_SCORED_ACTION` | 評估法術（分數 ≥ 6 才施放）與物理攻擊（分數 ≥ 6 才執行），都不成立就 fd2_ai_seek_optimal_position，再沒有就休息（0x13E02-0x13E52） |

位元 0x40（`AI_FLAG_PREFER_PHYSICAL`）：行動角色本身的旗標，同分時改採物理攻擊（0x14F4C-0x14F4F、0x14FE5、0x15000）。位元 0x80（`AI_FLAG_HEAL_ITEM_PRIORITY`）：被評估為道具回復對象的角色帶這個位元時，該目標的分數 ×3（0x158D1-0x158DC）；章節事件以 AND 0x80 保留它、清掉類別（0x34A2F）。0x15C53 回復法術測試的位元 0x01 在類別欄位之內（0x13AD7 的遮罩 0x0F、0x341CB 的 0xF0 都把它當類別的一部分），所以它是「類別值為奇數」，不是獨立旗標；src/ 保留字面 0x01，註解寫明是類別值的位元 0，不另訂旗標常數。

### 欄位爭議的裁決

- **+0x3C**：Ghidra 叫 `bMovement_order`，src/ 叫 `exp_carry`。全部 9 筆引用（0x10FD7、0x10FDD、0x1140A、0x1E309、0x1E517、0x20F25、0x20F57、0x31776、0x180BF）都是經驗值：升級流程讀出加上待入帳經驗值、寫回餘數，轉職時清 0，狀態面板當 EX 顯示，非我方寫 0xFF；沒有任何一筆是移動順序。定名 `exp`（uint8）。Ghidra 的名稱是**重大翻案**。0x20F25／0x20F57 的保存還原是因為欄位選擇器對 +0x3B 做 16 bit 加法（0x210D8）會進位到 +0x3C。
- **+0x4E**：全部引用（0x114FB 寫、0x1819C、0x1ED30、0x2A007、0x22A4C、0x2EC74）是迴避：值 = base_dx + 道具 +8（EV），在命中判定中讀防守方的這一欄；+0x4C 是同一個基值 + 道具 +4（HT），讀攻擊方的這一欄（0x1ED28、0x29FFF）。定名 `hit`（+0x4C）與 `evade`（+0x4E）。
- **+0x1F**：src/ 叫 `archetype_flag`、知識庫寫「boss/NPC 種類」。兩個初始化寫入的都是 race_id（0x10E7E、0x10DD8），顯示時加 0x8C 取種族名稱頁（0x181FF），比較的值 4、5、0xA 是種族龍人、魔族、龍。定名 `race_id`，屬**重大翻案**。
- **+0x3D**：知識庫叫 AI 目標角色編號。唯一的讀取（0x13AEB）只在類別 5 使用，當格事件編號索引兩張格事件表；定名 `ai_tile_event`，屬**重大翻案**。
- **+0x34 位元 0**：知識庫寫成「heal-boost 旗標」，依上一節是類別值的位元 0，屬**重大翻案**（第 370 則後續事項）。
- **+0x22～+0x27**：原本拆成 `status_flags_block`[1..4]、`status_paralysis_flag`、`combat_aux_block`[0]，依 0x1A97A-0x1A9A8 的索引迴圈與 0x10F6B 的 6 byte 清除合成一個 6 項陣列；+0x21 是等級，不屬狀態。
- **+0x26**：是麻痺（不是睡眠）：麻庳術 0x1B 寫入（0x22E4B）、袪麻術 0x15 清除（0x22BD0），歸 0 的訊息是「痲痺消退」（文字頁 0x1E5 = 0x1E1+4），帶這個狀態的角色 sprite 左右抖動、畫格固定（0x128E7、0x12914），不能行動（0x1D910）。
- **+0x07／+0x08**：見版面表；+0x07 改名 `form_id`，解決第 339 則後續事項。

## 型別、長度、邊界與依據

- 結構長度 0x50：陣列索引一律 idx×5×16（0x1BB9B-0x1BBA2），整筆複製長度 0x50（0x11572、0x10A77、0x3214B），清空長度 0x50（0x10B06）。`ASSERT_SIZE(runtime_char, RUNTIME_CHAR_SIZE)`。
- 戰場陣列 0x60 筆（malloc 0x1E00，0x102B6、0x109CE），標題畫面另配 2 筆（0xA0，0x1FA73）；名冊 0x20 筆（0xA00，0x1010F、0x2604A、0x302F9、0x300C8、0x19FFD）。
- `inventory_slot` 長度 2、`inventory` 8 格：迴圈上限 8（0x1B7A7），格位址 = 元素 + 格號×2 + 0xA（0x1B7AC-0x1B7B1）；移除時以 memmove 把下一格（+0xC 起）往前搬（0x1B91C、0x1B920）。
- `drop_record` 長度 3（pack(1)，`param` 在奇數位移 +0x32，以 word 存取 0x10FB2、0x13CEC）：陣亡時 memmove 3 byte（0x1B69E、0x1B709）。
- `status_turns` 6 項：0x1A97F 的上限 6、0x10F6B 的 6 byte memset；召喚術一次清 +0x25 起 3 byte（0x285C5-0x285CD，即毒、麻痺、封咒）；狀態面板以 3 項迴圈讀 +0x25+i（0x18276-0x1827F），3 = `STATUS_SLOT_COUNT - STATUS_POISON`。
- `reserved_28` 9 byte：+0x28～+0x30 沒有被任何候選紀錄引用。
- 號性：`base_ap`、`base_dp`、`base_dx` 的每個讀取都是 MOVSX（0x11480、0x1B776、0x2EFF4 等），宣告 int16；HP、MP、ap、dp、hit、evade 多數讀取是 MOVZX（例如 0x13FF6、0x1ED08、0x1ED28、0x1ED30），宣告 uint16，兩個狀態面板與必殺技的 MOVSX 讀取（0x17FEB-0x1819C、0x18C98-0x18CAC、0x2781E、0x27C14、0x27C26、0x2B107）在使用處轉成 int16；byte 欄位全部以 MOVZX 讀取或與無號值比較，宣告 uint8。
- `#pragma pack(1)` 下 `base_ap`（+0x37）、`base_dp`（+0x39）、`base_dx`（+0x3E）、`drop.param`（+0x32）是奇數或未對齊位移的 word，照宣告順序擺放、以 word 存取。
- 所有型別放在 `common.h`（我方、敵方、戰場、選單、存檔、劇情多個子系統共用），Ghidra category `/fd2/common`。

## 後續事項

- 223：成立。fd2_chapter_event_handler_1a__ch7_char_cond 在 0x349C1 推入的 0 是寫進 +0x34 低 4 bit（0x341CB-0x341D0）的 AI 行為類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`，dispatcher 在 0x13AEF 把類別 0 分派到 0x13AF3 的攻擊／找位置／前進行為，不是解除旗標；本設計已讓該值寫成 `AI_CLASS_ATTACK_SEEK_ADVANCE`，src/field/chevt1.c 的註解交給第 36 張逐函式改寫時改成「AI 行為類別設為 0」。
- 224：成立。fd2_chapter_event_handler_30__ch21_ai_ctrl 在 0x351D0、0x351DE 推入的 3 是類別 `AI_CLASS_ATTACK_CHASE_CHAR`（dispatcher 0x13B66 的 CMP EAX,0x3），不是旗標；0x351E4 的 JMP 目標是 0x34F39（fd2_chapter_event_handler_12__ch15_dialog_with_state 裡的 CALL fd2_set_combat_aux_block_byte_d_low4_for_char_range），不是函式入口 0x34F02。兩處註解交給第 36 張改寫 src/field/chevt2.c 時修正。
- 225：成立。fd2_chapter_event_handler_3c__ch26_ai_ctrl 在 0x3569A、0x356A8 推入的 0 是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`（0x13AEF），不是解除旗標；註解交給第 36 張。
- 267：+0x26 是麻痺：麻庳術 0x1B 經 0x22E4B 推入 0x26 附加、袪麻術 0x15 經 0x22BD0 推入 0x26 清除，歸 0 時顯示文字頁 0x1E5（0x1A9E6 的 0x1E1+4，「痲痺消退」）。本設計定名 `status_turns[STATUS_PARALYSIS]`，types.h 的舊名與 spelleff.c 註解的 bStatus_sleep_flag 都不再使用；fd2_cast_status_cure_spell 的註解交給第 36 張改成新名稱。
- 280：成立。fd2_chapter_event_handler_0a__ch14_first_time 在 0x34E52 推入的 EAX 經 0x34E4E-0x34E50 確定為 0，是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`（PUSH EAX 沒有立即數 key，屬寫法層級）；註解交給第 36 張。
- 283：成立。fd2_chapter_event_handler_12（0x34F33 推 0）、2b（0x3509B 推 3）、2c（0x350AE 推 3）、2d（0x350C3 推 3）、54（0x360CA 推 0）推入的都是 AI 行為類別值，dispatcher 以 0x13AD4-0x13AD7 取低 4 bit、0x13AEF／0x13B66 分派，0 與 3 都是列舉值；本設計寫成 `AI_CLASS_ATTACK_SEEK_ADVANCE`／`AI_CLASS_ATTACK_CHASE_CHAR`，src/field/chevt1.c、chevt2.c 的「per-event AI/dialog control flag」「disarm」註解交給第 36 張。
- 284：成立。fd2_chapter_event_handler_0d__ch15_dialog_with_state 在 0x34ED9 寫進 +0x35 的 0 是角色編號 0（索爾）：同一函式隨即在 0x34EE4 把角色槽 0x40～0x49 設成類別 3，dispatcher 在 0x13B7D 把 +0x35 傳給 fd2_find_char_by_id_or_template。+0x35 定名 `ai_param1`；值 0 屬角色編號列舉（`CHAR_` 常數，見本紀錄「紀錄對應」I:00034ed9:1 的說明）。0x34EF2 推入的 0 是類別 `AI_CLASS_ATTACK_SEEK_ADVANCE`。註解交給第 36 張。
- 314：成立。+0x35／+0x36 定名 `ai_param1`／`ai_param2`，header 註解寫出兩種用途（類別 3／9 的目標角色編號：0x13B7D、0x13DA5；類別 4／7／10 的目的格：0x13BF6-0x13BFA、0x13D43-0x13D47）。resource_info/fdfield.md 出場紀錄 +0x12／+0x13 的說法（「class 1/9/11 的目標」「class 7 的目的格」）與 asm 不符：類別 1、11 不讀 +0x35，類別 3 讀；類別 4、10 也讀目的格。交給知識庫翻新（第 39 張，resource_info 的出場紀錄格式）依本紀錄核對。
- 339：+0x07 與 +0x08 在出場時寫同值（0x10EFC／0x10EFF），轉職只改 +0x07（0x3157A）；+0x07 減 0x44 當 `enemy_data` 索引（0x1EFDB-0x1EFE8，攻擊方是我方、防守方 +0x07 ≥ 0x44 時），也用來選肖像、判斷等級上限。兩個欄位都屬角色編號空間，+0x07 是目前形態、+0x08 是不變的身分；本設計把 +0x07 定名 `form_id`、保留 +0x08 `char_id`。fd2_get_enemy_data_entry 紀錄稱參數為「角色 ID − 0x44」與此一致。
- 370：TEST byte ptr [EBX+0x34],0x1（0x15C53）測的是被回復目標 +0x34 的位元 0。這個位元落在 AI 行為類別的低 4 bit 之內（0x13AD7 以 0x0F 取類別、0x341CB 以 0xF0 保留高 4 bit 再 OR 新類別），所以它等於「目標的 AI 類別值是奇數」（1、3、5、7、9、11），沒有獨立旗標可言；是否為原作者有意的設計無法從 asm 判定（推論：可能是把旗標位元與類別重疊的疏失）。src/ 保留字面 0x01，src/battle/btl_aisc.c 的「heal-boost doubles」註解交給第 36 張改成「target AI class value has bit 0 set」。

## 套用

FD2.EXE 只能不變，或只有名稱與未初始化全域換位的差異（eqcheck 關卡）。本設計只改型別、欄位名稱與常數的寫法，每一處 src/ 的存取位址、寬度與號性都維持原樣；任何一處改寫後 codegen 不同，套用者恢復原狀並回報受阻、附 asm 差異，不自行改設計。

### 1. src/include/common.h

把 `/* ==== runtime_char ... */` 註解區塊起到 `#pragma pack()` 之後的常數（`RUNTIME_CHAR_SIZE` 到 `PORTRAIT_ID_MAX` 那幾組 `#define`，含其上方註解）整段換成下面的內容（`JOB_COUNT`、`JOB_ID_MAX`、`CHAPTER_COUNT` 與 BIOS 巨集不屬本物件，原樣保留在原處）。`PORTRAIT_ID_MAX` 刪除：src/ 沒有使用者，值 0x41 也沒有 asm 依據。

```c
/* ========================================================================
 * runtime_char  (80 bytes = 0x50)
 *
 * Per-unit battle state. The battle array (0x60 records) is pointed to by
 * data_fd2_battle_runtime_char_array_ptr (0x53A45); the party roster buffer
 * (0x20 records, pointed to by 0x53BF7) and the dialog speaker pointer
 * (0x53C1B) use the same layout.
 * ======================================================================== */

enum runtime_char_const {
    RUNTIME_CHAR_SIZE        = 0x50,  /* bytes per record */
    INVENTORY_SLOT_COUNT     = 8,     /* inventory slots per unit */
    SPELLS_KNOWN_BITMAP_SIZE = 5,     /* 40 spells x 1 bit */
    BATTLE_CHAR_CAPACITY     = 0x60,  /* records in the battle array */
    ROSTER_CHAR_CAPACITY     = 0x20   /* records in the party roster buffer */
};

/* runtime_char.facing */
enum facing {
    FACING_DOWN  = 0,
    FACING_LEFT  = 1,
    FACING_UP    = 2,
    FACING_RIGHT = 3
};

/* runtime_char.flags bits */
enum char_flag {
    CHARFLAG_DEAD       = 0x01,
    CHARFLAG_CANNOT_ACT = 0x04,  /* tested before acting; no code sets it */
    CHARFLAG_ACTED      = 0x80   /* acted this turn */
};

/* runtime_char.team */
enum team {
    TEAM_ENEMY  = 0,
    TEAM_NPC    = 1,  /* computer-controlled ally */
    TEAM_PLAYER = 2
};

/* inventory_slot.flags bits */
enum inventory_slot_flag {
    SLOT_EQUIPPED = 0x40,
    SLOT_EMPTY    = 0x80
};

/* Index into runtime_char.status_turns; each entry counts the turns left. */
enum status_slot {
    STATUS_AP_UP      = 0,
    STATUS_DP_UP      = 1,
    STATUS_DX_UP      = 2,
    STATUS_POISON     = 3,
    STATUS_PARALYSIS  = 4,
    STATUS_SILENCE    = 5,
    STATUS_SLOT_COUNT = 6
};

/* drop_record.kind: what a unit leaves behind when it dies */
enum drop_kind {
    DROP_ITEM   = 0,     /* param = item_id */
    DROP_GOLD   = 1,     /* param = gold amount */
    DROP_EVENT  = 2,     /* param = index into the drop event handler table */
    DROP_DIALOG = 3,     /* param = text page */
    DROP_NONE   = 0xFF
};

/* runtime_char.ai_class: the low 4 bits select the AI behavior dispatched by
 * fd2_enemy_turn_action_dispatcher; bits 6 and 7 are flags. Bit 0 is part of
 * the class value (fd2_score_spell_candidate tests it as such). */
enum ai_class {
    AI_CLASS_ATTACK_SEEK_ADVANCE = 0,   /* attack, else reposition, else advance */
    AI_CLASS_ATTACK_SEEK         = 1,   /* attack, else reposition, else rest */
    AI_CLASS_ATTACK_ONLY         = 2,   /* attack, else rest */
    AI_CLASS_ATTACK_CHASE_CHAR   = 3,   /* attack, else walk to char ai_param1 */
    AI_CLASS_MOVE_TO_TILE        = 4,   /* walk to (ai_param1, ai_param2) */
    AI_CLASS_ATTACK_LOOT_TILE    = 5,   /* attack, else go loot tile event ai_tile_event */
    AI_CLASS_END_TURN            = 6,   /* no action; the turn still ends normally */
    AI_CLASS_ESCAPE_AT_TILE      = 7,   /* walk to (ai_param1, ai_param2), leave the map there */
    AI_CLASS_SKIP_TURN           = 8,   /* return at once, no end-of-turn handling */
    AI_CLASS_FOLLOW_CHAR         = 9,   /* walk to char ai_param1 without attacking */
    AI_CLASS_ATTACK_MOVE_TO_TILE = 10,  /* attack, else walk to (ai_param1, ai_param2) */
    AI_CLASS_SCORED_ACTION       = 11,  /* scored spell / physical attack, else reposition */
    AI_CLASS_MASK                = 0x0F,
    AI_FLAG_PREFER_PHYSICAL      = 0x40,  /* on a tie, attack physically */
    AI_FLAG_HEAL_ITEM_PRIORITY   = 0x80   /* healing-item score x3 for this target */
};

#pragma pack(1)

typedef struct {
    uint8  flags;               /* +0x00 */ /* enum inventory_slot_flag */
    uint8  item_id;             /* +0x01 */
} inventory_slot;

ASSERT_OFFSET(inventory_slot, flags,   0x00);
ASSERT_OFFSET(inventory_slot, item_id, 0x01);
ASSERT_SIZE(inventory_slot, 2);

typedef struct {
    uint8  kind;                /* +0x00 */ /* enum drop_kind */
    uint16 param;               /* +0x01  item_id, gold, event index or text page */
} drop_record;

ASSERT_OFFSET(drop_record, kind,  0x00);
ASSERT_OFFSET(drop_record, param, 0x01);
ASSERT_SIZE(drop_record, 3);

typedef struct {
    uint8  pos_x;               /* +0x00  map tile x */
    uint8  pos_y;               /* +0x01  map tile y */
    uint8  sprite_slot;         /* +0x02  portrait cache slot */
    uint8  facing;              /* +0x03 */ /* enum facing */
    uint8  walk_phase;          /* +0x04  walk animation phase */
    uint8  flags;               /* +0x05 */ /* enum char_flag */
    uint8  team;                /* +0x06 */ /* enum team */
    uint8  form_id;             /* +0x07  char_id of the current form (changes on class change) */
    uint8  char_id;             /* +0x08  character identity (name page = char_id + 1) */
    uint8  reserved_09;         /* +0x09  written 0 by the init functions, never read */
    inventory_slot inventory[INVENTORY_SLOT_COUNT];  /* +0x0A */
    uint8  spells_known_bitmap[SPELLS_KNOWN_BITMAP_SIZE];  /* +0x1A */
    uint8  race_id;             /* +0x1F */
    uint8  job_id;              /* +0x20 */
    uint8  level;               /* +0x21 */
    uint8  status_turns[STATUS_SLOT_COUNT];  /* +0x22  indexed by enum status_slot */
    uint8  reserved_28[9];      /* +0x28  only copied with the whole record */
    drop_record drop;           /* +0x31  dropped on death */
    uint8  ai_class;            /* +0x34 */ /* enum ai_class */
    uint8  ai_param1;           /* +0x35  target char_id (AI class 3, 9) or destination x (4, 7, 10) */
    uint8  ai_param2;           /* +0x36  destination y (AI class 4, 7, 10) */
    int16  base_ap;             /* +0x37  AP without equipment and buffs */
    int16  base_dp;             /* +0x39  DP without equipment and buffs */
    uint8  move_range;          /* +0x3B */
    uint8  exp;                 /* +0x3C  EXP toward the next level; 0xFF for non-player units */
    uint8  ai_tile_event;       /* +0x3D  tile event looted by AI class 5 */
    int16  base_dx;             /* +0x3E  DX without equipment and buffs */
    uint16 hp_current;          /* +0x40 */
    uint16 hp_max;              /* +0x42 */
    uint16 mp_current;          /* +0x44 */
    uint16 mp_max;              /* +0x46 */
    uint16 ap;                  /* +0x48  with equipment and buffs */
    uint16 dp;                  /* +0x4A  with equipment and buffs */
    uint16 hit;                 /* +0x4C  base_dx + equipment HT */
    uint16 evade;               /* +0x4E  base_dx + equipment EV */
} runtime_char;

ASSERT_OFFSET(runtime_char, pos_x,               0x00);
ASSERT_OFFSET(runtime_char, pos_y,               0x01);
ASSERT_OFFSET(runtime_char, sprite_slot,         0x02);
ASSERT_OFFSET(runtime_char, facing,              0x03);
ASSERT_OFFSET(runtime_char, walk_phase,          0x04);
ASSERT_OFFSET(runtime_char, flags,               0x05);
ASSERT_OFFSET(runtime_char, team,                0x06);
ASSERT_OFFSET(runtime_char, form_id,             0x07);
ASSERT_OFFSET(runtime_char, char_id,             0x08);
ASSERT_OFFSET(runtime_char, reserved_09,         0x09);
ASSERT_OFFSET(runtime_char, inventory,           0x0A);
ASSERT_OFFSET(runtime_char, spells_known_bitmap, 0x1A);
ASSERT_OFFSET(runtime_char, race_id,             0x1F);
ASSERT_OFFSET(runtime_char, job_id,              0x20);
ASSERT_OFFSET(runtime_char, level,               0x21);
ASSERT_OFFSET(runtime_char, status_turns,        0x22);
ASSERT_OFFSET(runtime_char, reserved_28,         0x28);
ASSERT_OFFSET(runtime_char, drop,                0x31);
ASSERT_OFFSET(runtime_char, ai_class,            0x34);
ASSERT_OFFSET(runtime_char, ai_param1,           0x35);
ASSERT_OFFSET(runtime_char, ai_param2,           0x36);
ASSERT_OFFSET(runtime_char, base_ap,             0x37);
ASSERT_OFFSET(runtime_char, base_dp,             0x39);
ASSERT_OFFSET(runtime_char, move_range,          0x3B);
ASSERT_OFFSET(runtime_char, exp,                 0x3C);
ASSERT_OFFSET(runtime_char, ai_tile_event,       0x3D);
ASSERT_OFFSET(runtime_char, base_dx,             0x3E);
ASSERT_OFFSET(runtime_char, hp_current,          0x40);
ASSERT_OFFSET(runtime_char, hp_max,              0x42);
ASSERT_OFFSET(runtime_char, mp_current,          0x44);
ASSERT_OFFSET(runtime_char, mp_max,              0x46);
ASSERT_OFFSET(runtime_char, ap,                  0x48);
ASSERT_OFFSET(runtime_char, dp,                  0x4A);
ASSERT_OFFSET(runtime_char, hit,                 0x4C);
ASSERT_OFFSET(runtime_char, evade,               0x4E);
ASSERT_SIZE(runtime_char, RUNTIME_CHAR_SIZE);

#pragma pack()
```

### 2. src/include/ui_menu.h

`data_fd2_ui_per_basic_portrait_class_change_key_item_id_table` 上方註解中的 `runtime_char.portrait_id` 改成 `runtime_char.form_id`（只改註解；表的名稱屬另一個資料物件）。

### 3. src/ 與 tests/ 的使用處

下表是舊寫法到新寫法的對照，適用於所有對 `runtime_char` 紀錄（含經 `data_fd2_shared_menu_party_roster_buffer_ptr`、`data_fd2_dialog_current_speaker_char_ptr` 轉型取得的紀錄）的存取；以 `grep -rnw` 找出下列舊名的每一處（目前出現在 src/anim/anicine.c、aniend.c、anicombt.c、anispell.c、src/battle/battle.c、btl_aisc.c、btl_init.c、btl_turn.c、src/dialog/dialog.c、src/field/chend1.c、chend2.c、chevt1.c、chevt2.c、chinit.c、chtrans.c、src/gfx/rndmenu.c、rndscene.c、rndstat.c、src/input/input.c、src/life/main.c、src/rsrc/rsrc.c、src/spell/spellcin.c、spelleff.c、src/table/btltab3.c、strtab.c、uitab.c、src/ui_menu/menu.c、menufld.c、promote.c、shop.c、status.c、src/util/misc.c、tests/testglob.c、tests/include/minipfix.h）逐一改寫。名稱 `portrait_id` 也被函式參數、區域變數與其他表的名稱使用，只改 `runtime_char` 的成員存取（`.portrait_id`、`->portrait_id`），其他同名識別字不動。

| 舊寫法（成員存取） | 新寫法 |
| --- | --- |
| `sprite_state[0]` | `sprite_slot` |
| `sprite_state[1]` | `facing` |
| `sprite_state[2]` | `walk_phase` |
| `portrait_id` | `form_id` |
| `inventory_slots[i * 2]` | `inventory[i].flags` |
| `inventory_slots[i * 2 + 1]` | `inventory[i].item_id` |
| `&inventory_slots[i * 2]`（格的位址） | `&inventory[i]` |
| `archetype_flag` | `race_id` |
| `status_flags_block[0]` | `level` |
| `status_flags_block[1]`、`[2]`、`[3]`、`[4]` | `status_turns[STATUS_AP_UP]`、`[STATUS_DP_UP]`、`[STATUS_DX_UP]`、`[STATUS_POISON]` |
| `status_paralysis_flag` | `status_turns[STATUS_PARALYSIS]` |
| `combat_aux_block[0]` | `status_turns[STATUS_SILENCE]` |
| 以 +0x22 起的位址當 6 byte 區塊（memset 的目的位址） | `status_turns`（長度參數維持原本的字面 6，該立即數不在本物件的紀錄中） |
| 以 +0x25 起 3 byte 的位址 | `&status_turns[STATUS_POISON]` |
| `combat_aux_block[0xA]` | `drop.kind` |
| `combat_aux_block[0xB..0xC]` 的 word | `drop.param` |
| 以 +0x31 起 3 byte 的位址 | `&drop` |
| `combat_aux_block[0xD]` | `ai_class` |
| `combat_aux_block[0xE]` | `ai_param1` |
| `combat_aux_block[0xF]` | `ai_param2` |
| `*(int16 *)(combat_aux_block + 0x10)` 或 `(short *)(combat_aux_block + 0x10)` | `base_ap` 或 `&base_ap` |
| `*(int16 *)(combat_aux_block + 0x12)` 或 `(short *)(combat_aux_block + 0x12)` | `base_dp` 或 `&base_dp` |
| `combat_aux_block[0x14]` | `move_range` |
| `exp_carry` | `exp` |
| `ai_target_and_dx_block[0]` | `ai_tile_event` |
| `ai_target_and_dx_block[1..2]` 的 word | `base_dx` |
| `dx_current` | `hit` |
| `stat4_current` | `evade` |

常數與字面值：

- 以下列名稱出現的常數維持同名，只是從 `#define` 變成 enum 常數，不必改使用處：`RUNTIME_CHAR_SIZE`、`INVENTORY_SLOT_COUNT`、`CHARFLAG_DEAD`、`CHARFLAG_CANNOT_ACT`、`CHARFLAG_ACTED`、`TEAM_ENEMY`、`TEAM_NPC`、`TEAM_PLAYER`、`SLOT_EQUIPPED`、`SLOT_EMPTY`。
- 「紀錄對應」一節列出的每筆 `I:`／`D:` key，在它所屬函式的 src/ 中，對應那條指令的字面值改寫成表中的寫法（例如 `I:00013aca:1` 的 `0x05` 改成 `CHARFLAG_DEAD | CHARFLAG_CANNOT_ACT`，`I:00020e74:0` 的 `0x26` 改成 `offsetof(runtime_char, status_turns[STATUS_PARALYSIS])`）；表中寫成字面值的（角色槽編號、`0x01`、`100` 等）保留字面。寫成 `-` 的不在本次改寫範圍。`~CHARFLAG_ACTED`（0x13555、0x22C7F）與 `~AI_CLASS_MASK`（0x341CB）用在 uint8 的 `&` 或 `&=` 右邊，寫入 byte 時截成 0x7F／0xF0，與原本的字面值相同；其餘常數的值都等於原本的字面值，推入或比較的值不變。
- `M:` key 的寫法（`runtime_char.<欄位>`）只是欄位改名的結果，依上面的對照表改寫即可。

### 4. 驗證

- 改完建置後 `ASSERT_OFFSET`／`ASSERT_SIZE` 全部通過，以 `tools/data_design/apply.py gate` 判定等級：預期 `identical` 或 eqcheck `PASS[RELOC]`（header 新增 enum 與 typedef 可能讓未初始化全域在模組內換位）。
- `grep -rnw` 確認 src/ 與 tests/ 的程式碼（不含註解）不再出現 `sprite_state`、`inventory_slots`、`archetype_flag`、`status_flags_block`、`status_paralysis_flag`、`combat_aux_block`、`exp_carry`、`ai_target_and_dx_block`、`dx_current`、`stat4_current`、`PORTRAIT_ID_MAX`，以及 `runtime_char` 成員的 `portrait_id`。註解中的舊名在改到該函式時（第 36 張）一併更新。
- tests/ 的自我回歸與 `tools/ghidra_align/` 型別比對（struct、enum 與 category）對 `runtime_char`、`inventory_slot`、`drop_record` 與 8 個 enum 零差異。

### 5. Ghidra

全部放在 category `/fd2/common`（不存在就建立）。整數型別對應：uint8 → `uchar`、int16 → `short`、uint16 → `ushort`，以 `tools/ghidra_align/` 的比對結果為準。

1. 建立 8 個 1 byte 的 enum：`runtime_char_const`、`facing`、`char_flag`、`team`、`inventory_slot_flag`、`status_slot`、`drop_kind`、`ai_class`，成員與值和第 1 節的 C 定義完全相同。
2. 把現有的 `/inventory_slot`（2 byte）搬到 `/fd2/common`；欄位 +0 `bSlot_flag` 改名 `flags`、型別改成 enum `inventory_slot_flag`；+1 `bItem_id` 改名 `item_id`、型別 `uchar`。
3. 建立 struct `drop_record`（3 byte，pack 1）：+0 `kind`（enum `drop_kind`）、+1 `param`（`ushort`）。
4. 把現有的 `/runtime_char`（80 byte）搬到 `/fd2/common`，在原型別上就地改成第 1 節的版面（保留同一個型別物件，讓所有使用它的函式簽章、區域變數與全域 `data_fd2_battle_runtime_char_array_ptr` 的 `runtime_char *` 自動跟著改）：
   - +0 `pos_x` uchar、+1 `pos_y` uchar；
   - 原 +2 `pSprite_state` byte[3] 換成 +2 `sprite_slot` uchar、+3 `facing` enum `facing`、+4 `walk_phase` uchar；
   - +5 `flags` enum `char_flag`；+6 `team` enum `team`；+7 `form_id` uchar；+8 `char_id` uchar；+9 `reserved_09` uchar；
   - +0xA `inventory` `inventory_slot[8]`；+0x1A `spells_known_bitmap` uchar[5]；+0x1F `race_id` uchar；+0x20 `job_id` uchar；+0x21 `level` uchar；
   - 原 +0x21 `pStatus_flags_block` byte[5]、+0x26 `bStatus_paralysis_flag`、+0x27 `pCombat_aux_block` byte[21]、+0x3C `bMovement_order`、+0x3D `pAi_target_and_DX_block` byte[3] 全部清掉，依序放入 +0x22 `status_turns` uchar[6]、+0x28 `reserved_28` uchar[9]、+0x31 `drop` `drop_record`、+0x34 `ai_class` enum `ai_class`、+0x35 `ai_param1` uchar、+0x36 `ai_param2` uchar、+0x37 `base_ap` short、+0x39 `base_dp` short、+0x3B `move_range` uchar、+0x3C `exp` uchar、+0x3D `ai_tile_event` uchar、+0x3E `base_dx` short；
   - +0x40 `hp_current`、+0x42 `hp_max`、+0x44 `mp_current`、+0x46 `mp_max`、+0x48 `ap`、+0x4A `dp`、+0x4C `hit`、+0x4E `evade`，都是 `ushort`。
   - 每個欄位的 Ghidra 欄位註解寫成第 1 節同一欄位的英文註解（去掉位移）。
5. 長度維持 80 byte；改完檢查 `list_bookmarks(category="Bad Instruction")` 沒有新的 error bookmark，存檔並匯出快照。
6. Ghidra 標籤：本單位沒有標籤、`DAT_` 位址、`ref:` 引用或資料定義缺陷（plan 的 ghidra.tsv 是空的），不改任何標籤。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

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
| I:00011612:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001166a:R | runtime_char.pos_x |  |
| M:00011675:R | runtime_char.pos_y |  |
| M:000116b6:R | runtime_char.job_id |  |
| M:000116ba:R | runtime_char.form_id |  |
| I:000116bf:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C 達克塞） |
| I:00011832:1 | CHARFLAG_DEAD \| CHARFLAG_CANNOT_ACT \| CHARFLAG_ACTED |  |
| M:00011832:R | runtime_char.flags |  |
| M:00011838:R | runtime_char.team |  |
| I:0001183c:1 | TEAM_PLAYER |  |
| M:000118ea:R | runtime_char.team |  |
| M:000118f8:R | runtime_char.form_id |  |
| I:000118fc:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:00011905:R | runtime_char.race_id |  |
| I:00011909:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| I:00011912:1 | TEAM_PLAYER |  |
| I:00011917:1 | CHARFLAG_ACTED |  |
| M:00011917:R | runtime_char.flags |  |
| M:0001191d:R | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000119fc:R | runtime_char.form_id |  |
| I:00011a00:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:00011a09:R | runtime_char.race_id |  |
| I:00011a0d:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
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
| I:00013744:1 | CHARFLAG_DEAD |  |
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
| I:0001437a:0 | - | 屬於行動目標候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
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
| I:00015cbd:1 | offsetof(runtime_char, status_turns) - 0x11 |  |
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
| I:000181ff:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（種族名稱頁基底 0x8C） |
| M:0001822c:R | runtime_char.job_id |  |
| I:00018230:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:00018249:R | runtime_char.team |  |
| I:00018276:1 | STATUS_SLOT_COUNT - STATUS_POISON |  |
| M:0001827f:R | runtime_char.status_turns | 由迴圈索引選擇 status_turns[STATUS_POISON + i]（i = 0～2） |
| M:000186f4:R | inventory_slot.flags | runtime_char.inventory 中由索引決定的一格的旗標 byte |
| M:00018734:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:000188d9:R | runtime_char.move_range |  |
| M:000188e1:R | runtime_char.job_id |  |
| M:000188f9:R | runtime_char.form_id |  |
| I:000188fd:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:00018a5f:R | runtime_char.form_id |  |
| I:00018a63:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12） |
| I:00018a68:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x13） |
| I:00018a6d:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x22，轉職形態） |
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
| I:00018f41:0 | - | 屬於行動目標候選緩衝區（malloc 100 byte、每項 1 byte 角色索引）的常數：緩衝區大小，不是 runtime_char 的版面 |
| M:00019029:R | runtime_char.level |  |
| M:0001902d:R | runtime_char.job_id |  |
| I:00019031:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（界線 8） |
| I:00019036:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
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
| I:0001a781:1 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:0001a7a9:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:0001a897:R | runtime_char.status_turns[STATUS_POISON] |  |
| M:0001a89f:R | runtime_char.team |  |
| I:0001a8a9:1 | CHARFLAG_DEAD |  |
| M:0001a8a9:R | runtime_char.flags |  |
| M:0001a8af:R | runtime_char.hp_current |  |
| M:0001a8b3:R | runtime_char.hp_max |  |
| M:0001a8d0:W | runtime_char.hp_current |  |
| M:0001a8f1:R | runtime_char.form_id |  |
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
| I:0001ae2e:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001ae37:R | runtime_char.race_id |  |
| I:0001ae3b:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| M:0001ae40:R | runtime_char.team |  |
| I:0001ae44:1 | TEAM_NPC |  |
| M:0001ae4d:R | runtime_char.sprite_slot |  |
| M:0001ae8e:R | runtime_char.hp_current |  |
| M:0001ae92:R | runtime_char.hp_max |  |
| M:0001b623:R | runtime_char.team |  |
| M:0001b62b:R | runtime_char.form_id |  |
| I:0001b62f:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
| M:0001b634:R | runtime_char.race_id |  |
| I:0001b638:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（0xA 龍） |
| I:0001b685:1 | CHARFLAG_DEAD |  |
| M:0001b685:R | runtime_char.flags |  |
| M:0001b68b:R | runtime_char.drop.kind |  |
| I:0001b68f:1 | DROP_DIALOG |  |
| M:0001b694:R | runtime_char.hp_current |  |
| I:0001b69e:1 | offsetof(runtime_char, drop) |  |
| I:0001b6ed:1 | CHARFLAG_DEAD |  |
| M:0001b6ed:R | runtime_char.flags |  |
| M:0001b6f3:R | runtime_char.drop.kind |  |
| I:0001b6f7:1 | DROP_NONE |  |
| M:0001b6ff:R | runtime_char.hp_current |  |
| I:0001b709:1 | offsetof(runtime_char, drop) |  |
| I:0001b749:1 | offsetof(runtime_char, inventory[0].item_id) |  |
| M:0001b74c:R | inventory_slot.item_id | runtime_char.inventory 中由索引決定的一格的道具編號 |
| M:0001b776:R | runtime_char.base_ap |  |
| M:0001b77e:R | runtime_char.base_dp |  |
| M:0001b786:R | runtime_char.base_dx |  |
| M:0001b78e:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| I:0001b796:1 | - | 屬於狀態效果規則數值的資料物件（速度增益狀態對 DX 基值 +15，與風行術 0x22A47／0x22A4C 的 +15 同一個值）：是遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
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
| I:0001bdd0:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x18 希爾法） |
| M:0001bdd5:R | runtime_char.mp_max |  |
| I:0001bdd9:1 | - | 屬於法術資料（傳送術 MP 消耗 20）的資料物件：遊戲規則數值 |
| I:0001beb0:0 | - | 屬於給予對象候選緩衝區（malloc 100 byte）的常數：緩衝區大小，不是 runtime_char 的版面 |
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
| I:0001c8a7:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44） |
| I:0001c8b0:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（角色與單位的分界 0x44，減去後是 enemy_data 索引） |
| M:0001c8c0:R | runtime_char.level |  |
| M:0001c93c:R | runtime_char.hp_current |  |
| M:0001c940:R | runtime_char.hp_max |  |
| M:0001c990:R | runtime_char.hp_current |  |
| M:0001c998:W | runtime_char.hp_current |  |
| M:0001c99c:R | runtime_char.level |  |
| M:0001c9a0:R | runtime_char.job_id |  |
| I:0001c9a4:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:0001c9a9:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:0001c9ae:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:0001c9b1:R | runtime_char.form_id |  |
| I:0001c9b5:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（分界 0x4B） |
| M:0001ca04:R | runtime_char.mp_current |  |
| M:0001ca08:R | runtime_char.mp_max |  |
| M:0001ca58:R | runtime_char.mp_current |  |
| M:0001ca62:W | runtime_char.mp_current |  |
| M:0001ca66:R | runtime_char.form_id |  |
| I:0001ca6a:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（分界 0x4B） |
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
| I:0001e2e0:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1E） |
| I:0001e2e5:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1F） |
| I:0001e2ea:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（形態 0x1E／0x1F 的等級上限 99） |
| I:0001e2ef:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級上限 40） |
| M:0001e2f8:R | runtime_char.form_id |  |
| M:0001e309:R | runtime_char.exp |  |
| M:0001e328:R | runtime_char.form_id |  |
| M:0001e37a:R | runtime_char.level |  |
| M:0001e3ea:R | runtime_char.level |  |
| I:0001e3f3:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1E） |
| I:0001e3f9:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1F） |
| I:0001e403:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（形態 0x1E／0x1F 的等級上限 99） |
| M:0001e440:R | runtime_char.level |  |
| M:0001e440:W | runtime_char.level |  |
| D:0001e45b:1 | offsetof(runtime_char, base_ap) |  |
| D:0001e475:1 | offsetof(runtime_char, base_dp) |  |
| D:0001e48f:1 | offsetof(runtime_char, base_dx) |  |
| D:0001e4a9:1 | offsetof(runtime_char, hp_max) |  |
| D:0001e4c3:1 | offsetof(runtime_char, mp_max) |  |
| I:0001e4f6:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（等級 30） |
| M:0001e517:W | runtime_char.exp |  |
| M:0001e5b5:R | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e5b5:W | runtime_char | 參數 1 指向的 int16 能力值；呼叫者傳 base_ap、base_dp、base_dx、hp_max、mp_max 的位址（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3） |
| M:0001e81b:R | runtime_char.hp_current |  |
| M:0001e81f:R | runtime_char.hp_max |  |
| I:0001e827:2 | - | 屬於戰鬥 HP 條畫面幾何的資料物件（可填滿段數 0x45）：不是 runtime_char 的欄位值 |
| M:0001e8ec:R | runtime_char.hp_current |  |
| M:0001e8f4:R | runtime_char.hp_max |  |
| I:0001e8fb:2 | - | 屬於戰鬥 HP 條畫面幾何的資料物件（滿格段數 0x46）：不是 runtime_char 的欄位值 |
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
| I:0001f1a7:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:0001f1ac:R | runtime_char.job_id |  |
| I:0001f1b0:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x13 龍騎士） |
| M:0001f1b5:R | runtime_char.race_id |  |
| I:0001f1b9:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（4 龍人） |
| I:0001f1be:1 | - | 屬於種族編號列舉（RACE_ 常數）的資料物件：與 race_id 比較的種族值（5 魔族） |
| I:0001fa73:0 | 2 * RUNTIME_CHAR_SIZE |  |
| I:00020237:1 | CHARFLAG_DEAD |  |
| M:00020237:R | runtime_char.flags |  |
| M:0002023d:R | runtime_char.form_id |  |
| I:00020241:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x79 沼澤怪物） |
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
| I:0002074c:0 | 0xE | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:00020786:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000207de:0 | 0x3B | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020831:0 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020859:0 | 0x41 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00020881:0 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:0002088f:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208d9:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208e7:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000208f5:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002090d:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002093e:0 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002096e:1 | 0x26 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:0002097b:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000209ca:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000209d8:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000209f4:1 | 0x15 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:00020a01:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00020a17:1 | 0x2E | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:00020a24:1 | 0xF | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:00020d52:1 | - | 屬於道具使用效果代碼列舉（item_effect 的 use_effect）的資料物件：比較的是效果代碼 8 |
| I:00020d68:0 | offsetof(runtime_char, base_ap) |  |
| I:00020d7f:1 | - | 屬於道具使用效果代碼列舉的資料物件：效果代碼 9 |
| I:00020d95:0 | offsetof(runtime_char, base_dp) |  |
| I:00020d99:1 | - | 屬於道具使用效果代碼列舉的資料物件：效果代碼 0xA |
| I:00020daf:0 | offsetof(runtime_char, base_dx) |  |
| M:00020e2e:R | runtime_char.mp_max |  |
| I:00020e74:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00020ee6:0 | offsetof(runtime_char, hp_max) |  |
| I:00020f03:0 | offsetof(runtime_char, mp_max) |  |
| I:00020f0a:1 | - | 屬於道具使用效果代碼列舉的資料物件：效果代碼 0x13 |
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
| I:000221d0:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000221d5:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000221da:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000221e6:R | runtime_char.pos_y |  |
| M:000221eb:R | runtime_char.pos_x |  |
| M:00022359:W | runtime_char.pos_x |  |
| M:0002235f:W | runtime_char.pos_y |  |
| M:00022793:R | runtime_char.level |  |
| M:0002279b:R | runtime_char.job_id |  |
| I:0002279f:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000227a4:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000227a9:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000227ae:R | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d0:W | runtime_char.status_turns[STATUS_AP_UP] |  |
| M:000227d3:R | runtime_char.ap |  |
| M:00022806:R | runtime_char.ap |  |
| M:00022806:W | runtime_char.ap |  |
| M:000228d8:R | runtime_char.level |  |
| M:000228e0:R | runtime_char.job_id |  |
| I:000228e4:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:000228e9:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:000228ee:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:000228f3:R | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022915:W | runtime_char.status_turns[STATUS_DP_UP] |  |
| M:00022918:R | runtime_char.dp |  |
| M:0002294b:R | runtime_char.dp |  |
| M:0002294b:W | runtime_char.dp |  |
| M:00022a09:R | runtime_char.level |  |
| M:00022a10:R | runtime_char.job_id |  |
| I:00022a14:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022a19:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022a1e:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| M:00022a22:R | runtime_char.status_turns[STATUS_DX_UP] |  |
| M:00022a44:W | runtime_char.status_turns[STATUS_DX_UP] |  |
| I:00022a47:1 | - | 屬於狀態效果規則數值的資料物件（風行術的 DX 增益量 15）：遊戲規則數值，不是 runtime_char 的版面或欄位列舉 |
| M:00022a47:R | runtime_char.hit |  |
| M:00022a47:W | runtime_char.hit |  |
| I:00022a4c:1 | - | 屬於狀態效果規則數值的資料物件（風行術的增益量 15，與 I:00022a47:1 同值） |
| M:00022a4c:R | runtime_char.evade |  |
| M:00022a4c:W | runtime_char.evade |  |
| I:00022a8f:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| M:00022b64:R | runtime_char.level |  |
| M:00022b68:R | runtime_char.job_id |  |
| I:00022b6c:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022b71:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022b76:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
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
| I:00022c8b:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業下界 8） |
| I:00022c90:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（進階職業上界 0x19） |
| I:00022c95:1 | - | 屬於經驗值與等級規則數值的資料物件：遊戲規則數值，不是 runtime_char 的版面或欄位列舉（進階職業的等級加成 30） |
| I:00022cc9:0 | offsetof(runtime_char, status_turns[STATUS_POISON]) |  |
| M:00022d9c:R | runtime_char.job_id |  |
| M:00022da5:R | runtime_char.status_turns | 欄位選擇器：呼叫者傳 0x25、0x26、0x27 |
| I:00022db0:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x19 機兵） |
| I:00022db5:1 | - | 屬於職業編號列舉（JOB_ 常數）的資料物件：與 job_id 比較的職業值或職業範圍邊界，不是 runtime_char 的版面（0x1A ？？？） |
| M:00022e01:W | runtime_char.status_turns | 欄位選擇器：同 M:00022da5:R |
| M:00022e04:R | runtime_char.level |  |
| I:00022e4b:0 | offsetof(runtime_char, status_turns[STATUS_PARALYSIS]) |  |
| I:00022f44:1 | 0x5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00022f52:1 | 0xB | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:0002365e:1 | data_fd2_battle_runtime_char_array_ptr[0x32] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00023663:W | runtime_char.pos_x |  |
| M:00023666:W | runtime_char.pos_y |  |
| M:0002366a:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00023673:1 | data_fd2_battle_runtime_char_array_ptr[0x33] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:00023678:W | runtime_char.pos_x |  |
| M:0002367b:W | runtime_char.pos_y |  |
| M:0002367f:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00023688:1 | data_fd2_battle_runtime_char_array_ptr[0x34] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:0002368d:W | runtime_char.pos_x |  |
| M:00023690:W | runtime_char.pos_y |  |
| M:00023694:W | runtime_char.flags |  |
| I:0002369d:1 | data_fd2_battle_runtime_char_array_ptr[5] | 常數索引與元素大小折成的位移；索引保留字面 |
| M:000236a2:W | runtime_char.flags |  |
| I:00023816:0 | 0xE | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023a4c:0 | 0x41 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023a6b:1 | 0x8 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:00023a70:1 | 0x42 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00023ab2:R | runtime_char.hp_max |  |
| I:00023ab6:1 | - | 屬於第 16 章劇情規則數值的資料物件（hp_max 門檻 320）：比較的對象是 runtime_char.hp_max，但值是劇情條件，不是欄位列舉 |
| I:00023b91:0 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:00023bf4:0 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00023d24:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| M:00023ede:W | runtime_char.pos_x |  |
| M:00023ee4:W | runtime_char.pos_y |  |
| I:00023ee7:1 | FACING_LEFT |  |
| M:00023ee7:W | runtime_char.facing |  |
| I:00023eec:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| D:00023ef5:1 | 0x34 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00023f0e:W | runtime_char.pos_x |  |
| M:00023f14:W | runtime_char.pos_y |  |
| I:00023f17:1 | FACING_RIGHT |  |
| M:00023f17:W | runtime_char.facing |  |
| I:00023f1c:1 | 0x9 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00024147:0 | 0x19 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000241b1:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000241fd:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000244fd:0 | 0x48 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0002479f:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024836:0 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x12 蜜蒂） |
| I:0002487f:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000248f9:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024976:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000249c2:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024a0e:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00024b29:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00024c0a:R | runtime_char.char_id |  |
| I:00024ebe:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00024ee0:R | runtime_char.form_id |  |
| I:00024ee4:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1F 渥德） |
| M:00024ee9:W | runtime_char.pos_x |  |
| M:00024eec:W | runtime_char.pos_y |  |
| M:000250a9:W | runtime_char.flags |  |
| M:000250ad:R | runtime_char.hp_max |  |
| M:000250b1:W | runtime_char.hp_current |  |
| M:000250b5:R | runtime_char.mp_max |  |
| M:000250b9:W | runtime_char.mp_current |  |
| M:00025116:W | runtime_char.flags |  |
| I:00025120:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00025407:1 | data_fd2_battle_runtime_char_array_ptr[1] | 常數索引 1 與元素大小折成的位移 |
| M:0002540a:R | runtime_char.pos_y |  |
| M:0002540f:R | runtime_char.pos_x |  |
| I:0002541d:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000254be:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000254ce:1 | data_fd2_battle_runtime_char_array_ptr[0x14] | 常數索引與元素大小折成的位移；索引 0x14 保留字面 |
| I:000254d4:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 0x7E 空魔神） |
| M:000254d4:W | runtime_char.form_id |  |
| I:000254d8:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 0x7E 空魔神） |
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
| I:000277bf:1 | - | 屬於必殺技傷害倍率規則數值的資料物件（0xF） |
| I:000277d6:1 | - | 屬於必殺技傷害倍率規則數值的資料物件（0x14） |
| I:000277ed:1 | - | 屬於必殺技傷害倍率規則數值的資料物件（0xC） |
| I:000277fa:1 | - | 屬於必殺技傷害倍率規則數值的資料物件（0x12） |
| M:0002781e:R | runtime_char.ap |  |
| M:00027849:R | runtime_char.pos_y |  |
| M:00027855:R | runtime_char.pos_x |  |
| M:000279dc:R | runtime_char.form_id |  |
| I:00027a04:1 | - | 屬於 FIGANI.DAT 資源編號的資料物件（每個形態 3 筆資源中的第 2 筆）：不是 runtime_char 的欄位值 |
| M:00027a64:R | runtime_char.form_id |  |
| M:00027c14:R | runtime_char.hp_current |  |
| M:00027c26:R | runtime_char.dp |  |
| M:00027c69:W | runtime_char.hp_current |  |
| M:00027d4d:W | runtime_char.hp_current |  |
| M:0002803d:R | runtime_char.pos_y |  |
| M:00028042:R | runtime_char.pos_x |  |
| M:000280e0:R | runtime_char.form_id |  |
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
| I:00028b94:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| M:00028b9c:R | runtime_char.pos_y |  |
| M:00028ba1:R | runtime_char.pos_x |  |
| M:00028bb9:R | runtime_char.pos_y |  |
| M:00028bbe:R | runtime_char.pos_x |  |
| M:00028bda:R | runtime_char.job_id |  |
| M:00028be3:R | runtime_char.race_id |  |
| M:00028bf1:R | runtime_char.form_id |  |
| I:00028bf5:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（0x1C） |
| I:00028c27:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x1A） |
| I:00028c2e:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（形態 0x36） |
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
| I:0002a2c5:1 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:0002c8d3:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:0002c8ef:R | runtime_char.char_id |  |
| I:0002c8f2:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（章節文字中角色結局段落的起始頁 0xC） |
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
| I:00030ade:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（種族名稱頁基底 0x8C） |
| M:00030b07:R | runtime_char.job_id |  |
| I:00030b0b:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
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
| I:000310b9:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
| M:000314af:R | runtime_char.form_id |  |
| M:00031521:R | runtime_char.form_id |  |
| M:00031573:W | runtime_char.job_id |  |
| M:0003157a:W | runtime_char.form_id |  |
| M:000315c7:R | runtime_char.form_id |  |
| M:00031625:R | runtime_char.form_id |  |
| M:00031639:R | runtime_char.form_id |  |
| M:00031646:R | runtime_char.job_id |  |
| I:0003164a:1 | - | 屬於 FDTXT 文字頁編號的資料物件：文字頁基底，不是 runtime_char 的欄位值（職業名稱頁基底 0x96） |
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
| I:000317e6:1 | - | 屬於轉職規則數值的資料物件（可轉職的最低等級 20） |
| I:000317eb:1 | - | 屬於轉職資料（基本形態編號上限 0x12，等於 data_fd2_ui_per_basic_portrait_class_change_key_item_id_table 的長度）的資料物件 |
| I:000317f0:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（7 蘭斯洛特） |
| I:00031802:1 | - | 屬於轉職資料（基本形態到預設轉職形態的編號位移 0x20）的資料物件 |
| I:00031825:1 | - | 屬於轉職資料（基本形態到持道具轉職形態的編號位移 0x32）的資料物件：角色編號空間的算術，不是 runtime_char 的版面 |
| I:00031829:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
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
| I:0003295f:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:00033140:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000332a1:1 | FACING_UP |  |
| M:000332a1:W | runtime_char.facing |  |
| I:000332a7:1 | 0xB | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:0003331a:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:0003334b:1 | data_fd2_battle_runtime_char_array_ptr[0x32] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:00033350:1 | 100 | 保留字面：第 10 章劇情把麻痺回合數設成 100，是劇情指定值，沒有可重用的名稱 |
| M:00033350:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| I:00033359:1 | data_fd2_battle_runtime_char_array_ptr[0x33] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:0003335e:1 | 100 | 保留字面：同 I:00033350:1 |
| M:0003335e:W | runtime_char.status_turns[STATUS_PARALYSIS] |  |
| M:000334c5:R | runtime_char.char_id |  |
| I:00033594:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000336be:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000336f2:1 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00033709:R | runtime_char.hp_current |  |
| M:00033710:W | runtime_char.flags |  |
| I:00033714:1 | FACING_UP |  |
| M:00033714:W | runtime_char.facing |  |
| I:00033880:1 | FACING_UP |  |
| M:00033880:W | runtime_char.facing |  |
| I:0003388c:1 | FACING_UP |  |
| M:0003388c:W | runtime_char.facing |  |
| I:00033a9f:0 | 0x0 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033cbb:1 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033cef:1 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00033d06:R | runtime_char.hp_current |  |
| M:00033d0d:W | runtime_char.flags |  |
| I:00033ea2:0 | 0x15 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033eb0:0 | 0x16 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033ebe:0 | 0x17 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033ecc:0 | 0x18 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033f43:0 | 0x18 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033f51:0 | 0x19 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00033f5f:0 | 0x1A | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:000341c8:R | runtime_char.ai_class |  |
| I:000341cb:1 | ~AI_CLASS_MASK |  |
| M:000341d0:W | runtime_char.ai_class |  |
| I:000343f1:1 | data_fd2_battle_runtime_char_array_ptr[0xD] | 常數索引與元素大小折成的位移；索引保留字面 |
| I:000343f6:1 | TEAM_NPC |  |
| M:000343f6:W | runtime_char.team |  |
| I:00034499:1 | 0x5 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:000344b0:W | runtime_char.ai_param1 |  |
| M:000344b5:W | runtime_char.ai_param2 |  |
| I:000344bb:1 | 0xB | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:00034ada:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 form_id 的 6 萊汀） |
| M:00034ada:W | runtime_char.form_id |  |
| I:00034ade:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 char_id 的 6 萊汀） |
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
| I:00034ec2:1 | 0x40 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00034ed9:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（寫進 ai_param1 的目標角色 0 索爾） |
| M:00034ed9:W | runtime_char.ai_param1 |  |
| I:00034edf:1 | 0x49 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:00035352:0 | 0x12 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00035433:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00035442:0 | 0x11 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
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
| I:00035988:0 | 0x10 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00035ad5:1 | TEAM_ENEMY |  |
| M:00035ad5:R | runtime_char.team |  |
| I:00035b0f:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00035b11:0 | 0x2D | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035b13:0 | 0x29 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035ba7:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| M:00035bdb:W | runtime_char.hp_current |  |
| I:00035c98:1 | TEAM_ENEMY |  |
| M:00035c98:R | runtime_char.team |  |
| M:00035cb2:R | runtime_char.char_id |  |
| I:00035cb6:1 | - | 屬於角色編號列舉（char_id 編號空間的 CHAR_／UNIT_ 常數，含 0x20–0x43 轉職形態）的資料物件：值是 form_id／char_id 的特定編號，不是 runtime_char 的版面或欄位列舉（9 悠妮） |
| M:00035cbb:R | runtime_char.form_id |  |
| I:00035d7d:0 | 0x1 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035ddb:1 | 0x3 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:00035f64:0 | AI_CLASS_SCORED_ACTION |  |
| I:00035f66:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00035f68:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:00036024:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
| I:00036078:0 | AI_CLASS_SCORED_ACTION |  |
| I:0003607a:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:0003607c:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號，由出場資料順序決定，沒有可重用的名稱 |
| I:000360b9:0 | 0x14 | 保留字面：章節劇情指定的 runtime_char 陣列角色槽編號（或其範圍的起點、終點、個數），由出場資料順序決定，沒有可重用的名稱 |
| I:000360ca:0 | AI_CLASS_ATTACK_SEEK_ADVANCE |  |
