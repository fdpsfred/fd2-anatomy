# tests/timing/tile_blit_24x24_passthrough.md

判斷者：agent
commit：88dea076f

## L3-3 1:fc5c6ebd6509

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；把 24 × 24 的 RLE 精靈照原色畫進緩衝區 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；src src/gfx/blittile.c:549-552 fd2_tile_blit_24x24_passthrough | 保留 | |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DEF2-0x4DF3F fd2_tile_blit_24x24_passthrough | 修改 | 原寫長度只用來計數三種迴圈；跳過命令沒有迴圈，只把 EDI 加上長度（0x4DF39），補上 |
| 列數固定 24；目的緩衝區與列距只決定寫入的位址 | ghidra 0x4DEEE, 0x4DF43, 0x4DEE3, 0x4DEE6-0x4DEE9, 0x4DF41 fd2_tile_blit_24x24_passthrough | 保留 | |

## L5-5 1:88ee35bf1f7e

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一格重繪中畫圖塊與單位精靈的呼叫，由 `composite_battle_frame.md` 以 30 章的兩種計時快照計數 | repo tests/timing/composite_battle_frame.md；src src/gfx/rndscene.c:92-114 fd2_composite_battle_frame；ghidra 0x1220C fd2_composite_battle_tile_map；ghidra 0x1295A fd2_paint_char_sprite_at_world_pos | 保留 | 加上連結 |
| 函式不讀遊戲狀態，只用一張 CH02 待命快照直接呼叫，確保四種命令都走到 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 9 個驅動呼叫：四種命令的處理都走到 | 修改 | 選的不再只有精靈，補上圖塊 |
| 畫單位精靈的呼叫者從精靈快取取串流 | ghidra 0x1292C-0x1295A fd2_paint_char_sprite_at_world_pos；ghidra 0x1CCFA-0x1CD0D fd2_composite_chars_with_spell_effect_overlay；ghidra 0x1AE65-0x1AE86 fd2_render_terrain_info_hud_panel | 修改 | 原來只列後兩個，像是只有它們；其他呼叫者（0x1295A、0x1DB36、0x2D05A、0x31FE5）也從快取取，改成舉例並補上最主要的一個 |
| 精靈快取由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入，與 `dat` 讀進的單張 bytes 相同 | ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；repo tools/timing/timing.py:420-431 | 保留 | |
| 目的緩衝區是另一個測試緩衝區 | repo tests/timing/tile_blit_24x24_passthrough.md；repo tools/emu/emu.py:89-90 | 保留 | |
| 呼叫者傳的列距是 0x1C8、0x140、0x18 三種 | ghidra 0x31F63, 0x31FD2 fd2_render_recruitment_select_screen；ghidra 0x13A1E fd2_convert_battle_tiles_to_24px；ghidra 0x1294B fd2_paint_char_sprite_at_world_pos；ghidra 0x12787 fd2_blit_24x24_at_window_relative_pos；ghidra 0x2D01E fd2_render_town_screen；src src/include/gfx.h:47 | 修改 | 0x1C8 原寫「戰場工作區」，城鎮畫面也用同一塊工作區；招募畫面補上第二處 0x31FD2。由參數轉傳列距的呼叫者，逐一看過它們的呼叫端，傳的也只有這些值 |
| 戰場圖塊以 `dat` 讀進整個圖塊表，bytes 與遊戲載入的相同 | repo tools/timing/timing.py:420-431；src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource；data FDSHAP.DAT[50] | 修改 | 新增 |

## L7-15 8:83cf162946de

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 6 張涵蓋 FDICON.B24 走得到的每一條分支 | data FDICON.B24+0x0-0x98589；run 自寫腳本解碼 1680 張：每種命令在列中與列尾共出現 7 種情形，6 張都有 | 修改 | 原寫「涵蓋每一條路徑」；長度大於 1 的隔點填色與以隔點填色結束的列沒有走到 |
| 精靈 1、48、61、72、468 各走到的命令與長度 | data FDICON.B24+0x0-0x98589；run 自寫腳本逐命令解碼，都相符：48 的長度 24 字面複製與 61 的長度 24 連續填色各一個，72 的 8 個隔點填色長度都是 1，468 是 24 個長度 24 的跳過 | 修改 | 48 與 61 原來合寫一行，分開寫明各是哪一種 |
| 精靈 72 另以列距 0x140 與 0x18 各畫一次 | repo tests/timing/tile_blit_24x24_passthrough.md | 保留 | |
| 精靈 218 是 504 bytes，是每個單位面向下方的三張裡最長的 | data FDICON.B24+0x0-0x98589；ghidra 0x1291E-0x12935 fd2_paint_char_sprite_at_world_pos；src src/include/common.h:45；run 自寫腳本：每 12 張中的第 0～2 張最長是 504 bytes | 修改 | 原寫「肖像第 0～2 張中最長」；FDICON.B24 是戰場上的單位精靈，不是肖像 |
| 第 26 章的圖塊 38 在位移 0x455F、429 bytes，四種命令都有，一個隔點填色的長度是 2；這種圖塊共 5 個 | ghidra 0x4DF17-0x4DF19 fd2_tile_blit_24x24_passthrough；data FDSHAP.DAT[50]+0x455F；data FDSHAP.DAT[56]；data FDSHAP.DAT[58]；run 自寫腳本解碼 FDICON.B24 與 FDSHAP.DAT 的 33 份圖塊表；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 9 個驅動呼叫：0x4DF19 的 `LOOP` 兩個方向都走到 | 修改 | 新增；原來列為沒有走到的情形 |
| 圖塊 38 在第 26 章地圖的初始內容中有 7 格 | run 自寫腳本讀原版 CH26 待命快照的地圖，編號 38 的有 7 格 | 修改 | 新增 |

## L17-20 3:189aea92661d

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以隔點填色結束的列，單位精靈、戰場圖塊與游標圖都沒有 | ghidra 0x4DF1B-0x4DF1F fd2_tile_blit_24x24_passthrough；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 9 個驅動呼叫：沒有執行到的只有 0x4DF1F；run 自寫腳本解碼兩個檔的全部圖像，沒有一個隔點填色在列尾；ghidra 0x1279C fd2_blit_24x24_at_window_relative_pos；data FDOTHER.DAT[1]；run 自寫腳本解碼游標圖 20 張，沒有隔點填色 | 修改 | 補上游標圖，它也由這個函式畫 |
| 剩餘欄數繞回的列，單位精靈、戰場圖塊與游標圖都沒有 | ghidra 0x4DF07-0x4DF09, 0x4DF1B-0x4DF1D, 0x4DF2E-0x4DF30, 0x4DF3D-0x4DF3F fd2_tile_blit_24x24_passthrough；run 自寫腳本：兩個檔與游標圖（data FDOTHER.DAT[1]，20 張）每列的命令都剛好扣到 24 欄 | 修改 | 原來只寫 FDICON.B24，補上 FDSHAP.DAT 與游標圖 |

## L22-26 4:ba377cad0546

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `src` 指向的 0x200 bytes；FDICON.B24 最長的精靈是 509 bytes，圖塊 38 是 429 bytes | ghidra 0x4DEF2-0x4DF3F fd2_tile_blit_24x24_passthrough；data FDICON.B24+0x0-0x98589；data FDSHAP.DAT[50]+0x455F；repo tools/emu/emu.py:90；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 9 個驅動呼叫：7 個串流的指紋都不同 | 修改 | 補上圖塊 38 |
| `dst`、`stride` 只用來算位址，沒有分支看它們 | ghidra 0x4DEE3, 0x4DEE6-0x4DEE9, 0x4DF41 fd2_tile_blit_24x24_passthrough | 保留 | |

## L28-47 20:3bf5d709f99c

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、6 張精靈與一個圖塊表、9 個呼叫的來源與列距、指紋 | repo tools/timing/spec.md；data FDICON.B24+0x0-0x98589；data FDSHAP.DAT[50]；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 9 個驅動呼叫：全部返回 | 修改 | 加上圖塊 38 的呼叫 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 長度大於 1 的隔點填色沒有走到；`fd2_convert_battle_tiles_to_24px` 在第 26、29、30 章會走到 | ghidra 0x4DF17-0x4DF19 fd2_tile_blit_24x24_passthrough | 刪除 | 圖塊 38 已走到 |
