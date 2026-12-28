# tests/timing/play_class_promotion_cinematic.md

判斷者：agent
commit：0b76f5dbc

## L3-3 1:b9ef49367689

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個參數、檔案與位址 | src src/anim/anispell.c:313-406 fd2_play_class_promotion_cinematic；ghidra 0x2A2E8 fd2_play_class_promotion_cinematic | 保留 |  |
| 9 個滑入畫格之間沒有等待 | ghidra 0x2A3E6-0x2A48C fd2_play_class_promotion_cinematic；ghidra 0x11D40-0x11DED fd2_set_vga_palette_range | 保留 |  |
| 閃光段 20 步，每步設定色盤後 `delay(10)` | ghidra 0x2A4A0-0x2A4C9 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:377-380 fd2_play_class_promotion_cinematic | 修改 | 補上步數 20 |

## L5-8 3:f3d10a638c2d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個形態乘 3 後只當資源編號 | ghidra 0x2A364-0x2A3A8 fd2_play_class_promotion_cinematic；src src/include/anim.h:41 FIGANI_SHEETS_PER_FORM | 修改 | 原寫「函式只從遊戲狀態讀要轉職單位的形態」；它呼叫的設定色盤函式還會讀目前的調色盤，而目標形態也一樣只當資源編號 |
| 讀檔是 `stub`，回傳的緩衝區放姿勢表；畫格數與步數固定 | ghidra 0x2A3E6, 0x2A491, 0x2A4C6, 0x2A543 fd2_play_class_promotion_cinematic；repo tools/timing/spec.md | 保留 |  |
| 路徑取決於姿勢總數與停留畫格數 | ghidra 0x2A68C-0x2A6A8 fd2_cycle_sprite_anim_with_bg_frames | 保留 |  |
| 路徑也取決於目前的調色盤 | ghidra 0x11D93-0x11D97, 0x11DBB-0x11DBF, 0x11DE3-0x11DEB fd2_set_vga_palette_range；ghidra 0x11E45-0x11E4A, 0x11E71-0x11E76, 0x11E9D-0x11EA6 fd2_set_vga_palette_range_with_add；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個驅動呼叫，逐條數指令：第一次呼叫中歸零的三條共執行 2993 次、限制成 0x3F 的三條共 6013 次 | 修改 | 原寫「路徑由姿勢表與固定的畫格數決定」，漏了調色盤：這兩個函式照常執行並計入，分量歸零或限制在 0x3F 時多執行一條指令 |
| 調色盤是 FDOTHER.DAT 第 0 筆，兩邊相同 | run 用 python 讀兩邊 CH02 待命快照中 data_fd2_vga_palette_data_ptr 指向的 768 bytes，兩邊與 FDOTHER.DAT 第 0 筆都相同；data FDOTHER.DAT[0]；ghidra 0x53A65 data_fd2_vga_palette_data_ptr | 修改 | 新增；說明為什麼不列入指紋也能比對 |

## L10-15 4:022cf85ef4da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引 0、目標 32，用第 96 筆，4 個姿勢各停留 2 畫格 | data FIGANI.DAT[96]；run 用 python 讀 FIGANI.DAT 待機姿勢表的檔頭：第 0、96、120 筆是 4 個姿勢，第 24 筆是 1 個姿勢，每個姿勢停留 2 畫格，形態 32～67 沒有 1 個姿勢的 | 修改 | 原寫「形態 0 轉成 32 的姿勢表」，看不出是哪一個形態的表；第 96 筆是形態 32 的 |
| 讀 tick 後的 `JZ` 看的是 `ADD ESP,0xC` 的旗標，背景圖層每次都輪替，兩次計數相同 | ghidra 0x2A46A-0x2A48C fd2_play_class_promotion_cinematic；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個驅動呼叫，逐條數指令：tick 0 與 0x1234 都是 3394692 條，0x2A47B 都執行 9 次 | 保留 | 補上相加結果不會是 0，說明為什麼一定輪替 |
| src/ 與沒有初值的 `last_tick` 比較，編譯結果與原版走同一條路 | src src/anim/anispell.c:316,360-362 fd2_play_class_promotion_cinematic；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個驅動呼叫，逐條數指令：重建版也是 3394692 條 | 保留 |  |
| 索引 1、目標 40，用形態 8 的第 24 筆，1 個姿勢 | data FIGANI.DAT[24]；run 用 python 讀 FIGANI.DAT 待機姿勢表的檔頭：第 0、96、120 筆是 4 個姿勢，第 24 筆是 1 個姿勢，每個姿勢停留 2 畫格，形態 32～67 沒有 1 個姿勢的；ghidra 0x2A6A2-0x2A6B0 fd2_cycle_sprite_anim_with_bg_frames；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個驅動呼叫，逐條數指令：0x2A6AE 執行 20 次 | 修改 | 補上停留 2 畫格與走到的路徑 |
| 轉職前後的表是同一個緩衝區；形態 0 與 32 的檔頭相同；第三次的 24 畫格單一姿勢在遊戲不會出現 | ghidra 0x2A392, 0x2A3B0, 0x2A494, 0x2A546 fd2_play_class_promotion_cinematic；ghidra 0x317EB-0x317F3, 0x31800-0x31846 fd2_build_promotion_candidates_with_targets；data FIGANI.DAT[0]；data FIGANI.DAT[120]；run 用 python 讀 FIGANI.DAT 待機姿勢表的檔頭：第 0、96、120 筆是 4 個姿勢，第 24 筆是 1 個姿勢，每個姿勢停留 2 畫格，形態 32～67 沒有 1 個姿勢的 | 修改 | 新增；測試規格的規定要求寫明遊戲不會出現的輸入 |
| 姿勢循環的其他真實輸入由另一份規格涵蓋 | repo tests/timing/cycle_sprite_anim_with_bg_frames.md | 修改 | 新增連結 |

## L17-26 9:288c75db5c69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_wait_n_bios_ticks` 與 `delay` 是忙等 | ghidra 0x2A3DE, 0x2A4BD fd2_play_class_promotion_cinematic；ghidra 0x2A5F4 fd2_cycle_sprite_anim_with_bg_frames；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；ghidra 0x3DCFB-0x3DD02 | 修改 | 補上姿勢循環與讀 DOS 時間的位址 |
| `malloc` 兩次得到同一塊沒有影響 | ghidra 0x2A35A, 0x2A3B9 fd2_play_class_promotion_cinematic；ghidra 0x373C9-0x37411；ghidra 0x3DD10-0x3DD40 | 修改 | 原寫「長度固定，不看內容」；`memmove` 比較兩個位址、`memset` 看位址的對齊，所以補上兩邊位址相同 |
| `free` 不執行 | ghidra 0x2A575-0x2A5C0 fd2_play_class_promotion_cinematic | 保留 |  |
| 五次載入都得到姿勢表；背景圖層的指標只交給繪圖函式 | ghidra 0x2A314, 0x2A32E, 0x2A348, 0x2A38A, 0x2A3A8, 0x2A3F9, 0x2A4E7 fd2_play_class_promotion_cinematic；ghidra 0x2A643 fd2_cycle_sprite_anim_with_bg_frames | 保留 | 釋放它們的 `free` 也不執行 |
| 三個繪圖函式的計數由各自的規格負責，回傳值不被使用 | repo tests/timing/rle_blit_sprite.md；repo tests/timing/char_intro_slide_in.md；repo tests/timing/blit_rectangle.md；ghidra 0x2A405-0x2A40F, 0x2A420, 0x2A442-0x2A445 fd2_play_class_promotion_cinematic；ghidra 0x2A64F-0x2A692 fd2_cycle_sprite_anim_with_bg_frames | 修改 | 原寫「屬於別的單位」，改成指出三份規格 |
| 淡出與淡入沒有參數與回傳值；淡出有計數規格、淡入沒有 | src src/gfx/palette.c:526-534,550-558；ghidra 0x2A3D7, 0x2A552, 0x2A56D fd2_play_class_promotion_cinematic；repo tests/timing/cinematic_playback.md；run 搜尋 tests/timing 的 track 行：只有 fd2_play_palette_fade_to_black，沒有 fd2_play_palette_fade_in | 修改 | 原寫「屬於別的單位」，改成寫明計數由哪一份規格負責 |
| 其餘五個函式照常執行；`out` 不做事 | repo tools/timing/spec.md；repo tests/timing/play_class_promotion_cinematic.md | 保留 |  |

## L28-30 3:fa9ffe73c6c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取驅動呼叫的序號與其理由 | ghidra 0x2A37C-0x2A3A8 fd2_play_class_promotion_cinematic；ghidra 0x2A68C-0x2A6A8 fd2_cycle_sprite_anim_with_bg_frames；ghidra 0x11D87, 0x11E39；repo tools/timing/spec.md | 修改 | 原寫「決定路徑的只有姿勢表，由每個驅動呼叫之前的 `dat` 放入」；漏了調色盤，而且第二次呼叫之前沒有 `dat` |

## L32-52 21:453606e6a8ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、兩張姿勢表、兩次 `bda` 與三個驅動呼叫（L33～40） | data FIGANI.DAT[96]；data FIGANI.DAT[24]；repo tools/timing/spec.md；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個驅動呼叫，逐條數指令：兩邊都是 3394692、3394692、3394722 條 | 保留 |  |
| `marker`、`stub` 與 `track`（L41～51） | ghidra 0x2A314, 0x2A35A, 0x2A3D7, 0x2A3DE, 0x2A400, 0x2A41B, 0x2A43D, 0x2A4BD, 0x2A56D, 0x2A575 fd2_play_class_promotion_cinematic；repo tools/timing/spec.md | 保留 |  |
