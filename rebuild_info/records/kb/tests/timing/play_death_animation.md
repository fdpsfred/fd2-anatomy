# tests/timing/play_death_animation.md

判斷者：agent
commit：01780eb35

## L3-3 1:5b57487258d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/anim/anicombt.c`、原版 0x1DB65，是時序敏感的一般 C 函式 | src src/anim/anicombt.c:463-590 fd2_play_death_animation_and_mark_dead；ghidra 0x1DB65-0x1DB6A fd2_play_death_animation_and_mark_dead；repo rebuild_info/records/functions/fd2_play_death_animation_and_mark_dead.md | 保留 | |
| 先收集視窗範圍內剛倒下的單位，一個都沒有時只標記死亡、不演出 | ghidra 0x1DB7D-0x1DC61 fd2_play_death_animation_and_mark_dead | 修改 | 原文直接寫有 13 加 12 個畫格，沒有說明沒收集到單位時完全不演出；表中的呼叫 0、1、3、4 就是這種情形，所以補上 |
| 13 個原地轉向的畫格加 12 個死亡精靈的畫格，每格把視窗拷到畫面並等 1 個 tick | ghidra 0x1DC6B-0x1DD17, 0x1DDB6-0x1DE13, 0x1DE1C-0x1DE83 fd2_play_death_animation_and_mark_dead；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：25 次拷視窗、25 次等 tick | 保留 | |
| 每格的長度是工作取整到 tick 邊界 | ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 保留 | |
| 執行的指令取決於單位數、死亡旗標、HP、四個邊界與精靈的命令串流 | ghidra 0x1DB7D, 0x1DBA2, 0x1DBAC, 0x1DBB9, 0x1DBC9, 0x1DBD4, 0x1DBE5, 0x1DC5D, 0x1DCFB, 0x1DD05, 0x1DD48 fd2_play_death_animation_and_mark_dead；ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E916-0x4E92B | 保留 | |

## L5-5 1:237c042e6a74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 21 個單位，視窗原點 (10, 13) | run 讀原版 CH02 待命快照的單位陣列：21 個，視窗原點 (10, 13) | 保留 | |
| 收集範圍是 x 9～23、y 12～22 | ghidra 0x1DBB0-0x1DBE5 fd2_play_death_animation_and_mark_dead；ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles | 保留 | x 由原點減 1 到原點加 13，y 由原點減 1 到原點加 8 再加 1 |
| 把第 n 號以後的單位 HP 設成 0，再呼叫本函式 | ghidra 0x35BC5-0x35BEB fd2_kill_runtime_chars_from_index_to_end | 保留 | |
| 遊戲中由哪些事件呼叫 | ghidra 0x35354 fd2_chapter_event_handler_35__ch23_mech_captain_defeat；ghidra 0x3598A fd2_chapter_event_handler_40__ch27_mech_captain_defeat；ghidra 0x35BA9 fd2_chapter_event_handler_47__ch28_mech_captain_defeat；ghidra 0x360BB fd2_chapter_event_handler_53__ch30_final_boss_defeat；ghidra 0x254C0 fd2_chapter_29_end | 修改 | 原來只寫「遊戲中劇情事件的呼叫者」，補上位址與是哪幾章；第 30 章的事件跳到 0x35354 共用結尾 |
| 由後往前呼叫，每次倒下的是還沒標記死亡的單位 | run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：每次新標記死亡的依序是無、17～20、14～16、11～13、10、7～9、4～6、0～3 號 | 保留 | |

## L7-16 10:939f4ed133f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫 0：沒有 HP 為 0 的單位，不寫旗標 | ghidra 0x1DBAC-0x1DBAE, 0x1DC5D-0x1DC5F fd2_play_death_animation_and_mark_dead；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：21 個單位都由 HP 判斷跳過，標記的指令沒有執行 | 保留 | |
| 呼叫 1：17～20 號都在左邊界外，直接標記 | run 讀原版 CH02 待命快照的單位陣列：17～20 號在 (3, 9)、(2, 8)、(2, 10)、(1, 11)；ghidra 0x1DBB9, 0x1DC61 fd2_play_death_animation_and_mark_dead | 保留 | |
| 呼叫 2：14～16 號都在視窗內，17～20 號由死亡旗標跳過 | run 讀原版 CH02 待命快照的單位陣列：14～16 號在 (11, 19)、(10, 18)、(9, 19)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：4 個由死亡旗標跳過、14 個由 HP 跳過、收集 3 個 | 保留 | |
| 呼叫 3：11 號由下邊界跳過，12、13 號在左邊界外 | run 讀原版 CH02 待命快照的單位陣列：11～13 號在 (9, 17)、(7, 19)、(8, 18)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：左邊界跳過 2 個、下邊界跳過 1 個；ghidra 0x1DBE5 fd2_play_death_animation_and_mark_dead | 保留 | |
| 呼叫 4：10 號由上邊界跳過 | run 讀原版 CH02 待命快照的單位陣列：10 號在 (23, 6)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：上邊界跳過 1 個；ghidra 0x1DBD4 fd2_play_death_animation_and_mark_dead | 保留 | |
| 呼叫 5：7 號在左上角的邊界上，另兩個在左邊界外 | run 讀原版 CH02 待命快照的單位陣列：7～9 號在 (9, 12)、(7, 7)、(6, 10)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：收集 1 個、左邊界跳過 2 個 | 保留 | |
| 呼叫 6：4 號由右邊界跳過，5、6 號演出 | run 讀原版 CH02 待命快照的單位陣列：4～6 號在 (24, 15)、(16, 14)、(15, 13)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：右邊界跳過 1 個、收集 2 個；ghidra 0x1DBC9 fd2_play_death_animation_and_mark_dead | 保留 | |
| 呼叫 7：四個都演出，1、3 號的 x 是右邊界 23 | run 讀原版 CH02 待命快照的單位陣列：0～3 號在 (20, 14)、(23, 16)、(22, 13)、(23, 14)；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：收集 4 個，之後 21 個單位都已標記死亡 | 保留 | |

## L18-20 2:8c7df17d5d39

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 視窗原點在本函式中只當成比較與減法的輸入，另外傳給不執行的 `fd2_composite_battle_tile_map` | ghidra 0x1DBB0-0x1DBE3, 0x1DBEA, 0x1DC05, 0x1DCB2-0x1DCB8, 0x1DD65-0x1DD6B fd2_play_death_animation_and_mark_dead | 修改 | 原寫「只當成比較與減法的輸入」，漏了兩處原樣傳給合成地圖的函式 |
| 八次呼叫走過每條指令與每個條件跳躍的兩個方向 | run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：0x1DB65-0x1DEBD 沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 新增；讓讀者知道沒有未涵蓋的路徑 |

## L22-28 7:8bbf925a2ae2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_wait_n_bios_ticks` 是 `marker`，模擬器中 tick 不會動 | ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| `malloc` 配置 0x25680 byte，heap 不夠時以 INT 31h 要記憶體 | ghidra 0x1DD52-0x1DD57 fd2_play_death_animation_and_mark_dead；ghidra 0x3D51E-0x3D530, 0x3D574-0x3D57E；ghidra 0x3D465；run 以 Unicorn 執行同樣的呼叫但不換掉 `malloc`：呼叫 2、5、6、7 都停在 0x3D465 的 INT 31h（功能 0x501） | 修改 | 原來只說「快照的 heap 不夠時」；實跑證實這張快照確實不夠，改成肯定句並補上 INT 31h 的位址 |
| 測試緩衝區在工作區之後，`memmove` 在兩邊走同一條路徑 | ghidra 0x373D2-0x373DD memmove；repo tests/timing/play_death_animation.md | 修改 | 原寫位址不影響路徑；來源在目的之前時 `memmove` 多執行 3 條指令 |
| 回傳值沒有檢查，位址不影響路徑 | ghidra 0x1DD5C-0x1DD61 fd2_play_death_animation_and_mark_dead；ghidra 0x373D2-0x373DD memmove | 保留 | |
| `free` 釋放那個緩衝區 | ghidra 0x1DEA0-0x1DEA4 fd2_play_death_animation_and_mark_dead | 修改 | 補上不執行的理由：測試緩衝區不是 heap 區塊 |
| `fd2_play_sfx_with_handle` 進入 AIL，沒有回傳值 | ghidra 0x1DDAA-0x1DDB2 fd2_play_death_animation_and_mark_dead；src src/audio/audio.c:181-207 fd2_play_sfx_with_handle；ghidra 0x25AC7-0x25B38 fd2_play_sfx_with_handle | 保留 | |
| 五個繪圖函式的工作量隨 tick 與動畫相位改變，沒有回傳值，也不寫會影響本函式路徑的狀態 | ghidra 0x11EFF-0x12228 fd2_composite_battle_tile_map；ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame；ghidra 0x127F1-0x12975 fd2_paint_char_sprite_at_world_pos；ghidra 0x129EC-0x12AC1 fd2_redraw_terrain_tiles_under_chars；ghidra 0x12AD4-0x12C08 fd2_blit_animated_tile_at_pos | 修改 | 原寫「不改變本函式讀的狀態」不正確：它們會改寫工作區，而本函式會把工作區拷到畫面；工作區的內容不影響路徑。「自己的處理單位」也改成看得懂的說法 |
| 五個函式各有計數規格 | repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_all_chars_overlay.md；repo tests/timing/composite_battle_frame.md；repo tests/timing/paint_char_sprite_at_world_pos.md；repo tests/timing/redraw_terrain_tiles_under_chars.md | 修改 | 取代「各是自己的處理單位」 |

## L30-30 1:15aac136e2ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式照常執行並計入 | ghidra 0x1DC96, 0x1DDCD, 0x1DE00, 0x1DE3A, 0x1DE6D, 0x1DE94 fd2_play_death_animation_and_mark_dead；repo tests/timing/play_death_animation.md | 保留 | |
| 精靈表在遊戲啟動時載入，死亡動畫用 0x44～0x4F 的 12 張 | ghidra 0x25CE5-0x25CFA main；ghidra 0x1DDB6, 0x1DE16, 0x1DE1C-0x1DE23, 0x1DE80 fd2_play_death_animation_and_mark_dead；data FDOTHER.DAT[5] | 修改 | 補上是哪一筆資源、哪幾張，並說明精靈內容為什麼不必放進指紋 |

## L32-38 6:eae1b81e6ce8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `drv` 代替單位的狀態 | ghidra 0x1DB93, 0x1DB9B-0x1DBA8 fd2_play_death_animation_and_mark_dead；repo tools/emu/battlesnap.py；repo tools/timing/spec.md | 保留 | 單位陣列經指標讀取，不是全域本身 |
| 單位數是迴圈次數 | ghidra 0x1DB7D, 0x1DC3B, 0x1DCE1, 0x1DD2A fd2_play_death_animation_and_mark_dead | 保留 | |
| 視窗原點是邊界判斷的另一邊；寬與高沒有任何地方改寫 | ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；ghidra 0x1DBB0-0x1DBE5 fd2_play_death_animation_and_mark_dead | 修改 | 補上數值 13 與 8 及位址；交叉引用全部是讀取 |

## L40-66 27:0be52841262f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、視窗原點與八個驅動呼叫（L41～55）與正文的表相同 | repo tests/timing/play_death_animation.md；ghidra 0x53AA9 data_fd2_battle_view_window_origin_x；ghidra 0x53AAD data_fd2_battle_view_window_origin_y；run 以 Unicorn 對原版 CH02 待命快照逐次執行規格的八個驅動呼叫：結果與表相同 | 保留 | |
| `marker` 與八個 `stub`（L56～64） | ghidra 0x1DC6B, 0x1DCA0, 0x1DCD4, 0x1DD1B, 0x1DD57, 0x1DD81, 0x1DD95, 0x1DDAA, 0x1DE0A, 0x1DE77, 0x1DEA4, 0x1DEAE fd2_play_death_animation_and_mark_dead；repo tools/timing/spec.md | 保留 | |
| 指紋（L65）是 `drv`、單位數與視窗原點，各 4 bytes | ghidra 0x53BEB data_fd2_battle_runtime_char_count；ghidra 0x1DB7D, 0x1DBB0, 0x1DBCB fd2_play_death_animation_and_mark_dead；repo tools/timing/spec.md | 保留 | |
