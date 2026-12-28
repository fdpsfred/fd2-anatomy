# tests/timing/cycle_sprite_anim_with_bg_frames.md

判斷者：agent
commit：99b915e66

## L3-3 1:48cde888a4ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個參數、檔案與位址 | src src/anim/anispell.c:447-481 fd2_cycle_sprite_anim_with_bg_frames；ghidra 0x2A5D0 fd2_cycle_sprite_anim_with_bg_frames | 保留 | |
| 唯一的呼叫者，轉職前的表 16 畫格、轉職後的表 24 畫格 | ghidra 0x2A392, 0x2A3B0, 0x2A491-0x2A498, 0x2A543-0x2A54A fd2_play_class_promotion_cinematic；src src/anim/anispell.c:374,392 fd2_play_class_promotion_cinematic | 保留 | 交叉引用只有這兩處 |
| 時序敏感：每個畫格畫完才等 1 個 BIOS tick | ghidra 0x2A60C-0x2A6B0, 0x2A5F2-0x2A5F4 fd2_cycle_sprite_anim_with_bg_frames；ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 保留 | |

## L5-5 1:656e47b3a99c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑只取決於姿勢表與畫格數；讀到的遊戲全域只有背景圖層的指標 | ghidra 0x2A602, 0x2A643, 0x2A68E-0x2A6A8 fd2_cycle_sprite_anim_with_bg_frames | 修改 | 原寫「只讀姿勢表、不讀其他遊戲狀態」；其實 0x2A643 會讀背景圖層的指標，只是轉交給繪圖函式，與文件後面的說法矛盾 |
| `dat` 讀到的 bytes 與 `fd2_load_dat_resource` 載入的相同 | ghidra 0x11213-0x1128E fd2_load_dat_resource；repo tools/timing/timing.py | 保留 | |
| 每畫格清掉 `COMPOSITE_AREA_SIZE` bytes | ghidra 0x2A60C-0x2A617 fd2_cycle_sprite_anim_with_bg_frames；src src/include/gfx.h:125 COMPOSITE_AREA_SIZE | 保留 | |

## L7-12 5:e2d2e8c3870c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ch07_town_menu` 的三位由形態 0、9、4 轉成 32、59、36 | ghidra 0x317E6-0x31827 fd2_build_promotion_candidates_with_targets；run 用 python 讀案例的衍生存檔與原版檢查點：第 0～2 位的形態由 0、9、4 變成 32、59、36；repo tests/wgd/cases.tsv | 修改 | 原寫「CH07 城鎮選單案例」，改成案例的實際名稱與所在資料夾 |
| 資源編號是形態乘 3；六張表都是 4 個姿勢各停留 2 畫格 | ghidra 0x2A377-0x2A381, 0x2A39A-0x2A39F fd2_play_class_promotion_cinematic；src src/include/anim.h:41 FIGANI_SHEETS_PER_FORM；data FIGANI.DAT[0]；data FIGANI.DAT[96]；data FIGANI.DAT[27]；data FIGANI.DAT[177]；data FIGANI.DAT[12]；data FIGANI.DAT[108] | 保留 | |
| 形態 8 的表只有 1 個姿勢、停留 2 畫格，每 2 畫格回到姿勢 0 | data FIGANI.DAT[24]；ghidra 0x2A6A2-0x2A6B0 fd2_cycle_sprite_anim_with_bg_frames；run 以 Unicorn 對原版 CH02 待命快照執行規格的十個驅動呼叫，逐次數指令：16 畫格執行 0x2A6AE 8 次 | 保留 | |
| 能轉職的形態中只有 8 與 13 是單一姿勢，轉職後的形態都不是 | ghidra 0x317EB-0x317F3, 0x31800-0x31846 fd2_build_promotion_candidates_with_targets；ghidra 0x526A7 data_fd2_ui_per_basic_form_class_change_key_item_id_table；run 用 python 讀 FIGANI.DAT 每張待機姿勢表的檔頭：形態 0～17 中只有 8、13 是 1 個姿勢，32～67 沒有 1 個姿勢的 | 修改 | 新增；說明為什麼單一姿勢只取 16 畫格 |
| 畫格數 0 與 −1 直接離開；1 只畫一個畫格，停留計數還沒到 | ghidra 0x2A5FF-0x2A606, 0x2A697-0x2A69A fd2_cycle_sprite_anim_with_bg_frames；run 以 Unicorn 對原版 CH02 待命快照執行規格的十個驅動呼叫，逐次數指令：0 與 −1 沒有呼叫繪圖函式，1 各呼叫一次 | 保留 | |
| 0、−1 與 1 是刻意取的邊界值，遊戲只傳 16 與 24 | ghidra 0x2A491, 0x2A543 fd2_play_class_promotion_cinematic | 修改 | 新增；測試規格的規定要求寫明遊戲不會出現的輸入 |

## L14-14 1:d403ce75bb08

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 125 張非空待機姿勢表：90 張是 4 個姿勢、35 張是 1 個姿勢，每個姿勢都停留 2 畫格 | run 用 python 逐一讀 FIGANI.DAT 資源 0、3、6…的姿勢總數與每個姿勢的停留畫格數：90 張與 35 張，其餘是空表 | 保留 | |
| 能轉成的形態中只有 48 是空表，遊戲還沒用它呼叫本函式就停住 | data FIGANI.DAT[144]；ghidra 0x2A504-0x2A508, 0x2A54A fd2_play_class_promotion_cinematic；ghidra 0x2935B fd2_blit_indexed_sprite；ghidra 0x526A7 data_fd2_ui_per_basic_form_class_change_key_item_id_table；repo program_info/known_bugs.md | 修改 | 新增；說明空表為什麼不在規格內，停住的經過連到正本。形態 57、66、67 也是空表，但沒有角色能轉成它們 |

## L16-16 1:0b03d4faf3b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個繪圖函式設為 `stub`，計數由各自的規格負責 | repo tests/timing/rle_blit_sprite.md；repo tests/timing/char_intro_slide_in.md；repo tests/timing/blit_rectangle.md | 修改 | 原寫「它們是各自的處理單位」，看不出是什麼意思，改成指出三份規格 |
| 快照沒有載入背景圖層，三個指標都是 0 | run 用 python 讀原版 CH02 待命快照的 data_fd2_battle_special_cinematic_bg_layers：三個都是 0；ghidra 0x5410B data_fd2_battle_special_cinematic_bg_layers | 修改 | 補上實際的值 |
| 計數包含三個 `CALL` 與之後的收尾，以及 `memset` | ghidra 0x2A64A-0x2A64F, 0x2A65F-0x2A664, 0x2A684-0x2A689 fd2_cycle_sprite_anim_with_bg_frames；repo tools/timing/spec.md | 保留 | |
| 等 tick 的忙等在模擬器中不會結束，所以是 `marker` | ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |

## L18-26 7:b40410cfdadc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `pose_sheet` 取位址記號，每張表一個緩衝區；路徑由姿勢總數與停留畫格數決定 | ghidra 0x2A68C-0x2A6A8 fd2_cycle_sprite_anim_with_bg_frames；repo tests/timing/cycle_sprite_anim_with_bg_frames.md | 修改 | 原寫「每次呼叫用不同的測試緩衝區」；其實緩衝區 0 用了四次，不同的是每張表 |
| `composite` 只當參數，本函式沒有分支看它；`memset` 的路徑與對齊有關 | ghidra 0x2A613, 0x2A63B, 0x2A659, 0x2A676 fd2_cycle_sprite_anim_with_bg_frames；ghidra 0x3DD16-0x3DD18, 0x3DD4B-0x3DD4D | 修改 | 原寫「沒有分支看它」；`memset` 計入次數而且會看位址的對齊，補上兩邊對齊相同的理由 |
| `frame_total` 是迴圈上界 | ghidra 0x2A602-0x2A606 fd2_cycle_sprite_anim_with_bg_frames | 保留 | |
| 背景圖層的三個指標只推入當參數，不影響計數 | ghidra 0x2A643 fd2_cycle_sprite_anim_with_bg_frames | 保留 | |

## L28-52 25:f201452b664d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照與七張姿勢表（L29～36），資源編號與註解的形態相符 | data FIGANI.DAT[0]；data FIGANI.DAT[96]；data FIGANI.DAT[27]；data FIGANI.DAT[177]；data FIGANI.DAT[12]；data FIGANI.DAT[108]；data FIGANI.DAT[24]；repo tools/timing/spec.md | 保留 | |
| 十個驅動呼叫（L37～46）與正文相同 | ghidra 0x2A491, 0x2A543 fd2_play_class_promotion_cinematic；run 以 Unicorn 對原版 CH02 待命快照執行規格的十個驅動呼叫，逐次數指令 | 保留 | |
| `marker`、`stub` 與 `track`（L47～51） | ghidra 0x2A5F4, 0x2A64A, 0x2A65F, 0x2A684 fd2_cycle_sprite_anim_with_bg_frames；repo tools/timing/spec.md | 保留 | |

## L54-54 1:1730e52a0fad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各種呼叫的指令數 33、56115、897389、1346067、897401 | run 以 Unicorn 對原版 CH02 待命快照執行規格的十個驅動呼叫，逐次數指令：數字相同 | 保留 | |
| `__CHK` 是 11 條 | ghidra 0x36CD7-0x36CE4；ghidra 0x36CEA-0x36D06 | 保留 | |
| `memset` 清一次是 56034 條 | ghidra 0x375C0-0x375E1 memset；ghidra 0x3DD10-0x3DD40；ghidra 0x3DD47-0x3DDB2；run 以 Unicorn 對原版 CH02 待命快照執行規格的十個驅動呼叫，逐次數指令：1 畫格的 56115 減去本函式與 `__CHK` 的 81 條 | 修改 | 補上條件：`memset` 逐步寫到對齊 32 bytes 才進主迴圈，這個數字是工作區已經對齊時的 |
| 兩邊是同一份 CRT | run 用 python 比對兩邊快照中 `memset` 與它呼叫的兩段程式：除了 `CALL` 的位移，bytes 相同 | 保留 | |
| 本函式自己的指令 13、3、45、5、2、6 條 | ghidra 0x2A5D0-0x2A5F0, 0x2A5FF-0x2A606, 0x2A5F2-0x2A5FC, 0x2A60C-0x2A69A, 0x2A6A0-0x2A6A8, 0x2A6AE-0x2A6B0, 0x2A6B5-0x2A6BC fd2_cycle_sprite_anim_with_bg_frames | 修改 | 只把「條件判斷 3 條」改成「每次條件判斷 3 條」，說明它每個畫格都執行 |
