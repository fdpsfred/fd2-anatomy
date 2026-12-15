# spell_effect
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`spell_effect` 是法術效果表 `data_fd2_battle_spell_effect_table`（0x619FD，36 筆，全域本身由 `object3_00060000` 定型為 `const spell_effect[36]`）的一筆 7 byte 記錄。全部存取都經由 fd2_get_spell_effect_entry（0x4E516：法術編號 × 7 + 0x619FD，0x4E51C-0x4E529）回傳的該筆位址；它有 11 個呼叫點（0x14FC0、0x15327、0x15939、0x15A2F、0x15B92、0x1C79E、0x1C8FC、0x1CA98、0x1CF7F、0x1D175、0x1D698），每個呼叫點之後對回傳指標的讀取都已逐條讀過，沒有任何寫入。

### 版面（定案）

| 位移 | 長度 | 欄位 | src/ 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| +0 | 2 | `damage` | uint16 | 攻擊法術的傷害基值、回復法術的回復基值。魔法傷害公式讀出後乘職業魔抗再除以 10（0x1C7A8-0x1C7BA），回復法術原樣當基礎回復量（0x1C904-0x1C90C）；AI 拿它與目標目前 HP 比較判斷能否擊倒（0x15B9A-0x15B9D、0x15C12；道具包裝的法術 0x15946、0x15978）、與物理攻擊的 AP−DP 差比較（0x14FD1-0x14FD7）、同分時比大小（0x15AEC-0x15AF3、0x15B17-0x15B1A） |
| +2 | 1 | `hit_rate` | uint8 | 命中率百分比：亂數除以 100 的餘數有號小於它才命中（0x1C7BE-0x1C7C2、0x1C7ED-0x1C802） |
| +3 | 1 | `cast_range` | uint8 | 施法距離的範圍代碼，即 fd2_compute_aoe_targets 第 4 個參數的編碼：小於 0x10 是從施法者起算的洪水填充步數上限，0x10 以上是減去 0x10 後的十字形半長（0x14834-0x14837、0x148C9）。玩家選單把它原樣傳給 fd2_compute_aoe_targets 列出可選目標（0x1D18D、0x1D1B7、0x1D2AD），值為 0 表示不選目標、以施法者為中心（0x1D191-0x1D193、0x1D287-0x1D289）；法術 0x1E 另外把它減 0x10 當直線掃描的步數（0x1D33B-0x1D342）。AI 把整個 byte 當洪水填充步數上限（0x15A4F-0x15A60） |
| +4 | 1 | `area` | uint8 | 效果範圍的範圍代碼（同一個編碼）：以選定的目標格為中心傳給 fd2_compute_aoe_targets 第 4 個參數（0x1D1FB、0x1D314、0x15A98、0x1536B）；加 2 後寫進 `data_fd2_battle_anim_phase` 當游標疊圖模式（0x1D181-0x1D188、0x153AA-0x153B1） |
| +5 | 1 | `mp_cost` | uint8 | MP 消耗：施法後從目前 MP 扣除（0x1CABB-0x1CAC1），選單顯示（0x1CF8B-0x1CF9B），MP 不足時不能選（0x1D6A0-0x1D6A6）、AI 跳過（0x15A39-0x15A41） |
| +6 | 1 | `target_side` | uint8 | 作用對象的隊伍篩選值（玩家施法時的觀點），即 fd2_compute_aoe_targets 第 6 個參數與 fd2_wait_for_action_target_input 第 1 個參數的值：0 選 `team` 為 0 的單位、1 選 `team` 非 0 的單位、3 選 `team` 為 2 的單位（0x14992-0x149D2）。玩家選單原樣傳出（0x1D1B0、0x1D1D5、0x1D1F4、0x1D2A6、0x1D2DE、0x1D30D）；AI 在施法者陣營參數為 0 時把它反轉成 0／1（0x15338-0x15347、0x15B4B-0x15B5C），非 0 時原樣傳出（0x1534B、0x15A91） |

```c
typedef struct {
    uint16 damage;              /* +0  damage base of an attack spell / heal base of a healing spell */
    uint8  hit_rate;            /* +2  hit chance in percent */
    uint8  cast_range;          /* +3  reach from the caster as a range code: below 0x10 a flood-fill step limit, 0x10 and above a cross of half-length (code - 0x10); 0 = centred on the caster, no target pick */
    uint8  area;                /* +4  effect area around the chosen tile, same range code */
    uint8  mp_cost;             /* +5  MP spent by one cast */
    uint8  target_side;         /* +6  team filter seen from a player caster: 0 = team 0 (enemy) units, 1 = units of any other team, 3 = team 2 (player) units only */
} spell_effect;
```

### 裁決

- **`damage` 的號性**：7 個讀取點中 5 個是零擴展（MOVZX：0x14FD1、0x15946、0x15AEC、0x15B17、0x15B9A），2 個是有號擴展（MOVSX：0x1C7A8、0x1C904）。表中的值最大 999（0x61A3C 的 0x03E7），兩種讀法結果相同；欄位依多數宣告成 `uint16`，兩個有號讀取處在 src/ 以 `int16` 指標讀同一個位址（現行寫法，指令不變）。
- **+3 的名稱**：改名 `cast_range`（原名 `cast_range_flags`）。asm 沒有任何一處把它當位元旗標測試：比較是「有號大於等於 0x10」（0x14834-0x14837）而不是測試 bit 4，AI 更把整個 byte 當步數上限（0x15A4F）；它與 +4 `area` 是同一種範圍代碼，差別只在中心是施法者還是目標格。
- **0x10 以上的形狀**：fd2_compute_aoe_targets 對 0x10 以上的代碼標記的是中心列與中心欄兩條（十字，0x148C7-0x1493E），不是單一方向的直線；表中唯一 0x10 以上的值是法術 0x1E 的 0x14（0x61AD2），選單在選定目標後才另外以直線掃描收集目標（0x1D339-0x1D35C）。
- **存取函式的回傳型別**：fd2_get_spell_effect_entry 回傳的位址在全部 11 個呼叫點都只依這個版面讀取，回傳型別改成 `const spell_effect *`，呼叫端改成以欄位名讀取（見「套用」）。
- **常數**：本單位沒有立即數候選（範圍代碼的基底 0x10、隊伍篩選值、`area` 加上的 2 都是其他單位的候選，見「交出的事項」），不新增 enum。

## 型別、長度、邊界與依據

- 記錄大小 7 byte：fd2_get_spell_effect_entry 以 7 乘法術編號（0x4E51C-0x4E521）；表共 252 byte = 36 筆，緊接著是 0x61AF9 的敵方資料表。`ASSERT_SIZE(spell_effect, 7)` 與六個 `ASSERT_OFFSET` 的值取自上表的 asm 存取位移。
- `damage`（+0，word）：`MOVZX r32,word ptr [reg]`（0x14FD1、0x15946、0x15AEC、0x15B17、0x15B9A）、`MOVSX r32,word ptr [EAX]`（0x1C7A8、0x1C904）。
- `hit_rate`（+2，byte）：`MOVZX EAX,byte ptr [EBX+2]`（0x1C7BE）。
- `cast_range`（+3，byte）：`MOVZX`（0x15A4F、0x1D18D、0x1D33B）。表中的值：0（法術 0x0A～0x0C、0x1D、0x1F）、1、3、4、5、8，以及法術 0x1E 的 0x14。
- `area`（+4，byte）：`MOVZX`（0x15A98、0x1536B、0x153AA、0x1D181、0x1D1FB、0x1D314）。表中的值：0～3，以及法術 0x0A、0x0B、0x0C 的 5、7、9（0x61A47、0x61A4E、0x61A55）。
- `mp_cost`（+5，byte）：`MOVZX`（0x15A39、0x1CABB、0x1CF8B、0x1D6A0）。
- `target_side`（+6，byte）：`MOVZX`（0x15338、0x1534B、0x15A91、0x15B4B、0x1D1B0、0x1D1D5、0x1D1F4、0x1D2A6、0x1D2DE、0x1D30D）。表中的值：0、1，以及法術 0x17 的 3（0x61AA4）。
- 表中各值讀自 FD2.LE 0x619FD 起的 252 byte，與 `src/table/btltab3.c` 的初始值逐筆相同。

## 後續事項

- 162：確認。fd2_apply_heal_spell_to_target 在 0x1C904 以 `MOVSX EAX,word ptr [EAX]` 有號讀 +0，推成 fd2_apply_hp_heal_and_award_xp 的第 2 個參數（0x1C907-0x1C90C）。但另外 5 個讀取點是零擴展（0x14FD1、0x15946、0x15AEC、0x15B17、0x15B9A），欄位維持 `uint16`；這一處在 src/ 保留以 `int16` 指標讀取的寫法（「套用」第 4 項）。
- 166：確認。fd2_calc_magic_damage 在 0x1C7A8 以 `MOVSX EDX,word ptr [EAX]` 有號讀 +0 後乘魔抗（0x1C7AB）。結論同 162：欄位不改成 `int16`，這一處保留 `int16` 指標讀取。
- 443：確認。0x15A4F 的 `MOVZX EAX,byte ptr [EAX+3]` 在 0x15A53 原樣推成 fd2_init_movement_range_floodfill 的第 4 個參數（0x15A60），沒有遮罩也沒有與 0x10 比較。欄位改名 `cast_range`，註解改成範圍代碼的說明；header 原註解的「bit4=line, low4=distance」不成立（見「重大翻案」）。法術 0x1E（代碼 0x14）若進到這條路徑會被當成 20 步的洪水填充——這是 asm 的事實；AI 是否真的會為它評分取決於 fd2_score_spell_candidate 對法術編號的分支（0x15BA0-0x15D83 沒有 0x1E 的分支，分數為 0），屬於行為知識，不影響本設計。
- 別的單位交來的事項（以單位名稱 `spell_effect` 與本單位全部 31 筆候選的 key 搜尋已提交設計紀錄的「交出的事項」，只有下面一項）：
  - 來源 `rebuild_info/records/data/object3_00060000.md`「給 `spell_effect`：本單位退回的 2 筆（M:00015946:R、M:00015b9a:R，+0 的 damage 欄）」：確認並認領。fd2_score_item_candidate 在 0x15939 呼叫 fd2_get_spell_effect_entry，0x15946 以 `MOVZX EBP,word ptr [EAX]` 零擴展讀回傳記錄的 +0（道具效果種類為 0x18 時在 0x15941-0x15944 跳過這次讀取，EBP 保留道具的參數值），0x15973-0x15978 與目標的目前 HP 比較。fd2_score_spell_candidate 在 0x15B92 呼叫同一個函式，0x15B9A 以 `MOVZX EAX,word ptr [EAX]` 零擴展讀 +0 存到 [ESP]（0x15B9D），0x15C0E-0x15C12 與目標的目前 HP 比較。兩筆的寫法都是 `spell_effect.damage`（「個別決定」），號性的裁決見「裁決」的「`damage` 的號性」。

## 重大翻案

- 法術表 +3「施法距離」不是「bit 4 是直線旗標、低 4 位是距離」：程式把整個 byte 當一個範圍代碼，小於 0x10 是從施法者算起的步數，0x10 以上是減掉 0x10 之後的十字形（橫豎兩條）長度；敵方 AI 甚至直接把整個 byte 當步數用。知識庫 `assets/tables/spell_effect.md` 與 `table.h` 的註解都要改。依據：00014834-00014837, 000148c7-000148c9, 00015a4f-00015a60
- 法術表 +4「影響範圍」的最大值不是 3：三個以施法者為中心的法術（編號 0x0A、0x0B、0x0C）的值是 5、7、9（表中 0x61A47、0x61A4E、0x61A55），它和 +3 用同一種範圍代碼。依據：0001d1fb-0001d211, 0001d366-0001d38e
- 法術表 +6「作用對象」不只有 0（敵）和 1（己）兩種：法術 0x17 的值是 3（表中 0x61AA4），意思是只能選我方隊伍的單位；這個欄位存的就是目標篩選函式的隊伍篩選值。依據：00014992-000149d2, 0001d1b0-0001d1c9

## 交出的事項

- 給 `rest_battle_battle`：fd2_deduct_caster_mp 的 M:0001cabb:R（0x1CABB，`MOVZX EDX,byte ptr [EDX+5]`）是 `spell_effect.mp_cost`，已由本單位認領（「個別決定」），該單位不必再處理。
- 給 `params_battle_btl_aitg`：（1）fd2_compute_aoe_targets 第 4 個參數的範圍代碼基底 0x10（I:00014834:1、I:000148c9:1，0x14834、0x148C9）就是 `spell_effect.cast_range` 與 `spell_effect.area` 的編碼，常數由該單位命名；命名後 `table.h` 中這兩個欄位的註解可以改成引用常數名。（2）第 6 個參數的隊伍篩選值（0x14992-0x149D2 的 0、1、2、3）就是 `spell_effect.target_side` 存的值（表中出現 0、1、3）；該單位若為它訂 enum，注意參數是 4 byte、本欄位是 1 byte，同一個 enum 不能註明在兩種寬度上，本欄位目前不加 `/* enum */` 註解。
- 給 `rest_spell_spellsel`：（1）fd2_spell_selection_menu_main 的 I:0001d33f:1（0x1D33F 的 0x10）與上一項的範圍代碼基底是同一個常數。（2）該函式的區域變數 `aoe_kind` 存的是 `spell_effect.cast_range`（0x1D18D），函式標頭把它寫成「0 = single, !=0 = AoE」、分支註解寫成 single target／AoE 都與 asm 不符：+3 是施法距離，為 0 時以施法者為中心（0x1D366-0x1D38E），非 0 時先以它列出可選目標（0x1D1B7-0x1D1C9、0x1D2AD-0x1D2BF）再以 +4 `area` 收集範圍內的目標（0x1D1FB、0x1D314）；本單位不動函式標頭與區域變數名，改寫該函式時一併改。（3）fd2_draw_spell_selection_list、fd2_spell_select_input_loop、fd2_spell_selection_menu_main 的函式標頭仍以 `pSpell[n]`、`*(byte*)(pSpell + 5)` 描述欄位，改寫時改成欄位名。
- 給 `rest_battle_btl_ai`、`rest_battle_btl_aisc`：fd2_execute_ai_offensive_spell、fd2_ai_score_offensive_spell、fd2_score_item_candidate 的函式標頭仍以 `pSpell[6]`、`pSpell[3]`、`pSpell[4]`、`*(uint16*)pSpell`、`spell_effect_entry[0]` 描述欄位，並把 +6 說成「AoE flag／AoE byte」；+6 是 `target_side`（隊伍篩選值，0x15338-0x1534B、0x15A91、0x15B4B-0x15B5C），改寫時改成欄位名與正確語意。另外 fd2_ai_score_offensive_spell 在 0x15A3D-0x15A41 的 MP 比較是有號跳躍（0x15A39 `MOVZX EDX,byte ptr [EAX+0x5]` 讀 `mp_cost`，`CMP EDX,[ESP+0x2C]`、`JG`），`src/battle/btl_aisc.c` 寫成有號比較 `(int)spell->mp_cost > caster_mp`（`caster_mp` 是 `int`）。
- 給 `item_effect`：`item_effect` 的 +16 `cast_range`（原名 `cast_range_flags`）、+17 `target_side`、+18 `area` 與本單位的 +3、+6、+4 同名同註解；本單位依 asm 把 +3 改名 `cast_range`、註解改成範圍代碼（fd2_compute_aoe_targets 第 4 個參數的編碼，0x14834-0x148C9）。道具那三個欄位若經 asm 核對是同一種編碼，建議用相同的名稱與註解。
- 給 `object2_000514ca`：I:000153ae:1、I:0001d185:1（`area` 加 2 寫進 `data_fd2_battle_anim_phase`）的第 1 階段說明寫「area 0～3 對應模式 2～5」，但表中 `area` 還有 5、7、9（法術 0x0A、0x0B、0x0C，表中 0x61A47、0x61A4E、0x61A55），兩條寫入路徑都會寫入 7、9、11，但後續不同。（1）選單路徑（I:0001d185:1）：fd2_spell_selection_menu_main 在 0x1D181-0x1D188 寫入；這三個法術的 `cast_range` 是 0，選單隨即在 0x1D366-0x1D36E 讀回該值減 2 並把 `data_fd2_battle_anim_phase` 改寫成 1，所以 7、9、11 在這條路徑只是暫存值。（2）AI 路徑（I:000153ae:1）：fd2_execute_ai_offensive_spell 在 0x153AA-0x153B1 把 `area`+2 寫進 `data_fd2_battle_anim_phase`，寫入之前沒有任何法術編號或 `cast_range` 的判斷，之後也沒有立刻改寫；值一直保留到 0x153C2 的呼叫（0x12CEA）返回，0x153CA 才清成 0（函式結尾 0x15474 再清一次）。所以在這條路徑上 7、9、11 會在 0x12CEA 執行期間以游標疊圖模式的值實際生效——寫入不設防是 asm 的事實。fd2_score_spell_candidate 對編號小於 0x0D 的法術有評分分支（0x15BA0-0x15C1F，其中 0x15BE1-0x15BF7 專門處理 0x0A 以上的編號），因此法術 0x0A～0x0C 可以得到非零分數；AI 是否真的會選中它們是推論，沒有 runtime 證據。設計游標疊圖模式的值域時，7、9、11 要當成實際會被使用的值涵蓋，不只是選單裡一閃即逝的暫存值。
- 給編排者（知識庫與工具）：欄位改名與上面三項翻案要反映到 `assets/tables/spell_effect.md`（+3、+4、+6 三列的欄名與意義、entry sample 的 `cast_range_flags=`）、`assets/tables/_index.md` 第 48 行的 `DS→cast_range_flags`，以及 `tools/src_refine/data/src_info.json` 中描述 `spell_effect` 欄位的文字（`cast_range_flags`、「bit4=line attack」、「max 3」、「0=enemy, 1=self」）。套用者的提交範圍不含這些檔案。

## 套用

src/ 的修改只有欄位改名、註解、存取函式的回傳型別，以及呼叫端把位移索引換成欄位名；不改任何運算。FD2.EXE 預期不變（或只有名稱的差異），以 `apply.py gate` 判定。函式標頭註解一律不動（Ghidra 的 plate 因此不變）。

1. `src/include/table.h`：
   - `spell_effect` 的區塊註解與定義整段替換。替換前：

```c
/* ========================================================================
 * spell_effect  (7 bytes)
 *
 * .object3 table @ 0x619FD, 36 entries.
 * Layout from assets/tables/spell_effect.md.
 * ======================================================================== */
typedef struct {
    uint16 damage;              /* +0  max damage / heal power */
    uint8  hit_rate;            /* +2  % */
    uint8  cast_range_flags;    /* +3  bit4=line, low4=distance */
    uint8  area;                /* +4  max 3 */
    uint8  mp_cost;             /* +5 */
    uint8  target_side;         /* +6  0=enemy 1=self */
} spell_effect;

ASSERT_OFFSET(spell_effect, damage,           0);
ASSERT_OFFSET(spell_effect, hit_rate,         2);
ASSERT_OFFSET(spell_effect, cast_range_flags, 3);
ASSERT_OFFSET(spell_effect, area,             4);
ASSERT_OFFSET(spell_effect, mp_cost,          5);
ASSERT_OFFSET(spell_effect, target_side,      6);
ASSERT_SIZE(spell_effect, 7);
```

     替換後：

```c
/* ========================================================================
 * spell_effect  (7 bytes)
 *
 * .object3 table @ 0x619FD, 36 entries, indexed by spell id; read only
 * through fd2_get_spell_effect_entry.
 *
 * cast_range and area hold the range code that fd2_compute_aoe_targets takes
 * as its 4th argument: below 0x10 a flood-fill step limit, 0x10 and above a
 * cross (centre row and centre column) of half-length (code - 0x10).
 * ======================================================================== */
typedef struct {
    uint16 damage;              /* +0  damage base of an attack spell / heal base of a healing spell; two readers sign-extend it */
    uint8  hit_rate;            /* +2  hit chance in percent */
    uint8  cast_range;          /* +3  reach from the caster (range code); 0 = centred on the caster, no target pick */
    uint8  area;                /* +4  effect area around the chosen tile (range code) */
    uint8  mp_cost;             /* +5  MP spent by one cast */
    uint8  target_side;         /* +6  team filter seen from a player caster: 0 = team 0 (enemy) units, 1 = units of any other team, 3 = team 2 (player) units only */
} spell_effect;

ASSERT_OFFSET(spell_effect, damage,      0);
ASSERT_OFFSET(spell_effect, hit_rate,    2);
ASSERT_OFFSET(spell_effect, cast_range,  3);
ASSERT_OFFSET(spell_effect, area,        4);
ASSERT_OFFSET(spell_effect, mp_cost,     5);
ASSERT_OFFSET(spell_effect, target_side, 6);
ASSERT_SIZE(spell_effect, 7);
```

   - 原型 `uint8 *fd2_get_spell_effect_entry(int spell_id);` 改成 `const spell_effect *fd2_get_spell_effect_entry(int spell_id);`。
   - `item_effect` 的 `cast_range_flags` 欄位不動（屬於 `item_effect` 單位）。
2. `src/table/table.c` fd2_get_spell_effect_entry：`uint8 *fd2_get_spell_effect_entry(int spell_id)` 改成 `const spell_effect *fd2_get_spell_effect_entry(int spell_id)`；`return (uint8 *)&data_fd2_battle_spell_effect_table[spell_id];` 改成 `return &data_fd2_battle_spell_effect_table[spell_id];`。
3. `src/table/btltab3.c`：`data_fd2_battle_spell_effect_table` 定義前的註解中，`damage(u16), hit_rate, cast_range_flags, area, mp_cost, target_side.` 改成 `damage(u16), hit_rate, cast_range, area, mp_cost, target_side.`。同檔 `item_effect` 表註解中的 `cast_range_flags`（2 處）不動。初始值不動。
4. `src/battle/battle.c`（只改函式本體）：
   - fd2_deduct_caster_mp：`uint8 *spell_entry;` 改成 `const spell_effect *spell_entry;`；`- (uint16)spell_entry[5];` 改成 `- (uint16)spell_entry->mp_cost;`。
   - fd2_apply_heal_spell_to_target：`int16 *spell_entry;` 改成 `const spell_effect *spell_entry;`；`spell_entry = (int16 *)fd2_get_spell_effect_entry(spell_id);` 改成 `spell_entry = fd2_get_spell_effect_entry(spell_id);`；`(uint32)(int)*spell_entry);` 改成 `(uint32)(int)*(const int16 *)&spell_entry->damage);`。
   - fd2_calc_magic_damage：`uint8 *spell_entry;` 改成 `const spell_effect *spell_entry;`；`base_power = *(int16 *)spell_entry;` 改成 `base_power = *(const int16 *)&spell_entry->damage;`；`chance_pct = (uint32)spell_entry[2];` 改成 `chance_pct = (uint32)spell_entry->hit_rate;`。
5. `src/battle/btl_ai.c`（只改函式本體）：
   - fd2_execute_ai_offensive_spell：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；本體中 `pSpell[6]`（2 處）改成 `pSpell->target_side`，`pSpell[4]`（2 處）改成 `pSpell->area`。
   - fd2_attack_action_dispatch：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；`(int)(uint32)*(uint16 *)pSpell) {` 改成 `(int)(uint32)pSpell->damage) {`。
6. `src/battle/btl_aisc.c`（只改函式本體）：
   - fd2_score_spell_candidate：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；`spell_damage = *(uint16 *)pSpell;` 改成 `spell_damage = pSpell->damage;`。
   - fd2_score_item_candidate：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；`spell_or_damage = *(uint16 *)pSpell;` 改成 `spell_or_damage = pSpell->damage;`。
   - fd2_ai_score_offensive_spell：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；本體中 `pSpell[5]`（1 處）改成 `pSpell->mp_cost`，`pSpell[3]`（1 處）改成 `pSpell->cast_range`，`pSpell[6]`（2 處）改成 `pSpell->target_side`，`pSpell[4]`（1 處）改成 `pSpell->area`，`*(uint16 *)pSpell`（2 處）改成 `pSpell->damage`。
7. `src/spell/spellsel.c`（只改函式本體）：
   - fd2_draw_spell_selection_list：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；`(uint32)pSpell[5], 0x2a, 2);` 改成 `(uint32)pSpell->mp_cost, 0x2a, 2);`。
   - fd2_spell_select_input_loop：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；`if (pSpell[5] <= caster_MP) {` 改成 `if (pSpell->mp_cost <= caster_MP) {`。
   - fd2_spell_selection_menu_main：`uint8 *pSpell;` 改成 `const spell_effect *pSpell;`；本體中 `pSpell[4]`（4 處）改成 `pSpell->area`，`pSpell[3]`（2 處）改成 `pSpell->cast_range`，`pSpell[6]`（6 處）改成 `pSpell->target_side`。區域變數名 `aoe_kind` 不動。
8. `tests/table/table.c`：`uint8 *result = fd2_get_spell_effect_entry(0);` 改成 `const uint8 *result = (const uint8 *)fd2_get_spell_effect_entry(0);`；`uint8 *result = fd2_get_spell_effect_entry(35);` 改成 `const uint8 *result = (const uint8 *)fd2_get_spell_effect_entry(35);`。
9. 關卡：`apply.py gate` 應為 identical。若判定 `changed`，照 workflow 的規定回報，不要自行改寫法。

Ghidra：struct `spell_effect`（現在在根 category，欄位名 `wDA`、`bHT`、`bDS`、`bRN`、`bMP`、`bWH`）由 `ghidra_apply.py` 依 header 移到 `/fd2/table` 並就地改成新的欄位名。

### 手動

- fd2_get_spell_effect_entry（0x4E516）的回傳型別從 `undefined *` 改成 `spell_effect *`（參數與呼叫慣例不動）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00014fd1:R | spell_effect.damage | 零擴展讀出，與 AP−DP 差有號比較（0x14FD4-0x14FD7） |
| M:00015338:R | spell_effect.target_side | 施法者陣營參數為 0 時反轉成 0／1 |
| M:0001534b:R | spell_effect.target_side | 施法者陣營參數非 0 時原樣當隊伍篩選值 |
| M:0001536b:R | spell_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:000153aa:R | spell_effect.area | 加 2 寫進游標疊圖模式 |
| M:00015946:R | spell_effect.damage | 零擴展讀出，與目標目前 HP 比較的門檻 |
| M:00015a39:R | spell_effect.mp_cost | 與施法者目前 MP 比較 |
| M:00015a4f:R | spell_effect.cast_range | 整個 byte 當洪水填充步數上限 |
| M:00015a91:R | spell_effect.target_side | 施法者陣營參數非 0 時原樣當隊伍篩選值 |
| M:00015a98:R | spell_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:00015aec:R | spell_effect.damage | 零擴展讀出，同分時比大小 |
| M:00015b17:R | spell_effect.damage | 零擴展讀出，存成目前最佳候選的傷害基值 |
| M:00015b4b:R | spell_effect.target_side | 施法者陣營參數為 0 時反轉成 0／1 |
| M:00015b9a:R | spell_effect.damage | 零擴展讀出，與目標目前 HP 比較 |
| M:0001c7a8:R | spell_effect.damage | 有號擴展讀出（src/ 以 int16 指標讀同一位址） |
| M:0001c7be:R | spell_effect.hit_rate | |
| M:0001c904:R | spell_effect.damage | 有號擴展讀出（src/ 以 int16 指標讀同一位址） |
| M:0001cabb:R | spell_effect.mp_cost | 不在本單位候選中（`rest_battle_battle` 的候選）；fd2_deduct_caster_mp 讀回傳指標 +5，從目前 MP 扣除 |
| M:0001cf8b:R | spell_effect.mp_cost | 選單顯示的 MP 消耗 |
| M:0001d181:R | spell_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001d18d:R | spell_effect.cast_range | 為 0 時以施法者為中心，非 0 時當 fd2_compute_aoe_targets 的範圍代碼 |
| M:0001d1b0:R | spell_effect.target_side | |
| M:0001d1d5:R | spell_effect.target_side | fd2_wait_for_action_target_input 的目標選取模式 |
| M:0001d1f4:R | spell_effect.target_side | |
| M:0001d1fb:R | spell_effect.area | |
| M:0001d2a6:R | spell_effect.target_side | |
| M:0001d2de:R | spell_effect.target_side | fd2_wait_for_action_target_input 的目標選取模式 |
| M:0001d30d:R | spell_effect.target_side | |
| M:0001d314:R | spell_effect.area | |
| M:0001d33b:R | spell_effect.cast_range | 減 0x10 後當直線掃描的步數 |
| M:0001d6a0:R | spell_effect.mp_cost | 與施法者目前 MP 比較 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00014fd1:R | spell_effect.damage | 零擴展讀出，與 AP−DP 差有號比較（0x14FD4-0x14FD7） |
| M:00015338:R | spell_effect.target_side | 施法者陣營參數為 0 時反轉成 0／1 |
| M:0001534b:R | spell_effect.target_side | 施法者陣營參數非 0 時原樣當隊伍篩選值 |
| M:0001536b:R | spell_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:000153aa:R | spell_effect.area | 加 2 寫進游標疊圖模式 |
| M:00015946:R | spell_effect.damage | 零擴展讀出，與目標目前 HP 比較的門檻 |
| M:00015a39:R | spell_effect.mp_cost | 與施法者目前 MP 比較 |
| M:00015a4f:R | spell_effect.cast_range | 整個 byte 當洪水填充步數上限 |
| M:00015a91:R | spell_effect.target_side | 施法者陣營參數非 0 時原樣當隊伍篩選值 |
| M:00015a98:R | spell_effect.area | fd2_compute_aoe_targets 的範圍代碼 |
| M:00015aec:R | spell_effect.damage | 零擴展讀出，同分時比大小 |
| M:00015b17:R | spell_effect.damage | 零擴展讀出，存成目前最佳候選的傷害基值 |
| M:00015b4b:R | spell_effect.target_side | 施法者陣營參數為 0 時反轉成 0／1 |
| M:00015b9a:R | spell_effect.damage | 零擴展讀出，與目標目前 HP 比較 |
| M:0001c7a8:R | spell_effect.damage | 有號擴展讀出（src/ 以 int16 指標讀同一位址） |
| M:0001c7be:R | spell_effect.hit_rate |  |
| M:0001c904:R | spell_effect.damage | 有號擴展讀出（src/ 以 int16 指標讀同一位址） |
| M:0001cabb:R | spell_effect.mp_cost | 不在本單位候選中（`rest_battle_battle` 的候選）；fd2_deduct_caster_mp 讀回傳指標 +5，從目前 MP 扣除 |
| M:0001cf8b:R | spell_effect.mp_cost | 選單顯示的 MP 消耗 |
| M:0001d181:R | spell_effect.area | 加 2 寫進游標疊圖模式 |
| M:0001d18d:R | spell_effect.cast_range | 為 0 時以施法者為中心，非 0 時當 fd2_compute_aoe_targets 的範圍代碼 |
| M:0001d1b0:R | spell_effect.target_side |  |
| M:0001d1d5:R | spell_effect.target_side | fd2_wait_for_action_target_input 的目標選取模式 |
| M:0001d1f4:R | spell_effect.target_side |  |
| M:0001d1fb:R | spell_effect.area |  |
| M:0001d2a6:R | spell_effect.target_side |  |
| M:0001d2de:R | spell_effect.target_side | fd2_wait_for_action_target_input 的目標選取模式 |
| M:0001d30d:R | spell_effect.target_side |  |
| M:0001d314:R | spell_effect.area |  |
| M:0001d33b:R | spell_effect.cast_range | 減 0x10 後當直線掃描的步數 |
| M:0001d6a0:R | spell_effect.mp_cost | 與施法者目前 MP 比較 |
