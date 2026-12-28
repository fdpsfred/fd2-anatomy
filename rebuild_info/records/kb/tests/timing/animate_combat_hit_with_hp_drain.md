# tests/timing/animate_combat_hit_with_hp_drain.md

判斷者：agent
commit：3728c4782

## L3-3 1:1a8676a16105

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、檔案、位址；快速模式的一次物理攻擊 | ghidra 0x1E856-0x1E98B fd2_animate_combat_hit_with_hp_drain；ghidra 0x154F5-0x15504, 0x155A9, 0x1560E fd2_execute_ai_physical_attack；src src/anim/anicombt.c:871-925 fd2_animate_combat_hit_with_hp_drain | 修改 | 原寫「快速模式的一次物理攻擊」，看不出只用於電腦單位的攻擊與它引起的反擊；呼叫者只有這兩處，都在快速模式的分支，第二處把攻守兩方的索引對調 |
| 時序敏感的一般 C 函式：每一擊之後逐段重畫 HP 條，每段等 `delay(8)` | ghidra 0x1E93E-0x1E976 fd2_animate_combat_hit_with_hp_drain；repo rebuild_info/records/functions/fd2_animate_combat_hit_with_hp_drain.md | 保留 | |
| 路徑取決於攻擊次數、段數、是否倒下 | ghidra 0x1E8B1-0x1E8E6, 0x1E8FB-0x1E93B, 0x1E940, 0x1E978 fd2_animate_combat_hit_with_hp_drain | 修改 | 補上比較段數的位址 0x1E940，並把句子改通順 |

## L5-5 1:f8cb3ad53109

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 27 章待命快照，單位資料都是快照中的 | run 讀原版與重建版第 27 章待命快照：各 63 個單位，單位陣列的 bytes 兩邊相同，規格沒有寫入單位資料 | 保留 | |
| 種子都是遊戲中會出現的值，0x5885 是啟動後固定的種子 | ghidra 0x25D90-0x25DAF main；ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；run 照 0x4E893 的算式：從 0 前進 198 次得到 0x5885，再前進 7、171、264 次依序是 0x033B、0xA649、0xCA7C，兩邊快照中的種子都是 0x5885 | 修改 | 原寫「遊戲的初始種子 0x5885」；程式中的初值是 0，0x5885 是啟動時推進過之後的值 |
| 亂數依序供額外攻擊、命中、暴擊與傷害浮動使用 | ghidra 0x1E8BE fd2_animate_combat_hit_with_hp_drain；ghidra 0x1EEBC, 0x1EEE4, 0x1EFA7 fd2_execute_attack_damage_calculation；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：沒有命中時只取前兩個，順序相同 | 保留 | |
| 扣掉的 HP 延續 | ghidra 0x1EFCE fd2_execute_attack_damage_calculation；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：39 號第一次剩 458，第六次開始時仍是 458 | 保留 | |
| 不檢查距離與敵對關係；陣營只影響經驗值 | ghidra 0x1E856-0x1E98B fd2_animate_combat_hit_with_hp_drain；ghidra 0x1ECC7-0x1F045 fd2_execute_attack_damage_calculation；ghidra 0x1EFD2-0x1EFE2 fd2_execute_attack_damage_calculation；run 讀快照：16、39、43 號的陣營都是 0 | 修改 | 新增：說明規格中敵方攻擊敵方的兩次為什麼可用 |

## L7-16 10:81ad7fdce29c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個種子的前三個亂數 % 100 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；run 照算式重算：依序是（48、33、91）、（1、22、73）、（15、82、5）、（2、95、57） | 保留 | |
| 1 對 39：一擊命中；31 對 2：敵方攻擊我方，一擊命中 | run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：39 號 920 變 458，畫 70 到 35 段，2 號 416 變 36，畫 70 到 6 段，快照中 31 號的陣營是 0，2 號是 2 | 保留 | |
| 1 對 40：額外攻擊，第二擊倒下 | ghidra 0x1E8CF-0x1E8D4 fd2_animate_combat_hit_with_hp_drain；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：兩擊，HP 變 0，第二擊畫 34 到 1 段 | 保留 | |
| 15 對 41：連擊武器，第二擊倒下 | ghidra 0x1E8AD-0x1E8B6 fd2_animate_combat_hit_with_hp_drain；run 讀快照：15 號裝備道具 0x47，道具資料的特殊效果是 3；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：兩擊，HP 變 0 | 保留 | |
| 4 對 42：抽到額外攻擊，第一擊就倒下 | ghidra 0x1E8D4, 0x1E978-0x1E983 fd2_animate_combat_hit_with_hp_drain；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：第一個亂數是 1，只算一次傷害，HP 變 0 | 修改 | 原寫「兩擊的次數，但第一擊就倒下而提早離開」，不容易懂，改寫 |
| 16 對 0：沒有命中、HP 全滿，只畫 70 段一次 | run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：命中旗標是 1，HP 1084 不變，只畫一次 70 段 | 保留 | |
| 16 對 39：沒有命中、HP 不滿，一段也不畫 | ghidra 0x1E8FB-0x1E908, 0x1E930-0x1E940 fd2_animate_combat_hit_with_hp_drain；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：HP 458，起始 34 段、結束 35 段，沒有呼叫繪圖 | 修改 | 補上 HP 不滿是第一次呼叫造成的 |
| 16 對 43：額外攻擊的兩擊都沒有命中 | run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：第一個亂數是 2，兩次命中旗標都是 1，70 段畫兩次 | 修改 | 原寫「沒有命中、HP 全滿而且兩擊」；改成說明兩擊的原因與重畫次數 |

## L18-18 1:2c0a0e6557e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本函式的每條指令與每個條件跳躍的兩個方向都走到 | run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫並記錄執行過的位址：0x1E856-0x1E98B 沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 新增：說明涵蓋的程度 |
| HP 條函式收到 1 到 70 段；0 段的分支到不了 | ghidra 0x1E93B-0x1E940 fd2_animate_combat_hit_with_hp_drain；ghidra 0x1E757, 0x1E7C2-0x1E7DD fd2_render_combat_hp_bar_segments；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：只有這個分支沒有執行到 | 修改 | 新增：說明追蹤的第二個函式沒有走到的路徑 |

## L20-28 8:9f8c15c5cc6e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 讀 DOS 時間忙等 | ghidra 0x375B2 delay；ghidra 0x3DCFB-0x3DD02；repo tools/timing/spec.md | 保留 | |
| `fd2_animate_attack_hit_sequence` 有自己的規格，會配置記憶體與播音效，沒有回傳值 | repo tests/timing/animate_attack_hit_sequence.md；src src/anim/anicombt.c:961-1011 fd2_animate_attack_hit_sequence；ghidra 0x1EA20, 0x1EA81 fd2_animate_attack_hit_sequence；ghidra 0x1E928-0x1E930 fd2_animate_combat_hit_with_hp_drain | 保留 | 返回之後本函式不讀 `EAX`；它也沒有寫入單位資料 |
| `fd2_blit_sheet_sprite_at_offset` 只畫精靈，回傳值沒有人讀 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x1E763-0x1E7F5 fd2_render_combat_hp_bar_segments | 修改 | 原寫「屬於別的單位」，看不出是什麼意思；改成替身不影響計數的理由 |
| 本函式的指紋取前兩個參數與驅動序號 | ghidra 0x1E856-0x1E98B fd2_animate_combat_hit_with_hp_drain；run 比較兩邊的快照：單位陣列與種子相同，HP 變化與每擊的亂數也相同 | 保留 | |
| HP 條函式的指紋取三個參數與驅動序號 | ghidra 0x1E943-0x1E963 fd2_animate_combat_hit_with_hp_drain；ghidra 0x1E757, 0x1E788, 0x1E79E, 0x1E7A9 fd2_render_combat_hp_bar_segments | 修改 | 原寫「段數決定迴圈次數（0x1E757、0x1E79E）」；這兩處是分支，迴圈的條件在 0x1E788、0x1E7A9 |

## L30-30 1:56cb214c771d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 傷害計算與它呼叫的函式照常執行並計入，其中的 `delay` 除外 | repo tools/timing/spec.md；ghidra 0x1EF0E, 0x1EF29, 0x1EF44 fd2_execute_attack_damage_calculation；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：暴擊的兩次各走到 3 個 `delay` | 修改 | 原寫全部的 callee 都照常執行，漏了 `delay` 是替身 |
| 傷害計算沒有走到的情形 | ghidra 0x1ED8C, 0x1EE1A-0x1EE24, 0x1EE2C-0x1EEB9, 0x1EF8D-0x1EF8F, 0x1EF91-0x1EFA5, 0x1EFE2, 0x1EFF7, 0x1F005 fd2_execute_attack_damage_calculation；run 以 Unicorn 對原版第 27 章待命快照執行規格的 8 個驅動呼叫，列出沒有執行的指令與只走一個方向的條件跳躍：正是這幾處 | 修改 | 新增：傷害計算也計入，真實資料沒有走到的路徑要寫明 |
| 面板座標用第 0 筆，寫入 (100, 50)；先攻傳第 0 筆、反擊傳第 1 筆 | ghidra 0x155A1-0x155A9, 0x15603-0x1560E fd2_execute_ai_physical_attack；ghidra 0x1EC20 fd2_animate_combat_panels_open；ghidra 0x53A30 data_fd2_battle_combat_panel_pos_pair；ghidra 0x1E948-0x1E962 fd2_animate_combat_hit_with_hp_drain；run 讀快照：這兩筆都是 0 | 修改 | 原寫呼叫者傳入第 0 筆；反擊時傳的是第 1 筆。並補上座標不影響路徑 |

## L32-32 1:26c4512978df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式各多一條進入共用尾段的 `JMP` | ghidra 0x1E987 fd2_animate_combat_hit_with_hp_drain；ghidra 0x1F045 fd2_execute_attack_damage_calculation；repo tests/timing/shared_epilogue.tsv | 修改 | 新增：說明規格中的 `epilogue` |

## L34-60 27:7f1ce2107807

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、種子、面板座標與 8 個 `call` | repo tools/timing/spec.md；ghidra 0x53A30 data_fd2_battle_combat_panel_pos_pair；ghidra 0x627B8 data_fd2_shared_rng_seed；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析，得到 8 個驅動呼叫 | 保留 | 與正文的表相同 |
| 替身、追蹤與 `epilogue` | repo tools/timing/spec.md；repo tests/timing/shared_epilogue.tsv；run 以 Unicorn 對原版與重建版的第 27 章待命快照執行規格的 8 個驅動呼叫：三個替身都被呼叫到，兩個追蹤的函式各 8 次與 314 次 | 保留 | 與正文相同 |
