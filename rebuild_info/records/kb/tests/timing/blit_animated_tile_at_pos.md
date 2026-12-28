# tests/timing/blit_animated_tile_at_pos.md

判斷者：agent
commit：a5515c60d

## L3-3 1:6a9543be502c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/gfx/blittile.c`，三個參數是目的緩衝區與圖塊座標，是編譯器產生的一般 C 函式 | src src/gfx/blittile.c:92-148 fd2_blit_animated_tile_at_pos；ghidra 0x12AC6-0x12C0C fd2_blit_animated_tile_at_pos | 保留 | |
| 時序敏感：戰場每個畫格都經 `fd2_composite_all_chars_overlay` 執行它 | ghidra 0x11CF5 fd2_composite_battle_frame；ghidra 0x127D9 fd2_composite_all_chars_overlay；ghidra 0x12A82, 0x12A99 fd2_redraw_terrain_tiles_under_chars | 修改 | 原寫呼叫者「在每個畫格畫完全部角色之後」執行；它另有 0x1377B、0x1DC6B、0x32B86 三個不是一般畫格的呼叫者，改成寫明畫格走的是哪一條 |
| 唯一的呼叫者是 `fd2_redraw_terrain_tiles_under_chars` | ghidra 0x12A14, 0x12A27, 0x12A82, 0x12A99 fd2_redraw_terrain_tiles_under_chars | 保留 | |
| 只處理沒有死亡、不是飛行單位的角色 | ghidra 0x12A3D-0x12A54 fd2_redraw_terrain_tiles_under_chars；ghidra 0x1F183-0x1F1CB fd2_check_char_is_flying；ghidra 0x3453E-0x34564 fd2_check_char_is_dead | 修改 | 原寫「對每個角色」；飛行與死亡的角色在 0x12A47、0x12A54 跳過 |
| 所在格與上方一格各一次；行走中（+4 byte 不是 0）再加行走方向的格，上、下一格，左、右兩格 | ghidra 0x12A73-0x12AC1, 0x12A01-0x12A2C fd2_redraw_terrain_tiles_under_chars；src src/gfx/rndscene.c:379-417 fd2_redraw_terrain_tiles_under_chars | 修改 | 原來沒有寫行走方向的格只在行走中才畫，也沒有寫格數 |

## L5-9 4:37a3fbc0905d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張快照先呼叫一次 `fd2_redraw_terrain_tiles_under_chars()`，座標取自角色的位置，目的緩衝區是戰場畫面工作區 | ghidra 0x12A68-0x12A99 fd2_redraw_terrain_tiles_under_chars；repo tests/timing/blit_animated_tile_at_pos.md | 修改 | 原寫「就是快照中每個角色的位置」；死亡與飛行的角色不呼叫，也有上方一格 |
| 前四次直接呼叫依序走左、右、上、下的提早返回 | ghidra 0x12AD4-0x12B19 fd2_blit_animated_tile_at_pos | 修改 | 只改語句：原來五次寫在一句，讀起來像五次都提早返回 |
| 第五次的 y 是原點 y − 1，只有原點 y 為 0 才在 0x12B24 返回 | ghidra 0x12AF9-0x12B03, 0x12B1F-0x12B24 fd2_blit_animated_tile_at_pos | 保留 | |
| 60 張快照的原點 y 都大於 0，所以第五次通過五個檢查 | run 以自寫腳本讀原版的 60 張計時快照：原點 y 最小是 3，第五次呼叫 60 次都沒有提早返回 | 保留 | |
| 對視窗 13 × 8 格各呼叫一次 | ghidra 0x51A87-0x51A8E；run 解析規格區塊：104 行依序是 y 0～7、x 0～12，沒有缺漏或重複 | 保留 | |
| 角色腳下的格只有少數帶 `TILE_ATTR_OVER_CHARS` | run 自寫腳本：角色的呼叫中讀到圖塊的有 1266 次，帶這個旗標的 6 次 | 保留 | |
| 視窗各格走到 STEP_2、原色與換色繪製，位址範圍如正文 | ghidra 0x12B5C-0x12B6E, 0x12BD6-0x12C05 fd2_blit_animated_tile_at_pos；run 自寫腳本：視窗格中原色 131 次（其中 STEP_2 18 次）、換色 17 次（其中 STEP_2 2 次） | 保留 | |
| 換色只在顯示移動範圍時出現 | repo tools/emu/battlesnap.py:105-122；run 自寫腳本：30 張待命快照帶標記的格數都是 0，30 張顯示範圍的都大於 0 | 保留 | |

## L11-11 1:7760612cfe2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個繪圖函式設為 `stub`，只數本函式的指令 | ghidra 0x12BE9, 0x12C00 fd2_blit_animated_tile_at_pos；repo tools/timing/spec.md | 保留 | |
| 它們各有自己的規格 | repo tests/timing/tile_blit_24x24_passthrough.md；repo tests/timing/tile_blit_24x24_with_remap_table.md | 保留 | |

## L13-19 6:837a6da6a713

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `buf` 只加進目的位址，沒有分支看它 | ghidra 0x12BBB-0x12BC5, 0x12BD4 fd2_blit_animated_tile_at_pos | 保留 | |
| 工作區在堆積上，兩邊位址不同 | src src/life/main.c:119 main；run 自寫腳本比較原版與一份組語版建置的 60 對快照：工作區指標 60 對都不同 | 保留 | |
| `tile_x`、`tile_y` 決定五個比較與讀哪一格 | ghidra 0x12ADA-0x12B24, 0x12B2A-0x12B47 fd2_blit_animated_tile_at_pos | 保留 | |
| 視窗原點是邊界比較的另一邊，四個讀取位址 | ghidra 0x12AD4, 0x12AE4, 0x12AF9, 0x12B09 fd2_blit_animated_tile_at_pos | 保留 | |

## L21-25 4:c363c8e42fe8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖塊編號、+3 byte 與屬性的兩個位元決定三個分支 | ghidra 0x12B47-0x12B6E, 0x12BD6-0x12BE0 fd2_blit_animated_tile_at_pos | 保留 | |
| 同一張快照兩邊的地圖、屬性與帶標記的格數相同 | repo tools/emu/battlesnap.py:105-122；run 自寫腳本比較原版與一份組語版建置的 60 對快照：地圖各格、用到的圖塊屬性與標記格數沒有一對不同 | 保留 | |
| 地圖寬度也用來換算格子，兩邊相同 | ghidra 0x12B2E fd2_blit_animated_tile_at_pos；run 同上的比較：地圖寬度沒有一對不同 | 修改 | 新增；這也是決定讀哪一格的輸入，原來沒有列 |
| 圖塊動畫翻轉旗標與動畫格計數只算進圖塊編號與換色表位址，沒有分支看它們 | ghidra 0x12B61-0x12B69, 0x12B7A, 0x12B80-0x12B98 fd2_blit_animated_tile_at_pos | 保留 | 屬性在加上旗標之前已讀進 BL（0x12B58） |
| 兩者隨 BIOS tick 推進，兩邊快照常常不同 | src src/gfx/rndscene.c:1408-1411,1475-1491 fd2_composite_battle_tile_map；run 同上的比較：旗標 60 對中 29 對不同，計數 58 對不同 | 保留 | |
| 視窗的寬與高固定是 13 與 8，沒有程式寫入 | ghidra 0x51A87-0x51A8E；src src/table/btltab.c:45 data_fd2_battle_view_window_width_tiles | 修改 | 原寫「唯讀常數」；它們放在可寫的資料區，src/ 也沒有宣告成 const，只是 Ghidra 中所有引用都是讀取 |

## L27-27 1:d7131df82c1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式沒有等待 BIOS tick 的呼叫 | ghidra 0x12AC6-0x12C0C fd2_blit_animated_tile_at_pos | 保留 | 只呼叫 `__CHK` 與兩個設為 `stub` 的繪圖函式 |

## L29-145 117:efe70acf8896

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L30-31：30 章的待命與顯示移動範圍，共 60 張 | run `tools/timing/timing.py` 的 `parse_spec` 讀出 60 張起始快照 | 保留 | |
| L32-37：一次角色重畫與五次視窗外的呼叫，座標與正文相同 | repo tools/timing/spec.md；ghidra 0x12AD4-0x12B24 fd2_blit_animated_tile_at_pos | 保留 | `+0xfffffffe`、`+0xffffffff` 是減 2、減 1 |
| L38-141：視窗 104 格 | run 解析規格區塊：與正文的 13 × 8 格逐行相同 | 保留 | |
| L142-144：兩個替身與指紋 | run `parse_spec` 讀出的替身、追蹤函式與指紋項與正文相同 | 保留 | |

## L147-150 3:a604668c2eca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tile_y < 0` 的返回沒有計數到，由靜態 review 負責 | ghidra 0x12B1F-0x12B24 fd2_blit_animated_tile_at_pos；repo rebuild_info/records/review/fd2_blit_animated_tile_at_pos.md；run 自寫腳本：11560 次呼叫沒有一次走到 | 修改 | 只搬位置：原來夾在驅動的說明中 |
| 帶 STEP_2 而沒有 OVER_CHARS 的圖塊沒有計數到 | ghidra 0x12B5C-0x12B6E fd2_blit_animated_tile_at_pos；repo rebuild_info/records/review/fd2_blit_animated_tile_at_pos.md；run 自寫腳本：7410 次沒有 OVER_CHARS 的返回都不帶 STEP_2 | 修改 | 新增；原來沒有寫這種組合沒被涵蓋（它會是 57 條指令） |

## L152-161 9:5133b357de38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張 109 次直接呼叫；角色的呼叫每個 2 次，沒有角色在行走 | run 自寫腳本：60 張共 2510 個符合條件的角色，行走中的 0 個 | 修改 | 原寫「每個角色 2～4 次」；快照中沒有行走的角色，所以都是 2 次 |
| 11560 次呼叫；不同的指紋逐張計算再相加是 10430 種 | run 自寫腳本依 asm 重算原版的 60 張快照：109 × 60 + 2 × 2510 = 11560 次，每張各自不同的指紋相加是 10430 種，60 張放在一起是 5106 種；repo tools/timing/timing.py | 修改 | 原寫「60 張合計 10430 種指紋」，會讀成 60 張放在一起有這麼多種；工具是逐張比對後相加 |
| 各路徑的指令數 22、26、30、35、54、89、90、92、93 | ghidra 0x12AC6-0x12C0C fd2_blit_animated_tile_at_pos；ghidra 0x36CD7-0x36D06 | 保留 | 逐條數過；`__CHK` 連同 `PUSH` 與 `CALL` 是 13 條，替身不計指令 |
