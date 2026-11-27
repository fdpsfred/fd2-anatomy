# rest_battle_btl_aisc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/battle/btl_aisc.c 的四個 AI 計分函式中還沒有歸宿的 25 筆必要候選：17 筆立即數與 8 筆 `runtime_char` 欄位存取。設計分成五部分。

**1. AI 每目標分數（加進 battle.h 既有的 `enum ai_action_score`）。** `fd2_score_spell_candidate`（0x15B77）與 `fd2_score_item_candidate`（0x15880）把每個受影響目標的分數加總（EDI），總分寫進 `data_fd2_battle_ai_best_spell_score`／`data_fd2_battle_ai_best_item_score`，再與 `AI_SCORE_ACTION_THRESHOLD` 比較，與已有的 `AI_SCORE_SPELL_BUFF_TARGET`、`AI_SCORE_SPELL_AILMENT_TARGET`、`AI_SCORE_PHYSICAL_HIT`、`AI_SCORE_PHYSICAL_KO` 是同一套分數（params_battle_btl_aitg.md「## 交出的事項」也建議加進這個 enum）。逐筆讀 asm 後新增 10 個成員：

| 成員 | 值 | asm | 規則 |
| --- | --- | --- | --- |
| `AI_SCORE_SPELL_DAMAGE_TARGET` | 8 | 0x15C0E-0x15C15 `JGE` 成立 → 0x15BAF | 攻擊法術（編號 < 0xD）：目標目前 HP 不小於法術傷害（打不倒） |
| `AI_SCORE_SPELL_KO_TARGET` | 0x18 | 0x15C15 不成立 → 0x15C17 | 攻擊法術：目標目前 HP 小於法術傷害（可打倒）；之後兩者在 0x15BB7-0x15BCE 對 `char_id` 為 0 的目標乘 1.5 |
| `AI_SCORE_SPELL_HEAL_LOW_TARGET` | 8 | 0x15C89-0x15CA6 | 回復法術（0xD～0x10）：hp_max/3（`IDIV`）大於目前 HP |
| `AI_SCORE_SPELL_HEAL_HALF_TARGET` | 3 | 0x15C30-0x15C41 | 回復法術：不符合上一條、但 hp_max/2 大於目前 HP；之後 0x15C53-0x15C59 依 `ai_class` 位元 0 乘 2 |
| `AI_SCORE_SPELL_CURE_TARGET` | 6 | 0x15CEB-0x15CF4、0x15D22-0x15D2B | 解毒術（0x14）每個中毒目標、袪麻術（0x15）每個麻痺目標，直接加進總分 |
| `AI_SCORE_SPELL_SILENCE_TARGET` | 6 | 0x15D55-0x15D6C | 封咒術（0x16）每個尚未封咒（+0x27 為 0）且學有法術（`fd2_build_usable_spell_list(target, 0)` 回傳非 0）的目標 |
| `AI_SCORE_ITEM_HEAL_LOW_TARGET` | 8 | 0x15905-0x15922 | 回復 HP 道具（使用效果 0x05／0x0D）：目前 HP 不大於 hp_max/3 |
| `AI_SCORE_ITEM_HEAL_HALF_TARGET` | 3 | 0x158B9-0x158C8 | 回復 HP 道具：目前 HP 大於 hp_max/3、但不大於 hp_max/2；之後 0x158D1-0x158DC 對 `AI_FLAG_HEAL_ITEM_PRIORITY` 的目標乘 3 |
| `AI_SCORE_ITEM_DAMAGE_TARGET` | 8 | 0x15978-0x1597C | 法術傷害道具（0x14／0x15／0x18）：門檻（傷害）小於目標目前 HP（打不倒） |
| `AI_SCORE_ITEM_KO_TARGET` | 0x12 | 0x1597A `JGE` 成立 → 0x1594D | 法術傷害道具：門檻不小於目標目前 HP（可打倒） |

命名的取捨：

- 法術與道具各自命名，不共用：兩邊的分數不同（打倒目標時法術 0x18、道具 0x12），回復的邊界也不同（法術是「小於」1/3、1/2，0x15CA4、0x15C3F 的 `JLE` 跳到下一級；道具是「不大於」，0x15920、0x158C6 的 `JG` 跳到下一級），乘數也不同（法術依 `ai_class` 位元 0 乘 2，道具依 `AI_FLAG_HEAL_ITEM_PRIORITY` 乘 3），是兩條各自的規則，值剛好相同的 8、3 不併名。
- 攻擊法術打不倒的 8 不沿用 `AI_SCORE_PHYSICAL_HIT`：物理攻擊的 8 是「估計傷害大於 2」的分數等級（0x1458C-0x14595），法術的 8 是「目標 HP 不小於法術傷害」，條件不同。
- 解毒術與袪麻術的 6 是同一條規則（每個身上有該異常狀態的目標加 6），共用 `AI_SCORE_SPELL_CURE_TARGET`；封咒術的 6 條件不同（目標沒有被封咒、且學有法術），另訂 `AI_SCORE_SPELL_SILENCE_TARGET`。

**2. 物理攻擊的可忽略傷害（新增 `enum ai_physical_damage_rule`，battle.h）。** `fd2_ai_score_physical_attack`（0x14237）在 0x1458A `SUB ESI,EDI` 算出「有效攻擊力 − 目標有效防禦力」，0x1458C `CMP ESI,0x2`／0x1458F `JLE` 有號比較：不大於 2 時 0x14479 把分數等級設 0，否則 0x14595 設 `AI_SCORE_PHYSICAL_HIT`。2 是遊戲規則的傷害門檻，不是分數，所以不放進 `enum ai_action_score`，另訂 `AI_PHYSICAL_NEGLIGIBLE_DAMAGE = 2`。`AI_SCORE_PHYSICAL_HIT` 註解中的「above 2」改成引用這個名稱。

**3. 物理攻擊的目標隊伍篩選（沿用 common.h 的 `enum team_filter`）。** 框架 −0x48（[ESP+0x1C]）在 0x14250 設 0，0x14316 `CMP dword ptr [ESP+0x6C],0x0`／0x1431B `JNZ` 判斷第 2 個參數，為 0 時 0x1431D 改成 1；0x14430 `PUSH dword ptr [ESP+0x1C]` 是 0x14448 呼叫 `fd2_compute_aoe_targets`（0x14818）時最先推入的引數，即第 6 個參數（params_battle_btl_aitg.md 定為 `enum team_filter`：0 只收 `team` 為 0 的單位、1 收 `team` 非 0 的單位）。所以 0 是 `TEAM_FILTER_ENEMY`、1 是 `TEAM_FILTER_NOT_ENEMY`；這個區域變數在 src/ 叫 `use_smaller_aoe`、說成「small-AoE evaluation mode」是錯的，改名為 `team_filter`。

**4. 範圍代碼的直線基底（沿用 common.h 的 `RANGE_CODE_STRAIGHT_BASE`）。** `fd2_ai_score_item_use`（0x1567E）的三筆都是 `fd2_get_item_effect_entry` 回傳指標 +0x10 的 `item_effect.cast_range`：0x1572F `MOV DL,[EAX+0x10]`、0x15732 `MOVZX EAX,DL` 後 0x15735 `CMP EAX,0xf`／0x15738 `JLE`（大於 0xF 時 0x1573A 把範圍改 1 並在 DH 記下直線旗標）；0x1578F `MOV DL,[ESI+0x10]`、0x15792 `MOVZX EBP,DL` 後 0x15795 `CMP EBP,0xf`／0x15798 `JLE 0x157BF`（不大於 0xF 走 `fd2_compute_aoe_targets`），否則 0x1579C `SUB EBP,0x10` 把直線步數推給 `fd2_scan_chars_along_line_with_team_filter`（0x157B5）。0xF 是「基底 − 1」、0x10 是基底本身，與 params_battle_btl_aitg 定的 `RANGE_CODE_STRAIGHT_BASE` 是同一個常數（item_effect.md、params_battle_btl_aitg.md「## 交出的事項」交給本單位沿用）。src/ 維持現在的運算子形式只換常數、不加轉型：0x15735 的 `range_class > 0x0F` 寫成 `range_class > RANGE_CODE_STRAIGHT_BASE - 1`（保留 `> 0xF` 的形式），0x15795 的 `pItem[0x10] < 0x10` 寫成 `pItem[0x10] < RANGE_CODE_STRAIGHT_BASE`，0x1579C 的 `- 0x10` 寫成 `- RANGE_CODE_STRAIGHT_BASE`。不加 `(int)` 的理由：HEAD 的重建版在這兩處本來就編成 byte 無號比較（`CMP AL,0xf`／`SETA`、`CMP byte ptr [EBX+0x10],0x10`／`JAE`），與原版的 MOVZX 後有號比較（0x15732-0x15738、0x15792-0x15798）不同；加 `(int)` 會把重建版改成原版的形式，使 FD2.EXE 改變（套用者實測：函式長 11 bytes），違反第 2 階段 FD2.EXE 不變的要求。不加轉型時常數換名不改變指令（見「## 型別、長度、邊界與依據」的試編結果）；兩邊指令形式的差異交給第 36 張（見「## 交出的事項」）。

**5. `fd2_score_spell_candidate` 的 `runtime_char` 欄位存取（8 筆 `M:`）。** 每個迴圈都以「目標編號 × 0x50 + `data_fd2_battle_runtime_char_array_ptr`」（0x15BF9-0x15C0C、0x15C6C-0x15C7F、0x15CD7-0x15CE5、0x15D0F-0x15D1D、0x15D42-0x15D50）定位目前目標的 `runtime_char`，位移對到既有欄位：+0x08 `char_id`（0x15BB7）、+0x40 `hp_current`（0x15C0E、0x15C81）、+0x42 `hp_max`（0x15C89）、+0x34 `ai_class`（0x15C53）、+0x25 `status_turns[STATUS_POISON]`（0x15CEB）、+0x26 `status_turns[STATUS_PARALYSIS]`（0x15D22）、+0x27 `status_turns[STATUS_SILENCE]`（0x15D55）。第 1 階段說明中的 `status_flags_block`、`combat_aux_block`、`status_paralysis_flag` 是 runtime_char.md 定案前的舊名，以 runtime_char.md 的欄位名為準。runtime_char.md 認領了同檔 `fd2_score_item_candidate` 的同類存取（M:00015905:R 等），但沒有認領這 8 筆，由本單位認領，寫法與它一致。src/ 目前以 `pChar + 0x40` 這類位移存取，改寫成欄位存取屬於逐函式改寫（runtime_char.md 交給第 36 張），本單位不改。

同函式的 I:00014293:1（0x14293 `CMP EAX,-0x1`／0x14296 `JZ 0x145C3`，`fd2_find_equipped_item_by_kind` 「找不到已裝備格」的回傳值）已由 rest_battle_battle 認領為 `EQUIPPED_SLOT_NONE` 並套用（HEAD 第 501 行已是 `if (slot == EQUIPPED_SLOT_NONE) return 0;`），不再是本單位的候選，本單位不碰。

## 型別、長度、邊界與依據

- 新增的 `enum ai_action_score` 成員都只用在 `int` 區域變數的指定（`MOV dword ptr [ESP+0x8],imm`、`MOV EAX,imm`）與 `ADD EDI,imm` 的加法上，沒有比較，常數換名不影響號性；值 3～0x18 都放得下 Ghidra 現有 1 byte 的 `/fd2/battle/ai_action_score`（已以 get_enum_values 確認大小 1 byte）。這個 enum 沒有註明在任何欄位、全域或參數上，不必改大小。
- `AI_PHYSICAL_NEGLIGIBLE_DAMAGE`：0x1458C 的比較是有號（`JLE`），src/ 的 `raw_dmg <= 2`（`int raw_dmg`）改寫後寫成 `raw_dmg <= (int)AI_PHYSICAL_NEGLIGIBLE_DAMAGE`（`src_conventions.md`「enum 常數用在有號比較時要轉型」）。新 enum 沒有註明在任何宣告上。
- `team_filter` 區域變數：dword 堆疊槽（0x14250、0x1431D 以 `MOV dword ptr` 寫、0x14430 以 dword 推入），維持 `uint32`。
- `RANGE_CODE_STRAIGHT_BASE`：原版 0x15735、0x15795 是 MOVZX 後的 32 位元有號 `JLE`，但 HEAD 的重建版是 byte 無號比較（`uint8` 運算元與字面值 0x0F／0x10 比較，編譯器縮成 byte 比較）。9.5a 把 `RANGE_CODE_STRAIGHT_BASE` 當無號（`src_conventions.md`「enum 常數用在有號比較時要轉型」），與 `uint8` 比較時仍是無號、值 0～0xFF 全在範圍內，所以不加轉型時重建版的指令不變；這裡不套用「有號比較要轉型」的規則，因為要保持的是 HEAD 的無號指令，不是原版的有號跳躍。已以 Watcom 9.5a 單檔試編確認：HEAD 的 btl_aisc.c 與套用全部清單（第 5 項不加轉型）後的 btl_aisc.c 以 WDISASM 反組譯的清單逐行相同（868 行，`Code size: 2719` 兩邊相同；0x5E6、0x5F8 `cmp al,0fH`，0x65E `cmp byte ptr +10H[ebx],10H`）。0x1579C 是減法，不轉型。
- `runtime_char` 欄位：`char_id`、`ai_class`、`status_turns[]` 以 `MOVZX ... byte ptr`（0x15BB7、0x15CEB、0x15D22、0x15D55）或 `TEST byte ptr`（0x15C53）讀，`hp_current`、`hp_max` 以 `MOVZX ... word ptr`（0x15C0E、0x15C81、0x15C89）讀，與 src/include/common.h 的宣告寬度相同。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中交給本單位的事項逐項核對如下：

- params_battle_btl_aitg.md「## 交出的事項」給 rest_battle_btl_aisc 的一項（`fd2_score_spell_candidate` 的每目標分數 I:00015baf:1、I:00015c17:1、I:00015c41:1、I:00015ca6:1、I:00015cf4:1、I:00015d2b:1、I:00015d6c:1，0x15BAF-0x15D6C）：成立。七筆都寫進 EDI 總分或寫進框架 +0x8 後加進 EDI（0x15BD2、0x15C5D、0x15CF4、0x15D2B、0x15D6C），與 `AI_SCORE_SPELL_BUFF_TARGET`（0x15CB7）是同一個總分，已加進 `enum ai_action_score`（「## 設計」第 1 部分），插入方式照該紀錄的建議（插在 `AI_SCORE_PHYSICAL_KO` 那一行之前）。同一項提到的格座標緩衝區 `i * 2` 改用 `tile_pos`：那些乘數紀錄（0x15833、0x15714 一帶）不在本單位候選中，本單位不改，留給第 36 張逐函式改寫（見「## 交出的事項」）。
- params_battle_btl_aitg.md「## 交出的事項」給 rest_battle_btl_ai、rest_battle_btl_aisc、rest_spell_spellsel 的一項（範圍代碼的直線基底；本單位的 I:00015735:1、I:00015795:1、I:0001579c:1，0x15735、0x15795-0x1579C）：成立，見「## 設計」第 4 部分；`RANGE_CODE_STRAIGHT_BASE` 已在 HEAD 的 src/include/common.h，不需前置單位。
- item_effect.md「## 交出的事項」給 params_battle_btl_aitg、rest_battle_btl_ai、rest_battle_btl_aisc 的一項（0x15735、0x15795、0x1579C 的範圍代碼基底）：與上一項相同，成立，已沿用。
- spell_effect.md「## 交出的事項」給 rest_battle_btl_ai、rest_battle_btl_aisc 的一項（函式標頭以 `pSpell[6]` 等描述欄位、+6 說成 AoE flag；`fd2_ai_score_offensive_spell` 0x15A3D-0x15A41 的 MP 比較是有號跳躍）：核對 0x15A91 `MOVZX EAX,byte ptr [ESI+0x6]`、0x15A95 `PUSH EAX` 成為 `fd2_compute_aoe_targets` 的第 6 個參數（隊伍篩選值），說法成立；但這些都是函式標頭文字與控制流號性，不是本單位候選的寫法，標頭與 plate 一起由第 36 張逐函式改寫處理（見「## 交出的事項」）。
- base_work_area_geometry.md 退回的 I:00015c17:1（0x15C17 `MOV dword ptr [ESP+0x8],0x18`）：成立，是 AI 法術計分的分數，寫成 `AI_SCORE_SPELL_KO_TARGET`。
- params_battle_btl_aisc.md 只交給 consts_spell_id 與編排者，沒有交給本單位的事項；它把 `fd2_score_spell_candidate` 的法術編號比較值退給 consts_spell_id，本單位不碰那些比較值與 `fd2_score_spell_candidate` 的標頭（consts_spell_id 可能改寫標頭的區間說明）。

## 重大翻案

- `fd2_ai_score_physical_attack` 的區域變數 `use_smaller_aoe`（Ghidra `use_smaller_aoe_flag`）並不是「小範圍評估模式」的旗標，而是傳給 `fd2_compute_aoe_targets` 第 6 個參數的目標隊伍篩選值：行動方參數為 0（敵方）時設成 1，只把非敵方單位當目標，否則是 0，只把敵方單位當目標（0x14250、0x14316-0x1431D、0x14430-0x14448）。
- `fd2_score_item_candidate` 的標頭註解與 Ghidra plate 把使用效果 0x05／0x0D 說成「HP 傷害、攻擊性道具」，0x80 位元說成「高價值／易受攻擊的目標」；其實 0x05／0x0D 是回復 HP 的道具（`USE_EFFECT_HEAL_HP`、`USE_EFFECT_HEAL_HP_KEEP_ITEM`），HP 越低分數越高，0x80 是 `AI_FLAG_HEAL_ITEM_PRIORITY`（優先回復這個目標，分數乘 3）（0x158A7-0x158DE、0x15905-0x15922）。

## 交出的事項

- 給第 36 張（逐函式改寫）：
  - `fd2_ai_score_physical_attack`（0x14237）的 Ghidra 區域變數 `use_smaller_aoe_flag`（Stack[-0x48]）改名為 `team_filter`，與本單位改過的 src/ 同名。本單位不在套用時改：它是第 1 階段立即數用途（`local:fd2_ai_score_physical_attack:use_smaller_aoe_flag`）的名稱，套用中改名會讓本紀錄「## 決定」的位置失去成員。
  - `fd2_score_spell_candidate`（0x15B77）回復法術的比較：asm 以有號 `IDIV`（0x15C95-0x15C9C）、`SAR`（0x15C30-0x15C39）除以 3 與 2，再以有號 `JLE`（0x15CA4、0x15C3F）比較，src/ 寫成 `(uint32)hp_current < (uint32)hp_max / 3` 這種無號除法與比較。兩邊的值都不超過 0xFFFF，結果相同，但號性要在改寫時對齊。
  - btl_aisc.c 的 `fd2_score_item_candidate`、`fd2_ai_score_offensive_spell`、`fd2_ai_score_physical_attack` 標頭與 Ghidra plate 本來就不一致（0x15880、0x14237 的 plate 與 src/ 標頭內容不同），本單位只改 src/ 標頭中自己常數的值與「## 重大翻案」的錯誤說法；plate 與標頭的對齊、`pSpell[6]` 等舊欄位寫法（spell_effect.md 交出的事項）、格座標緩衝區 `tile_j * 2` 改用 `tile_pos`（params_battle_btl_aitg.md 交出的事項）都在改寫時處理。
  - `fd2_ai_score_item_use`（0x1567E）範圍代碼的兩次比較，重建版與原版的指令不同：原版是 MOVZX 後的 32 位元有號比較（0x1572F `MOV DL,[EAX+0x10]`、0x15732 `MOVZX EAX,DL`、0x15735 `CMP EAX,0xf`／0x15738 `JLE`，結果另存在 DH（0x1572D、0x1573C）；0x1578F `MOV DL,[ESI+0x10]`、0x15792 `MOVZX EBP,DL`、0x15795 `CMP EBP,0xf`／0x15798 `JLE`），HEAD 的重建版是 byte 無號比較（`CMP AL,0xf`／`SETA`、`CMP byte ptr [EBX+0x10],0x10`／`JAE`），暫存器配置與堆疊槽也不同。本單位為了讓 FD2.EXE 不變，src/ 寫成不加轉型的 `range_class > RANGE_CODE_STRAIGHT_BASE - 1`、`pItem[0x10] < RANGE_CODE_STRAIGHT_BASE`；逐函式改寫時改成原版的形式（套用者實測：加 `(int)range_class > (int)RANGE_CODE_STRAIGHT_BASE - 1`、`(int)pItem[0x10] < (int)RANGE_CODE_STRAIGHT_BASE` 後重建版變成與原版相同的 MOVZX／`CMP EAX,0xf`／`JLE` 形式，函式長 11 bytes），並以 asm_align 關卡確認。
  - `fd2_ai_score_physical_attack` 的第 2 個參數 `ctx_flag` 傳給 `fd2_paint_threat_overlay_for_team`（0x14325-0x14329）與 `fd2_mark_char_occupant_tiles_for_team`（0x1434C-0x14354），0x14316 只比較是否為 0，用法與 params_battle_btl_aisc.md 定為 `team` 的 `fd2_ai_score_item_use` 第 2 個參數相同。推論：它也是行動方的隊伍值；本單位沒有讀呼叫者的推入值，未定案，改寫時讀呼叫者（`fd2_attack_action_dispatch`、`fd2_enemy_turn_action_dispatcher`）確認後再改名。

## 套用

src/ 的修改只是新增 enum 與 enum 成員、把字面值換成值相同的常數、改一個區域變數名稱與幾段註解，預期 FD2.EXE 逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked，不自行改寫。行號以本紀錄寫成時的 HEAD 為準，已移動時以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/battle.h`，`enum ai_action_score`：
   - `    AI_SCORE_PHYSICAL_HIT     = 8,    /* physical attack: estimated damage above 2 */` 這一行只把 `above 2 */` 換成 `above AI_PHYSICAL_NEGLIGIBLE_DAMAGE */`。
   - 檔中還沒有下面這十行就插在 `    AI_SCORE_PHYSICAL_KO      = 0x12  /* physical attack: estimated damage defeats the target */` 那一行之前（該行本身不改）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
    AI_SCORE_SPELL_DAMAGE_TARGET    = 8,    /* attack spell: each target whose current HP is at least the spell's damage */
    AI_SCORE_SPELL_KO_TARGET        = 0x18, /* attack spell: each target whose current HP is below the spell's damage */
    AI_SCORE_SPELL_HEAL_LOW_TARGET  = 8,    /* healing spell: each target below 1/3 of its maximum HP */
    AI_SCORE_SPELL_HEAL_HALF_TARGET = 3,    /* healing spell: each target from 1/3 up to below 1/2 of its maximum HP */
    AI_SCORE_SPELL_CURE_TARGET      = 6,    /* 解毒術 / 袪麻術: each poisoned / paralysed target */
    AI_SCORE_SPELL_SILENCE_TARGET   = 6,    /* 封咒術: each target not yet silenced that has learned a spell */
    AI_SCORE_ITEM_HEAL_LOW_TARGET   = 8,    /* HP-restoring item: each target at or below 1/3 of its maximum HP */
    AI_SCORE_ITEM_HEAL_HALF_TARGET  = 3,    /* HP-restoring item: each target above 1/3 and at or below 1/2 of its maximum HP */
    AI_SCORE_ITEM_DAMAGE_TARGET     = 8,    /* spell-damage item: each target whose current HP is above the damage */
    AI_SCORE_ITEM_KO_TARGET         = 0x12, /* spell-damage item: each target whose current HP is at most the damage */
```

2. `src/include/battle.h`：檔中還沒有下面這一段就插在 `/* AI action scores (data_fd2_battle_ai_best_*_score). */` 那一行之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Estimated physical damage (attacker's effective AP minus the target's
 * effective DP) at or below which fd2_ai_score_physical_attack gives the
 * target score class 0. */
enum ai_physical_damage_rule {
    AI_PHYSICAL_NEGLIGIBLE_DAMAGE = 2
};
```

3. `src/battle/btl_aisc.c` `fd2_score_spell_candidate`：
   - 第 49 行 `                per_score = 0x18;` → `                per_score = AI_SCORE_SPELL_KO_TARGET;`（0x15C17）
   - 第 51 行 `                per_score = 8;` → `                per_score = AI_SCORE_SPELL_DAMAGE_TARGET;`（0x15BAF）
   - 第 67 行 `                per_score = 8;` → `                per_score = AI_SCORE_SPELL_HEAL_LOW_TARGET;`（0x15CA6）
   - 第 70 行 `                per_score = 3;` → `                per_score = AI_SCORE_SPELL_HEAL_HALF_TARGET;`（0x15C41）
   - 第 89 行 `                total_score += 6;`（`pChar[0x25]` 的分支）→ `                total_score += AI_SCORE_SPELL_CURE_TARGET;`（0x15CF4）
   - 第 98 行 `                total_score += 6;`（`pChar[0x26]` 的分支）→ `                total_score += AI_SCORE_SPELL_CURE_TARGET;`（0x15D2B）
   - 第 109 行 `                total_score += 6;`（`pChar[0x27]` 與 `fd2_build_usable_spell_list` 的分支）→ `                total_score += AI_SCORE_SPELL_SILENCE_TARGET;`（0x15D6C）
   - 本函式的標頭、法術編號比較、`pChar + 0x40` 等欄位位移與 `pChar[0x34] & 0x01` 都不動。
4. `src/battle/btl_aisc.c` `fd2_score_item_candidate`：
   - 第 171 行 `                per_score = 8;` → `                per_score = AI_SCORE_ITEM_HEAL_LOW_TARGET;`（0x15922）
   - 第 175 行 `                per_score = 3;` → `                per_score = AI_SCORE_ITEM_HEAL_HALF_TARGET;`（0x158C8）
   - 第 194 行 `                per_score = 0x12;` → `                per_score = AI_SCORE_ITEM_KO_TARGET;`（0x1594D）
   - 第 196 行 `                per_score = 8;` → `                per_score = AI_SCORE_ITEM_DAMAGE_TARGET;`（0x1597C）
   - 標頭第 125 行 ` * Per-candidate offensive-item scorer for enemy AI. Called by` → ` * Per-candidate item scorer for the AI. Called by`
   - 標頭第 130～133 行
     ```
      *   0x05 / 0x0D (HP-damage item): per target by current HP vs max,
      *     +0 if hp > max/2, +3 if hp > max/3, +8 if hp <= max/3; then
      *     x3 if the target's combat_aux_block[0xD] bit 0x80 is set
      *     (high-value / vulnerable target amplification).
     ```
     改成
     ```
      *   0x05 / 0x0D (HP-restoring item): per target by current HP vs max,
      *     +0 if hp > max/2, +AI_SCORE_ITEM_HEAL_HALF_TARGET if hp > max/3,
      *     +AI_SCORE_ITEM_HEAL_LOW_TARGET if hp <= max/3; then x3 if the
      *     target's ai_class has AI_FLAG_HEAL_ITEM_PRIORITY set.
     ```
   - 標頭第 136～138 行
     ```
      *     effect-code == 0x18; per target +8 if hp > threshold, else +0x12
      *     (kill shot).
      *   other effect-codes: score 0 (not treated as offensive).
     ```
     改成
     ```
      *     effect-code == 0x18; per target +AI_SCORE_ITEM_DAMAGE_TARGET if
      *     hp > threshold, else +AI_SCORE_ITEM_KO_TARGET (the item defeats
      *     the target).
      *   other effect-codes: score 0.
     ```
   - 標頭第 140、141 行（`Reads runtime_char wHP_current ...`）不動。
5. `src/battle/btl_aisc.c` `fd2_ai_score_item_use`：
   - 不加任何 `(int)` 或其他轉型：加了會改變 FD2.EXE（理由見「## 設計」第 4 部分）。
   - 第 376 行 `        if (range_class > 0x0F) range_for_aoe = 1;` → `        if (range_class > RANGE_CODE_STRAIGHT_BASE - 1) range_for_aoe = 1;`（0x15735）
   - 第 382 行 `            (uint32)(range_class > 0x0F), TEAM_FILTER_ENEMY);` 中的 `(range_class > 0x0F)` → `(range_class > RANGE_CODE_STRAIGHT_BASE - 1)`，即 `            (uint32)(range_class > RANGE_CODE_STRAIGHT_BASE - 1), TEAM_FILTER_ENEMY);`（同一次比較 0x15735，原版以 DH 保存結果）
   - 第 398 行 `            if (pItem[0x10] < 0x10) {` → `            if (pItem[0x10] < RANGE_CODE_STRAIGHT_BASE) {`（0x15795）
   - 第 407 行 `                        (uint32)pItem[0x10] - 0x10, 0);` → `                        (uint32)pItem[0x10] - RANGE_CODE_STRAIGHT_BASE, 0);`（0x1579C；最後的 `0` 不動）
6. `src/battle/btl_aisc.c` `fd2_ai_score_physical_attack`：
   - 第 473 行 `    uint32 use_smaller_aoe;` → `    uint32 team_filter;`
   - 第 493 行 `    use_smaller_aoe = 0;` → `    team_filter = TEAM_FILTER_ENEMY;`（0x14250）
   - 第 519 行 `    if (ctx_flag == 0) use_smaller_aoe = 1;` → `    if (ctx_flag == 0) team_filter = TEAM_FILTER_NOT_ENEMY;`（0x1431D；`ctx_flag == 0` 不動）
   - 第 553 行 `            weapon_aoe_y, weapon_aoe_x, use_smaller_aoe);` → `            weapon_aoe_y, weapon_aoe_x, team_filter);`
   - 第 582 行 `            if (raw_dmg <= 2) {` → `            if (raw_dmg <= (int)AI_PHYSICAL_NEGLIGIBLE_DAMAGE) {`（0x1458C）
   - 第 501 行 `    if (slot == EQUIPPED_SLOT_NONE) return 0;` 不動（rest_battle_battle 已套用）。
   - 標頭第 442、443 行
     ```
      * occupants. ctx_flag selects the team/context (passed to the threat and
      * occupant passes) and, when 0, enables small-AoE evaluation mode.
     ```
     改成
     ```
      * occupants. ctx_flag selects the team/context (passed to the threat and
      * occupant passes) and the team filter of the targets: when 0 the units
      * not on the enemy team (TEAM_FILTER_NOT_ENEMY), otherwise enemy units.
     ```
   - 標頭第 448 行 ` * target_DP, yielding score class 0 (negligible, raw_dmg <= 2), 8 (normal` 中只把 `raw_dmg <= 2` 換成 `raw_dmg <= AI_PHYSICAL_NEGLIGIBLE_DAMAGE`。
7. 檔中確認沒有其他 `use_smaller_aoe`；tests/ 沒有引用要改的識別字，不改。8 筆 `runtime_char` 欄位存取的 src/ 寫法是轉錄用的正式寫法，src/ 的 `pChar + 0x40` 等寫法不在本次改（第 36 張）。

Ghidra 的 `enum ai_action_score` 新成員與 `enum ai_physical_damage_rule`（`/fd2/battle`）由 `ghidra_apply.py` 依 header 建立。本單位沒有全域、沒有標籤項目。

### 手動

- 無。Ghidra 區域變數 `use_smaller_aoe_flag` 的改名與 plate 的對齊交給第 36 張（理由見「## 交出的事項」）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_score_spell_candidate:total_score | 0x6 | 3 | AI_SCORE_SPELL_CURE_TARGET | 00015ceb-00015cf4, 00015d22-00015d2b | 解毒術、袪麻術對每個中毒／麻痺目標所加的分數；同組的 0x15D6C（封咒術）另列在個別決定 |
| expr:INT_ADD | 0x8 | 2 | AI_SCORE_ITEM_DAMAGE_TARGET | 00015978-0001597c, 00015952 | 法術傷害道具打不倒目標時的分數；同組的 0x15BAF（攻擊法術）另列在個別決定 |
| m:b:ret:fd2_get_item_effect_entry+0x10 | 0xf | 2 | RANGE_CODE_STRAIGHT_BASE - 1 | 0001572f, 00015732, 00015735, 00015738 | 範圍代碼的直線基底減 1：`> 0xF` 即代碼不小於基底；不加轉型，保持 HEAD 的 byte 無號比較；同組的 0x15795 寫成 `< RANGE_CODE_STRAIGHT_BASE`，另列在個別決定 |
| expr:INT_ADD | 0x12 | 1 | AI_SCORE_ITEM_KO_TARGET | 00015978, 0001597a, 0001594d, 00015952 | 法術傷害道具可打倒目標時的分數 |
| expr:INT_ADD | 0x18 | 1 | AI_SCORE_SPELL_KO_TARGET | 00015c0e-00015c15, 00015c17, 00015c1f | 攻擊法術可打倒目標時的分數 |
| expr:INT_SUB | 0x2 | 1 | AI_PHYSICAL_NEGLIGIBLE_DAMAGE | 0001458a, 0001458c, 0001458f, 00014479, 00014595 | 物理攻擊估計傷害不大於它時分數等級為 0（有號比較，寫成 `(int)` 轉型） |
| local:fd2_ai_score_physical_attack:use_smaller_aoe_flag | 0x0 | 1 | TEAM_FILTER_ENEMY | 00014250, 00014430, 00014448 | fd2_compute_aoe_targets 第 6 個參數：只收敵方單位 |
| local:fd2_ai_score_physical_attack:use_smaller_aoe_flag | 0x1 | 1 | TEAM_FILTER_NOT_ENEMY | 00014316, 0001431b, 0001431d, 00014430, 00014448 | 行動方為敵方時改成只收非敵方單位 |
| local:fd2_score_item_candidate:per_target_score | 0x3 | 1 | AI_SCORE_ITEM_HEAL_HALF_TARGET | 000158b9-000158c8, 000158d1-000158de | 回復 HP 道具：目標 HP 大於最大值 1/3、不大於 1/2 |
| local:fd2_score_item_candidate:per_target_score | 0x8 | 1 | AI_SCORE_ITEM_HEAL_LOW_TARGET | 00015905-00015922, 000158d1-000158de | 回復 HP 道具：目標 HP 不大於最大值 1/3 |
| local:fd2_score_spell_candidate:per_target_score | 0x3 | 1 | AI_SCORE_SPELL_HEAL_HALF_TARGET | 00015c30-00015c41, 00015c53-00015c5d | 回復法術：目標 HP 不小於最大值 1/3、小於 1/2 |
| local:fd2_score_spell_candidate:per_target_score | 0x8 | 1 | AI_SCORE_SPELL_HEAL_LOW_TARGET | 00015c89-00015ca6, 00015c53-00015c5d | 回復法術：目標 HP 小於最大值 1/3 |
| m:b:ret:fd2_get_item_effect_entry+0x10 | 0x10 | 1 | RANGE_CODE_STRAIGHT_BASE | 00015792, 0001579c, 0001579f, 000157b5 | 範圍代碼減去直線基底得直線步數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00015d6c:1 | AI_SCORE_SPELL_SILENCE_TARGET | 封咒術對每個尚未封咒且學有法術的目標所加的分數（0x15D55-0x15D6C），條件與解毒術、袪麻術不同 |
| I:00015baf:1 | AI_SCORE_SPELL_DAMAGE_TARGET | 攻擊法術打不倒目標（hp_current ≥ 傷害，0x15C0E-0x15C15）時的分數；與同組的道具分數是不同規則 |
| I:00015795:1 | RANGE_CODE_STRAIGHT_BASE | src/ 寫成不加轉型的 `pItem[0x10] < RANGE_CODE_STRAIGHT_BASE`，重建版保持 HEAD 的 `CMP byte ptr [EBX+0x10],0x10`／`JAE`；原版是 `CMP EBP,0xf`／`JLE`（0x15795、0x15798），差異交給第 36 張 |
| M:00015bb7:R | runtime_char.char_id | 目前目標的 char_id 為 0 時分數乘 1.5（0x15BB7-0x15BCE） |
| M:00015c0e:R | runtime_char.hp_current | 與法術傷害有號比較（0x15C0E-0x15C15） |
| M:00015c53:R | runtime_char.ai_class | 測位元 0（字面 0x01 由 runtime_char.md 決定保留），成立時分數乘 2（0x15C53-0x15C59） |
| M:00015c81:R | runtime_char.hp_current | 與 hp_max/3、hp_max/2 比較（0x15C81-0x15CA4、0x15C3B） |
| M:00015c89:R | runtime_char.hp_max | 除以 3 與 2（0x15C89-0x15C9C、0x15C30-0x15C39） |
| M:00015ceb:R | runtime_char.status_turns[STATUS_POISON] | 非 0（中毒中）時加 `AI_SCORE_SPELL_CURE_TARGET`（0x15CEB-0x15CF4） |
| M:00015d22:R | runtime_char.status_turns[STATUS_PARALYSIS] | 非 0（麻痺中）時加 `AI_SCORE_SPELL_CURE_TARGET`（0x15D22-0x15D2B） |
| M:00015d55:R | runtime_char.status_turns[STATUS_SILENCE] | 為 0（未封咒）時才看 fd2_build_usable_spell_list（0x15D55-0x15D6C） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00014250:1 | TEAM_FILTER_ENEMY | fd2_compute_aoe_targets 第 6 個參數：只收敵方單位 |
| I:0001431d:1 | TEAM_FILTER_NOT_ENEMY | 行動方為敵方時改成只收非敵方單位 |
| I:0001458c:1 | AI_PHYSICAL_NEGLIGIBLE_DAMAGE | 物理攻擊估計傷害不大於它時分數等級為 0（有號比較，寫成 `(int)` 轉型） |
| I:00015735:1 | RANGE_CODE_STRAIGHT_BASE - 1 | 範圍代碼的直線基底減 1：`> 0xF` 即代碼不小於基底；不加轉型，保持 HEAD 的 byte 無號比較；同組的 0x15795 寫成 `< RANGE_CODE_STRAIGHT_BASE`，另列在個別決定 |
| I:00015795:1 | RANGE_CODE_STRAIGHT_BASE | src/ 寫成不加轉型的 `pItem[0x10] < RANGE_CODE_STRAIGHT_BASE`，重建版保持 HEAD 的 `CMP byte ptr [EBX+0x10],0x10`／`JAE`；原版是 `CMP EBP,0xf`／`JLE`（0x15795、0x15798），差異交給第 36 張 |
| I:0001579c:1 | RANGE_CODE_STRAIGHT_BASE | 範圍代碼減去直線基底得直線步數 |
| I:000158c8:1 | AI_SCORE_ITEM_HEAL_HALF_TARGET | 回復 HP 道具：目標 HP 大於最大值 1/3、不大於 1/2 |
| I:00015922:1 | AI_SCORE_ITEM_HEAL_LOW_TARGET | 回復 HP 道具：目標 HP 不大於最大值 1/3 |
| I:0001594d:1 | AI_SCORE_ITEM_KO_TARGET | 法術傷害道具可打倒目標時的分數 |
| I:0001597c:1 | AI_SCORE_ITEM_DAMAGE_TARGET | 法術傷害道具打不倒目標時的分數；同組的 0x15BAF（攻擊法術）另列在個別決定 |
| I:00015baf:1 | AI_SCORE_SPELL_DAMAGE_TARGET | 攻擊法術打不倒目標（hp_current ≥ 傷害，0x15C0E-0x15C15）時的分數；與同組的道具分數是不同規則 |
| M:00015bb7:R | runtime_char.char_id | 目前目標的 char_id 為 0 時分數乘 1.5（0x15BB7-0x15BCE） |
| M:00015c0e:R | runtime_char.hp_current | 與法術傷害有號比較（0x15C0E-0x15C15） |
| I:00015c17:1 | AI_SCORE_SPELL_KO_TARGET | 攻擊法術可打倒目標時的分數 |
| I:00015c41:1 | AI_SCORE_SPELL_HEAL_HALF_TARGET | 回復法術：目標 HP 不小於最大值 1/3、小於 1/2 |
| M:00015c53:R | runtime_char.ai_class | 測位元 0（字面 0x01 由 runtime_char.md 決定保留），成立時分數乘 2（0x15C53-0x15C59） |
| M:00015c81:R | runtime_char.hp_current | 與 hp_max/3、hp_max/2 比較（0x15C81-0x15CA4、0x15C3B） |
| M:00015c89:R | runtime_char.hp_max | 除以 3 與 2（0x15C89-0x15C9C、0x15C30-0x15C39） |
| I:00015ca6:1 | AI_SCORE_SPELL_HEAL_LOW_TARGET | 回復法術：目標 HP 小於最大值 1/3 |
| M:00015ceb:R | runtime_char.status_turns[STATUS_POISON] | 非 0（中毒中）時加 `AI_SCORE_SPELL_CURE_TARGET`（0x15CEB-0x15CF4） |
| I:00015cf4:1 | AI_SCORE_SPELL_CURE_TARGET | 解毒術、袪麻術對每個中毒／麻痺目標所加的分數；同組的 0x15D6C（封咒術）另列在個別決定 |
| M:00015d22:R | runtime_char.status_turns[STATUS_PARALYSIS] | 非 0（麻痺中）時加 `AI_SCORE_SPELL_CURE_TARGET`（0x15D22-0x15D2B） |
| I:00015d2b:1 | AI_SCORE_SPELL_CURE_TARGET | 解毒術、袪麻術對每個中毒／麻痺目標所加的分數；同組的 0x15D6C（封咒術）另列在個別決定 |
| M:00015d55:R | runtime_char.status_turns[STATUS_SILENCE] | 為 0（未封咒）時才看 fd2_build_usable_spell_list（0x15D55-0x15D6C） |
| I:00015d6c:1 | AI_SCORE_SPELL_SILENCE_TARGET | 封咒術對每個尚未封咒且學有法術的目標所加的分數（0x15D55-0x15D6C），條件與解毒術、袪麻術不同 |
