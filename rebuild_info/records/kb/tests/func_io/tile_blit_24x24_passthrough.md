# tests/func_io/tile_blit_24x24_passthrough.md

判斷者：agent
commit：add01bc91

## L3-3 1:2beaa10d3239

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、三個參數；把 24 × 24 的 RLE 精靈照原色畫進緩衝區 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；src src/gfx/blittile.c:549-552 fd2_tile_blit_24x24_passthrough | 修改 | 補上原版位址 |
| 精靈快取由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入 | ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-290 fd2_load_map_sprites_to_cache | 保留 | |
| 呼叫者會傳列距 0x1C8、0x140、0x18 | ghidra 0x31F63, 0x31FD2 fd2_render_recruitment_select_screen；ghidra 0x13A1E fd2_convert_battle_tiles_to_24px；src src/gfx/blittile.c:58-61 fd2_blit_24x24_at_window_relative_pos；src src/include/gfx.h:47 | 保留 | |
| 戰場圖塊與目的緩衝區的原有內容取自 CH26 待命快照 | ghidra 0x53A49 data_fd2_graphics_work_area_ptr；repo tests/func_io/tile_blit_24x24_passthrough.md；run 自寫腳本比對原版的 CH26 待命快照：章節編號是 25，圖塊表與 FDSHAP.DAT 第 50 項逐 byte 相同 | 修改 | 原用 CH02；第 2 章的圖塊表沒有長度 2 的隔點填色 |

## L5-14 8:86b1bfa37350

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈與列距和計數規格相同 | repo tests/timing/tile_blit_24x24_passthrough.md | 改成連結 | 精靈與列距的選法以計數規格為準，原本只寫路徑，改成連結 |
| 六張精靈各走到哪些命令、長度與張數 | data FDICON.B24+0x0-0x98589；run 自寫腳本由規格的位移反查編號並逐命令解碼：1、48、61、72、468、218 都相符，精靈 72 的隔點填色 8 個、長度都是 1，精靈 218 長 504 bytes | 修改 | 改成逐張列出，並寫明精靈編號 |
| 精靈 218 是每個單位面向下方的三張裡最長的 | data FDICON.B24+0x0-0x98589；src src/include/common.h:45；src src/include/gfx.h:98；run 自寫腳本數 1680 張的長度：每 12 張中的第 0～2 張最長是 504 bytes | 修改 | 原寫「肖像第 0～2 張」；FDICON.B24 是戰場上的單位精靈，不是肖像 |
| 圖塊 38 四種命令都有，一個隔點填色長度 2；戰場圖塊只有 5 個有，FDICON.B24 沒有；第 26 章地圖有 7 格 | ghidra 0x4DF17-0x4DF19 fd2_tile_blit_24x24_passthrough；ghidra 0x1220C fd2_composite_battle_tile_map；data FDSHAP.DAT[50]+0x455F；data FDSHAP.DAT[56]；data FDSHAP.DAT[58]；data FDICON.B24+0x0-0x98589；run 自寫腳本解碼 FDSHAP.DAT 的 33 個圖塊表，並數 CH26 待命快照的地圖：圖塊 38 有 7 格，屬性沒有動畫旗標；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：0x4DF19 跳回 0x4DF17 1 次 | 修改 | 新增案例：原本沒有案例走到這個跳回 |

## L16-16 1:e0ee3a4343be

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以隔點填色結束的列沒有走到，兩個檔都沒有 | ghidra 0x4DF1B-0x4DF1F fd2_tile_blit_24x24_passthrough；data FDICON.B24+0x0-0x98589；data FDSHAP.DAT+0x0-0x3649A1；run 自寫腳本解碼 FDICON.B24 的 1680 張與 FDSHAP.DAT 的 8256 個圖塊：沒有一列以隔點填色結束；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：沒走到的指令只有 0x4DF1F | 修改 | 原寫長度大於 1 的隔點填色沒有走到，已由圖塊 38 的案例涵蓋；改寫成仍沒有走到的情形 |
| 剩餘欄數繞回的列，兩個檔都沒有 | ghidra 0x4DF07-0x4DF09, 0x4DF1B-0x4DF1D, 0x4DF2E-0x4DF30, 0x4DF3D-0x4DF3F fd2_tile_blit_24x24_passthrough；data FDICON.B24+0x0-0x98589；data FDSHAP.DAT+0x0-0x3649A1；run 自寫腳本：每列的命令都剛好扣到 24 欄 | 修改 | 新增 |

## L18-21 3:442205a8f6dc

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳的是位移表的值，函式只讀精靈本身 | data FDICON.B24+0x6-0x1A45；ghidra 0x4DEF2, 0x4DF04, 0x4DF16, 0x4DF2C fd2_tile_blit_24x24_passthrough；repo tools/func_io/func_io.py:340-356 | 保留 | |
| 緩衝區 1 是戰場視窗左上角起 24 列、0x2AC0 bytes，涵蓋三種列距 | src src/include/gfx.h:47-49；ghidra 0x53A49 data_fd2_graphics_work_area_ptr；run 自寫腳本：三種列距寫到的最後位置是 0x290F、0x1CD7、0x23F | 保留 | |
| 函式只寫不讀；複製畫面而不清零，誤寫的 0 才看得出來 | ghidra 0x4DF05, 0x4DF18, 0x4DF2C, 0x4DF39 fd2_tile_blit_24x24_passthrough | 修改 | 原寫「精靈像素也可能是 0」；FDICON.B24 全部 1680 張都沒有值為 0 的像素 |
| 列距 0x1C8 的案例略過的像素底都不是 0；另兩種列距各有 28 與 17 個是 0 | data FDICON.B24+0x0-0x98589；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行九個案例，逐像素看沒有寫入的位置原有的值 | 修改 | 原寫底是「非零的真實畫面」；CH26 待命快照中複製的 0x2AC0 bytes 有 3456 個是 0，都在 312 欄寬的戰場視窗之外 |
| 圖塊 38 的案例複製 0x1AD bytes，正好是它的長度；沒有值為 0 的像素 | data FDSHAP.DAT[50]+0x455F；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：沒有讀到沒提供的 byte，寫入的像素都不是 0，自寫腳本解碼這個圖塊用掉 429 bytes | 修改 | 新增案例的緩衝區 |

## L23-23 1:4c4589e1176f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，AL 留著最後一次 `LODSB` 讀到的 byte，不寫遊戲全域 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough | 修改 | 原寫「EAX 留著最後讀到的 byte」；`LODSB` 只寫 AL，字面複製的 `MOVSB` 讀的 byte 不經過 AL |

## L25-64 40:0a6463085f83

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH26 待命快照、不比回傳值、八個案例的精靈位移、目的與列距，以及圖塊 38 的案例；參數順序是來源、目的、列距 | ghidra 0x4DEE0-0x4DEE6 fd2_tile_blit_24x24_passthrough；data FDICON.B24+0x0-0x98589；data FDSHAP.DAT[50]+0x455F；repo tools/func_io/func_io.py:121-255；run 以工具的解析函式讀入：八個位移都是位移表中的值，編號與案例名稱相同，圖塊 38 的位移在圖塊表的 +0x9E；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：九個案例都執行完，沒有讀到沒提供的 byte | 修改 | 快照由 CH02 換成 CH26，多了圖塊 38 的案例 |
