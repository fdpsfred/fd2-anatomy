# consts_spell_id
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

法術編號是 `data_fd2_battle_spell_effect_table`（0x619FD，36 筆，`fd2_get_spell_effect_entry` 0x4E516 以它索引）與其他每法術表的索引，也是全部 `spell_id` 參數的值。本單位的 130 筆候選全是其他單位退回的法術編號（立即數），沒有全域、沒有 Ghidra 資料項目。本單位把編號空間寫成一個列舉 `enum spell_id`，放在 `src/include/common.h`（`enum char_id`、`enum job_id`、`enum race_id` 所在的共用 header；使用處分散在 anim、battle、spell、field 四個子系統），Ghidra category `/fd2/common`。

### enum spell_id

36 個法術全部列出。常數名是 `SPELL_` 加 assets/proper_nouns.md「法術（spell_id）」的識別字（`SPELL_FIRE` = 0x00 … `SPELL_DARK_WRAITH` = 0x23，0x1F 是名稱頁空白的 `SPELL_UNUSED_1F`），名稱是對照表的封閉事實；列出全部成員讓之後退回的同類常數不必再改 header。成員旁的註解寫中文原名。

程式以「範圍」測試法術編號（下表的比較都讀過 asm），所以編號的先後有意義，header 的說明註解寫出這些段落：

| 段落 | 依據 |
| --- | --- |
| 0x00–0x0C 攻擊法術；0x0A–0x0C（碎岩術、地震術、裂地術）先呼叫 `fd2_check_char_is_flying` | fd2_calc_magic_damage 0x1C7C6 `CMP [ESP+0x88],0x9`／JLE、0x1C7D0 `CMP …,0xd`／JGE 夾出 0x0A–0x0C 才 0x1C7E1 呼叫 0x1F183；fd2_score_spell_candidate 0x15BA0 `< 0xD` 走傷害評分、0x15BE1 `>= 0xA` 才檢查免疫 |
| 0x0D–0x10 回復 | 0x15BA0／0x15C21：`>= 0xD` 且 `< 0x11` 走 HP 缺額評分；0x21B09、0x21BC9、0x2214C、0x22183 四個處理函式都呼叫 fd2_execute_variant_b_heal_cast |
| 0x11–0x13 能力提升 | 0x15C21 `>= 0x11`、0x15CB0 `< 0x14`；0x15CB9-0x15CC0 以「法術編號 + 0x11」當 `runtime_char` 的欄位位移（status_turns[法術編號 − 0x11]） |
| 0x14–0x1B 狀態與其他法術，0x18 破龍擊（劍技）夾在其中 | 0x15CB0／0x15CF9／0x15D30／0x15D71／0x15D7E 逐一比較；fd2_spell_selection_menu_main 0x1D414 `CMP EAX,9`／JL、0x1D419 `CMP EAX,0x18`／JZ、0x1D41E `CMP EAX,0x1b`／JLE：9～0x1B 而且不是 0x18 的法術走 `data_fd2_battle_spell_handler_table` |
| 0x1C–0x1E 劍技 | fd2_play_figani_animation_loop 0x2B70F `CMP ESI,0x1b`／JLE、0x2B714 `CMP ESI,0x1f`／JGE 夾出 0x1C–0x1E（與 0x2B70A 的 0x18）播姿勢音效；fd2_play_spell_cast_sequence 0x2A7DB `CMP EBP,0x18`／JZ、0x2A7E0 `CMP EBP,0x1b`／JLE：0x18 與大於 0x1B 的走 fd2_execute_special_attack_skill（0x2A7FB） |
| 0x1F 空槽 | 名稱頁空白（對照表） |
| 0x20–0x23 召喚 | 0x2A7B3 `CMP EBP,0x20`／JL：不小於 0x20 的走 fd2_execute_summon_spell_cast；該函式 0x2836F `SUB AL,0x20` 得召喚索引 |

範圍的分界值一律寫成分界上的那個法術編號（例如 `< SPELL_HEAL` 就是攻擊法術、`> SPELL_PARALYZE` 就是劍技以後），不另開分界列舉：每個分界值本身都是編號空間中的一個法術，比較寫成「與哪個法術比」最能對照 asm，分界列舉也不會顯示在反編譯結果中。0x1F 只當劍技段的上界（`< SPELL_UNUSED_1F`，0x2B714）。

### 各組的讀法（全部 130 筆讀過 asm）

- **呼叫參數**：推入 `fd2_execute_offensive_targeted_spell`（0x21218、0x2135D、0x21376、0x2138F、0x214A6）、`fd2_execute_offensive_full_screen_flash_spell`（0x213A8、0x2145B、0x21474、0x2148D）、`fd2_cast_earthquake_spell_with_screen_shake`（0x21539、0x21893、0x21AD2）、`fd2_execute_variant_b_heal_cast`（0x21B09、0x21BC9、0x2214C、0x22183）、`fd2_deduct_caster_mp`（0x214D9、0x221A5、0x226FE、0x22843、0x22974、0x22C23）、`fd2_calc_magic_damage`（0x214E7）、`fd2_animate_spell_impact_per_target`（0x20DC4、0x211BC、0x214CB、0x2273A、0x2287F、0x229B0、0x22C33）、`fd2_animate_status_effect_overlay_flicker`（0x20DDD、0x211CC、0x22750、0x22895、0x229C6、0x22C43、0x253F6）、`fd2_apply_item_stat_modifier_with_anim`（0x20D57、0x20D84、0x20D9E、0x20ED5、0x20EF2、0x20F2D）、`fd2_cast_status_cure_spell`（0x20D05、0x20D4E）、`fd2_apply_status_effect_with_anim`（0x22A99、0x22BDA）、`fd2_cast_status_inflict_spell_wrapper`（0x22BF5、0x22CD3、0x22E55）、`fd2_cast_status_inflict_spell`（0x20E7E、0x2865E、0x28680、0x286A2）與 `fd2_apply_attack_spell_damage`（0x28586）的法術編號參數，全是 `PUSH imm8`。被呼叫端都把這個參數當法術編號：`fd2_deduct_caster_mp` 0x1CA94 推入 0x4E516 取法術效果表項，`fd2_calc_magic_damage` 0x1C797 同樣推入 0x4E516，`fd2_animate_spell_impact_per_target` 0x1C4DD 讀入 EBP 後索引 0x1C647／0x1C650 的每法術音效表並在 0x1C6B0-0x1C723 比較，`fd2_apply_item_stat_modifier_with_anim` 0x21092-0x210B3 把第 7 個參數原樣傳給 0x1C4CC 與 0x1C2DA 的第 2 個參數。
- **`fd2_apply_item_stat_modifier_with_anim` 的第 7 個參數**：`uint32 spell_id`，是法術編號（0x21096、0x210AB 以 `PUSH dword ptr [ESP+0x28]` 原樣推給兩個法術演出函式）：提升 HP 上限、MP 上限的道具借用治療術的演出（0x20ED5、0x20EF2 推 0xD），提升移動力的借用風行術（0x20F2D 推 0x13），AP、DP、DX 提升借用魔刃術、魔鎧術、風行術（0x20D57、0x20D84、0x20D9E）。所以寫 `SPELL_HEAL` 等。
- **`fd2_animate_status_effect_overlay_flicker` 的第 2 個參數**：`uint32 /* enum spell_id */ spell_id`（0x1C2EB `MOV EBP,dword ptr [ESP+0x40]` 讀入，0x1C34B 當顏色表的索引），每個呼叫端傳的都是同時傳給法術命中動畫的法術編號（params_anim_anicombt.md 的結論，0x20DC4/0x20DDD、0x2273A/0x22750、0x2287F/0x22895、0x229B0/0x229C6、0x22C33/0x22C43 成對出現）；fd2_chapter_27_end 0x253F6 推 0x13 是借用風行術的閃爍色。寫 `SPELL_` 常數。
- **扣 MP 的法術**：fd2_cast_spell_11_ap_boost 0x226FE 推的是 0x12（魔鎧術），不是自己的 0x11；asm 就是如此（0x226FE `PUSH 0x12`、0x22704 `CALL 0x1CA89`），src/ 的函式註解已寫明，所以寫 `SPELL_MAGIC_ARMOR`。
- **比較**：`fd2_animate_spell_impact_per_target` 的 EBP（0x1C4DD `MOV EBP,[ESP+0x8c]`，第 2 個參數）、`fd2_calc_magic_damage` 的 [ESP+0x88]（第 2 個參數）、`fd2_score_spell_candidate` 的 [ESP+0x24]（第 1 個參數）、`fd2_execute_special_attack_skill` 的 [ESP+0xe4]（0x276FA `SUB ESP,0xcc` 之後的第 2 個參數）、`fd2_execute_summon_spell_cast` 的 [ESP+0x50]（0x27FD7 `SUB ESP,0x38` 之後的第 2 個參數）、`fd2_play_spell_cast_sequence` 的 EBP（0x2A6D1 `MOV EBP,[ESP+0x148]`）、`fd2_play_figani_animation_loop` 的 ESI（0x2B66A `MOV ESI,[ESP+0x38]`）、`fd2_animate_spell_hit_cinematic` 的 EDI（0x2BA37，第 8 個參數，呼叫端 0x2B02C 推入 fd2_play_spell_cast_sequence 的 EBP）、`fd2_spell_selection_menu_main` 由 0x1D19F／0x1D295／0x1D300／0x1D40C 以 MOVZX 從選單清單讀出的法術編號、`data_fd2_battle_ai_best_spell_id`（0x14FC8、0x153DE）。每一處的值都是與法術編號比較的法術編號或範圍分界。
- **召喚索引**：0x2836F `SUB AL,0x20` 把法術編號減掉第一個召喚法術熾天使的編號，得到 0～3 的召喚索引（0x283E8-0x283F9 以它索引三張堆疊上的表），寫 `spell_id - SPELL_SERAPH`。

## 型別、長度、邊界與依據

- `enum spell_id` 是整數常數，依 src_conventions.md 寫成 enum 常數；值域 0x00–0x23。法術編號參數在堆疊上佔 4 byte，被呼叫端以 dword 讀取（例如 0x1C2EB `MOV EBP,dword ptr [ESP+0x40]`、0x1C4DD `MOV EBP,dword ptr [ESP+0x8c]`、0x2BA37 `MOV EDI,dword ptr [ESP+0x3c]`）。src/ 中 `fd2_animate_spell_impact_per_target`、`fd2_animate_status_effect_overlay_flicker`、`fd2_animate_spell_hit_cinematic`、`fd2_execute_variant_b_heal_cast`、`fd2_execute_offensive_targeted_spell`、`fd2_execute_offensive_targeted_spell_variant_b`、`fd2_execute_offensive_full_screen_flash_spell`、`fd2_apply_status_effect_with_anim`、`fd2_cast_status_inflict_spell_wrapper`、`fd2_apply_attack_spell_damage`、`fd2_cast_status_cure_spell` 的 `spell_id` 宣告成 `uint32 /* enum spell_id */`；其餘法術編號參數（例如 `fd2_apply_item_stat_modifier_with_anim`、`fd2_deduct_caster_mp`、`fd2_calc_magic_damage`、`fd2_score_spell_candidate`、`fd2_play_figani_animation_loop`）與全域 `data_fd2_battle_ai_best_spell_id`（`int32`）不帶這個註解。Ghidra 端的 enum 由 `ghidra_apply.py` 依 header 建立。
- **有號的關係比較**：原版是有號跳躍的關係比較（JL、JLE、JG、JGE）的地方，src/ 把法術編號以 `(int)`／`(int32)` 轉成有號，常數寫成 `(int)SPELL_…`，常數的 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）：0x1C7C6、0x1C7D0、0x14FC8、0x153DE、0x15BA0、0x15BE1、0x15C21、0x15CB0、0x2A7B3、0x2A7E0、0x2A81F、0x2B6A9、0x2B70F、0x2B714、0x2B766、0x2B76B、0x2B7E0、0x2B977。src/spell/spellsel.c 的 fd2_spell_selection_menu_main 直接比較清單的 `uint8` 項目（0x1D40C `MOVZX`），與 `SPELL_DEATH_CURSE`、`SPELL_PARALYZE` 比大小就是有號比較（0x1D417 `JL`、0x1D421 `JLE`），常數不加轉型。等值比較與函式引數也不加轉型。
- fd2_play_figani_animation_loop 的 0x2B76B `CMP ESI,0x20`／`JL`（不小於 0x20 才畫背景圖與地形底座，分界是第一個召喚法術熾天使）在 src/anim/anicine.c 寫成 `((int32)spell_id >= (int)SPELL_SERAPH)`，與原版同為有號比較。
- 恆假的條件照原樣保留：0x2B6AE `CMP ESI,0x23`（只在 ESI ≤ 3 時執行，params_anim_anicine 已記為痕跡候選）、0x1D2A0 的 `JZ`（spellsel.c 中第二個分支條件的 `!= SPELL_TELEPORT`，走到這裡時恆真，rest_spell_spellsel 已記）。
- 三張閃光色表（`data_fd2_animation_spell_palette_flash_r_table`、`_g_table`、`_b_table`）各是 36 byte、以法術編號索引（0x2B855 `MOVZX EAX,byte ptr [ESI+0x51aad]`、0x2B86A `[ESI+0x51ad1]`、0x2B87F `[ESI+0x51af5]`，間距 0x24），長度就是法術編號數 `SPELL_COUNT`（table.h `enum table_entry_count` 的 36），宣告寫成 `[SPELL_COUNT]`。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項（以 `consts_spell_id` 與候選的 key、位址搜尋已 commit 的設計紀錄「## 交出的事項」與退回列）：

1. base_work_area_geometry.md（0x1D419、0x277B5、0x2B70A、0x2A7DB 的 0x18）：成立，都是與法術編號比較的破龍擊（0x1D419 `CMP EAX,0x18`、0x277B5 `CMP [ESP+0xe4],0x18`、0x2B70A `CMP ESI,0x18`、0x2A7DB `CMP EBP,0x18`），寫 `SPELL_DRAGON_BREAKER`。
2. consts_special_attack_multiplier.md（0x277CC 的 0x1C、0x277E3 的 0x1D）：成立，寫 `SPELL_BLEAK_RADIANCE_SLASH`、`SPELL_BLAZING_BLADE`（0x277CC-0x277F8 依法術選倍率）。
3. consts_figani_resource.md（0x2B70F 的 0x1B、0x2B714 的 0x1F）：成立，ESI 是第 2 個參數 spell_id（0x2B66A），寫 `(int)SPELL_PARALYZE`、`(int)SPELL_UNUSED_1F`。
4. object2_000514ca.md（0x1D414 的 9、0x1D41E 的 0x1B）：成立，寫 `SPELL_DEATH_CURSE`、`SPELL_PARALYZE`。同一紀錄給「consts_spell_id（或擁有法術數常數的單位）」的三張閃光色表長度 36：成立（見「型別、長度、邊界與依據」），本單位在 anim.h 改用 `SPELL_COUNT`，並為此 include `table.h`（套用第 2 項）。
5. object2_000521b3.md（fd2_play_spell_cast_sequence 的比較與兩個呼叫者的分流條件）：成立，全部在本單位候選中，寫法見「## 決定」。
6. object2_00053a81.md（法術編號的分界退回）：0x14FC8 的 0xB 與 0x153DE 的 0xA 是 `data_fd2_battle_ai_best_spell_id` 的有號比較（`JGE`），寫 `(int)SPELL_EARTHQUAKE`、`(int)SPELL_STONE_BREAK`。
7. params_anim_anicine.md（fd2_play_figani_animation_loop 14 筆、fd2_animate_spell_hit_cinematic 4 筆）：成立，寫法見「## 決定」；0x2B6AE 恆假照原樣保留。`fd2_animate_spell_hit_cinematic` 的第 8 個參數是 `uint32 /* enum spell_id */ spell_id`（0x2BA37 `MOV EDI,dword ptr [ESP+0x3c]`）。
8. params_anim_anicombt.md（24 筆）：成立。
9. params_anim_anispell.md（13 筆）：成立。
10. params_battle_battle.md（9 筆）：成立；0x226FE 推的是魔鎧術 0x12，寫 `SPELL_MAGIC_ARMOR`。
11. params_battle_btl_aisc.md（8 筆比較值，與 I:00015cbd:1 的 0x11）：8 筆成立。I:00015cbd:1（0x15CBD `ADD EAX,0x11`）已由 runtime_char.md 認領成 `offsetof(runtime_char, status_turns) - 0x11`，一筆紀錄只能被一個物件認領，本單位不重複認領；它的字面 0x11 是魔刃術的編號（0x15C21 下界 0x11、0x15CB0 上界 0x14、0x15CB9-0x15CC0 法術編號加 0x11 當欄位位移），所以本單位把 src/ 改成 `offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE`，並同時改 runtime_char.md 該列的 src/ 寫法（套用第 9 項，`--also runtime_char`）。同一則建議改寫的 btl_aisc.c 檔頭區間說明：那段是函式標頭（Ghidra plate 同文），本單位不動，數字本身正確，不需交出。
12. runtime_char.md「法術編號基準 0x11」：同第 11 則，已處理。
13. params_spell_spellcin.md（27 筆）：成立。
14. params_spell_spelleff.md（27 筆）：成立。另一則「fd2_apply_use_effect_dispatch 0x21015 `CMP EAX,0x16` 成立時 0x21024 `PUSH EAX` 把效果代碼 0x16 直接當法術編號（封咒術）推給 fd2_cast_status_inflict_spell」：成立（0x21015-0x21025 跳到 0x20E80 共用尾段），這不是立即數、沒有紀錄，src/spell/spelleff.c 第 145 行的 `0x16` 是法術編號，改寫成 `SPELL_SILENCE`（值相同，codegen 不變；套用第 6 項）。
15. rest_spell_spellsel.md（0x1D1A7、0x1D29D 的 0x17，0x1D308 的 0x1E）：成立，寫 `SPELL_TELEPORT`、`SPELL_SONIC_BLADE`。
16. rest_anim_anispell.md 給編排者的三張區域表：編排者已定案交給 param_fd2_load_dat_resource，排在本單位 commit 之後，本單位不處理。
17. rest_battle_btl_aisc.md：只說明本單位可能改寫 `fd2_score_spell_candidate` 的標頭；本單位不改標頭。

## 重大翻案

- src/battle/battle.c `fd2_calc_magic_damage` 標頭說「Status spells (id 10-12) check immunity first」，其實 0x0A～0x0C 是碎岩術、地震術、裂地術三個攻擊法術，不是狀態法術；只有這三個在擲命中前先查目標是不是飛行單位（0x1C7C6-0x1C7EB）。
- `fd2_apply_item_stat_modifier_with_anim` 的最後一個參數 `spell_id` 是法術編號：提升能力的道具借用法術的演出，HP／MP 上限借治療術、移動力借風行術（0x20ED5、0x20EF2、0x20F2D、0x21092-0x210B3）。

## 交出的事項

- **第 36 張（逐函式改寫）**：
  - src/battle/battle.c `fd2_calc_magic_damage` 標頭第 171 行「Status spells (id 10-12) check immunity first.」改成 0x0A～0x0C 是攻擊法術 `SPELL_STONE_BREAK`～`SPELL_FISSURE`（0x1C7C6-0x1C7EB）。
  - src/spell/spelleff.c `fd2_apply_item_stat_modifier_with_anim` 的參數 `anim_idx` 改名 `spell_id`（0x21092-0x210B3 原樣傳給兩個法術演出函式的法術編號參數），標頭補上「借用該法術的演出」；`fd2_cast_group_hp_heal_spell` 標頭「heal sparkles (sprite id 0x0D)」的 0x0D 是 `SPELL_HEAL`（0x211BC、0x211CC）。
  - 各函式的 `spell_id` 參數、`data_fd2_battle_ai_best_spell_id` 可在改寫時加註 `/* enum spell_id */`，Ghidra 端要另建或調整大小相符的型別（參數多為 4 byte，enum 是 1 byte）；本單位不做。

## 套用

src/ 的修改只有新增列舉、把字面值換成常數名、一個陣列長度改用既有常數與一個 include，不改任何運算；FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）。函式標頭註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動或同一行已被其他單位改過時，以「函式名加原文」定位，只換本紀錄指明的那個字面值。本單位不依賴任何未 commit 單位。

### 1. src/include/common.h

在 `enum race_id` 的結尾（`    RACE_DRAGON      = 0x0A  /* 龍 */` 下一行的 `};`）之後、空一行，插入下面一段（後面也空一行）：

```c
/* Spell ids: the index of data_fd2_battle_spell_effect_table and of the other
 * per-spell tables (SPELL_COUNT ids), and the value of every spell_id
 * argument. The code tests the ids by range, so their order matters:
 * 0x00-0x0C attack spells (0x0A-0x0C first check
 * fd2_check_char_is_flying), 0x0D-0x10 healing, 0x11-0x13 stat boosts,
 * 0x14-0x1B status and utility spells with the sword skill 0x18 among them,
 * 0x1C-0x1E sword skills, 0x1F an unused slot, 0x20-0x23 summons. A range
 * bound is written as the spell id on the bound. */
enum spell_id {
    SPELL_FIRE                 = 0x00, /* 火炎術 */
    SPELL_BLAZE                = 0x01, /* 烈炎術 */
    SPELL_FLAME_DRAGON         = 0x02, /* 炎龍術 */
    SPELL_SKYFIRE              = 0x03, /* 天火術 */
    SPELL_SHOCK                = 0x04, /* 電擊術 */
    SPELL_THUNDERBOLT          = 0x05, /* 落雷術 */
    SPELL_THUNDERCLAP          = 0x06, /* 轟雷術 */
    SPELL_DIVINE_THUNDER       = 0x07, /* 神雷術 */
    SPELL_HOLY_BOLT            = 0x08, /* 聖光彈 */
    SPELL_DEATH_CURSE          = 0x09, /* 咒殺術 */
    SPELL_STONE_BREAK          = 0x0A, /* 碎岩術 */
    SPELL_EARTHQUAKE           = 0x0B, /* 地震術 */
    SPELL_FISSURE              = 0x0C, /* 裂地術 */
    SPELL_HEAL                 = 0x0D, /* 治療術 */
    SPELL_RECOVER              = 0x0E, /* 回復術 */
    SPELL_REGENERATE           = 0x0F, /* 再生術 */
    SPELL_DIVINE_GRACE         = 0x10, /* 神恩術 */
    SPELL_MAGIC_BLADE          = 0x11, /* 魔刃術 */
    SPELL_MAGIC_ARMOR          = 0x12, /* 魔鎧術 */
    SPELL_HASTE                = 0x13, /* 風行術 */
    SPELL_CURE_POISON          = 0x14, /* 解毒術 */
    SPELL_CURE_PARALYSIS       = 0x15, /* 袪麻術 */
    SPELL_SILENCE              = 0x16, /* 封咒術 */
    SPELL_TELEPORT             = 0x17, /* 傳送術 */
    SPELL_DRAGON_BREAKER       = 0x18, /* 破龍擊 */
    SPELL_REACTIVATE           = 0x19, /* 行動術 */
    SPELL_POISON_STRIKE        = 0x1A, /* 毒擊術 */
    SPELL_PARALYZE             = 0x1B, /* 麻庳術 */
    SPELL_BLEAK_RADIANCE_SLASH = 0x1C, /* 淒煌斬 */
    SPELL_BLAZING_BLADE        = 0x1D, /* 熾炎刀 */
    SPELL_SONIC_BLADE          = 0x1E, /* 音速刃 */
    SPELL_UNUSED_1F            = 0x1F, /* name page is blank */
    SPELL_SERAPH               = 0x20, /* 熾天使 */
    SPELL_SYLPH                = 0x21, /* 風妖精 */
    SPELL_DESTROYER            = 0x22, /* 破壞神 */
    SPELL_DARK_WRAITH          = 0x23  /* 暗邪鬼 */
};
```

### 2. src/include/anim.h

- `#include "gfx.h"` 這一行之後加一行 `#include "table.h"`（`SPELL_COUNT` 在 table.h）。
- 三張閃光色表（`data_fd2_animation_spell_palette_flash_r_table`、`_g_table`、`_b_table`）的宣告長度寫成 `SPELL_COUNT`。

### 3. src/anim/anicombt.c，fd2_animate_spell_impact_per_target

- 第 209 行 `} else if (spell_id == 0x16 && frame_idx == 7) {` → `} else if (spell_id == SPELL_SILENCE && frame_idx == 7) {`
- 第 211 行 `} else if (spell_id == 0x19) {` → `} else if (spell_id == SPELL_REACTIVATE) {`
- 第 215 行 `} else if (spell_id == 0x12 && frame_idx == 4) {` → `} else if (spell_id == SPELL_MAGIC_ARMOR && frame_idx == 4) {`
- 第 217 行 `} else if (spell_id == 0x13) {` → `} else if (spell_id == SPELL_HASTE) {`
- 第 221 行 `} else if (spell_id == 8) {` → `} else if (spell_id == SPELL_HOLY_BOLT) {`
- 第 225 行 `} else if (spell_id == 9) {` → `} else if (spell_id == SPELL_DEATH_CURSE) {`
- 同函式的 `frame_idx` 比較值與音效編號不動。

### 4. src/anim/anicine.c

fd2_play_figani_animation_loop（只改程式碼，標頭註解不動）：

- 第 1107 行 `if ((spell_id == 8) || (spell_id == 0x20) || (spell_id == 0x21)) {` → `if ((spell_id == SPELL_HOLY_BOLT) || (spell_id == SPELL_SERAPH) || (spell_id == SPELL_SYLPH)) {`
- 第 1109 行 `} else if (((int32)spell_id > 3) || (spell_id == 0x23)) {` → `} else if (((int32)spell_id > (int)SPELL_SKYFIRE) || (spell_id == SPELL_DARK_WRAITH)) {`
- 第 1119 行 `if (((spell_id == 0x18) ||` → `if (((spell_id == SPELL_DRAGON_BREAKER) ||`
- 第 1120 行 `(((int32)spell_id > 0x1B) && ((int32)spell_id < 0x1F))) &&` → `(((int32)spell_id > (int)SPELL_PARALYZE) && ((int32)spell_id < (int)SPELL_UNUSED_1F))) &&`
- 第 1129 行 `if (((int32)spell_id < 10) || ((int32)spell_id > 31)) {` → `if (((int32)spell_id < (int)SPELL_STONE_BREAK) || ((int32)spell_id >= (int)SPELL_SERAPH)) {`；gate 不是 identical 時，這一行的後半改成 `((int32)spell_id > (int)SPELL_SERAPH - 1)` 再試。
- 第 1151 行與第 1161 行（兩行相同）`if (((int32)spell_id < 10) || (spell_id == 0x1C)) {` → `if (((int32)spell_id < (int)SPELL_STONE_BREAK) || (spell_id == SPELL_BLEAK_RADIANCE_SLASH)) {`

fd2_animate_spell_hit_cinematic：

- 第 1350 行與第 1372 行（兩行相同）`if (spell_type_idx == 7 || spell_type_idx == 3) {` → `if (spell_type_idx == SPELL_DIVINE_THUNDER || spell_type_idx == SPELL_SKYFIRE) {`。參數名不改。

### 5. src/anim/anispell.c，fd2_play_spell_cast_sequence（標頭註解不動）

- 第 535 行 `if ((int)spell_id >= 0x20) {` → `if ((int)spell_id >= (int)SPELL_SERAPH) {`
- 第 541 行 `if ((spell_id == 0x18) || (0x1b < (int)spell_id)) {` → `if ((spell_id == SPELL_DRAGON_BREAKER) || ((int)SPELL_PARALYZE < (int)spell_id)) {`
- 第 547 行 `if (spell_id == 8) {` → `if (spell_id == SPELL_HOLY_BOLT) {`
- 第 550 行 `} else if (3 < (int)spell_id) {` → `} else if ((int)SPELL_SKYFIRE < (int)spell_id) {`
- 第 643、787 行 `if (spell_id == 9) {` → `if (spell_id == SPELL_DEATH_CURSE) {`（兩處）
- 第 668、704、774 行 `if (spell_id != 9) {` → `if (spell_id != SPELL_DEATH_CURSE) {`（三處，縮排照原樣）
- 第 695 行 `if ((spell_id == 7) || (spell_id == 3) || (spell_id == 9)) {` → `if ((spell_id == SPELL_DIVINE_THUNDER) || (spell_id == SPELL_SKYFIRE) || (spell_id == SPELL_DEATH_CURSE)) {`
- 函式中的註解（第 642、786 行的「spell_id == 9 only」等）不動。

### 6. src/spell/spelleff.c

fd2_apply_use_effect_dispatch：

- 第 40 行 `caster_idx, 0x14, target_count, …` 的 `0x14` → `SPELL_CURE_POISON`
- 第 48 行 `caster_idx, 0x15, target_count, …` 的 `0x15` → `SPELL_CURE_PARALYSIS`
- 第 56 行 `target_count, p_target_array, 0x11);` → `target_count, p_target_array, SPELL_MAGIC_BLADE);`
- 第 60 行 `target_count, p_target_array, 0x12);` → `target_count, p_target_array, SPELL_MAGIC_ARMOR);`
- 第 64 行 `target_count, p_target_array, 0x13);` → `target_count, p_target_array, SPELL_HASTE);`
- 第 68、70 行 `caster_idx, 0x0D, target_count, p_target_array);` 的 `0x0D` → `SPELL_HEAL`（兩處）
- 第 93 行 `caster_idx, 0x1B, target_count, …` 的 `0x1B` → `SPELL_PARALYZE`
- 第 103、107 行 `target_count, p_target_array, 0x0D);` → `target_count, p_target_array, SPELL_HEAL);`（兩處）
- 第 117 行 `target_count, p_target_array, 0x13);` → `target_count, p_target_array, SPELL_HASTE);`
- 第 145 行 `caster_idx, 0x16, target_count, …` 的 `0x16` → `SPELL_SILENCE`（原版在 0x21024 推的是 EAX，值同為 0x16，codegen 不變）

其他函式：

- fd2_cast_spell_17_teleport 第 413 行 `fd2_deduct_caster_mp(caster, 0x17);` → `fd2_deduct_caster_mp(caster, SPELL_TELEPORT);`
- fd2_cast_group_hp_heal_spell 第 469、471 行 `caster_idx, 0x0D, n_targets, targets);` 的 `0x0D` → `SPELL_HEAL`（兩處）
- fd2_execute_offensive_single_target_spell_id_9：第 575 行 `(uint32)caster_unit_id, 9, (uint32)n_targets,` 的 `9` → `SPELL_DEATH_CURSE`；第 577 行 `fd2_deduct_caster_mp((uint32)caster_unit_id, 9);` → `fd2_deduct_caster_mp((uint32)caster_unit_id, SPELL_DEATH_CURSE);`；第 580 行 `(uint32)*target_id_array, 9);` → `(uint32)*target_id_array, SPELL_DEATH_CURSE);`
- fd2_cast_ap_boost_spell 第 703、706 行 `(uint32)caster_unit_id, 0x11,` → `(uint32)caster_unit_id, SPELL_MAGIC_BLADE,`（兩處）
- fd2_cast_dp_boost_spell 第 798、801 行 `(uint32)caster_unit_id, 0x12,` → `(uint32)caster_unit_id, SPELL_MAGIC_ARMOR,`（兩處）
- fd2_cast_speed_boost_spell 第 895、897 行 `caster_unit_id, 0x13, num_targets, target_id_array);` 的 `0x13` → `SPELL_HASTE`（兩處）
- fd2_execute_reactivate_spell_id_25：第 967 行 `fd2_deduct_caster_mp((uint32)caster_unit_id, 0x19);` → `fd2_deduct_caster_mp((uint32)caster_unit_id, SPELL_REACTIVATE);`；第 969、972 行 `(uint32)caster_unit_id, 0x19,` → `(uint32)caster_unit_id, SPELL_REACTIVATE,`（兩處）

### 7. src/spell/spell.c（各處理函式的程式碼，註解不動）

- fd2_spell_handler_id_0／1／2／3／8_via_targeted_blink：`fd2_execute_offensive_targeted_spell(caster, 0, n_tgt, (int)tgt_arr);` 的 `0` → `SPELL_FIRE`；`1` → `SPELL_BLAZE`；`2` → `SPELL_FLAME_DRAGON`；`3` → `SPELL_SKYFIRE`；`8` → `SPELL_HOLY_BOLT`（第 26、32、38、44、50 行）
- fd2_spell_handler_id_4／5／6／7_via_full_screen_flash：`caster, 4, n_tgt, (int)tgt_arr);` 的 `4` → `SPELL_SHOCK`；`5` → `SPELL_THUNDERBOLT`；`6` → `SPELL_THUNDERCLAP`；`7` → `SPELL_DIVINE_THUNDER`（第 59、66、73、80 行）
- fd2_cast_spell_0a_basic／0b_with_prefx／0c_with_prefx：`caster, 0xa, n_tgt, tgt_arr);` 的 `0xa` → `SPELL_STONE_BREAK`；`0xb` → `SPELL_EARTHQUAKE`；`0xc` → `SPELL_FISSURE`（第 89、101、114 行）。同函式的 `fd2_play_sfx_with_handle(…, 2, 1)` 與 `fd2_play_rising_pre_cast_effect(caster, 0xf, 10)` 等不動。
- fd2_cast_spell_0d／0e／0f／10_variant_b：`fd2_execute_variant_b_heal_cast(caster, 0xd, n_tgt, (int)tgt_arr);` 的 `0xd` → `SPELL_HEAL`；`0xe` → `SPELL_RECOVER`；`0xf` → `SPELL_REGENERATE`；`0x10` → `SPELL_DIVINE_GRACE`（第 131、142、153、167 行）。`fd2_play_sfx_with_handle(…, 0xb, 1)` 與 slide 參數不動。
- fd2_cast_spell_11_ap_boost 第 179 行與 fd2_cast_spell_12_dp_boost 第 191 行 `fd2_deduct_caster_mp(caster, 0x12);` → `fd2_deduct_caster_mp(caster, SPELL_MAGIC_ARMOR);`（兩處）
- fd2_cast_spell_13_speed_boost 第 205 行 `fd2_deduct_caster_mp(caster, 0x13);` → `fd2_deduct_caster_mp(caster, SPELL_HASTE);`
- fd2_cast_spell_14_dispatch 第 220 行 `caster, 0x14, n_tgt, …` 的 `0x14` → `SPELL_CURE_POISON`；fd2_cast_spell_15_dispatch 第 232 行 `caster, 0x15, n_tgt, …` 的 `0x15` → `SPELL_CURE_PARALYSIS`
- fd2_cast_spell_16_dispatch 第 248 行 `caster, 0x16, n_tgt, …` 的 `0x16` → `SPELL_SILENCE`；fd2_cast_spell_1a_dispatch 第 261 行 `caster, 0x1a, n_tgt, …` 的 `0x1a` → `SPELL_POISON_STRIKE`；fd2_cast_spell_1b_dispatch 第 275 行 `caster, 0x1b, n_tgt, …` 的 `0x1b` → `SPELL_PARALYZE`

### 8. src/spell/spellcin.c

fd2_execute_special_attack_skill：

- 第 1101 行 `if (spell_id == 0x18) {` → `if (spell_id == SPELL_DRAGON_BREAKER) {`
- 第 1103 行 `} else if (spell_id == 0x1c) {` → `} else if (spell_id == SPELL_BLEAK_RADIANCE_SLASH) {`
- 第 1105 行 `} else if (spell_id == 0x1d) {` → `} else if (spell_id == SPELL_BLAZING_BLADE) {`
- 第 1149、1206 行 `if (spell_id == 0x1c) {` → `if (spell_id == SPELL_BLEAK_RADIANCE_SLASH) {`（兩處）
- 第 1176 行 `(uint32)(spell_id != 0x1c),` → `(uint32)(spell_id != SPELL_BLEAK_RADIANCE_SLASH),`
- 第 1187 行 `if (spell_id != 0x1c) {` → `if (spell_id != SPELL_BLEAK_RADIANCE_SLASH) {`

fd2_execute_summon_spell_cast（標頭註解不動）：

- 第 1431 行 `(uint32)((uint8 *)&sfx_bank_index)[spell_id - 0x20]);` → `(uint32)((uint8 *)&sfx_bank_index)[spell_id - SPELL_SERAPH]);`（0x28141 的位移已摺進 −0x20，值相同）
- 第 1463 行 `if (spell_id == 0x21 || spell_id == 0x22) {` → `if (spell_id == SPELL_SYLPH || spell_id == SPELL_DESTROYER) {`
- 第 1473 行 `if (spell_id == 0x22 && uVar3 == 2) {` → `if (spell_id == SPELL_DESTROYER && uVar3 == 2) {`
- 第 1476 行 `} else if (spell_id == 0x23 && uVar3 == 1) {` → `} else if (spell_id == SPELL_DARK_WRAITH && uVar3 == 1) {`
- 第 1479 行 `} else if (spell_id == 0x21 && uVar3 == 6) {` → `} else if (spell_id == SPELL_SYLPH && uVar3 == 6) {`
- 第 1482 行 `} else if (spell_id == 0x20 && uVar3 == 1) {` → `} else if (spell_id == SPELL_SERAPH && uVar3 == 1) {`
- 第 1489 行 `summon_idx = (uint8)(spell_id - 0x20);` → `summon_idx = (uint8)(spell_id - SPELL_SERAPH);`
- 第 1492 行 `if (spell_id == 0x20 || spell_id == 0x23) {` → `if (spell_id == SPELL_SERAPH || spell_id == SPELL_DARK_WRAITH) {`
- 第 1554 行 `if (spell_id == 0x20) {` → `if (spell_id == SPELL_SERAPH) {`
- 第 1556 行 `(uint32)target_id_array, 0x20);` → `(uint32)target_id_array, SPELL_SERAPH);`
- 第 1557 行 `} else if (spell_id == 0x21) {` → `} else if (spell_id == SPELL_SYLPH) {`
- 第 1565 行 `} else if (spell_id == 0x22) {` → `} else if (spell_id == SPELL_DESTROYER) {`
- 第 1574 行 `} else if (spell_id == 0x23) {` → `} else if (spell_id == SPELL_DARK_WRAITH) {`
- 第 1575 行 `fd2_cast_status_inflict_spell(caster_idx, 0x1a, n_targets,` → `fd2_cast_status_inflict_spell(caster_idx, SPELL_POISON_STRIKE, n_targets,`
- 第 1578 行 `fd2_cast_status_inflict_spell(caster_idx, 0x16, n_targets,` → `fd2_cast_status_inflict_spell(caster_idx, SPELL_SILENCE, n_targets,`
- 第 1581 行 `fd2_cast_status_inflict_spell(caster_idx, 0x1b, n_targets,` → `fd2_cast_status_inflict_spell(caster_idx, SPELL_PARALYZE, n_targets,`

### 9. src/battle/btl_aisc.c，fd2_score_spell_candidate（標頭註解不動）與 runtime_char.md

- 第 37 行 `if ((int)spell_id < 0xd) {` → `if ((int)spell_id < (int)SPELL_HEAL) {`
- 第 39 行 `if ((int)spell_id >= 10) {` → `if ((int)spell_id >= (int)SPELL_STONE_BREAK) {`
- 第 59 行 `} else if ((int)spell_id < 0x11) {` → `} else if ((int)spell_id < (int)SPELL_MAGIC_BLADE) {`
- 第 79 行 `} else if ((int)spell_id < 0x14) {` → `} else if ((int)spell_id < (int)SPELL_CURE_POISON) {`
- 第 82 行 `(int)spell_id + (offsetof(runtime_char, status_turns) - 0x11), AI_SCORE_SPELL_BUFF_TARGET);` → `(int)spell_id + (offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE), AI_SCORE_SPELL_BUFF_TARGET);`
- 第 83 行 `} else if (spell_id == 0x14) {` → `} else if (spell_id == SPELL_CURE_POISON) {`（與第 79 行共用 0x15CB0 的同一次比較）
- 第 92 行 `} else if (spell_id == 0x15) {` → `} else if (spell_id == SPELL_CURE_PARALYSIS) {`
- 第 101 行 `} else if (spell_id == 0x16) {` → `} else if (spell_id == SPELL_SILENCE) {`
- 第 112 行 `} else if (spell_id == 0x1a) {` → `} else if (spell_id == SPELL_POISON_STRIKE) {`
- 第 115 行 `} else if (spell_id == 0x1b) {` → `} else if (spell_id == SPELL_PARALYZE) {`
- rebuild_info/records/data/runtime_char.md：I:00015cbd:1 的 src/ 寫法隨第 82 行改變，兩格同時改：「## 決定」中位置 `param:fd2_score_spell_candidate#0`、值 `0x11` 那一列（本紀錄寫成時第 434 行）的第 4 欄 `offsetof(runtime_char, status_turns) - 0x11` → `offsetof(runtime_char, status_turns) - SPELL_MAGIC_BLADE`；「## 紀錄對應」中 key `I:00015cbd:1` 那一列（第 1727 行）的第 2 欄同樣改。兩列的「說明」與其他列都不動。`unit.py check` 與 `unit.py commit` 都加 `--also runtime_char`；check 點到 runtime_char.md 的失敗時停下回報 blocked。

### 10. src/battle/btl_ai.c

- fd2_execute_ai_offensive_spell 第 282 行 `if ((int)data_fd2_battle_ai_best_spell_id < 10 &&` → `if ((int)data_fd2_battle_ai_best_spell_id < (int)SPELL_STONE_BREAK &&`
- fd2_attack_action_dispatch 第 497 行 `if ((int)data_fd2_battle_ai_best_spell_id < 0xB) {` → `if ((int)data_fd2_battle_ai_best_spell_id < (int)SPELL_EARTHQUAKE) {`

### 11. src/battle/battle.c，fd2_calc_magic_damage

- 第 191 行 `if (((int)spell_id > 9) && ((int)spell_id < 0xd)) {` → `if (((int)spell_id > (int)SPELL_DEATH_CURSE) && ((int)spell_id < (int)SPELL_HEAL)) {`。標頭第 171 行的錯誤說明不改（交第 36 張）。

### 12. src/spell/spellsel.c，fd2_spell_selection_menu_main

- 第 402 行 `if (aoe_kind != 0 && spell_id == 0x17) {` → `if (aoe_kind != 0 && spell_id == SPELL_TELEPORT) {`
- 第 430 行 `else if (aoe_kind == 0 || spell_id == 0x17) {` → `else if (aoe_kind == 0 || spell_id == SPELL_TELEPORT) {`
- 第 454 行 `if (spell_id == 0x1e) {` → `if (spell_id == SPELL_SONIC_BLADE) {`
- 第 479 行 `if (spell_id < 9 || spell_id == 0x18 || spell_id > 0x1b) {` → `if (spell_id < SPELL_DEATH_CURSE || spell_id == SPELL_DRAGON_BREAKER || spell_id > SPELL_PARALYZE) {`（`spell_id` 是 `uint32`，不加轉型）
- 第 444 行的註解不動。

### 13. src/field/chend2.c，fd2_chapter_27_end

- 第 796 行 `fd2_animate_status_effect_overlay_flicker(0, 0x13, 1,` → `fd2_animate_status_effect_overlay_flicker(0, SPELL_HASTE, 1,`

### 14. tests/ 與驗證

- tests/ 不需修改：本設計只新增名稱，沒有改名。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。不同時：先確認每個關係比較都有 `(int)` 轉型（見「型別、長度、邊界與依據」），再試第 4 項第 1129 行的替代寫法；仍不同就還原並回報 changed。

Ghidra 的 enum `spell_id`（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立；三張閃光色表在 Ghidra 的長度不變（各 36 byte）。本單位沒有全域、沒有標籤項目。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_play_spell_cast_sequence#1 | 0x9 | 6 | SPELL_DEATH_CURSE | 0002a6d1, 0002ab4b, 0002ad1d, 0002adcc, 0002afe8, 0002b245, 0002b271 | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| param:fd2_execute_special_attack_skill#1 | 0x1c | 5 | SPELL_BLEAK_RADIANCE_SLASH | 00027700, 000277cc, 00027982, 00027aa3, 00027b85, 00027c6d | 淒煌斬 |
| param:fd2_execute_summon_spell_cast#1 | 0x20 | 4 | SPELL_SERAPH | 00028352, 0002836f, 00028375, 0002857f | 熾天使；0x2836F 是 `spell_id - SPELL_SERAPH` 的召喚索引 |
| param:fd2_execute_summon_spell_cast#1 | 0x21 | 3 | SPELL_SYLPH | 00028278, 00028346, 000285a1 | 風妖精 |
| param:fd2_execute_summon_spell_cast#1 | 0x22 | 3 | SPELL_DESTROYER | 0002827f, 0002831e, 000285f4 | 破壞神 |
| param:fd2_execute_summon_spell_cast#1 | 0x23 | 3 | SPELL_DARK_WRAITH | 000282a0, 0002837c, 0002864d | 暗邪鬼 |
| param:fd2_play_figani_animation_loop#1 | 0xa | 3 | SPELL_STONE_BREAK | 0002b66a, 0002b766, 0002b7e0, 0002b977 | 有號 `< (int)SPELL_STONE_BREAK`（JL） |
| m:stack[] | 0x17 | 2 | SPELL_TELEPORT | 0001d19f, 0001d1a7, 0001d295, 0001d29d | 傳送術；0x1D2A0 的 JZ 恆不成立，照原樣 |
| param:fd2_animate_spell_hit_cinematic#7 | 0x3 | 2 | SPELL_SKYFIRE | 0002ba37, 0002bb2c, 0002bc3c | 天火術 |
| param:fd2_animate_spell_hit_cinematic#7 | 0x7 | 2 | SPELL_DIVINE_THUNDER | 0002ba37, 0002bb27, 0002bc37 | 神雷術 |
| param:fd2_animate_spell_impact_per_target#1 | 0x9 | 2 | SPELL_DEATH_CURSE | 0001c4dd, 0001c720, 000214cb | 比較與呼叫參數 |
| param:fd2_animate_spell_impact_per_target#1 | 0xd | 2 | SPELL_HEAL | 00020dc4, 000211bc | 治療術的演出（MP 回復道具與群體回復借用） |
| param:fd2_animate_spell_impact_per_target#1 | 0x12 | 2 | SPELL_MAGIC_ARMOR | 0001c6d5, 0002287f | 魔鎧術 |
| param:fd2_animate_spell_impact_per_target#1 | 0x13 | 2 | SPELL_HASTE | 0001c6e8, 000229b0 | 風行術 |
| param:fd2_animate_spell_impact_per_target#1 | 0x19 | 2 | SPELL_REACTIVATE | 0001c6c0, 00022c33 | 行動術 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0xd | 2 | SPELL_HEAL | 00020ddd, 000211cc | 第 2 個參數是法術編號 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x13 | 2 | SPELL_HASTE | 000229c6, 000253f6 | 0x253F6 是第 27 章結局借用風行術的閃爍色 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0xd | 2 | SPELL_HEAL | 00020ed5, 00020ef2, 00021092, 000210a6 | 第 7 個參數是借用演出的法術編號 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x13 | 2 | SPELL_HASTE | 00020d9e, 00020f2d, 00021092, 000210a6 | 同上 |
| param:fd2_calc_magic_damage#1 | 0x9 | 2 | SPELL_DEATH_CURSE | 0001c7c6, 000214e7 | 0x1C7C6 是有號 `> (int)SPELL_DEATH_CURSE`（JLE）；0x214E7 是呼叫參數 |
| param:fd2_cast_status_inflict_spell#1 | 0x1b | 2 | SPELL_PARALYZE | 00020e7e, 000286a2 | 麻庳術 |
| param:fd2_deduct_caster_mp#1 | 0x12 | 2 | SPELL_MAGIC_ARMOR | 0001ca94, 000226fe, 00022843 | 0x226FE 是魔刃術處理函式以魔鎧術的 MP 消耗扣 MP，照原版 |
| param:fd2_play_figani_animation_loop#1 | 0x1c | 2 | SPELL_BLEAK_RADIANCE_SLASH | 0002b7e5, 0002b97c | 淒煌斬 |
| param:fd2_play_figani_animation_loop#1 | 0x20 | 2 | SPELL_SERAPH | 0002b695, 0002b76b | 0x2B76B 寫成 `>= (int)SPELL_SERAPH`（JL） |
| param:fd2_play_spell_cast_sequence#1 | 0x3 | 2 | SPELL_SKYFIRE | 0002a81f, 0002afdf | 0x2A81F 是有號 `(int)SPELL_SKYFIRE < (int)spell_id`（JLE） |
| m:g:data_fd2_battle_ai_best_spell_id | 0xa | 1 | SPELL_STONE_BREAK | 000153de, 000153e5 | 有號 `< (int)SPELL_STONE_BREAK`（JGE） |
| m:g:data_fd2_battle_ai_best_spell_id | 0xb | 1 | SPELL_EARTHQUAKE | 00014fc8, 00014fcf | 有號 `< SPELL_EARTHQUAKE`（JGE；`data_fd2_battle_ai_best_spell_id` 是 `int32`，不必轉型） |
| m:stack[] | 0x9 | 1 | SPELL_DEATH_CURSE | 0001d40c, 0001d414 | 選單路徑的分流下界 |
| m:stack[] | 0x18 | 1 | SPELL_DRAGON_BREAKER | 0001d419 | 破龍擊 |
| m:stack[] | 0x1b | 1 | SPELL_PARALYZE | 0001d41e, 0001d421 | 選單路徑的分流上界 |
| m:stack[] | 0x1e | 1 | SPELL_SONIC_BLADE | 0001d300, 0001d308 | 音速刃 |
| param:fd2_animate_spell_impact_per_target#1 | 0x8 | 1 | SPELL_HOLY_BOLT | 0001c704 | 聖光彈 |
| param:fd2_animate_spell_impact_per_target#1 | 0x11 | 1 | SPELL_MAGIC_BLADE | 0002273a | 魔刃術 |
| param:fd2_animate_spell_impact_per_target#1 | 0x16 | 1 | SPELL_SILENCE | 0001c6b0 | 封咒術 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x11 | 1 | SPELL_MAGIC_BLADE | 00022750 | 魔刃術 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x12 | 1 | SPELL_MAGIC_ARMOR | 00022895 | 魔鎧術 |
| param:fd2_animate_status_effect_overlay_flicker#1 | 0x19 | 1 | SPELL_REACTIVATE | 00022c43 | 行動術 |
| param:fd2_apply_attack_spell_damage#3 | 0x20 | 1 | SPELL_SERAPH | 00028586 | 熾天使的傷害 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x11 | 1 | SPELL_MAGIC_BLADE | 00020d57 | 借用魔刃術的演出 |
| param:fd2_apply_item_stat_modifier_with_anim#6 | 0x12 | 1 | SPELL_MAGIC_ARMOR | 00020d84 | 借用魔鎧術的演出 |
| param:fd2_apply_status_effect_with_anim#1 | 0x14 | 1 | SPELL_CURE_POISON | 00022a99 | 解毒術 |
| param:fd2_apply_status_effect_with_anim#1 | 0x15 | 1 | SPELL_CURE_PARALYSIS | 00022bda | 袪麻術 |
| param:fd2_calc_magic_damage#1 | 0xd | 1 | SPELL_HEAL | 0001c7d0, 0001c7d8 | 有號 `< (int)SPELL_HEAL`（JGE） |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xa | 1 | SPELL_STONE_BREAK | 00021539 | 碎岩術 |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xb | 1 | SPELL_EARTHQUAKE | 00021893 | 地震術 |
| param:fd2_cast_earthquake_spell_with_screen_shake#1 | 0xc | 1 | SPELL_FISSURE | 00021ad2 | 裂地術 |
| param:fd2_cast_status_cure_spell#1 | 0x14 | 1 | SPELL_CURE_POISON | 00020d05 | 解毒術 |
| param:fd2_cast_status_cure_spell#1 | 0x15 | 1 | SPELL_CURE_PARALYSIS | 00020d4e | 袪麻術 |
| param:fd2_cast_status_inflict_spell#1 | 0x16 | 1 | SPELL_SILENCE | 00028680 | 封咒術 |
| param:fd2_cast_status_inflict_spell#1 | 0x1a | 1 | SPELL_POISON_STRIKE | 0002865e | 毒擊術 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x16 | 1 | SPELL_SILENCE | 00022bf5 | 封咒術 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x1a | 1 | SPELL_POISON_STRIKE | 00022cd3 | 毒擊術 |
| param:fd2_cast_status_inflict_spell_wrapper#1 | 0x1b | 1 | SPELL_PARALYZE | 00022e55 | 麻庳術 |
| param:fd2_deduct_caster_mp#1 | 0x9 | 1 | SPELL_DEATH_CURSE | 000214d9 | 咒殺術 |
| param:fd2_deduct_caster_mp#1 | 0x13 | 1 | SPELL_HASTE | 00022974 | 風行術 |
| param:fd2_deduct_caster_mp#1 | 0x17 | 1 | SPELL_TELEPORT | 000221a5 | 傳送術 |
| param:fd2_deduct_caster_mp#1 | 0x19 | 1 | SPELL_REACTIVATE | 00022c23 | 行動術 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x4 | 1 | SPELL_SHOCK | 000213a8 | 電擊術 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x5 | 1 | SPELL_THUNDERBOLT | 0002145b | 落雷術 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x6 | 1 | SPELL_THUNDERCLAP | 00021474 | 轟雷術 |
| param:fd2_execute_offensive_full_screen_flash_spell#1 | 0x7 | 1 | SPELL_DIVINE_THUNDER | 0002148d | 神雷術 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x0 | 1 | SPELL_FIRE | 00021218 | 火炎術 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x1 | 1 | SPELL_BLAZE | 0002135d | 烈炎術 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x2 | 1 | SPELL_FLAME_DRAGON | 00021376 | 炎龍術 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x3 | 1 | SPELL_SKYFIRE | 0002138f | 天火術 |
| param:fd2_execute_offensive_targeted_spell#1 | 0x8 | 1 | SPELL_HOLY_BOLT | 000214a6 | 聖光彈 |
| param:fd2_execute_special_attack_skill#1 | 0x18 | 1 | SPELL_DRAGON_BREAKER | 00027700, 000277b5 | 破龍擊 |
| param:fd2_execute_special_attack_skill#1 | 0x1d | 1 | SPELL_BLAZING_BLADE | 000277e3 | 熾炎刀 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xd | 1 | SPELL_HEAL | 00021b09 | 治療術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xe | 1 | SPELL_RECOVER | 00021bc9 | 回復術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0xf | 1 | SPELL_REGENERATE | 0002214c | 再生術 |
| param:fd2_execute_variant_b_heal_cast#1 | 0x10 | 1 | SPELL_DIVINE_GRACE | 00022183 | 神恩術 |
| param:fd2_play_figani_animation_loop#1 | 0x3 | 1 | SPELL_SKYFIRE | 0002b6a9, 0002b6ac | 有號 `> (int)SPELL_SKYFIRE`（JG） |
| param:fd2_play_figani_animation_loop#1 | 0x8 | 1 | SPELL_HOLY_BOLT | 0002b690 | 聖光彈 |
| param:fd2_play_figani_animation_loop#1 | 0x18 | 1 | SPELL_DRAGON_BREAKER | 0002b70a | 破龍擊 |
| param:fd2_play_figani_animation_loop#1 | 0x1b | 1 | SPELL_PARALYZE | 0002b70f, 0002b712 | 劍技段的下界，有號 `> (int)SPELL_PARALYZE`（JLE） |
| param:fd2_play_figani_animation_loop#1 | 0x1f | 1 | SPELL_UNUSED_1F | 0002b714, 0002b717 | 劍技段的上界，有號 `< (int)SPELL_UNUSED_1F`（JGE） |
| param:fd2_play_figani_animation_loop#1 | 0x21 | 1 | SPELL_SYLPH | 0002b69a | 風妖精 |
| param:fd2_play_figani_animation_loop#1 | 0x23 | 1 | SPELL_DARK_WRAITH | 0002b6ae | 暗邪鬼；條件恆假，照原樣 |
| param:fd2_play_spell_cast_sequence#1 | 0x7 | 1 | SPELL_DIVINE_THUNDER | 0002afd6 | 神雷術 |
| param:fd2_play_spell_cast_sequence#1 | 0x8 | 1 | SPELL_HOLY_BOLT | 0002a802 | 聖光彈 |
| param:fd2_play_spell_cast_sequence#1 | 0x18 | 1 | SPELL_DRAGON_BREAKER | 0002a7db | 破龍擊 |
| param:fd2_play_spell_cast_sequence#1 | 0x1b | 1 | SPELL_PARALYZE | 0002a7e0, 0002a7e3 | 有號 `(int)SPELL_PARALYZE < (int)spell_id`（JLE） |
| param:fd2_play_spell_cast_sequence#1 | 0x20 | 1 | SPELL_SERAPH | 0002a7b3, 0002a7b6 | 有號 `>= (int)SPELL_SERAPH`（JL） |
| param:fd2_score_spell_candidate#0 | 0xa | 1 | SPELL_STONE_BREAK | 00015be1, 00015be6 | 有號 `>= (int)SPELL_STONE_BREAK`（JL） |
| param:fd2_score_spell_candidate#0 | 0xd | 1 | SPELL_HEAL | 00015ba0, 00015ba5 | 有號 `< (int)SPELL_HEAL`（JGE） |
| param:fd2_score_spell_candidate#0 | 0x11 | 1 | SPELL_MAGIC_BLADE | 00015c21, 00015c26 | 有號 `< (int)SPELL_MAGIC_BLADE`（JGE） |
| param:fd2_score_spell_candidate#0 | 0x14 | 1 | SPELL_CURE_POISON | 00015cb0, 00015cb5, 00015cc6 | 有號 `< (int)SPELL_CURE_POISON`（JGE）；0x15CC6 的 JNZ 沿用同一次比較，即第 83 行的 `== SPELL_CURE_POISON` |
| param:fd2_score_spell_candidate#0 | 0x15 | 1 | SPELL_CURE_PARALYSIS | 00015cf9 | 袪麻術 |
| param:fd2_score_spell_candidate#0 | 0x16 | 1 | SPELL_SILENCE | 00015d30 | 封咒術 |
| param:fd2_score_spell_candidate#0 | 0x1a | 1 | SPELL_POISON_STRIKE | 00015d71 | 毒擊術 |
| param:fd2_score_spell_candidate#0 | 0x1b | 1 | SPELL_PARALYZE | 00015d7e | 麻庳術 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00014fc8:1 | SPELL_EARTHQUAKE | 有號 `< SPELL_EARTHQUAKE`（JGE；`data_fd2_battle_ai_best_spell_id` 是 `int32`，不必轉型） |
| I:000153de:1 | SPELL_STONE_BREAK | 有號 `< (int)SPELL_STONE_BREAK`（JGE） |
| I:00015ba0:1 | SPELL_HEAL | 有號 `< (int)SPELL_HEAL`（JGE） |
| I:00015be1:1 | SPELL_STONE_BREAK | 有號 `>= (int)SPELL_STONE_BREAK`（JL） |
| I:00015c21:1 | SPELL_MAGIC_BLADE | 有號 `< (int)SPELL_MAGIC_BLADE`（JGE） |
| I:00015cb0:1 | SPELL_CURE_POISON | 有號 `< (int)SPELL_CURE_POISON`（JGE）；0x15CC6 的 JNZ 沿用同一次比較，即第 83 行的 `== SPELL_CURE_POISON` |
| I:00015cf9:1 | SPELL_CURE_PARALYSIS | 袪麻術 |
| I:00015d30:1 | SPELL_SILENCE | 封咒術 |
| I:00015d71:1 | SPELL_POISON_STRIKE | 毒擊術 |
| I:00015d7e:1 | SPELL_PARALYZE | 麻庳術 |
| I:0001c6b0:1 | SPELL_SILENCE | 封咒術 |
| I:0001c6c0:1 | SPELL_REACTIVATE | 行動術 |
| I:0001c6d5:1 | SPELL_MAGIC_ARMOR | 魔鎧術 |
| I:0001c6e8:1 | SPELL_HASTE | 風行術 |
| I:0001c704:1 | SPELL_HOLY_BOLT | 聖光彈 |
| I:0001c720:1 | SPELL_DEATH_CURSE | 比較與呼叫參數 |
| I:0001c7c6:1 | SPELL_DEATH_CURSE | 0x1C7C6 是有號 `> (int)SPELL_DEATH_CURSE`（JLE）；0x214E7 是呼叫參數 |
| I:0001c7d0:1 | SPELL_HEAL | 有號 `< (int)SPELL_HEAL`（JGE） |
| I:0001d1a7:1 | SPELL_TELEPORT | 傳送術；0x1D2A0 的 JZ 恆不成立，照原樣 |
| I:0001d29d:1 | SPELL_TELEPORT | 傳送術；0x1D2A0 的 JZ 恆不成立，照原樣 |
| I:0001d308:1 | SPELL_SONIC_BLADE | 音速刃 |
| I:0001d414:1 | SPELL_DEATH_CURSE | 選單路徑的分流下界 |
| I:0001d419:1 | SPELL_DRAGON_BREAKER | 破龍擊 |
| I:0001d41e:1 | SPELL_PARALYZE | 選單路徑的分流上界 |
| I:00020d05:0 | SPELL_CURE_POISON | 解毒術 |
| I:00020d4e:0 | SPELL_CURE_PARALYSIS | 袪麻術 |
| I:00020d57:0 | SPELL_MAGIC_BLADE | 借用魔刃術的演出 |
| I:00020d84:0 | SPELL_MAGIC_ARMOR | 借用魔鎧術的演出 |
| I:00020d9e:0 | SPELL_HASTE | 同上 |
| I:00020dc4:0 | SPELL_HEAL | 治療術的演出（MP 回復道具與群體回復借用） |
| I:00020ddd:0 | SPELL_HEAL | 第 2 個參數是法術編號 |
| I:00020e7e:0 | SPELL_PARALYZE | 麻庳術 |
| I:00020ed5:0 | SPELL_HEAL | 第 7 個參數是借用演出的法術編號 |
| I:00020ef2:0 | SPELL_HEAL | 第 7 個參數是借用演出的法術編號 |
| I:00020f2d:0 | SPELL_HASTE | 同上 |
| I:000211bc:0 | SPELL_HEAL | 治療術的演出（MP 回復道具與群體回復借用） |
| I:000211cc:0 | SPELL_HEAL | 第 2 個參數是法術編號 |
| I:00021218:0 | SPELL_FIRE | 火炎術 |
| I:0002135d:0 | SPELL_BLAZE | 烈炎術 |
| I:00021376:0 | SPELL_FLAME_DRAGON | 炎龍術 |
| I:0002138f:0 | SPELL_SKYFIRE | 天火術 |
| I:000213a8:0 | SPELL_SHOCK | 電擊術 |
| I:0002145b:0 | SPELL_THUNDERBOLT | 落雷術 |
| I:00021474:0 | SPELL_THUNDERCLAP | 轟雷術 |
| I:0002148d:0 | SPELL_DIVINE_THUNDER | 神雷術 |
| I:000214a6:0 | SPELL_HOLY_BOLT | 聖光彈 |
| I:000214cb:0 | SPELL_DEATH_CURSE | 比較與呼叫參數 |
| I:000214d9:0 | SPELL_DEATH_CURSE | 咒殺術 |
| I:000214e7:0 | SPELL_DEATH_CURSE | 0x1C7C6 是有號 `> (int)SPELL_DEATH_CURSE`（JLE）；0x214E7 是呼叫參數 |
| I:00021539:0 | SPELL_STONE_BREAK | 碎岩術 |
| I:00021893:0 | SPELL_EARTHQUAKE | 地震術 |
| I:00021ad2:0 | SPELL_FISSURE | 裂地術 |
| I:00021b09:0 | SPELL_HEAL | 治療術 |
| I:00021bc9:0 | SPELL_RECOVER | 回復術 |
| I:0002214c:0 | SPELL_REGENERATE | 再生術 |
| I:00022183:0 | SPELL_DIVINE_GRACE | 神恩術 |
| I:000221a5:0 | SPELL_TELEPORT | 傳送術 |
| I:000226fe:0 | SPELL_MAGIC_ARMOR | 0x226FE 是魔刃術處理函式以魔鎧術的 MP 消耗扣 MP，照原版 |
| I:0002273a:0 | SPELL_MAGIC_BLADE | 魔刃術 |
| I:00022750:0 | SPELL_MAGIC_BLADE | 魔刃術 |
| I:00022843:0 | SPELL_MAGIC_ARMOR | 0x226FE 是魔刃術處理函式以魔鎧術的 MP 消耗扣 MP，照原版 |
| I:0002287f:0 | SPELL_MAGIC_ARMOR | 魔鎧術 |
| I:00022895:0 | SPELL_MAGIC_ARMOR | 魔鎧術 |
| I:00022974:0 | SPELL_HASTE | 風行術 |
| I:000229b0:0 | SPELL_HASTE | 風行術 |
| I:000229c6:0 | SPELL_HASTE | 0x253F6 是第 27 章結局借用風行術的閃爍色 |
| I:00022a99:0 | SPELL_CURE_POISON | 解毒術 |
| I:00022bda:0 | SPELL_CURE_PARALYSIS | 袪麻術 |
| I:00022bf5:0 | SPELL_SILENCE | 封咒術 |
| I:00022c23:0 | SPELL_REACTIVATE | 行動術 |
| I:00022c33:0 | SPELL_REACTIVATE | 行動術 |
| I:00022c43:0 | SPELL_REACTIVATE | 行動術 |
| I:00022cd3:0 | SPELL_POISON_STRIKE | 毒擊術 |
| I:00022e55:0 | SPELL_PARALYZE | 麻庳術 |
| I:000253f6:0 | SPELL_HASTE | 0x253F6 是第 27 章結局借用風行術的閃爍色 |
| I:000277b5:1 | SPELL_DRAGON_BREAKER | 破龍擊 |
| I:000277cc:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:000277e3:1 | SPELL_BLAZING_BLADE | 熾炎刀 |
| I:00027982:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:00027aa3:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:00027b85:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:00027c6d:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:00028278:1 | SPELL_SYLPH | 風妖精 |
| I:0002827f:1 | SPELL_DESTROYER | 破壞神 |
| I:000282a0:1 | SPELL_DARK_WRAITH | 暗邪鬼 |
| I:0002831e:1 | SPELL_DESTROYER | 破壞神 |
| I:00028346:1 | SPELL_SYLPH | 風妖精 |
| I:00028352:1 | SPELL_SERAPH | 熾天使；0x2836F 是 `spell_id - SPELL_SERAPH` 的召喚索引 |
| I:0002836f:1 | SPELL_SERAPH | 熾天使；0x2836F 是 `spell_id - SPELL_SERAPH` 的召喚索引 |
| I:00028375:1 | SPELL_SERAPH | 熾天使；0x2836F 是 `spell_id - SPELL_SERAPH` 的召喚索引 |
| I:0002837c:1 | SPELL_DARK_WRAITH | 暗邪鬼 |
| I:0002857f:1 | SPELL_SERAPH | 熾天使；0x2836F 是 `spell_id - SPELL_SERAPH` 的召喚索引 |
| I:00028586:0 | SPELL_SERAPH | 熾天使的傷害 |
| I:000285a1:1 | SPELL_SYLPH | 風妖精 |
| I:000285f4:1 | SPELL_DESTROYER | 破壞神 |
| I:0002864d:1 | SPELL_DARK_WRAITH | 暗邪鬼 |
| I:0002865e:0 | SPELL_POISON_STRIKE | 毒擊術 |
| I:00028680:0 | SPELL_SILENCE | 封咒術 |
| I:000286a2:0 | SPELL_PARALYZE | 麻庳術 |
| I:0002a7b3:1 | SPELL_SERAPH | 有號 `>= (int)SPELL_SERAPH`（JL） |
| I:0002a7db:1 | SPELL_DRAGON_BREAKER | 破龍擊 |
| I:0002a7e0:1 | SPELL_PARALYZE | 有號 `(int)SPELL_PARALYZE < (int)spell_id`（JLE） |
| I:0002a802:1 | SPELL_HOLY_BOLT | 聖光彈 |
| I:0002a81f:1 | SPELL_SKYFIRE | 0x2A81F 是有號 `(int)SPELL_SKYFIRE < (int)spell_id`（JLE） |
| I:0002ab4b:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002ad1d:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002adcc:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002afd6:1 | SPELL_DIVINE_THUNDER | 神雷術 |
| I:0002afdf:1 | SPELL_SKYFIRE | 0x2A81F 是有號 `(int)SPELL_SKYFIRE < (int)spell_id`（JLE） |
| I:0002afe8:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002b245:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002b271:1 | SPELL_DEATH_CURSE | 咒殺術的施法前後滑入、滑出與跳過的演出段 |
| I:0002b690:1 | SPELL_HOLY_BOLT | 聖光彈 |
| I:0002b695:1 | SPELL_SERAPH | 0x2B76B 寫成 `>= (int)SPELL_SERAPH`（JL） |
| I:0002b69a:1 | SPELL_SYLPH | 風妖精 |
| I:0002b6a9:1 | SPELL_SKYFIRE | 有號 `> (int)SPELL_SKYFIRE`（JG） |
| I:0002b6ae:1 | SPELL_DARK_WRAITH | 暗邪鬼；條件恆假，照原樣 |
| I:0002b70a:1 | SPELL_DRAGON_BREAKER | 破龍擊 |
| I:0002b70f:1 | SPELL_PARALYZE | 劍技段的下界，有號 `> (int)SPELL_PARALYZE`（JLE） |
| I:0002b714:1 | SPELL_UNUSED_1F | 劍技段的上界，有號 `< (int)SPELL_UNUSED_1F`（JGE） |
| I:0002b766:1 | SPELL_STONE_BREAK | 有號 `< (int)SPELL_STONE_BREAK`（JL） |
| I:0002b76b:1 | SPELL_SERAPH | 0x2B76B 寫成 `>= (int)SPELL_SERAPH`（JL） |
| I:0002b7e0:1 | SPELL_STONE_BREAK | 有號 `< (int)SPELL_STONE_BREAK`（JL） |
| I:0002b7e5:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:0002b977:1 | SPELL_STONE_BREAK | 有號 `< (int)SPELL_STONE_BREAK`（JL） |
| I:0002b97c:1 | SPELL_BLEAK_RADIANCE_SLASH | 淒煌斬 |
| I:0002bb27:1 | SPELL_DIVINE_THUNDER | 神雷術 |
| I:0002bb2c:1 | SPELL_SKYFIRE | 天火術 |
| I:0002bc37:1 | SPELL_DIVINE_THUNDER | 神雷術 |
| I:0002bc3c:1 | SPELL_SKYFIRE | 天火術 |
