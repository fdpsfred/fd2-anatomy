# tests/timing/spell_target_animations.md

判斷者：agent
commit：3a6760625

## L3-5 2:0a2ee2cca73e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式在 `src/anim/anicombt.c`；原版位址 | src src/anim/anicombt.c:610 fd2_animate_floating_damage_queue；src src/anim/anicombt.c:149-151 fd2_animate_spell_impact_per_target；ghidra 0x1DF58 fd2_animate_floating_damage_queue；ghidra 0x1C4CC fd2_animate_spell_impact_per_target | 保留 |  |
| 第一次呼叫時佇列是空的，直接返回 | ghidra 0x1DF78-0x1DF7F fd2_animate_floating_damage_queue；run 以 Unicorn 對原版 CH02 待命快照執行規格的 7 個驅動呼叫：開始時佇列長度 0，第一次沒有畫任何東西 | 保留 | 位址改寫成條件跳躍 0x1DF7F |
| `fd2_show_damage_number(123, 0x69, 0)` 排入 4 筆，第一筆是不畫的空位 | ghidra 0x1E15E-0x1E1D0 fd2_show_damage_number；ghidra 0x1E012-0x1E01B fd2_animate_floating_damage_queue；run 以 Unicorn 對原版 CH02 待命快照執行規格的 7 個驅動呼叫：佇列長度變成 4，精靈編號是 0、0x6A、0x6B、0x6C | 修改 | 新增；原來沒有寫佔幾筆，也沒有寫走到了不畫的那一邊 |
| 第二次走完 22 格 | ghidra 0x1DFE5-0x1DFE8 fd2_animate_floating_damage_queue；run 以 Unicorn 對原版 CH02 待命快照執行規格的 7 個驅動呼叫：拷視窗 22 次、畫精靈 66 次、`delay(2)` 22 次與最後的 `delay(500)` 1 次 | 保留 |  |
| 遊戲先排進佇列再播放 | ghidra 0x21B6D-0x21B94 fd2_execute_variant_b_heal_cast；ghidra 0x21190-0x2119A | 修改 | 原寫兩個函式「就是這樣接著呼叫」；中間還重畫一次戰場，並補上位址 |

## L6-16 10:66fc457c1c42

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前七次呼叫的法術名稱與編號 | data FDTXT.DAT[0]；src src/include/common.h:606-631 | 修改 | 加上聖光彈、魔鎧術、風行術 |
| 畫格數 7、27、13、13、11、12、11 | ghidra 0x51F54-0x51F74；ghidra 0x1C66F-0x1C675 fd2_animate_spell_impact_per_target；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 14 個驅動呼叫：各次 `fd2_wait_n_bios_ticks` 的次數就是這些數 | 修改 | 加上三個法術 |
| 第 0 格以外播放音效的畫格 | ghidra 0x1C6B0-0x1C73B fd2_animate_spell_impact_per_target；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 14 個驅動呼叫：聖光彈、風行術各播 3 次，魔鎧術 2 次（含第 0 格），0x1C6DF、0x1C6FB、0x1C717 都走到 | 修改 | 加上聖光彈 3、6，魔鎧術 4，風行術 3、6 |
| 封咒術零個目標時內層迴圈 0 次 | ghidra 0x1C55D-0x1C564 fd2_animate_spell_impact_per_target；run 以 Unicorn 對原版 CH02 待命快照執行規格的 7 個驅動呼叫：沒有畫精靈 | 保留 |  |

## L18-29 9:60d7a7053c19

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試緩衝區 2 全 0，每個目標都是 0 號單位；用快照的視窗原點時它在視窗內 | repo tools/timing/spec.md；ghidra 0x1C56A-0x1C587 fd2_animate_spell_impact_per_target；run 讀原版 CH02 待命快照：0 號單位在 (20, 14)，視窗原點 (10, 13)、13 × 8 格 | 修改 | 只有前七次用快照的原點 |
| 精靈表由 `main` 在啟動時載入，快照中已經在 | src src/life/main.c:113-116 main；run 讀原版與重建版 CH02 待命快照：指標所指的 33415 bytes 與 FDOTHER.DAT 第 6 筆相同 | 保留 |  |
| 後四次改視窗原點，讓單位落在左、右、上、下邊緣之外 | ghidra 0x1C594-0x1C5BF fd2_animate_spell_impact_per_target；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 14 個驅動呼叫：四個邊界的跳躍各成立一次，兩個方向都走到 | 修改 | 新增；原來四個邊界都沒有走到 |
| X = 0x16 與 Y = 0x10 超過視窗能捲到的最遠位置 (14, 13)，是刻意取的邊界值 | run 讀原版 CH02 待命快照：地圖 27 × 21，視窗 13 × 8 | 修改 | 新增；刻意取的值要寫明 |

## L31-34 3:1b24dfc12a3a

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `malloc` 失敗的路徑 | ghidra 0x1C530-0x1C539 fd2_animate_spell_impact_per_target | 修改 | 新增 |
| 第 0 格沒有音效的法術不會傳給這個函式 | ghidra 0x51F75-0x51F95；ghidra 0x20DCD, 0x20F80, 0x2100B fd2_apply_use_effect_dispatch；ghidra 0x2109E fd2_apply_item_stat_modifier_with_anim；src src/spell/spelleff.c:61-177 fd2_apply_use_effect_dispatch；src src/spell/spell.c:42-648；src src/spell/spellcin.c:1501-1536；run 讀原版快照的道具資料表 215 筆：以參數當法術編號的使用效果 0x14、0x15、0x18，參數只有 0、1、2、3、6、7 | 修改 | 新增；逐一看過全部 16 個呼叫處傳入的編號：0x00～0x09、0x0D～0x16、0x19～0x1B、0x20 |

## L36-36 1:c41ccda8e8dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 飄字動畫每格只等 `delay(2)` | ghidra 0x1DFDA-0x1DFDC fd2_animate_floating_damage_queue | 修改 | 位址原寫推入參數的 0x1DFDA，改成呼叫的位址 |
| 命中動畫每格等 1 個 BIOS tick | ghidra 0x1C664-0x1C666 fd2_animate_spell_impact_per_target；ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 修改 | 位址原寫推入參數的 0x1C664，改成呼叫的位址 |
| 每格還原工作區、畫精靈、拷視窗，照常執行並計入 | ghidra 0x1C692-0x1C6A1, 0x1C60A, 0x1C63B fd2_animate_spell_impact_per_target；ghidra 0x1DFEE-0x1DFFD, 0x1E0B0, 0x1DFD2 fd2_animate_floating_damage_queue；repo tests/timing/spell_target_animations.md | 保留 | 飄字動畫是逐筆畫，不是逐目標，補上「逐筆」 |

## L38-44 7:bcb6272c7daf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個等待函式 | ghidra 0x3DCFB-0x3DD02；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | 補上 INT 21h 的位址 |
| `malloc` 配置 0x25680 bytes；快照的 heap 不夠，CRT 要以 INT 31h 要記憶體 | ghidra 0x1C51F-0x1C524 fd2_animate_spell_impact_per_target；ghidra 0x1DF85-0x1DF8A fd2_animate_floating_damage_queue；ghidra 0x3D461-0x3D465 crt_dpmi_alloc_memory；run 讀原版 CH02 待命快照的 heap：15 個空閒區塊，最大 0x24874 bytes | 修改 | 原寫「不夠時」是條件句，讀快照確定不夠；位址改成呼叫的位址 |
| 只有命中動畫檢查回傳值 | ghidra 0x1C530-0x1C532 fd2_animate_spell_impact_per_target；ghidra 0x1DF8F-0x1DFA2 fd2_animate_floating_damage_queue | 修改 | 原寫「回傳值不是 0 就走正常路徑」，沒有區分兩個函式 |
| 備份的位址會影響 `memmove` 的路徑，兩邊都在工作區之後 | ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md；run 讀 CH02 待命快照：工作區在原版 0x246018、重建版 0x244018，測試緩衝區 0 在 0x1000000 | 修改 | 原寫「位址是哪裡不影響路徑」，這不正確：來源在目的之前時多執行 3 條指令 |
| `free` 釋放備份 | ghidra 0x1C740-0x1C744 fd2_animate_spell_impact_per_target；ghidra 0x1E0BD-0x1E0C1 fd2_animate_floating_damage_queue | 修改 | 補上不執行的理由：替身給的位址不是 heap 的區塊 |
| `fd2_composite_battle_frame` 在動畫前後各呼叫一次，工作量隨動畫相位改變，執行路徑不看它的結果 | ghidra 0x1C517, 0x1C74E, 0x1C692-0x1C6A1 fd2_animate_spell_impact_per_target；ghidra 0x11CB7-0x11D36 fd2_composite_battle_frame；ghidra 0x12987-0x129E1 fd2_tick_map_anim_phases；ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E916-0x4E92B；run 讀 CH02 待命快照：待命畫格計數原版 2、重建版 3 | 修改 | 原寫「兩邊快照不同的動畫相位」，只能說不一定相同；「不依賴這次重畫」改成執行路徑不看它的結果，因為備份的像素本來就來自這次重畫 |
| 圖塊層的計數由另一份規格負責 | repo tests/timing/composite_battle_frame.md | 保留 | 改成連結 |
| `fd2_play_sfx_with_handle` 不寫本函式讀的狀態 | ghidra 0x25AA4-0x25B44 fd2_play_sfx_with_handle；ghidra 0x1C65C-0x1C661 fd2_animate_spell_impact_per_target | 修改 | 補上「音效開啟時」與沒有回傳值；「屬於別的單位」改成不在計數範圍 |

## L46-46 1:85950938e5fc

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用結尾紀錄 0x1E0D6 的 `JMP 0x11452`，只在走完動畫時執行 | ghidra 0x1E0D6, 0x1DF7F fd2_animate_floating_damage_queue；ghidra 0x11452-0x11459；repo tests/timing/shared_epilogue.tsv:9 | 保留 |  |
| 暫存器搬移紀錄 0x1C5C1，每畫一個目標執行一次，目標在視窗外時不執行 | ghidra 0x1C5BF-0x1C5C9 fd2_animate_spell_impact_per_target；repo tests/timing/register_move.tsv:4 | 修改 | 補上視窗外的情形 |

## L48-51 4:8b130e4d4e22

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 佇列長度決定是否返回與迴圈次數；佇列內容由同一個驅動序列排入 | ghidra 0x1DF78, 0x1E00A-0x1E01B, 0x1E03D-0x1E049 fd2_animate_floating_damage_queue；run 讀兩邊的 CH02 待命快照並執行驅動呼叫：排入的精靈編號相同 | 修改 | 補上內容影響什麼（哪幾筆不畫、畫哪一張） |
| 法術編號決定畫格數、精靈與音效分支；目標數是迴圈次數；第 1 個參數不讀 | ghidra 0x1C66F, 0x1C67B-0x1C688, 0x1C647, 0x1C6B0-0x1C73B, 0x1C55D, 0x1C4CC-0x1C75D fd2_animate_spell_impact_per_target | 修改 | 補上選精靈與第 0 格音效的位址 |
| 視窗原點與目標位置決定畫不畫；原點列入指紋，位置在堆積上、兩邊相同 | ghidra 0x1C587-0x1C5BF fd2_animate_spell_impact_per_target；repo tools/emu/battlesnap.py:4-6；run 讀原版與重建版 CH02 待命快照：0 號單位都在 (20, 14) | 修改 | 規格會改視窗原點，所以加進指紋 |

## L53-85 33:910d880944c7

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、14 個驅動呼叫、2 個 `marker`、4 個替身、兩個 `track` 與兩種紀錄 | repo tools/timing/spec.md；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 14 個驅動呼叫：全部返回，指紋各不相同 | 修改 | 加上三個法術與四個邊界的呼叫 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個法術的音效分支與四個邊界判斷沒有走到 | ghidra 0x1C594-0x1C5BF, 0x1C6D5-0x1C71B fd2_animate_spell_impact_per_target | 刪除 | 新增的呼叫已走到 |
