# tests/timing/play_spell_cast_sequence_miss.md

判斷者：agent
commit：490c0e7b3

## L3-3 1:384f4149b454

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案與原版位址 | src src/anim/anispell.c:568-569 fd2_play_spell_cast_sequence；ghidra 0x2A6BD fd2_play_spell_cast_sequence | 保留 | |
| 傷害函式回傳 0 時受擊段每個畫格走 0x2AF61-0x2AF94 | ghidra 0x2B114-0x2B121, 0x2ADEF-0x2AE0C, 0x2AF61-0x2AF94 fd2_play_spell_cast_sequence | 修改 | 只改語句：補上是「受擊段的每個畫格」，其他各段與命中時相同 |
| 不震動、不染色、HP 不下降 | ghidra 0x2AF61-0x2AF6D, 0x2ADF7-0x2ADFE, 0x2AE12-0x2AE60, 0x2AF09, 0x2B13A fd2_play_spell_cast_sequence | 保留 | |
| 替身的回傳值在一份規格中是固定的 | repo tools/timing/timing.py:829-839 | 保留 | |
| 時序敏感的理由見命中的那一份 | repo tests/timing/play_spell_cast_sequence.md；ghidra 0x2AB54-0x2ABE9, 0x2AFC4 fd2_play_spell_cast_sequence | 保留 | |

## L5-12 7:814ac4138293

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 待命快照、目標清單與五個亂數種子同命中的那一份 | repo tests/timing/play_spell_cast_sequence.md；repo tests/timing/play_spell_cast_sequence_miss.md | 修改 | 原寫「精靈表」也相同；命中的那一份第一次呼叫時緩衝區是空的，這一份從第一次呼叫起就有精靈表 |
| 單位 11 是敵方、單位 1 是我方，各施放哪些法術 | run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：單位 1 的 team 是 2、單位 11 是 0；src src/include/common.h:80 | 保留 | |
| 敵方的目標數輪流 2、3、1，單位 1 都只有一個目標 | repo tests/timing/play_spell_cast_sequence_miss.md | 修改 | 原來只寫「目標數 1～3」，看不出單位 1 只有一個目標 |
| 每次都由 0x2AA4A 跳過改載 | data FIGANI.DAT[96]；ghidra 0x2AA45-0x2AA5C fd2_play_spell_cast_sequence；run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：0x2AA4C 沒有執行過 | 修改 | 新增；與命中的那一份不同，原來沒有寫 |
| 種子只供電擊術與落雷術的階段處理函式選精靈編號，未命中時本函式不取亂數 | ghidra 0x26A55-0x26A71, 0x26BC8-0x26BE4 fd2_tick_cast_anim_shock；ghidra 0x26C7F-0x26C97, 0x26D85-0x26D9D fd2_tick_cast_anim_thunderbolt；ghidra 0x2AF40 fd2_play_spell_cast_sequence；run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：72 次取亂數全部來自這四處 | 修改 | 新增，寫明種子在未命中時的用途 |
| 由命中的那一份走到的情形 | run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：0x2A7B8、0x2A7E5、0x2AA4C 沒有執行過，0x2BA73 從不跳躍；repo tests/timing/play_spell_cast_sequence.md；ghidra 0x2A7B3-0x2A800 fd2_play_spell_cast_sequence；ghidra 0x2BA6C-0x2BA7D fd2_animate_spell_hit_cinematic | 修改 | 新增；規格要寫明沒有走到的路徑 |
| 會飛的施法者或目標沒有走到 | ghidra 0x2A8D4-0x2A8DC fd2_play_spell_cast_sequence；ghidra 0x2B641-0x2B649 fd2_resolve_terrain_for_aoe_targets；ghidra 0x1F1A3-0x1F1CB fd2_check_char_is_flying；run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：0x2A8D8 沒有執行過 | 修改 | 新增；快照中單位 1、2、11、12、20 的種族都是 1，職業是 5、3、7、7、7，都不符合會飛的條件 |
| 炎龍術的效果動畫推進讀到位移表之外 | ghidra 0x2673F-0x26794 fd2_tick_sprite_animation_step；data FIGANI.DAT[96]；run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：炎龍術讀停留格數 78 次，其中 62 次讀到緩衝區 1 之外；ghidra 0x26599, 0x265C1 fd2_tick_cast_anim_flame_dragon | 修改 | 新增；精靈表只有 4 個姿勢，編號 4 以上取到的不是位移 |

## L14-19 5:e4e4a9b2760f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其餘不執行的函式與照常執行的函式同命中的那一份 | repo tests/timing/play_spell_cast_sequence.md；ghidra 0x2AC02, 0x2B56E-0x2B576 fd2_play_spell_cast_sequence；ghidra 0x2BB19, 0x2BC26 fd2_animate_spell_hit_cinematic；ghidra 0x2673F fd2_tick_sprite_animation_step | 改成連結 | 原來重複列出同一張表與同一串函式，而且有錯：讀第一個 byte 的指令寫成 0x2ABFB（應為 0x2AC02）、說第三塊 `malloc` 也交給 `memset` 與繪圖函式（只存進全域）、等待的位址漏了 0x2BB19 與 0x2BC26、照常執行的函式漏了 `fd2_tick_sprite_animation_step`、說繪圖函式都有自己的計數規格（有幾個沒有）。正本已是正確內容 |
| 傷害函式在 0x2B114 呼叫，只取回傳值是否為 0 與目標 HP | ghidra 0x2B112-0x2B13A fd2_play_spell_cast_sequence | 保留 | |
| 沒有命中時原版也回傳 0、不改 HP | ghidra 0x1C7ED-0x1C818 fd2_calc_magic_damage | 修改 | 新增，寫明替身的效果是遊戲中會出現的情形；刪去「它屬於別的單位」 |
| 兩個轉交函式不會被呼叫到 | ghidra 0x2A7B3-0x2A802 fd2_play_spell_cast_sequence；run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：兩者都沒有被呼叫 | 修改 | 原寫「0x2A7CE、0x2A7FB 轉交後就結束」，看起來像這份規格會走到；它只施放法術 0～9 |

## L21-23 3:ef09ae511741

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三個參數決定路徑，第 4 個每次相同 | ghidra 0x2A7B3-0x2A822, 0x2A87F-0x2A8B0, 0x2AAA9, 0x2B08A-0x2B09D fd2_play_spell_cast_sequence | 保留 | |
| 種子與緩衝區兩邊同一序號相同 | repo tools/timing/timing.py:861-877；repo tools/timing/spec.md | 保留 | |

## L25-91 67:24e240978ea4

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、目標清單 12、20、2 與 FIGANI.DAT 第 96 筆（單位形態 32，4 個姿勢） | data FIGANI.DAT[96]；repo tools/timing/spec.md；ghidra 0x2A9D6-0x2A9DF fd2_play_spell_cast_sequence | 保留 | |
| 19 個驅動呼叫與各自的種子 | run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：全部執行到返回，施法者、法術、目標數與規格相同 | 保留 | |
| `marker`、`stub`、`track` 各行 | run 自寫模擬腳本以 unicorn 從 CH02 待命的原版快照照規格執行 19 個驅動呼叫：除了兩個轉交函式，每個不執行的函式都有被呼叫；repo tools/timing/spec.md | 保留 | |
