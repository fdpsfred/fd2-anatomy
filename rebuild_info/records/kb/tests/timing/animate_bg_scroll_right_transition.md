# tests/timing/animate_bg_scroll_right_transition.md

判斷者：agent
commit：a93069d22

## L3-3 1:2e50f00d2f78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個參數、檔案與位址 | src src/anim/anispell.c:144-180 fd2_animate_bg_scroll_right_transition；ghidra 0x29C90 fd2_animate_bg_scroll_right_transition | 保留 | |
| 畫面往右移（標題） | ghidra 0x29CA1, 0x29CE0-0x29CE5, 0x29CFA, 0x29DCA-0x29DCF, 0x29DE4 fd2_animate_bg_scroll_right_transition | 保留 | 視窗在工作區中由第 288 欄移到第 0 欄，看到的畫面往右移 |
| 前後兩段各 10 個畫格，每格解碼一張圖層到工作區、把 320 × 200 複製到畫面，沒有等待 | ghidra 0x29CA1-0x29CFD, 0x29D84-0x29DE7 fd2_animate_bg_scroll_right_transition | 保留 | |
| 兩段之間合成單位的場景時也沒有等待 | ghidra 0x29CFF-0x29D81 fd2_animate_bg_scroll_right_transition；run 以 Unicorn 對兩邊 CH02 待命快照執行規格的三個驅動呼叫：沒有進入 fd2_wait_n_bios_ticks，也沒有讀 BIOS tick | 修改 | 新增；原來只說畫格之間沒有等待，還不足以說明過場的長度就是執行時間 |
| 繪圖函式全部照常執行，沒有替身 | repo tests/timing/animate_bg_scroll_right_transition.md；repo tools/timing/spec.md | 保留 | |

## L5-5 1:961e3a0af22f

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個迴圈固定各 10 次，沒有取決於輸入的分支 | ghidra 0x29CA1-0x29CA6, 0x29CFA-0x29CFD, 0x29D84-0x29D89, 0x29DE4-0x29DE7 fd2_animate_bg_scroll_right_transition | 保留 | |
| 指令數取決於圖層、場景背景的圖與姿勢表的第 0 個姿勢 | ghidra 0x29CC2-0x29CC9, 0x29D22-0x29D35, 0x29D6E-0x29D7C, 0x29DAC-0x29DB3 fd2_animate_bg_scroll_right_transition；ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite；ghidra 0x29366-0x29393 fd2_blit_indexed_sprite | 修改 | 原寫「單位姿勢的圖」；寫明只畫第 0 個姿勢 |
| 面板的位置依 team 決定，第 25 章的 0x11 號單位例外 | ghidra 0x2A2A7-0x2A2CC fd2_render_mini_char_status_panel_by_team；src src/battle/battle.c:634-646 fd2_render_mini_char_status_panel_by_team | 修改 | 補上例外與位址 |
| 面板的內容是 HP 與 MP 的長條和數字、等級與名字 | ghidra 0x18C98-0x18D7F fd2_render_mini_char_status_panel | 修改 | 原來只寫「數字」，漏了長條與名字 |
| 每個字檢查鍵盤緩衝區，有按鍵時多兩條指令；快照中沒有按鍵 | ghidra 0x16486-0x1648F fd2_display_dialog_scene；ghidra 0x1062F-0x10647 fd2_check_keyboard_buffer_nonempty；run 用 python 讀兩邊 CH02 待命計時快照的 0x41A 與 0x41C：四個值都是 0x2E | 修改 | 新增；原來列的「會改變指令數的內容」漏了這一項 |

## L7-13 5:5769fd94b837

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 待命快照，直接呼叫三次；圖層與工作緩衝區的安排 | repo tests/timing/animate_bg_scroll_right_transition.md；repo tools/timing/spec.md；run 以 parse_spec 與 write_job 解析規格區塊：與正文相同 | 保留 | |
| 三張圖層是 BG.DAT 第 0～2 筆，呼叫者載入的也是這三筆 | ghidra 0x278F4-0x27939 fd2_execute_special_attack_skill；data BG.DAT[0]；data BG.DAT[1]；data BG.DAT[2] | 保留 | |
| 11 號單位是敵方、形態 0x60；0 號單位是我方、形態 0 | run 用 python 讀兩邊 CH02 待命計時快照的單位陣列：11 號 team 0、form_id 0x60，0 號 team 2、form_id 0；src src/include/common.h:80-82,671-672 | 保留 | |
| 姿勢表第 288 筆與第 0 筆是這兩個形態的待機姿勢表 | src src/include/anim.h:38,41；data FIGANI.DAT[288]；data FIGANI.DAT[0] | 修改 | 補上「待機姿勢表」 |
| 場景背景第 5 筆、第 34 筆（寬 318）、第 36 筆（101 列） | data BG.DAT[5]；data BG.DAT[34]；data BG.DAT[36] | 保留 | |
| 遊戲只在三種情形呼叫本函式 | run 以 Ghidra 列出本函式的引用：只有 0x2961A、0x29C74、0x27BC1；ghidra 0x29532-0x2953C, 0x295F8-0x2961A, 0x29B89-0x29B93, 0x29C58-0x29C74 fd2_execute_combat_hit_cinematic；ghidra 0x27B85-0x27BC1 fd2_execute_special_attack_skill | 修改 | 新增；測試規格的規定要求寫明遊戲不會出現的輸入 |
| 普通攻擊時雙方必定一方是敵方、一方不是 | src src/ui_menu/menu.c:609-624；src src/battle/btl_aisc.c:602,631 fd2_ai_score_physical_attack；src src/anim/aniend.c:491-498,653-667 fd2_play_game_ending_cinematic；src src/field/chevt2.c:391；data FIGANI.DAT[313]+0x1 | 修改 | 新增。第 25 章劇情中非敵方的 0x11 號單位攻擊我方是例外，但牠的攻擊姿勢表的 lead_in_scene 是 0，不會捲動 |
| 劍技的目標都是敵方單位，電腦單位不會走到劍技的演出 | ghidra 0x61AA5-0x61AD5 data_fd2_battle_spell_effect_table；ghidra 0x1D30D-0x1D32A, 0x1D339-0x1D35C, 0x1D414-0x1D43C fd2_spell_selection_menu_main；ghidra 0x153DE-0x15400 fd2_execute_ai_offensive_spell | 修改 | 新增；四種劍技的目標陣營欄都是 0（敵方），音速刃另以直線收集敵方單位。所以後兩次的我方單位是刻意取的 |

## L15-15 1:26a932417d56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名字經 fd2_display_dialog_scene 畫出，每次呼叫差一條結尾的 JMP | ghidra 0x18D7F fd2_render_mini_char_status_panel；ghidra 0x164E3 fd2_display_dialog_scene；repo tests/timing/shared_epilogue.tsv:8；run 以 Unicorn 對兩邊 CH02 待命快照執行規格的三個驅動呼叫：每次呼叫都只進入它一次，原版都多一條指令 | 保留 | |

## L17-19 3:2afdd9fb3ae6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位編號決定面板；兩邊快照的單位陣列相同 | ghidra 0x29D3D-0x29D45 fd2_animate_bg_scroll_right_transition；run 用 python 比對兩邊 CH02 待命計時快照 0 號與 11 號單位的 80 bytes：相同 | 保留 | |
| 放圖的緩衝區內容不變，位址指認是哪一張圖 | repo tests/timing/animate_bg_scroll_right_transition.md | 修改 | 原寫「每個測試緩衝區的內容在整份規格中不變」；兩個工作緩衝區每次呼叫都會改寫 |
| 兩個工作緩衝區只用來算讀寫的位置 | ghidra 0x29CAF, 0x29CE5, 0x29D06, 0x29D16, 0x29D29, 0x29D41, 0x29D5C, 0x29D65, 0x29D75, 0x29D92, 0x29DCF fd2_animate_bg_scroll_right_transition | 修改 | 原來只列四個位址，補齊並分清是哪一個緩衝區 |
| memset 與 memmove 的路徑看位址，兩邊的緩衝區相同所以路徑相同 | ghidra 0x3DD16-0x3DD18, 0x3DD4B-0x3DD4D；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 修改 | 新增；原來的說法讓人以為位址不影響指令數 |

## L21-37 17:e1e77f67b270

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊（L21～37）：快照、八筆資源、圖層指標、三個驅動呼叫、共用結尾、追蹤的參數 | repo tools/timing/spec.md；run 以 parse_spec 與 write_job 解析規格區塊：與正文相同，三個圖層指標是 0x1000000、0x1100000、0x1200000；ghidra 0x5410B data_fd2_battle_special_cinematic_bg_layers | 保留 | |
