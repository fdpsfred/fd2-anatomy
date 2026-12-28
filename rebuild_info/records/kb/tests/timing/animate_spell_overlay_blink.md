# tests/timing/animate_spell_overlay_blink.md

判斷者：agent
commit：3793f758c

## L3-3 1:b8ae688960ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的簽名、檔案與原版位址 | src src/anim/anicombt.c:339-341 fd2_animate_spell_overlay_blink；ghidra 0x1CD17 fd2_animate_spell_overlay_blink | 保留 | |
| 10 個畫格；每格還原工作區、逐目標以 8 色色帶畫一次、拷視窗到畫面、等 1 個 tick | ghidra 0x1CD9C-0x1CDB9, 0x1CDD3-0x1CDF9, 0x1CD65-0x1CD98 fd2_animate_spell_overlay_blink；ghidra 0x4DC49-0x4DC4E, 0x4DC6B-0x4DC6F fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 每格的長度取整到 tick 邊界，所以是時序敏感 | ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks；ghidra 0x1CD93 fd2_animate_spell_overlay_blink | 保留 | |
| 路徑取決於目標數、四個邊界、待命畫格計數與命令串流 | ghidra 0x1CE02-0x1CE06, 0x1CE31-0x1CE62, 0x1CEA4-0x1CEB4 fd2_animate_spell_overlay_blink；ghidra 0x4DC58-0x4DCBF fd2_tile_blit_24x24_with_tint_offset | 修改 | 計數與 3 比較後的分支位址補成 0x1CEAB（原寫 0x1CEA4，是比較指令），並寫明命令串流由哪個函式解碼 |

## L5-5 1:3dcfec6eff77

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種計時快照（待命、顯示移動範圍）都不會進入法術演出 | repo tools/timing/snapshots.md；ghidra 0x20F9B, 0x21263, 0x212F5 | 保留 | 三個呼叫位址都在施法或使用道具的函式中 |
| 測試緩衝區 2 全 0，每個目標都是 0 號單位，它在 (20, 14) | repo tools/timing/spec.md；ghidra 0x1CE0C-0x1CE2D fd2_animate_spell_overlay_blink；run 讀原版與重建版 CH02 待命快照：0 號單位都在 (20, 14)、精靈槽 0 | 保留 | |
| 精靈在快取中已載入；沒有走到的命令串流情形由另一份規格涵蓋 | run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：畫的是精靈槽 0 的第 0、1、2 張，0x4DC79-0x4DC91 與 0x4DC77 沒有執行；repo tests/timing/tile_blit_24x24_with_tint_offset.md | 修改 | 原寫「那一張」，實際依待命畫格計數用到三張；新增沒有走到的兩種情形（隔點填色、以連續填色結尾的列）與連結 |
| 法術編號 0、1、2、3、8 是遊戲會傳入的全部值 | ghidra 0x21206-0x21226 fd2_spell_handler_id_0_via_targeted_blink；ghidra 0x2134B-0x21363 fd2_spell_handler_id_1_via_targeted_blink；ghidra 0x21364-0x2137C fd2_spell_handler_id_2_via_targeted_blink；ghidra 0x2137D-0x21395 fd2_spell_handler_id_3_via_targeted_blink；ghidra 0x21494-0x214AC fd2_spell_handler_id_8_via_targeted_blink；ghidra 0x20F5F-0x20F9B fd2_apply_use_effect_dispatch；run 讀原版快照的道具資料表 215 筆：使用效果 0x14、0x18 的有 0x0B、0x38、0x3C、0x4F 四件，參數是 2、0、2、3 | 修改 | 原寫「攻擊法術與以它們為參數的道具」，看起來像五個編號都有道具；道具只用到 0、2、3 |

## L7-12 6:c0e5116b6add

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫 0～3：視窗原點、計數與選到的精靈 | ghidra 0x1CEA1-0x1CEB4, 0x1CDC0-0x1CDC6 fd2_animate_spell_overlay_blink；run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：計數 2 與 3 畫同一張，計數 3 每格多 1 條指令 | 修改 | 原寫「第 2 張」，看不出是從 0 起算；改成「2 號」並寫明計數 0～2 取同號 |
| 呼叫 4、5：內層迴圈三次、零次 | ghidra 0x1CE01-0x1CE06 fd2_animate_spell_overlay_blink；run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：每格畫 3 次、0 次 | 保留 | |
| 呼叫 6～9 依序由四個邊界跳過 | ghidra 0x1CE31-0x1CE62 fd2_animate_spell_overlay_blink；run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：四次依序只由 0x1CE39、0x1CE48、0x1CE52、0x1CE62 跳過，都沒有畫精靈 | 保留 | |

## L14-14 1:4a29bf7ec90e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 待命畫格計數依 BIOS tick 推進、循環 0～3，兩邊快照的值不一定相同 | ghidra 0x12987-0x129CD fd2_tick_map_anim_phases；run 讀 CH02 待命快照：原版是 2，重建版是 3 | 修改 | 原寫「兩邊快照的值不同」；值隨拍攝時刻而定，只能說不一定相同，並補上推進的位址 |
| 視窗原點只當成比較與減法的輸入 | ghidra 0x1CE31-0x1CE60, 0x1CE64, 0x1CE79 fd2_animate_spell_overlay_blink | 保留 | |
| (22, 13) 與 (10, 16) 是游標捲動不到的原點 | ghidra 0x11C12-0x11C31 fd2_cursor_move_right；ghidra 0x11BB3-0x11BD2 fd2_cursor_move_down；run 讀原版 CH02 待命快照：地圖 27 × 21 格 | 修改 | 原寫「不保證移動得到」；查證後可以確定移動不到，最遠是 (14, 13) |

## L16-20 5:446d28e3fe11

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等 tick 的函式不執行：模擬器中 tick 不會動 | ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| `malloc` 配置 0x25680 bytes；快照的 heap 不夠，CRT 要以 INT 31h 要記憶體 | ghidra 0x1CD3C-0x1CD41 fd2_animate_spell_overlay_blink；ghidra 0x36D26 _nmalloc；ghidra 0x3D51E-0x3D57E __ExpandDGROUP；ghidra 0x3D461-0x3D465 crt_dpmi_alloc_memory；run 讀原版 CH02 待命快照的 heap：15 個空閒區塊，最大 0x24874 bytes | 修改 | 原寫「不夠時」是條件句；實際讀快照確定不夠 |
| 測試緩衝區在工作區之後，`memmove` 在兩邊走同一條路徑 | ghidra 0x373D2-0x373DD memmove；repo tests/timing/animate_spell_overlay_blink.md | 修改 | 原寫位址不影響路徑；來源在目的之前時 `memmove` 多執行 3 條指令 |
| 回傳值沒有檢查，位址不影響路徑 | ghidra 0x1CD46-0x1CD59, 0x1CDAA, 0x1CEC8 fd2_animate_spell_overlay_blink | 保留 | |
| `free` 釋放備份 | ghidra 0x1CEE4-0x1CEE8 fd2_animate_spell_overlay_blink；ghidra 0x1C4BC | 修改 | 補上是跳到共用結尾才呼叫，以及不執行的理由：替身給的位址不是 heap 的區塊 |

## L22-22 1:4f4b3c856ffa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式照常執行並計入 | ghidra 0x1CD59, 0x1CDB4, 0x1CDF9, 0x1CD89, 0x1CEDC fd2_animate_spell_overlay_blink；repo tests/timing/animate_spell_overlay_blink.md | 保留 | 規格的 `marker`、`stub` 沒有列它們 |

## L24-30 6:3321b92da9cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目標數是內層迴圈次數；法術編號只選出色號；第 1 個參數不讀、第 4 個每次相同 | ghidra 0x1CD28, 0x1CDE9-0x1CDEE, 0x1CE02, 0x1CE0C-0x1CE10, 0x1CD17-0x1CEE8 fd2_animate_spell_overlay_blink | 修改 | 「陣列內容固定」改成寫明是第 4 個參數，每次都指向同一個陣列 |
| 待命畫格計數與 3 比較並選出精靈 | ghidra 0x1CEA4-0x1CEB1, 0x1CDC0 fd2_animate_spell_overlay_blink | 修改 | 補上 0x1CDC0 只在計數不是 3 時執行 |
| 視窗原點是四個邊界判斷的另一邊；視窗寬高從不改寫 | ghidra 0x1CE31-0x1CE60 fd2_animate_spell_overlay_blink；ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；src src/table/btltab.c:35-56 data_fd2_battle_view_window_width_tiles | 修改 | 原寫「唯讀常數」；它們在可寫的資料區、不是 const，只是沒有任何指令寫入 |

## L32-61 30:97b4a5b03a21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、`set` 的值與 10 個驅動呼叫同正文的表 | repo tools/timing/spec.md；run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：全部執行到返回，計數、原點、目標數與正文相同 | 保留 | |
| 替身與 `track` 的指紋同正文 | repo tools/timing/spec.md；run 以 Unicorn 對原版 CH02 待命快照執行規格的 10 個驅動呼叫：`malloc`、`free` 各被呼叫 10 次，`fd2_wait_n_bios_ticks` 100 次 | 保留 | |
