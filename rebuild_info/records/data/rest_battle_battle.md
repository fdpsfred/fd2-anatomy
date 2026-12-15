# rest_battle_battle
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

src/battle/battle.c 中沒有其他單位認領的 45 筆必要候選，分成三類：兩個以位址傳出的輸出區塊（訂成 struct）、一組新的規則常數，以及沿用既有常數的比較值。全部放在 `src/include/battle.h`（Ghidra 型別在 `/fd2/battle`），只有沿用的名稱在 common.h／gfx.h 已有。

### 1. `combat_hit_outcome`：fd2_calculate_combat_hit_outcome 第 3 個參數指向的區塊

fd2_calculate_combat_hit_outcome（0x29F72）在 0x29F83 把第 3 個參數載入 ESI，之後 ESI 不再改變，所有寫入都以 ESI 加固定位移寫 dword：

| 位移 | 欄位 | 寫入 | 唯一呼叫者 fd2_execute_combat_hit_cinematic 的讀取（區塊在它的 [ESP+0x18]） |
| --- | --- | --- | --- |
| +0x00 | `miss_flag` | 0x29F8F 預設 1；命中判定成功時 0x2A168 改 0 | 0x2977D `CMP [ESP+0x18],0`，為 0 才做受擊閃色與搖晃 |
| +0x04 | `crit_flag` | 0x29F95 清 0；暴擊骰成功 0x2A196 寫 1 | 0x2992A，非 0 時 DAC 閃白 |
| +0x08 | `poison_applied` | 0x29F9C 清 0；武器特效 `ITEM_SPECIAL_POISON` 的中毒骰成功 0x2A132 寫 1（在命中骰之前，未命中也可能成立） | 0x2989D，非 0 時 DAC 閃洋紅 |
| +0x0C | `reserved_0c` | 0x29FA3 清 0，本函式沒有其他寫入 | 劇本模式 0x29504 寫 0；本單位讀過的讀取點中沒有讀它 |
| +0x10 | `double_hit_flag` | 0x29FAA 清 0；武器特效 `ITEM_SPECIAL_DOUBLE_ATTACK` 時 0x2A140 寫 1 | 0x294DA，非 0 而且還沒用過時出手次數加 1 |
| +0x14 | `damage_value` | 0x29FB1 清 0；結尾 0x2A27E 以框架 [ESP+0x30] 的傷害覆寫（未命中時仍是 0x29F87 的 0） | 0x2972E 以它乘命中畫格數，逐步扣 HP |

六個欄位意義各不相同，依 src_conventions 宣告成具名欄位的 struct，不保留成 `uint32[6]`。欄位名沿用 `src/anim/anicine.c` 中那個匿名 struct 已有的名稱（`miss_flag`、`crit_flag`、`poison_applied`、`double_hit_flag`、`damage_value`），只把 `unused` 改成依位移命名的 `reserved_0c`；anicine.c 的區域變數改用這個型別，兩邊共用一個定義。

### 2. `tile_info`：fd2_read_tile_attribute_at_pos 第 3 個參數指向的 8 byte 區塊

fd2_read_tile_attribute_at_pos（0x12E38）在 0x12E46 把第 3 個參數載入 EDX，依序寫入：

| 位移 | 欄位 | 型別 | 依據 |
| --- | --- | --- | --- |
| +0 | `tile_id` | uint16 | 0x12E67 以 word 讀格 `battle_tile.tile_word`，0x12E6A `AND BH,0x3`（= `& 0x3FF`），0x12E76 寫 word；0x12E7D 以 MOVSX 擴展後 ×4 索引圖塊屬性表 |
| +2 | `tile_event` | uint16 | 0x12E6D 讀格 `battle_tile.flags`，0x12E70 `AND AL,0x1F`，0x12E72 `MOVZX AX,AL`，0x12E79 寫 word：格事件編號（object2_00053a4d 的結論；不是地形類別） |
| +4 | `attr` | `tile_attribute`（4 byte） | 0x12E8E-0x12EA2 把 `data_fd2_tile_attribute_flags_buffer_ptr` 中該圖塊的 4 byte 逐 byte 複製到 +4～+7，順序與 `tile_attribute` 的 +0～+3 相同（object2_00053a5d 的版面） |

+4～+7 是整筆 `tile_attribute` 的複本，所以以內嵌的 `tile_attribute` 欄位宣告，不攤成 4 個 byte 欄位。呼叫者讀回的位置與意義與這個版面相符：+0 當 `data_fd2_battle_scene_tile_gfx_ptr` 位移表的索引（0x1ADA5），+4 測位元 0x60（0x1229E、0x13A64、0x190DD），+5 是地形類別、索引地形修正表（0x2A07B、0x2A0C0、0x1EDA2、0x143EC），+6 是戰鬥動畫背景（0x28BAD）。

函式的第 3 個參數宣告成 `tile_info *info`：0x12E46 `MOV EDX,dword ptr [ESP+0x14]` 載入後，0x12E76、0x12E79 以 word、0x12E90-0x12EA2 以 byte 經 EDX 寫入上表的欄位。約 20 個呼叫點（11 個 .c 檔）傳入 `tile_info` 區域變數的位址，或轉型成 `tile_info *` 的 8 byte 區域陣列。

### 3. 新常數（battle.h）

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `BATTLE_TILE_ID_MASK` | 0x3FF | `battle_tile.tile_word` 的圖塊編號（低 10 bit）：0x12E6A `AND BH,0x3` 是編譯器對 `& 0x3FF` 的產物 |
| `BATTLE_TILE_EVENT_MASK` | 0x1F | `battle_tile.flags` 的格事件編號（低 5 bit）：0x12E70 `AND AL,0x1F` |
| `EQUIPPED_SLOT_NONE` | −1 | fd2_find_equipped_item_by_kind 找不到符合的已裝備格時的回傳值：0x1B868 `CMP EDX,0x8`／0x1B86B JGE 跳到 0x1B89E `MOV EAX,0xFFFFFFFF`。呼叫者全部以 `CMP EAX,-0x1` 檢查：0x1DF2C、0x1F15B（本單位）、0x14293（btl_aisc.c）、0x18DD9（menu.c） |
| `MELEE_DISTANCE` | 1 | 近身攻擊的距離：fd2_check_can_counter_attack 0x1F146 `ADD EAX,EDI`（abs(X 差)+abs(Y 差)）後 0x1F148 `CMP EAX,0x1`／JNZ，fd2_check_can_default_attack_target 0x1DF17-0x1DF1C 相同；兩個函式再以武器 `range_min`（道具效果項 +0xB）與同一個 1 比較：反擊要求等於 1（0x1F176-0x1F17D `CMP EAX,0x1`／JNZ），普通攻擊要求不大於 1（0x1DF47-0x1DF4E `CMP EAX,0x1`／JG，有號）。四處都是「這把武器打得到相鄰一格」這一條規則，用同一個名稱 |
| `WEAPON_POISON_TURNS_MIN` | 2 | 武器特效中毒的回合數下限：0x2A12C／0x1EE5A `ADD EDX,0x2` 後以 byte 寫進防守方 +0x25（`status_turns[STATUS_POISON]`，0x2A12F、0x1EE5D） |
| `WEAPON_POISON_TURNS_SPREAD` | 4 | 中毒回合數的取值個數：0x2A122／0x1EE50 `MOV EBX,0x4`，0x2A127-0x2A12A／0x1EE55-0x1EE58 `SAR EDX,0x1F`／`IDIV EBX` 有號取餘數；回合數因此是 2～5 |

各自一個 enum（`battle_tile_mask`、`equipped_slot_result`、`melee_rule`、`weapon_poison_rule`）：值的集合互不相干，不併進既有的 enum。中毒回合數不放進 common.h 的 `enum status_effect_rule`：那是別的單位已定的列舉，另開一個 enum 讓套用不必改既有的整行文字。

### 4. 沿用既有常數

| 寫法 | 位置 | 依據 |
| --- | --- | --- |
| `TEAM_PLAYER` | 攻擊方 +0x06 等於 2 才計算經驗值（0x2A209-0x2A210、0x1EFD2-0x1EFD9）；src/ 已是這個寫法 | `enum team` |
| `(int)JOB_BASIC_LAST`、`(int)JOB_ADVANCED_END` | 攻擊方 +0x20 有號 `> 8`（JLE）與 `< 0x19`（JL）：0x2A227-0x2A233、0x1EFF0-0x1EFFC | consts_job_id.md「交出的事項」的寫法 |
| `CHAR_DAKSE` | 0x1EFFE `MOVZX EDX,[EDI+0x8]`、0x1F002 `CMP EDX,0x1C`／JNZ：攻擊方 `char_id` 是達克塞時也加等級；與 consts_char_id 對 0x2A239 的決定相同 | `enum char_id` |
| `(int)INVENTORY_SLOT_COUNT` | 三個逐格迴圈的上限：0x1B868（fd2_find_equipped_item_by_kind，EDX）、0x1B7A7（fd2_recalculate_combat_stats，ESI）、0x114A0（fd2_recompute_runtime_char_total_stats，ESI），都是 `CMP reg,0x8` 接有號 JGE，迴圈內以 reg×2 + 0xA 取 `runtime_char.inventory` 的一格（0x1B86D-0x1B872、0x1B7AC-0x1B7B1、0x114A5-0x114AA） | `enum runtime_char_const` |
| `(int)FACING_UP` | fd2_compute_combat_bubble_screen_pos 0x1EC70 `MOVZX EAX,[EBX+0x3]`、0x1EC74 `CMP EAX,0x2`／0x1EC77 JGE（有號）：面向小於 `FACING_UP`（向下、向左）時氣泡放在上方 | runtime_char.md「交出的事項」 |
| `(int)SCREEN_WIDTH - 1` | 0x1EC8E `ADD EAX,0x6C`、0x1EC91 `CMP EAX,0x13F`／JLE：氣泡右緣超過畫面最右一欄時改往左放 | `enum screen_geometry` |
| `(int)SCREEN_HEIGHT - 1` | 0x1ECA5 `ADD EAX,0x25`、0x1ECA8 `CMP EAX,0xC7`／JLE：氣泡下緣不超過畫面最下一列才往下放 | `enum screen_geometry` |

所有出現在有號比較（JL／JLE／JG／JGE）中的 enum 常數在 src/ 都寫成 `(int)常數`，有號 `%`（IDIV，0x1EE58、0x2A12A）寫成 `(int)fd2_advance_rng_state() % WEAPON_POISON_TURNS_SPREAD`，被除數已轉成 `int`，enum 常數本來就是 `int`，除數不必轉型；比較中的 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。

### 5. 記憶體存取

fd2_deduct_caster_mp 的 M:0001cab7:R、M:0001cac1:W：0x1CAB0-0x1CAB5 算出 `[0x53A45]` + 第 1 個參數×0x50，0x1CAB7 `MOVZX EBX,word ptr [EAX+0x44]`、0x1CABF `SUB EBX,EDX`、0x1CAC1 `MOV word ptr [EAX+0x44],BX`，是 `runtime_char.mp_current`（src/ 已是這個寫法）。

## 型別、長度、邊界與依據

- `combat_hit_outcome`：6 個 `uint32`，大小 0x18。每個欄位都以 dword 寫入（0x29F8F-0x29FB1 的 `MOV dword ptr [ESI+n]`）、呼叫者以 dword 比較或乘法讀取（0x2977D、0x2992A、0x2989D、0x294DA 的 `CMP dword ptr`，0x2972E 的 `IMUL EDX,dword ptr`）。旗標只測 0／非 0，號性不影響；`damage_value` 在本函式是有號計算的結果（0x2A1B6 IDIV、0x2A1BC-0x2A1C0 小於 0 時歸 0），存入時已不小於 0，呼叫者以有號 IMUL 使用，宣告成 `uint32` 沿用 anicine.c 現有的寫法，不影響指令。
- `tile_info`：大小 8；`tile_id`、`tile_event` 以 word 寫（0x12E76、0x12E79）；`attr` 以 byte 逐一寫（0x12E90、0x12E96、0x12E9C、0x12EA2）。兩個 word 都是遮罩後的值，最高位為 0，號性不影響；宣告成 `uint16`。
- 兩個 struct 依 src_conventions 以 `#pragma pack(1)` 包住並寫 `ASSERT_OFFSET`／`ASSERT_SIZE`。欄位都在自然對齊的位移，pack(1) 不改版面。
- 常數都是整數常數，寫成 enum 常數；沒有任何儲存宣告成這些 enum，沒有 `/* enum X */` 註記，Ghidra 端新建 enum 的大小由 ghidra_apply.py 取放得下的最小大小。
- `EQUIPPED_SLOT_NONE` = −1：與 `uint32` 的 `weapon_slot` 以 `==` 比較時轉成 0xFFFFFFFF，與原本的字面相同（`CMP EAX,-0x1`）；`return EQUIPPED_SLOT_NONE;` 從回傳 `uint32` 的函式傳回 0xFFFFFFFF（0x1B89E）。
- `WEAPON_POISON_TURNS_MIN` 加在 `%` 的 int 結果上，兩者的和直接指定給 `uint8 status_turns[STATUS_POISON]`，編成 `ADD EDX,0x2` 後寫回 byte（0x1EE5A-0x1EE5D、0x2A12C-0x2A12F）。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節，「Ghidra 標籤」表是空的。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項（在 rebuild_info/records/data/ 以 `rest_battle_battle` 與本單位候選的 key、位址搜尋）：

1. consts_job_id.md「交出的事項」rest_battle_battle 一項（0x1EFF4、0x1EFF9、0x2A22B、0x2A230）：核對成立。四處都是攻擊方 `job_id`（0x1EFF0、0x2A227 的 MOVZX +0x20）與 8、0x19 的有號比較（JLE、JL），寫成 `(int)JOB_BASIC_LAST`、`(int)JOB_ADVANCED_END`。依據 0001eff0-0001effc、0002a227-0002a233。
2. consts_char_id.md「交出的事項」rest_battle_battle 一項（I:0002a239:1 已由該單位認領；0x2A216／0x2A21B 的 0x44 是 `UNIT_ID_BASE`）：核對成立；這兩筆都不在本單位的候選中，src/ 已是 `CHAR_DAKSE` 與 `UNIT_ID_BASE`，不處理。同一條件在 fd2_execute_attack_damage_calculation 的 0x1F002（本單位候選）照同樣寫成 `CHAR_DAKSE`。依據 0001effe-0001f005、0002a235-0002a23c。
3. consts_exp_level_rule.md「交出的事項」rest_battle_battle 一項（I:0001f007:1、I:0002a23e:1 已由該單位認領為 `ADVANCED_JOB_LEVEL_BONUS`）：核對成立，這兩筆不在本單位的候選中，src/ 已是該寫法，不處理。依據 0001f007、0002a23e。
4. runtime_char.md「交出的事項」中 I:0001ec74:1 一項（寫 `FACING_UP`）：核對成立。0x1EC74 是有號比較（JGE），寫成 `rc->facing < (int)FACING_UP`。依據 0001ec70-0001ec77。
5. runtime_char.md「交出的事項」中 inventory_slot 分工一項（`INVENTORY_SLOT_COUNT` 是 0x1B7A7 的迴圈上限）：核對成立，三個迴圈上限（0x1B868、0x1B7A7、0x114A0）都寫成 `(int)INVENTORY_SLOT_COUNT`。依據 0001b868-0001b86b、0001b7a7-0001b7aa、000114a0-000114a3。
6. object2_00053a4d.md「交出的事項」（給持有格旗標與 tile word 遮罩紀錄的單位：0x12E70 的 0x1F、0x12E6A 的 0x3FF 適合訂成遮罩常數）：核對成立，訂成 `BATTLE_TILE_EVENT_MASK`、`BATTLE_TILE_ID_MASK`。同一份交出事項列的 0x4DC1B、0x4DC24 是 rest_save_save 的候選，見「交出的事項」。依據 00012e67-00012e79。
7. object2_00053a5d.md「交出的事項」給第 36 張的一項（fd2_read_tile_attribute_at_pos 的輸出區塊 +4～+7 與 `tile_attribute` 同序，可以欄位存取）：核對成立，本單位把輸出區塊訂成 `tile_info`（`attr` 欄位是 `tile_attribute`），函式內的寫入改成欄位寫法；區域變數名 `terrain_byte` 與標頭的 terrain class 仍屬第 36 張。依據 00012e8e-00012ea2。
8. spell_effect.md 給 rest_battle_battle 的一項（M:0001cabb:R 已由該單位認領為 `spell_effect.mp_cost`）：不在本單位的候選中，不處理。
9. inventory_slot.md 給 rest_battle_battle 的一項（I:000114ad:1 已由該單位認領為 `SLOT_EQUIPPED`）：不在本單位的候選中，不處理。
10. item_effect.md 認領的 I:0001ee17:1、I:0001ee29:1、I:0002a0f0:1、I:0002a0ff:1、I:0002a13b:1（`special_type` 的比較值）：不在本單位的候選中，src/ 已是 `ITEM_SPECIAL_*`，不處理。
11. object2_000521b3.md 給 rest_battle_battle 的一項（暴擊率表以 `job_id − 1` 索引，職業 0x00 會讀到表前一個 byte）：屬於逐函式改寫時的相鄰性問題，不是本單位的資料定義；0x2A00F-0x2A013、0x1ED3C 的 `DEC` 已在 src/ 寫成 `- 1`，本單位不改，留給該紀錄指定的改寫。

## 重大翻案

- src/battle/battle.c fd2_compute_combat_bubble_screen_pos 的標頭註解把「面向小於 2」說成向下或向右、「大於等於 2」說成向上或向左；實際上面向 1 是向左、3 是向右（`enum facing`），所以氣泡放在上方的是向下、向左，放在下方的是向上、向右（0x1EC70-0x1EC77）。

## 交出的事項

- **rest_battle_btl_aisc**：I:00014293:1（fd2_ai_score_physical_attack，0x1428B CALL 0x1B83D 後 0x14293 `CMP EAX,-0x1`／0x14296 JZ）是 fd2_find_equipped_item_by_kind 的「找不到」回傳值，已由本紀錄認領為 `EQUIPPED_SLOT_NONE`（「個別決定」），src/battle/btl_aisc.c 的修改也在本紀錄的「套用」。該單位設計時以「→ rest_battle_battle」退回。
- **rest_ui_menu_menu**：I:00018dd9:1（fd2_player_inline_action_menu_dispatch，0x18DD1 CALL 0x1B83D 後 0x18DD9 `CMP EAX,-0x1`／0x18DDC JNZ）是同一個回傳哨兵值，已由本紀錄認領為 `EQUIPPED_SLOT_NONE`（「個別決定」），src/ui_menu/menu.c 第 519 行的修改在本紀錄的「套用」。該單位設計時不要再處理這筆，也不要改這一行。
- **rest_save_save**：fd2_battle_reset_tile_transient_state 的 I:0004dc1b:1（格 +2 byte 保留低 5 bit 的 0x1F）與 I:0004dc24:1（格 +1 byte 保留圖塊編號高 2 bit 的 0x03）與本單位 0x12E70、0x12E6A 是同一組欄位遮罩；請讀 asm 後沿用 `BATTLE_TILE_EVENT_MASK`，0x03 是 `BATTLE_TILE_ID_MASK` 的高 byte（`BATTLE_TILE_ID_MASK >> 8`），寫法由該單位依 src/save/save.c 的運算決定。本單位沒有讀 0x4DC18-0x4DC27 的 asm。
- **rest_util_pathfnd**（或持有 src/util/pathfnd.c `attr_word & 0x3FF` 紀錄的單位）：那裡的 0x3FF 若是 `battle_tile.tile_word` 的圖塊編號遮罩，可沿用 `BATTLE_TILE_ID_MASK`（object3_00060000.md 記錄該寫法保留了字面）；本單位沒有讀那一段的 asm。
- **第 36 張（逐函式改寫）**：
  - fd2_read_tile_attribute_at_pos 的約 20 個呼叫者（src/anim/anicine.c、anispell.c、aniwalk.c，src/battle/battle.c、btl_aisc.c、btl_aitg.c、btl_turn.c，src/field/chevt2.c，src/gfx/rndstat.c，src/input/input.c，src/spell/spellcin.c，src/ui_menu/menufld.c）以 `uint8[8]` 區域陣列與 `[4]`／`[5]`／`[6]`、`*(uint16 *)(buf + 2)` 讀回，可改成 `tile_info` 區域變數與欄位存取，函式的第 3 個參數同時改成 `tile_info *`（Ghidra 參數型別一起改）。依據 00012e46-00012ea2。
  - src/battle/battle.c 標頭註解：fd2_compute_combat_bubble_screen_pos 的面向描述（見「重大翻案」，0x1EC70-0x1EC77）；fd2_calculate_combat_hit_outcome 的「Output[0..5]」改成 `combat_hit_outcome` 的欄位；fd2_check_can_counter_attack 與 fd2_check_can_default_attack_target 的「kind 0 = physical」改成 `EQUIP_CLASS_WEAPON`、距離與射程改用 `MELEE_DISTANCE` 的說法；fd2_find_equipped_item_by_kind 的回傳說明改用 `EQUIPPED_SLOT_NONE`（0x1B89E）。
  - src/anim/anicine.c fd2_execute_combat_hit_cinematic 的標頭註解「outcome block (miss/crit/poison/reserved/double-hit/damage)」可改成 `combat_hit_outcome`。

## 套用

本設計只新增型別與常數、把字面值換成同值的常數、把以位址傳出的區塊改成 struct 欄位存取，不改任何運算。FD2.EXE 應逐 byte 不變（`apply.py gate` 為 identical）；任何一項使 FD2.EXE 改變時還原那一項並回報 blocked，不自行改寫。行號以 HEAD 為準，每一行都以寫出的原文定位；已移動時以「函式名加原文」定位，只改本紀錄指明的部分。本紀錄不依賴任何其他未 commit 單位。

### 1. src/include/battle.h

(a) 在 HEAD 已有的一行 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */` 之前插入下面這一段（段後空一行；檔中已有這一段就確認逐字相同後跳過，不同就停下回報 blocked）：

```c
/* Masks of the battle_tile fields that fd2_read_tile_attribute_at_pos
 * extracts. */
enum battle_tile_mask {
    BATTLE_TILE_ID_MASK    = 0x3FF, /* battle_tile.tile_word: tile id */
    BATTLE_TILE_EVENT_MASK = 0x1F   /* battle_tile.flags: tile event number (0 = none) */
};

/* tile_info -- what fd2_read_tile_attribute_at_pos stores for one map
 * position: the tile id and the tile event number of the battle_tile, then a
 * copy of the tile_attribute record of that tile id. */
#pragma pack(1)

typedef struct {
    uint16         tile_id;     /* +0  battle_tile.tile_word & BATTLE_TILE_ID_MASK */
    uint16         tile_event;  /* +2  battle_tile.flags & BATTLE_TILE_EVENT_MASK */
    tile_attribute attr;        /* +4  copy of data_fd2_tile_attribute_flags_buffer_ptr[tile_id] */
} tile_info;

ASSERT_OFFSET(tile_info, tile_id,    0);
ASSERT_OFFSET(tile_info, tile_event, 2);
ASSERT_OFFSET(tile_info, attr,       4);
ASSERT_SIZE(tile_info, 8);

#pragma pack()

```

(b) 在 HEAD 已有的一行 `/* ---- globals ---- */` 之前插入下面這一段（段後空一行；已有就確認逐字相同後跳過，不同就停下回報 blocked）：

```c
/* Value fd2_find_equipped_item_by_kind returns when no equipped item of the
 * requested class is found. */
enum equipped_slot_result {
    EQUIPPED_SLOT_NONE = -1
};

/* Melee rule of fd2_check_can_counter_attack and
 * fd2_check_can_default_attack_target: the two units are orthogonally
 * adjacent (Manhattan distance MELEE_DISTANCE), and the weapon's range_min
 * must equal it (counter-attack) or not exceed it (default attack). */
enum melee_rule {
    MELEE_DISTANCE = 1
};

/* Poison of a weapon with special_type ITEM_SPECIAL_POISON: the defender's
 * status_turns[STATUS_POISON] is set to WEAPON_POISON_TURNS_MIN +
 * rng % WEAPON_POISON_TURNS_SPREAD, i.e. 2 to 5 turns. */
enum weapon_poison_rule {
    WEAPON_POISON_TURNS_MIN    = 2,
    WEAPON_POISON_TURNS_SPREAD = 4
};

/* combat_hit_outcome -- one physical strike, pre-computed by
 * fd2_calculate_combat_hit_outcome and played out frame by frame by
 * fd2_execute_combat_hit_cinematic. */
#pragma pack(1)

typedef struct {
    uint32 miss_flag;        /* +0x00  1 until the hit roll succeeds */
    uint32 crit_flag;        /* +0x04  1 = critical hit (white DAC flash) */
    uint32 poison_applied;   /* +0x08  1 = the weapon poisoned the defender, rolled before the hit roll (magenta DAC flash) */
    uint32 reserved_0c;      /* +0x0C  always written 0 */
    uint32 double_hit_flag;  /* +0x10  1 = the weapon strikes twice */
    uint32 damage_value;     /* +0x14  HP damage, 0 on a miss; drained across the hit frames */
} combat_hit_outcome;

ASSERT_OFFSET(combat_hit_outcome, miss_flag,       0x00);
ASSERT_OFFSET(combat_hit_outcome, crit_flag,       0x04);
ASSERT_OFFSET(combat_hit_outcome, poison_applied,  0x08);
ASSERT_OFFSET(combat_hit_outcome, reserved_0c,     0x0C);
ASSERT_OFFSET(combat_hit_outcome, double_hit_flag, 0x10);
ASSERT_OFFSET(combat_hit_outcome, damage_value,    0x14);
ASSERT_SIZE(combat_hit_outcome, 0x18);

#pragma pack()

```

(c) 第 205 行 `void fd2_calculate_combat_hit_outcome(uint32 attacker_idx, uint32 defender_idx, uint32 *outcome_out_ptr);` → `void fd2_calculate_combat_hit_outcome(uint32 attacker_idx, uint32 defender_idx, combat_hit_outcome *outcome);`

### 2. src/battle/battle.c

fd2_calculate_combat_hit_outcome：

- 第 277 行 `                                       uint32 *outcome_out_ptr)` → `                                       combat_hit_outcome *outcome)`
- 第 304～309 行依序換成：
  - `    outcome_out_ptr[0] = 1;` → `    outcome->miss_flag = 1;`
  - `    outcome_out_ptr[1] = 0;` → `    outcome->crit_flag = 0;`
  - `    outcome_out_ptr[2] = 0;` → `    outcome->poison_applied = 0;`
  - `    outcome_out_ptr[3] = 0;` → `    outcome->reserved_0c = 0;`
  - `    outcome_out_ptr[4] = 0;` → `    outcome->double_hit_flag = 0;`
  - `    outcome_out_ptr[5] = 0;` → `    outcome->damage_value = 0;`
- 第 361 行 `                (uint8)((int)rng_val % 4) + 2;` → `                (uint8)((int)rng_val % (int)WEAPON_POISON_TURNS_SPREAD) + WEAPON_POISON_TURNS_MIN;`
- 第 362 行 `            outcome_out_ptr[2] = 1;` → `            outcome->poison_applied = 1;`
- 第 365 行 `        outcome_out_ptr[4] = 1;` → `        outcome->double_hit_flag = 1;`
- 第 371 行 `        outcome_out_ptr[0] = 0;` → `        outcome->miss_flag = 0;`
- 第 376 行 `            outcome_out_ptr[1] = 1;` → `            outcome->crit_flag = 1;`
- 第 396 行 `        if ((pAttacker[0x20] > 8 && pAttacker[0x20] < 0x19)` → `        if ((pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END)`
- 第 410 行 `    outcome_out_ptr[5] = damage;` → `    outcome->damage_value = damage;`

fd2_compute_combat_bubble_screen_pos：

- 第 476 行 `    if (rc->facing < 2) {` → `    if (rc->facing < (int)FACING_UP) {`
- 第 483 行 `        if (*(int32 *)out_xy_ptr + 0x6C > 0x13F) {` → `        if (*(int32 *)out_xy_ptr + 0x6C > (int)SCREEN_WIDTH - 1) {`
- 第 488 行 `        if (*(int32 *)(out_xy_ptr + 4) + 0x25 <= 0xC7) {` → `        if (*(int32 *)(out_xy_ptr + 4) + 0x25 <= (int)SCREEN_HEIGHT - 1) {`

fd2_read_tile_attribute_at_pos（函式標頭與區域變數不動）：

- 第 586 行 `    sprite_idx = *(uint16 *)(tile_meta_addr + 4) & 0x3FF;` → `    sprite_idx = *(uint16 *)(tile_meta_addr + 4) & BATTLE_TILE_ID_MASK;`
- 第 588 行 `    *(uint16 *)out_buf = sprite_idx;` → `    ((tile_info *)out_buf)->tile_id = sprite_idx;`
- 第 589 行 `    *(uint16 *)(out_buf + 2) = (uint16)(terrain_byte & 0x1F);` → `    ((tile_info *)out_buf)->tile_event = (uint16)(terrain_byte & BATTLE_TILE_EVENT_MASK);`
- 第 592 行 `    *(uint8 *)(out_buf + 4) = *(uint8 *)attr_ptr;` → `    ((tile_info *)out_buf)->attr.flags = *(uint8 *)attr_ptr;`
- 第 593 行 `    *(uint8 *)(out_buf + 5) = *(uint8 *)(attr_ptr + 1);` → `    ((tile_info *)out_buf)->attr.terrain_class = *(uint8 *)(attr_ptr + 1);`
- 第 594 行 `    *(uint8 *)(out_buf + 6) = *(uint8 *)(attr_ptr + 2);` → `    ((tile_info *)out_buf)->attr.cinematic_terrain = *(uint8 *)(attr_ptr + 2);`
- 第 595 行 `    *(uint8 *)(out_buf + 7) = *(uint8 *)(attr_ptr + 3);` → `    ((tile_info *)out_buf)->attr.reserved_03 = *(uint8 *)(attr_ptr + 3);`

迴圈上限：

- 第 633 行（fd2_recompute_runtime_char_total_stats）`    for (slot_iter = 0; (int)slot_iter < 8; slot_iter = slot_iter + 1) {` → `    for (slot_iter = 0; (int)slot_iter < (int)INVENTORY_SLOT_COUNT; slot_iter = slot_iter + 1) {`
- 第 675 行（fd2_recalculate_combat_stats）同一行原文，同樣換成 `(int)INVENTORY_SLOT_COUNT`。
- 第 1004 行（fd2_find_equipped_item_by_kind）`    for (slot_iter = 0; (int)slot_iter < 8; slot_iter = slot_iter + 1) {` 同樣換成 `(int)INVENTORY_SLOT_COUNT`。

fd2_check_can_counter_attack：

- 第 733 行 `    if (dx_dist + dy_dist != 1) {` → `    if (dx_dist + dy_dist != MELEE_DISTANCE) {`
- 第 737 行 `    if (weapon_slot == 0xffffffff) {` → `    if (weapon_slot == EQUIPPED_SLOT_NONE) {`
- 第 742 行 `    if (weapon_entry[0xb] != 1) {` → `    if (weapon_entry[0xb] != (int)MELEE_DISTANCE) {`

fd2_check_can_default_attack_target：

- 第 779 行 `    if (dx_dist + dy_dist != 1) {` → `    if (dx_dist + dy_dist != MELEE_DISTANCE) {`
- 第 783 行 `    if (weapon_slot == 0xffffffff) {` → `    if (weapon_slot == EQUIPPED_SLOT_NONE) {`
- 第 788 行 `    if (weapon_entry[0xb] > 1) {` → `    if (weapon_entry[0xb] > (int)MELEE_DISTANCE) {`

fd2_execute_attack_damage_calculation：

- 第 920 行 `                (uint8)((int)rng_val % 4) + 2;` → `                (uint8)((int)rng_val % (int)WEAPON_POISON_TURNS_SPREAD) + WEAPON_POISON_TURNS_MIN;`
- 第 968 行 `        if ((pAttacker[0x20] > 8 && pAttacker[0x20] < 0x19)` → `        if ((pAttacker[0x20] > (int)JOB_BASIC_LAST && pAttacker[0x20] < (int)JOB_ADVANCED_END)`
- 第 969 行 `            || pAttacker[8] == 0x1c) {` → `            || pAttacker[8] == CHAR_DAKSE) {`

fd2_find_equipped_item_by_kind：

- 第 1013 行 `    return 0xffffffff;` → `    return EQUIPPED_SLOT_NONE;`

### 3. src/anim/anicine.c（fd2_execute_combat_hit_cinematic）

- 第 748～758 行（從 `    /* fd2_calculate_combat_hit_outcome writes 6 consecutive dwords through the` 到 `    } oc;` 共 11 行，即註解三行與匿名 struct 的宣告）整段換成一行 `    combat_hit_outcome oc;`
- 第 826 行 `                                             (uint32 *)&oc);` → `                                             &oc);`
- 第 838 行 `            oc.unused = 0;` → `            oc.reserved_0c = 0;`
- 其他 `oc.` 欄位名（`miss_flag`、`crit_flag`、`poison_applied`、`double_hit_flag`、`damage_value`）與新 struct 相同，不改。

### 4. 其他呼叫者

- src/battle/btl_aisc.c 第 501 行（fd2_ai_score_physical_attack）`    if (slot == 0xFFFFFFFF) return 0;` → `    if (slot == EQUIPPED_SLOT_NONE) return 0;`
- src/ui_menu/menu.c 第 519 行（fd2_player_inline_action_menu_dispatch）`    if (weapon_slot == 0xffffffff) {` → `    if (weapon_slot == EQUIPPED_SLOT_NONE) {`

### 5. 檢查

- 每個 `.c` 只 include `fd2.h`，battle.h 已 include common.h，新段落用到的 `tile_attribute` 定義在插入點之前；anicine.c、btl_aisc.c、menu.c 經 fd2.h 取得 battle.h，不需新增 include。
- tests/：tests/emu/fd2_calculate_combat_hit_outcome.md 只以函式名與 `arg buf` 描述第 3 個參數，不引用參數名或型別；tests/ 的原始碼沒有引用改動的名稱，不需修改。
- 建置後 FD2.EXE 應與套用前逐 byte 相同。特別注意 fd2_execute_combat_hit_cinematic 的堆疊框架（`oc` 改成 pack(1) 的 typedef 後，區塊應仍在 [ESP+0x18]，0x2977D、0x29504）與 fd2_read_tile_attribute_at_pos 的寫入順序（0x12E76-0x12EA2）；不同就還原並回報 blocked。

Ghidra 的 `battle_tile_mask`、`equipped_slot_result`、`melee_rule`、`weapon_poison_rule` 四個 enum 與 `tile_info`、`combat_hit_outcome` 兩個 struct（`/fd2/battle`）由 `ghidra_apply.py` 依 header 建立。fd2_calculate_combat_hit_outcome 的原型改了指標參數型別，腳本只套 `/* enum X */` 參數，所以參數型別列在下面。

### 手動

- fd2_calculate_combat_hit_outcome（0x29F72）第 3 個參數：型別改成 `combat_hit_outcome *`（/fd2/battle 的 `combat_hit_outcome`，ghidra_apply.py 建立後），名稱改成 `outcome`。仍是 4 byte 的堆疊參數（0x29F83 `MOV ESI,[ESP+0x58]`），storage 與呼叫慣例不變；改完以 `get_function_signature` 或反編譯確認呼叫慣例仍是原本的 stack 參數。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_find_equipped_item_by_kind | 0xffffffff | 3 | EQUIPPED_SLOT_NONE | 0001b868-0001b86b, 0001b89e-0001b8a5, 0001df2c-0001df2f, 0001f15b-0001f15e | fd2_find_equipped_item_by_kind 找不到符合的已裝備格時的回傳值 −1 |
| expr:INT_ADD | 0x1 | 2 | MELEE_DISTANCE | 0001df17-0001df1c, 0001f146-0001f14b | abs(X 差)+abs(Y 差) 必須等於 1：近身攻擊的距離 |
| expr:INT_SREM | 0x2 | 2 | WEAPON_POISON_TURNS_MIN | 0001ee58-0001ee5d, 0002a12a-0002a12f | 武器中毒回合數的下限，加在亂數 % 4 上寫進 status_turns[STATUS_POISON] |
| m:b:ptr:f:runtime_char[]+0x20 | 0x8 | 2 | (int)JOB_BASIC_LAST | 0001eff0-0001eff7, 0002a227-0002a22e | 攻擊方 job_id 有號大於 8（進階職業下界），經驗值除數加等級 |
| m:b:ptr:f:runtime_char[]+0x20 | 0x19 | 2 | (int)JOB_ADVANCED_END | 0001eff9-0001effc, 0002a230-0002a233 | 攻擊方 job_id 有號小於 0x19（進階職業上界，不含） |
| m:b:ptr:f:runtime_char[]+0x6 | 0x2 | 2 | TEAM_PLAYER | 0001efd2-0001efd9, 0002a209-0002a210 | 攻擊方是玩家方才計算經驗值 |
| m:b:ret:fd2_get_item_effect_entry+0xb | 0x1 | 2 | (int)MELEE_DISTANCE | 0001df47-0001df4e, 0001f176-0001f17d | 武器 range_min 與近身距離比較：反擊要求等於、普通攻擊要求不大於（有號 JG） |
| m:g:data_fd2_battle_job_crit_rate_table[] | 0x4 | 2 | (int)WEAPON_POISON_TURNS_SPREAD | 0001ee50-0001ee58, 0002a122-0002a12a | 武器中毒回合數的取值個數，亂數有號取餘數的除數 |
| local:fd2_find_equipped_item_by_kind:slot_iter | 0x8 | 1 | (int)INVENTORY_SLOT_COUNT | 0001b863-0001b872 | 逐格迴圈上限（有號 JGE） |
| local:fd2_recalculate_combat_stats:slot_iter | 0x8 | 1 | (int)INVENTORY_SLOT_COUNT | 0001b7a2-0001b7b1 | 逐格迴圈上限（有號 JGE） |
| local:fd2_recompute_runtime_char_total_stats:slot_iter | 0x8 | 1 | (int)INVENTORY_SLOT_COUNT | 0001149b-000114aa | 逐格迴圈上限（有號 JGE） |
| m:b:param:fd2_compute_combat_bubble_screen_pos#0+0x0 | 0x13f | 1 | (int)SCREEN_WIDTH - 1 | 0001ec8c-0001ec98 | 氣泡右緣與畫面最右一欄比較（有號 JLE） |
| m:b:param:fd2_compute_combat_bubble_screen_pos#0+0x4 | 0xc7 | 1 | (int)SCREEN_HEIGHT - 1 | 0001eca2-0001ecb5 | 氣泡下緣與畫面最下一列比較（有號 JLE） |
| m:b:ptr:f:runtime_char[]+0x3 | 0x2 | 1 | (int)FACING_UP | 0001ec70-0001ec77 | 面向小於向上（向下、向左）時氣泡放在角色上方（有號 JGE） |
| m:b:ptr:f:runtime_char[]+0x8 | 0x1c | 1 | CHAR_DAKSE | 0001effe-0001f005 | 攻擊方 char_id 是達克塞時也加等級，與 0x2A239 相同 |
| m:f:battle_tile.flags | 0x1f | 1 | BATTLE_TILE_EVENT_MASK | 00012e6d-00012e79 | 格事件編號遮罩 |
| m:f:battle_tile.tile_word | 0x3 | 1 | BATTLE_TILE_ID_MASK | 00012e67-00012e76 | 圖塊編號遮罩 0x3FF（編譯器只對高 byte AND 0x3） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00029f8f:W | combat_hit_outcome.miss_flag | 進入時預設 1（0x29F83 ESI = 第 3 個參數） |
| M:00029f95:W | combat_hit_outcome.crit_flag | 進入時清 0 |
| M:00029f9c:W | combat_hit_outcome.poison_applied | 進入時清 0 |
| M:00029fa3:W | combat_hit_outcome.reserved_0c | 進入時清 0，本函式沒有其他寫入 |
| M:00029faa:W | combat_hit_outcome.double_hit_flag | 進入時清 0 |
| M:00029fb1:W | combat_hit_outcome.damage_value | 進入時清 0 |
| M:0002a132:W | combat_hit_outcome.poison_applied | 中毒骰成功寫 1 |
| M:0002a140:W | combat_hit_outcome.double_hit_flag | 武器特效連擊寫 1 |
| M:0002a168:W | combat_hit_outcome.miss_flag | 命中時清 0 |
| M:0002a196:W | combat_hit_outcome.crit_flag | 暴擊骰成功寫 1 |
| M:0002a27e:W | combat_hit_outcome.damage_value | 結尾寫入傷害值 |
| M:00012e76:W | tile_info.tile_id | 遮罩後的圖塊編號（word） |
| M:00012e79:W | tile_info.tile_event | 遮罩後的格事件編號（word） |
| M:00012e90:W | tile_info.attr.flags | 圖塊屬性項 +0 的複本 |
| M:00012e96:W | tile_info.attr.terrain_class | 圖塊屬性項 +1 的複本 |
| M:00012e9c:W | tile_info.attr.cinematic_terrain | 圖塊屬性項 +2 的複本 |
| M:00012ea2:W | tile_info.attr.reserved_03 | 圖塊屬性項 +3 的複本 |
| M:0001cab7:R | runtime_char.mp_current | 施法者目前 MP（word 讀） |
| M:0001cac1:W | runtime_char.mp_current | 扣掉 MP 消耗後以 word 寫回，沒有下限檢查 |
| I:00014293:1 | EQUIPPED_SLOT_NONE | 不在本單位候選中（rest_battle_btl_aisc 的候選）：fd2_ai_score_physical_attack 0x14293 `CMP EAX,-0x1` 檢查 fd2_find_equipped_item_by_kind 的回傳值 |
| I:00018dd9:1 | EQUIPPED_SLOT_NONE | 不在本單位候選中（rest_ui_menu_menu 的候選）：fd2_player_inline_action_menu_dispatch 0x18DD9 `CMP EAX,-0x1` 檢查 fd2_find_equipped_item_by_kind 的回傳值 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000114a0:1 | (int)INVENTORY_SLOT_COUNT | 逐格迴圈上限（有號 JGE） |
| I:00012e6a:1 | BATTLE_TILE_ID_MASK | 圖塊編號遮罩 0x3FF（編譯器只對高 byte AND 0x3） |
| I:00012e70:1 | BATTLE_TILE_EVENT_MASK | 格事件編號遮罩 |
| M:00012e76:W | tile_info.tile_id | 遮罩後的圖塊編號（word） |
| M:00012e79:W | tile_info.tile_event | 遮罩後的格事件編號（word） |
| M:00012e90:W | tile_info.attr.flags | 圖塊屬性項 +0 的複本 |
| M:00012e96:W | tile_info.attr.terrain_class | 圖塊屬性項 +1 的複本 |
| M:00012e9c:W | tile_info.attr.cinematic_terrain | 圖塊屬性項 +2 的複本 |
| M:00012ea2:W | tile_info.attr.reserved_03 | 圖塊屬性項 +3 的複本 |
| I:00014293:1 | EQUIPPED_SLOT_NONE | 不在本單位候選中（rest_battle_btl_aisc 的候選）：fd2_ai_score_physical_attack 0x14293 `CMP EAX,-0x1` 檢查 fd2_find_equipped_item_by_kind 的回傳值 |
| I:00018dd9:1 | EQUIPPED_SLOT_NONE | 不在本單位候選中（rest_ui_menu_menu 的候選）：fd2_player_inline_action_menu_dispatch 0x18DD9 `CMP EAX,-0x1` 檢查 fd2_find_equipped_item_by_kind 的回傳值 |
| I:0001b7a7:1 | (int)INVENTORY_SLOT_COUNT | 逐格迴圈上限（有號 JGE） |
| I:0001b868:1 | (int)INVENTORY_SLOT_COUNT | 逐格迴圈上限（有號 JGE） |
| I:0001b89e:1 | EQUIPPED_SLOT_NONE | fd2_find_equipped_item_by_kind 找不到符合的已裝備格時的回傳值 −1 |
| M:0001cab7:R | runtime_char.mp_current | 施法者目前 MP（word 讀） |
| M:0001cac1:W | runtime_char.mp_current | 扣掉 MP 消耗後以 word 寫回，沒有下限檢查 |
| I:0001df19:1 | MELEE_DISTANCE | abs(X 差)+abs(Y 差) 必須等於 1：近身攻擊的距離 |
| I:0001df2c:1 | EQUIPPED_SLOT_NONE | fd2_find_equipped_item_by_kind 找不到符合的已裝備格時的回傳值 −1 |
| I:0001df4b:1 | (int)MELEE_DISTANCE | 武器 range_min 與近身距離比較：反擊要求等於、普通攻擊要求不大於（有號 JG） |
| I:0001ec74:1 | (int)FACING_UP | 面向小於向上（向下、向左）時氣泡放在角色上方（有號 JGE） |
| I:0001ec91:1 | (int)SCREEN_WIDTH - 1 | 氣泡右緣與畫面最右一欄比較（有號 JLE） |
| I:0001eca8:1 | (int)SCREEN_HEIGHT - 1 | 氣泡下緣與畫面最下一列比較（有號 JLE） |
| I:0001ee50:1 | WEAPON_POISON_TURNS_SPREAD | 武器中毒回合數的取值個數，亂數有號取餘數的除數 |
| I:0001ee5a:1 | WEAPON_POISON_TURNS_MIN | 武器中毒回合數的下限，加在亂數 % 4 上寫進 status_turns[STATUS_POISON] |
| I:0001efd6:1 | TEAM_PLAYER | 攻擊方是玩家方才計算經驗值 |
| I:0001eff4:1 | JOB_BASIC_LAST | 攻擊方 job_id 有號大於 8（進階職業下界），經驗值除數加等級 |
| I:0001eff9:1 | JOB_ADVANCED_END | 攻擊方 job_id 有號小於 0x19（進階職業上界，不含） |
| I:0001f002:1 | CHAR_DAKSE | 攻擊方 char_id 是達克塞時也加等級，與 0x2A239 相同 |
| I:0001f148:1 | MELEE_DISTANCE | abs(X 差)+abs(Y 差) 必須等於 1：近身攻擊的距離 |
| I:0001f15b:1 | EQUIPPED_SLOT_NONE | fd2_find_equipped_item_by_kind 找不到符合的已裝備格時的回傳值 −1 |
| I:0001f17a:1 | (int)MELEE_DISTANCE | 武器 range_min 與近身距離比較：反擊要求等於、普通攻擊要求不大於（有號 JG） |
| M:00029f8f:W | combat_hit_outcome.miss_flag | 進入時預設 1（0x29F83 ESI = 第 3 個參數） |
| M:00029f95:W | combat_hit_outcome.crit_flag | 進入時清 0 |
| M:00029f9c:W | combat_hit_outcome.poison_applied | 進入時清 0 |
| M:00029fa3:W | combat_hit_outcome.reserved_0c | 進入時清 0，本函式沒有其他寫入 |
| M:00029faa:W | combat_hit_outcome.double_hit_flag | 進入時清 0 |
| M:00029fb1:W | combat_hit_outcome.damage_value | 進入時清 0 |
| I:0002a122:1 | (int)WEAPON_POISON_TURNS_SPREAD | 武器中毒回合數的取值個數，亂數有號取餘數的除數 |
| I:0002a12c:1 | WEAPON_POISON_TURNS_MIN | 武器中毒回合數的下限，加在亂數 % 4 上寫進 status_turns[STATUS_POISON] |
| M:0002a132:W | combat_hit_outcome.poison_applied | 中毒骰成功寫 1 |
| M:0002a140:W | combat_hit_outcome.double_hit_flag | 武器特效連擊寫 1 |
| M:0002a168:W | combat_hit_outcome.miss_flag | 命中時清 0 |
| M:0002a196:W | combat_hit_outcome.crit_flag | 暴擊骰成功寫 1 |
| I:0002a20d:1 | TEAM_PLAYER | 攻擊方是玩家方才計算經驗值 |
| I:0002a22b:1 | (int)JOB_BASIC_LAST | 攻擊方 job_id 有號大於 8（進階職業下界），經驗值除數加等級 |
| I:0002a230:1 | (int)JOB_ADVANCED_END | 攻擊方 job_id 有號小於 0x19（進階職業上界，不含） |
| M:0002a27e:W | combat_hit_outcome.damage_value | 結尾寫入傷害值 |
