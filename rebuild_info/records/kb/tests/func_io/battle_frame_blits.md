# tests/func_io/battle_frame_blits.md

判斷者：agent
commit：02ccca234

## L3-3 1:c25d3c07fe29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在原版上呼叫一次 `fd2_composite_battle_frame(0)`；它依序畫地圖、游標、角色與地形資訊面板 | ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame；src src/gfx/rndscene.c:92-115 fd2_composite_battle_frame；repo tools/func_io/func_io.py:280-298 | 修改 | 補上原版位址 |
| 三個都是手寫組語函式 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；ghidra 0x4DCC6-0x4DD51 fd2_tile_blit_24x24_remap；ghidra 0x4E63D-0x4E7F7 fd2_rle_blit_sprite；repo tools/compiler_id/data/no_probe.tsv:47,51,78 | 保留 | 有 LODSB、REP STOSB、LOOP |
| 記錄每次呼叫的全部參數，處理後不同的呼叫各是一個案例 | repo tools/func_io/func_io.py:280-348；run 自寫腳本統計這份規格的呼叫紀錄與工作檔：98、20、10 次呼叫，去掉重複後是 65、16、5 個案例 | 修改 | 原寫「每個不同的呼叫」；目的地換成緩衝區之後才比較是否相同，同一個圖塊畫在好幾格只算一個，補上說明 |
| 範圍內的格子改用 `fd2_tile_blit_24x24_remap`，一格就涵蓋三個函式 | ghidra 0x121FA-0x12225 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1530-1534 fd2_composite_battle_tile_map；run 自寫腳本讀 CH02 顯示移動範圍的原版快照：視窗 13 × 8 格中有 20 格的範圍標記不是 0xFF，與 20 次呼叫相符 | 保留 | |

## L5-11 6:296763001e05

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式的原型都在 `src/include/gfx.h` | src src/include/gfx.h:692-693 fd2_rle_blit_sprite；src src/include/gfx.h:746 fd2_tile_blit_24x24_passthrough；src src/include/gfx.h:756 fd2_tile_blit_24x24_remap | 修改 | 原寫 `src/include/`；寫明是哪個檔 |
| 圖塊函式的三個參數是串流、目的地、列距 | ghidra 0x4DEE0-0x4DEE9, 0x4DF41 fd2_tile_blit_24x24_passthrough | 修改 | 「行寬」改成同資料夾其他規格用的「列距」：它是相鄰兩列的距離 |
| `fd2_tile_blit_24x24_remap` 多一個換色表，以一個 byte 為索引，所以是 0x100 bytes | ghidra 0x4DCCC-0x4DCDD, 0x4DCF6, 0x4DD0C, 0x4DD26, 0x4DD3C fd2_tile_blit_24x24_remap；data FDOTHER.DAT[3] | 保留 | |
| `fd2_rle_blit_sprite` 的六個參數 | ghidra 0x4E643-0x4E679 fd2_rle_blit_sprite | 保留 | |
| 各參數在案例中的處理 | repo tests/func_io/battle_frame_blits.md:22-24；repo tools/func_io/func_io.py:326-348 | 保留 | 與規格區塊的 `from` 三行逐項相同 |

## L13-13 1:4b84af01fdd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製的長度只是上限，讀到範圍以外的 byte 案例就失敗 | repo tools/func_io/func_io.py:695-704；run 自寫腳本解碼這一格的全部串流：最長的圖塊 600 bytes、精靈 679 bytes | 保留 | |
| 寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | ghidra 0x4DF05, 0x4DF17-0x4DF18, 0x4DF2C, 0x4DF39 fd2_tile_blit_24x24_passthrough；ghidra 0x4DCF6 fd2_tile_blit_24x24_remap；ghidra 0x4E6BC-0x4E6BD, 0x4E6E1, 0x4E794, 0x4E7CD fd2_rle_blit_sprite；run 自寫腳本解碼這一格的全部串流：沒有值為 0 的像素，用到的換色表沒有值為 0 的項 | 修改 | 新增：取代原本以「會讀目的地」解釋清零的理由；疊色最小寫入 0x12、剪影寫入 0x45 |

## L15-15 1:1ecb33b97e9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `palette_op` 的三條路徑與判斷順序 | ghidra 0x4E676-0x4E68A, 0x4E68C, 0x4E6FB, 0x4E772 fd2_rle_blit_sprite；src src/gfx/blitspr.c:560-637 fd2_rle_blit_sprite | 保留 | |
| 這一格中它畫地形資訊面板的底圖、正負號與數字，都是原樣複製 | ghidra 0x1AD72-0x1AD86 fd2_render_terrain_info_hud_panel；ghidra 0x1AEBC-0x1AEF8, 0x1AF14 fd2_render_signed_modifier_with_icon；ghidra 0x18869-0x18879；ghidra 0x168AC fd2_blit_indexed_sprite_rle；run 自寫腳本對照呼叫紀錄：10 次呼叫都在這個面板，圖像是精靈表的 130、131、31、36、40，`palette_op` 都是 0xFFFFFFFF | 修改 | 原寫「一格戰場畫面的精靈都是原樣複製」；角色精靈是由圖塊函式畫的，改成寫明這個函式畫的是什麼 |
| `0x45` 是剪影、填色 0x45 | ghidra 0x4E67E-0x4E68A, 0x4E716, 0x4E72D, 0x4E748 fd2_rle_blit_sprite | 保留 | |
| `0x312` 是半透明，寫入（像素值 + 3）的低 3 位元加 0x12 | ghidra 0x4E772, 0x4E790-0x4E794, 0x4E7AB-0x4E7AF, 0x4E7C9-0x4E7CD fd2_rle_blit_sprite | 修改 | 原寫「底色 0x12、旋轉 3」，看不出怎麼算，改成算式 |
| 每個精靈另以這兩個值各跑一次 | repo tools/func_io/func_io.py:344-348；repo tests/func_io/battle_frame_blits.md:25 | 保留 | |
| 寫入的兩個遊戲全域另外讀出比對；列數每列減 1，結束時是 0 | ghidra 0x4E648, 0x4E650, 0x4E6ED, 0x4E764, 0x4E7EA fd2_rle_blit_sprite；ghidra 0x627B4 data_fd2_graphics_blit_width；ghidra 0x627B6 data_fd2_graphics_blit_row_count；repo tools/func_io/func_io.py:516-535 | 修改 | 補上列數在呼叫結束時的值 |

## L17-21 4:0f2ef6d465a0

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍內的圖塊只有連續填色與逐像素轉換，沒有走到隔點填色與就地轉換 | ghidra 0x4DCEE-0x4DD45 fd2_tile_blit_24x24_remap；run 自寫腳本解碼範圍內 16 個不同的圖塊：逐像素轉換 743 個、連續填色 561 個，沒有另外兩種，這些圖塊都沒有動畫旗標 | 修改 | 原寫「remap 會讀目的地的 byte 來查表，所以目的地是清零的輸入」；函式有這條路徑，但這一格沒有走到，改列為沒有涵蓋的情形 |
| 就地轉換讀目的地的 byte 來查表 | ghidra 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap | 保留 | |
| 這兩種命令由 `tile_blit_24x24_remap.md` 涵蓋 | repo tests/func_io/tile_blit_24x24_remap.md；data FDSHAP.DAT[50]+0x455F | 修改 | 新增：圖塊 38 的案例四種命令都有 |
| `fd2_rle_blit_sprite` 的座標都是 (0, 0)，其他座標由 `rle_blit_sprite.md` 涵蓋 | ghidra 0x1AD81-0x1AD83 fd2_render_terrain_info_hud_panel；ghidra 0x1AEF3-0x1AEF5 fd2_render_signed_modifier_with_icon；src src/gfx/blitspr.c:286；repo tests/func_io/rle_blit_sprite.md | 修改 | 新增：原本沒有寫出沒走到的情形；另一份的案例用 (0, 0x32) 與 (0xA4, 0x9D) |
| 隔點填色長度都是 1；長度大於 1 的情形，圖塊函式見它自己的規格，精靈函式自己的規格也沒有涵蓋 | ghidra 0x4DF17-0x4DF19 fd2_tile_blit_24x24_passthrough；ghidra 0x4E6BC-0x4E6BE, 0x4E72F-0x4E731, 0x4E7B1-0x4E7B3 fd2_rle_blit_sprite；repo tests/func_io/tile_blit_24x24_passthrough.md；repo tests/func_io/rle_blit_sprite.md；run 自寫腳本解碼這一格的全部串流：圖塊函式有 2 個、精靈函式有 1 個隔點填色，長度都是 1 | 修改 | 原寫兩個函式自己的規格都沒有涵蓋；圖塊函式的規格已加上第 26 章的圖塊 38 |

## L23-23 1:c7bac9459a79

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式都沒有回傳值，EAX 不比 | src src/include/gfx.h:692 fd2_rle_blit_sprite；src src/include/gfx.h:746 fd2_tile_blit_24x24_passthrough；src src/include/gfx.h:756 fd2_tile_blit_24x24_remap；repo tools/func_io/func_io.py:624-641 | 保留 | |

## L25-37 13:0ce9ccb40910

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 顯示移動範圍的快照、一次驅動呼叫、三個函式的參數處理、`vary` 第 5 個參數（`palette_op`，從 0 起算）、回傳值不比、兩個 2 bytes 的全域 | repo tools/func_io/func_io.py:121-255；ghidra 0x4E648, 0x4E650, 0x4E676 fd2_rle_blit_sprite；src src/gfx/blitspr.c:31 data_fd2_graphics_blit_width；src src/gfx/blitspr.c:39 data_fd2_graphics_blit_row_count | 保留 | 逐行對照正文與工具語法；區塊沒有改動 |
