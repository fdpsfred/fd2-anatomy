# tests/timing/animate_bg_scroll_left_transition.md

判斷者：agent
commit：215914805

## L3-3 1:41bdf67c9000

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個參數、檔案與位址 | src src/anim/anispell.c:229-273 fd2_animate_bg_scroll_left_transition；ghidra 0x29DED fd2_animate_bg_scroll_left_transition | 保留 | |
| 前後兩段 9 + 10 個畫格，每格解碼一張圖層到工作區、把 320 × 200 複製到畫面，沒有等待 | ghidra 0x29E06-0x29E62, 0x29F0A-0x29F6B fd2_animate_bg_scroll_left_transition | 保留 | |
| 兩段之間合成單位的場景時也沒有等待 | ghidra 0x29E64-0x29F07 fd2_animate_bg_scroll_left_transition；run 以 Unicorn 對兩邊 CH02 待命快照執行規格的三個驅動呼叫：沒有進入 fd2_wait_n_bios_ticks，也沒有讀 BIOS tick | 修改 | 新增；原來只說畫格之間沒有等待，還不足以說明過場的長度就是執行時間 |
| 繪圖函式全部照常執行，沒有替身 | repo tests/timing/animate_bg_scroll_left_transition.md；repo tools/timing/spec.md | 保留 | |

## L5-5 1:01ace9e9dca6

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個迴圈固定 9 次與 10 次，沒有取決於輸入的分支 | ghidra 0x29DFF-0x29E04, 0x29E5F-0x29E62, 0x29F0A-0x29F0F, 0x29F68-0x29F6B fd2_animate_bg_scroll_left_transition | 保留 | |
| 指令數取決於圖層、場景背景、底座的圖與姿勢表的第 0 個姿勢 | ghidra 0x29E20-0x29E27, 0x29E87-0x29EBB, 0x29EF4-0x29F02, 0x29F2E-0x29F35 fd2_animate_bg_scroll_left_transition；ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite；ghidra 0x29366-0x29393 fd2_blit_indexed_sprite | 修改 | 原寫「單位姿勢的圖」；寫明只畫第 0 個姿勢 |
| 面板的位置依 team 決定，第 25 章的 0x11 號單位例外 | ghidra 0x2A2A7-0x2A2CC fd2_render_mini_char_status_panel_by_team；src src/battle/battle.c:634-646 fd2_render_mini_char_status_panel_by_team | 修改 | 補上例外與位址 |
| 面板的內容是 HP 與 MP 的長條和數字、等級與名字 | ghidra 0x18C98-0x18D7F fd2_render_mini_char_status_panel；src src/include/common.h:671-673 | 修改 | 原來只寫「數字」，漏了長條與名字 |
| 每個字檢查鍵盤緩衝區，有按鍵時多兩條指令；快照中沒有按鍵 | ghidra 0x16486-0x1648F fd2_display_dialog_scene；ghidra 0x1062F-0x10647 fd2_check_keyboard_buffer_nonempty；run 用 python 讀兩邊 CH02 待命計時快照的 0x41A 與 0x41C：四個值都是 0x2E | 修改 | 新增；原來列的「會改變指令數的內容」漏了這一項 |

## L7-13 5:2423c6f4d37c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 待命快照，直接呼叫三次；圖層與工作緩衝區的安排 | repo tests/timing/animate_bg_scroll_left_transition.md；repo tools/timing/spec.md；run 以 parse_spec 與 write_job 解析規格區塊：與正文相同 | 保留 | |
| 三張圖層是 BG.DAT 第 0～2 筆 | src src/anim/anicine.c:485-496 fd2_play_full_combat_cinematic；src src/include/rsrc.h:143-145；data BG.DAT[0]；data BG.DAT[1]；data BG.DAT[2] | 保留 | |
| 0 號單位是我方、形態 0；11 號單位是敵方、形態 0x60 | run 用 python 讀兩邊 CH02 待命計時快照的單位陣列：0 號 team 2、form_id 0，11 號 team 0、form_id 0x60；src src/include/common.h:80-82,671-672 | 保留 | |
| 姿勢表第 0 筆與第 288 筆是這兩個形態的待機姿勢表 | src src/include/anim.h:41 FIGANI_SHEETS_PER_FORM；data FIGANI.DAT[0]；data FIGANI.DAT[288] | 修改 | 補上「待機姿勢表」 |
| 底座第 4 筆寬 154，第 3 筆不畫任何像素 | data TAI.DAT[4]；data TAI.DAT[3]；src src/include/rsrc.h:151 | 保留 | |
| 場景背景第 5 筆、第 34 筆（寬 318）、第 36 筆（101 列） | data BG.DAT[5]；data BG.DAT[34]；data BG.DAT[36] | 保留 | |
| 遊戲只在兩種情形呼叫，捲進來的都是非敵方單位；第三次的敵方單位是刻意取的 | ghidra 0x29532-0x29542, 0x296D4-0x296FD, 0x29B5B-0x29B93, 0x29BDE-0x29C01 fd2_execute_combat_hit_cinematic；src src/battle/btl_aisc.c:602-631 fd2_ai_score_physical_attack；src src/anim/aniend.c:491-498,653-667 fd2_play_game_ending_cinematic；run 以 Ghidra 列出本函式的引用：只有 0x296FD 與 0x29C01 | 修改 | 新增；測試規格的規定要求寫明遊戲不會出現的輸入。片尾對打的每一組也都是一方敵方、一方非敵方 |

## L15-17 3:90009a84781f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位編號決定面板；兩邊快照的單位陣列相同 | ghidra 0x29EC3-0x29ECB fd2_animate_bg_scroll_left_transition；repo tools/emu/battlesnap.py；run 用 python 比對兩邊 CH02 待命計時快照 0 號與 11 號單位的 80 bytes：相同 | 保留 | |
| 放圖的緩衝區內容不變，位址指認是哪一張圖 | repo tests/timing/animate_bg_scroll_left_transition.md | 修改 | 原寫「每個測試緩衝區的內容在整份規格中不變」；兩個工作緩衝區每次呼叫都會改寫 |
| 兩個工作緩衝區只用來算讀寫的位置 | ghidra 0x29E43, 0x29E59, 0x29E6B, 0x29E7B, 0x29E8E, 0x29EA9, 0x29EC7, 0x29EE2, 0x29F18, 0x29F51 fd2_animate_bg_scroll_left_transition | 修改 | 原來只列四個位址，補齊並分清是哪一個緩衝區 |
| memset 與 memmove 的路徑看位址，兩邊的緩衝區相同所以路徑相同 | ghidra 0x3DD16-0x3DD18, 0x3DD4B-0x3DD4D；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 修改 | 新增；原來的說法讓人以為位址不影響指令數 |

## L19-19 1:26a932417d56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名字經 fd2_display_dialog_scene 畫出，每次呼叫差一條結尾的 JMP | ghidra 0x18D7F fd2_render_mini_char_status_panel；ghidra 0x164E3 fd2_display_dialog_scene；repo tests/timing/shared_epilogue.tsv:8；run 以 Unicorn 對兩邊 CH02 待命快照執行規格的三個驅動呼叫：每次呼叫都只進入它一次，原版都多一條指令 | 保留 | |

## L21-39 19:fe951860ebb2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（L21～39）：快照、十筆資源、圖層指標、三個驅動呼叫、共用結尾、追蹤的參數 | repo tools/timing/spec.md；run 以 parse_spec 與 write_job 解析規格區塊：與正文相同，三個圖層指標是 0x1000000、0x1100000、0x1200000；ghidra 0x5410B data_fd2_battle_special_cinematic_bg_layers | 保留 | |
