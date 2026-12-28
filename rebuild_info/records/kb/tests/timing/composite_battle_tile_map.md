# tests/timing/composite_battle_tile_map.md

判斷者：agent
commit：3793f758c

## L3-3 1:4e4b16df1adb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的六個參數、所在檔案與位址，是時序敏感的一般 C 函式 | ghidra 0x11EEE-0x12261 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1392-1540 fd2_composite_battle_tile_map；ghidra 0x11CE8, 0x12FB8, 0x130E1, 0x13234, 0x132DE, 0x13422 | 保留 | 每個戰場畫格與走步畫格都呼叫它，本體是逐格畫圖塊的迴圈 |
| `fd2_composite_battle_frame` 先畫這一層（背景與圖塊），游標、角色、地形面板在後 | ghidra 0x11CB7-0x11D0A fd2_composite_battle_frame；ghidra 0x11FDE-0x1209D fd2_composite_battle_tile_map | 修改 | 原寫「每次重繪戰場的第一步，畫章節背景」；在它之前還有推進動畫相位與調色盤，而且只有 10 章有背景 |

## L5-5 1:2b137b10d99e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章兩種快照各直接呼叫七次，前五次的引數照 `fd2_composite_battle_frame` | ghidra 0x11CC8-0x11CE8 fd2_composite_battle_frame；repo tests/timing/composite_battle_tile_map.md；run 以 `parse_spec` 解析：60 張快照、7 個 `call` | 修改 | 補上「前五次」；後兩次的列數、欄數不同 |
| 走步捲動時多一列 9、多一欄 14 | ghidra 0x12FD1 fd2_walk_step_down；ghidra 0x132CA fd2_walk_step_up；ghidra 0x130CF fd2_walk_step_left；ghidra 0x1343D fd2_walk_step_right | 修改 | 補上往下與往右的位址 |
| 待命快照的 `range_mark` 全是 0xFF、走 passthrough；移動範圍快照的範圍內走 remap | ghidra 0x121FA-0x12225 fd2_composite_battle_tile_map；run 自寫腳本讀 60 張原版快照：30 張待命的視窗內沒有不是 0xFF 的格，30 張移動範圍都有 | 修改 | 補上待命快照走的函式；位址範圍加上判斷的比較 |

## L7-17 10:416ca70e3acd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑取決於 tick 與隨它推進的全域，所以用 `bda`、`set` 寫成同一組值 | ghidra 0x11F04-0x11F0D, 0x11F59-0x11F62, 0x120A4-0x120AD, 0x12114-0x12130 fd2_composite_battle_tile_map；repo tools/timing/spec.md | 修改 | 原寫「每次呼叫前」都寫入；第 2、6、7 次之前沒有寫入，沿用前一次的狀態 |
| 第 1 次：翻轉、更新背景而索引 15 歸 0、差值 0x64 推進而計數 19 歸 0 | ghidra 0x11F0F, 0x11F8B-0x11F9A, 0x1211D-0x12141 fd2_composite_battle_tile_map | 保留 | |
| 第 2 次：tick 與三個 latch 都相同，三者都不變 | ghidra 0x11F0D, 0x11F62, 0x120AD, 0x12130 fd2_composite_battle_tile_map | 保留 | |
| 第 3 次：差值 2，不大於 2 也不倒退，圖塊動畫不推進；其他兩者改變 | ghidra 0x1211D-0x12130 fd2_composite_battle_tile_map | 保留 | |
| 第 4 次：差值 0x67 − 0x64 = 3，推進而不歸 0；同時翻轉、更新背景 | ghidra 0x1211D-0x1213F fd2_composite_battle_tile_map | 修改 | 補上翻轉與更新背景 |
| 第 5 次：tick 倒退，差值是負的，由第二個比較推進；同時翻轉、更新背景 | ghidra 0x1210F-0x12132 fd2_composite_battle_tile_map | 修改 | 原寫「16 位元回繞」；tick 以有號 word 讀取，會倒退的是 0x7FFF 變 0x8000，0xFFFF 變 0 是 −1 變 0，差值仍是 1。並補上翻轉與更新背景 |
| 第 6、7 次：tick 不變，三者都不變；9 列、14 欄 | ghidra 0x11F0D, 0x11F62, 0x120AD, 0x12130, 0x1218F, 0x1222F fd2_composite_battle_tile_map | 修改 | 原寫「不推進」，改成三者都不變 |

## L19-19 1:1e64770efc86

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 隨 tick 更新背景的只有 CH10、CH25、CH26、CH29、CH30 與 CH24，索引只由前五章使用 | ghidra 0x11F23-0x11F9A, 0x12096-0x120C1 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1411-1431,1458-1467 fd2_composite_battle_tile_map | 修改 | 新增：原表沒有說明只有這六章才走得到 |

## L21-21 1:599f805ea654

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 環境動畫相位的範圍是 0～3，設成 3 讓 AMBIENT 圖塊加 1 | ghidra 0x129AC-0x129BB fd2_tick_map_anim_phases；ghidra 0x121CB-0x121DD fd2_composite_battle_tile_map | 保留 | |
| 視窗內三種動畫圖塊各在哪幾章 | ghidra 0x1224C-0x12261, 0x121CB-0x121E6 fd2_composite_battle_tile_map；run 自寫腳本查 60 張原版快照 13 × 8 視窗每格的屬性：STEP_2 在 CH10（7 格）、CH28（3 格），AMBIENT 在 CH20（10 格），STEP_1 在 CH28（1 格）、CH29（4 格） | 修改 | 新增：說明三個分支都有真實資料走到 |
| 兩個走步捲動量維持快照的值，只用來算來源位址 | ghidra 0x1204E-0x12073 fd2_composite_battle_tile_map | 修改 | 原寫「只進除法與加法」；垂直的那個還乘以背景列距 |

## L23-23 1:e887de86b393

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 固定動畫格不為 −1 的分支到不了：初值 −1，沒有寫入 | ghidra 0x51A93 data_fd2_graphics_forced_tile_anim_frame；ghidra 0x12106, 0x1215A fd2_composite_battle_tile_map；run 在 Ghidra 搜尋位元組 `93 1a 05 00`，只有 0x12108 與 0x1215B 兩處，都是這兩道讀取指令的運算元 | 保留 | |

## L25-25 1:89131ae29ee8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七章的視窗在地圖最下面，第 9 列讀到緩衝區之後，兩邊內容相同 | ghidra 0x12199-0x121B3 fd2_composite_battle_tile_map；run 自寫腳本讀原版與重建版的待命快照：這七章的原點列加 8 等於地圖高度，第 9 列的 52 bytes 兩邊逐 byte 相同，14 欄那次 60 張都沒有超出 | 修改 | 原寫「都在載入的緩衝區內或緊接其後」；補上是哪幾章、哪一次 |
| 走步不會讀到地圖之外：往下已到底時只畫 8 列，往上從原點上一列畫起 | ghidra 0x12EF9-0x12F0A, 0x12F94-0x12FD3 fd2_walk_step_down；ghidra 0x132A6-0x132DE fd2_walk_step_up；data FDFIELD.DAT[0]；run 自寫腳本讀 FDFIELD.DAT 30 章的地圖：高度最小 20，原點在第 0 列時畫 9 列不會超出 | 修改 | 新增：這種輸入與走步時的差別 |

## L27-27 1:4805a082e9a2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_scroll_map_bg_down_by_rows` 設為 `stub`：本函式只在 CH24 呼叫，它只搬移背景像素，不影響路徑 | ghidra 0x12096-0x120B6 fd2_composite_battle_tile_map；ghidra 0x24D41-0x24DEC fd2_scroll_map_bg_down_by_rows；ghidra 0x1083D, 0x24C82, 0x24CF3；repo tests/timing/scroll_static_bg_down.md | 修改 | 原寫「只有 CH24 呼叫」，容易誤解成沒有別的呼叫者（載入背景與 CH24 結尾也呼叫）；「它是另一個處理單位」改成連到它自己的規格 |
| 其餘被呼叫的函式照常執行，計入總數 | ghidra 0x11F76, 0x120FE, 0x1220C, 0x12220 fd2_composite_battle_tile_map；repo tools/timing/output.md | 保留 | |

## L29-39 10:9c62490a88ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dst_buf` 只加進目的位址 | ghidra 0x11FBD-0x11FCD, 0x1207A-0x12084, 0x120DF-0x120EF, 0x121C1-0x121C5 fd2_composite_battle_tile_map | 保留 | |
| 欄數、列數是迴圈上限，視窗原點決定讀哪些格 | ghidra 0x1218F, 0x1222F, 0x12199-0x121B3 fd2_composite_battle_tile_map | 修改 | 原來與列距合成一列，改成各寫各的理由 |
| `dst_stride` 只用來算目的位址 | ghidra 0x11FB9, 0x12076, 0x120DB, 0x121B9-0x121C5, 0x12206, 0x1221A fd2_composite_battle_tile_map；ghidra 0x4DEE6-0x4DEE9, 0x4DF41 fd2_tile_blit_24x24_passthrough；ghidra 0x4DCD2-0x4DCD8, 0x4DD47 fd2_tile_blit_24x24_remap；ghidra 0x11EC2, 0x11EDC fd2_blit_rectangle | 修改 | 原來的理由是迴圈上限與讀哪些格，列距與這兩件事無關 |
| `drv` 指認 tick 狀態，每張快照相同 | repo tools/timing/spec.md；repo tests/timing/composite_battle_tile_map.md | 保留 | |
| 章節編號決定背景分支與地圖 | ghidra 0x11F23-0x1209D fd2_composite_battle_tile_map；src src/rsrc/rsrc.c:354-369 | 保留 | |
| 游標覆蓋模式不影響路徑，兩種快照都是 1，計數逐張快照分開比對 | ghidra 0x51A83 data_fd2_battle_cursor_overlay_mode；ghidra 0x11EEE-0x12261 fd2_composite_battle_tile_map；repo tools/timing/timing.py:995-1019,1066-1080；run 自寫腳本讀原版與重建版各 60 張快照，這個全域都是 1 | 修改 | 原寫它用來分開同一章的待命與顯示移動範圍兩張快照；實際兩張的值相同，分不開，也不需要分開 |

## L41-41 1:d7131df82c1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式中沒有等待 tick 的呼叫 | ghidra 0x11EF3, 0x11F76, 0x120B1, 0x120FE, 0x1220C, 0x12220 fd2_composite_battle_tile_map | 保留 | 這是全部的呼叫，讀 tick 都只讀一次就往下走 |

## L43-67 25:abf4d8a110d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：60 張快照、7 個 `set`、4 個 `bda`、7 個 `call`、1 個 `stub`、1 個 `track`，值與正文相同 | repo tests/timing/composite_battle_tile_map.md；repo tools/timing/spec.md；ghidra 0x53A00, 0x539F8, 0x539F4, 0x53A40, 0x539FC, 0x53C1F, 0x53C0B, 0x53A49, 0x53AA9, 0x53AAD；run 以 `parse_spec` 解析成功：60 張快照、18 個步驟，`track` 的 9 個指紋項與指紋表相同 | 保留 | |
