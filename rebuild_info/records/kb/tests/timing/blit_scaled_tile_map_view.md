# tests/timing/blit_scaled_tile_map_view.md

判斷者：agent
commit：88dea076f

## L3-3 1:099586fd7a18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的參數、檔案與位址，是一般 C 函式 | src src/gfx/blittile.c:183-184 fd2_blit_scaled_tile_map_view；ghidra 0x1F558-0x1F6EA fd2_blit_scaled_tile_map_view | 保留 | 有 `__CHK` 開頭 |
| 戰場總覽的 13 格每格呼叫一次，畫格之間沒有等待 | ghidra 0x2014A-0x201C5, 0x20309-0x20386 fd2_open_tactical_overview_zoom | 保留 | 開場 7 格、結束 6 格 |
| 每格另外只有一次 64000 byte 的 `memmove`，動畫執行的指令大部分是本函式的 | ghidra 0x201AA-0x201BA, 0x2036B-0x2037B fd2_open_tactical_overview_zoom；ghidra 0x373C4-0x37415；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 10 個呼叫：開場 7 格每格 434502～1164818 條指令，`memmove` 是 16000 次 `MOVSD` 的重複 | 修改 | 原寫「動畫的長度主要由它的指令數決定」；寫 VGA 所花的時間沒有量過，改成能查證的說法 |

## L5-5 1:638753c93208

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十次都是呼叫者在這張快照的狀態下會傳的值 | run 以 `timing.py` 的 `Snap` 讀原版與重建版的第 2 章待命快照，依兩個呼叫者的 asm 算出 10 組參數，與規格的 10 組相同；ghidra 0x2006B-0x200DB, 0x2014A-0x201A2 fd2_open_tactical_overview_zoom；ghidra 0x2167B-0x216D0 fd2_cast_earthquake_spell_with_screen_shake | 保留 | |
| 地圖 27 × 21、視窗原點 (10, 13)、大小 13 × 8，兩個中心的座標，0xC00 是一格 | run 以 `timing.py` 的 `Snap` 讀原版與重建版的第 2 章待命快照：兩邊都是這些值，中心是 (50688, 52224) 與 (41472, 32256)；src src/include/gfx.h:499 | 保留 | |

## L7-8 2:59485b408693

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前七次的中心與步長公式，除法捨去小數 | ghidra 0x2014E-0x201A1 fd2_open_tactical_overview_zoom；src src/ui_menu/menufld.c:518-524 fd2_open_tactical_overview_zoom | 修改 | 公式不變；補上捨去小數，否則算不出規格的整數 |
| 0x280 是高度不超過 40 格的地圖用的值 | ghidra 0x2002A, 0x20055-0x20063 fd2_open_tactical_overview_zoom | 修改 | 新增；較高的地圖用 0x380 |
| 結束的 6 格用 frame = 6～1 的同一組值 | ghidra 0x20302-0x20386 fd2_open_tactical_overview_zoom | 保留 | |
| 後三次是慢速抖動三格的偏移與步長 | ghidra 0x2166C-0x216D0 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x52096-0x520B9 | 修改 | 數值不變；補上位址 |

## L10-10 1:13b84adff6de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個條件跳躍的兩個方向都走到 | run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 10 個呼叫：函式內 10 個條件跳躍的兩個方向都有執行 | 保留 | |
| 0x1F5C9 與 0x1F5D5 看的是 y 與 x 的餘數，正負都有 | ghidra 0x1F5C3-0x1F5DD fd2_blit_scaled_tile_map_view；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 10 個呼叫：0x1F5C9 跳 6 次、不跳 4 次，0x1F5D5 跳 4 次、不跳 6 次 | 修改 | 原寫「來源座標有正有負」；asm 比較的是除以 0xC00 的餘數，並分清楚哪一個是 y、哪一個是 x |
| 地圖四邊之外都有跳過的列與像素 | ghidra 0x1F6C3-0x1F6D4, 0x1F61A-0x1F624 fd2_blit_scaled_tile_map_view；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 10 個呼叫：0x1F6C8、0x1F6D4、0x1F61C、0x1F624 跳 148、291、42055、53920 次 | 保留 | |

## L12-12 1:c1af9fd39d87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表放在緩衝區 0 的 0x100 起、內容為 0；地圖左邊之外的項也會被讀取，第 0 列時在表的前面 | repo tools/timing/spec.md；ghidra 0x1F64D-0x1F664, 0x1F6D6-0x1F6E2 fd2_blit_scaled_tile_map_view；run 以 x86 模擬器（Unicorn）從原版第 2 章待命快照執行規格的 10 個呼叫：讀到的項最小是 -26（表前 104 byte），最大是 1332 | 保留 | |
| 表項只變成讀取像素的位址，像素值只被複製 | ghidra 0x1F664-0x1F666, 0x1F635-0x1F63E, 0x1F6E2-0x1F6E4 fd2_blit_scaled_tile_map_view | 保留 | |
| `memset` 照常執行並計入，沒有等待 tick 的呼叫 | ghidra 0x1F55D, 0x1F5FC fd2_blit_scaled_tile_map_view；ghidra 0x375C0；repo tools/timing/spec.md | 保留 | 函式只呼叫 `__CHK` 與 `memset` |
| `memset` 的指令數取決於位址除以 32 的餘數，兩邊都是 0x18 | ghidra 0x3DD16-0x3DD21, 0x3DD4B-0x3DD55；run 以 `timing.py` 的 `Snap` 讀原版與重建版的第 2 章待命快照：`data_fd2_graphics_work_area_ptr` 是 0x246018 與 0x23E018 | 修改 | 新增；這是指紋沒有涵蓋、但會影響計數的輸入 |

## L14-16 3:5b66a86ca4bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分支只看來源座標與地圖寬高，座標由前三個參數算出，列數與欄數固定；第 4 個參數只是讀取的位址 | ghidra 0x1F569-0x1F5DE, 0x1F612-0x1F624, 0x1F645, 0x1F67B, 0x1F69D-0x1F6D4, 0x1F660, 0x1F6DE fd2_blit_scaled_tile_map_view；ghidra 0x53AC1 data_fd2_battle_map_width_tiles；ghidra 0x53AC5 data_fd2_battle_map_height_tiles | 修改 | 結論不變；補上固定次數的兩個迴圈條件 |

## L18-31 14:85ba99c5a17a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L19：快照是第 2 章待命；L20-29：10 個呼叫與正文相同；L30：指紋項與正文的表相同 | run 以 `parse_spec` 解析規格：1 張快照、10 個 `call`、1 個 `track`，10 組參數與依 asm 算出的相同；repo tools/timing/spec.md | 保留 | |
