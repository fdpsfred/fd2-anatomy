# tests/timing/tile_blit_24x24_with_remap_table.md

判斷者：agent
commit：3a6760625

## L3-3 1:edffdd5c3dc4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的四個參數、所在檔案與位址；把 24 × 24 的圖塊圖像經換色表畫進緩衝區 | ghidra 0x4DD52-0x4DDD6 fd2_tile_blit_24x24_with_remap_table；src src/gfx/blittile.c:1496-1556 fd2_tile_blit_24x24_with_remap_table | 保留 | |
| 唯一的呼叫者在 0x12C00，對範圍標記不是 0xFF 的格子（選移動目的地，以及選攻擊、法術與道具的目標時的可選範圍）畫「圖塊編號 + 1」的圖像 | ghidra 0x12B74-0x12B7E, 0x12BD6-0x12C00 fd2_blit_animated_tile_at_pos；ghidra 0x18F6A, 0x18F76, 0x18F86 fd2_player_inline_action_menu_dispatch；ghidra 0x1BD43, 0x1BD54, 0x1BD64 fd2_item_command_menu_dispatch；ghidra 0x1D1C9, 0x1D1DA, 0x1D1EC fd2_spell_selection_menu_main；ghidra 0x148C2, 0x148FD, 0x14939 fd2_compute_aoe_targets | 修改 | 原來的標題與這一句都寫「移動範圍內」；標記不只用於移動，選攻擊、法術與道具的目標時也由 0x14818 寫入，選完才清除 |
| 帶 `TILE_ATTR_ANIM_STEP_2` 時也會畫「圖塊編號 + 3」的圖像 | ghidra 0x12B5C-0x12B69, 0x12B7A fd2_blit_animated_tile_at_pos；src src/include/battle.h:75-79 | 修改 | 原來在這一句只寫 + 1；翻轉旗標是 1 時編號先加 2 |
| 列距 0x1C8；換色表是第 0～10 張之一，依圖塊動畫畫格選用 | ghidra 0x12BF9, 0x12B80-0x12B96 fd2_blit_animated_tile_at_pos；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup；src src/include/gfx.h:47 | 修改 | 原寫「目前動畫畫格的那一張」；畫格計數先經 20 項的查表換成 0～10，不是直接當編號 |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DD6F-0x4DDCA fd2_tile_blit_24x24_with_remap_table | 修改 | 原寫長度只用來計數 `REP STOSB`／`LOOP`；跳過命令沒有迴圈，只把 EDI 加上長度（0x4DDC4），補上 |
| 列數固定 24 | ghidra 0x4DD6B, 0x4DDCE fd2_tile_blit_24x24_with_remap_table | 保留 | |
| 目的位址、列距與換色表不影響路徑 | ghidra 0x4DD5B-0x4DD64, 0x4DD82, 0x4DD98, 0x4DDB2, 0x4DDCC fd2_tile_blit_24x24_with_remap_table | 保留 | |

## L5-5 1:5afe9ba4538d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不讀遊戲狀態，只用一張已載入換色表的 CH02 待命快照直接呼叫 | ghidra 0x4DD52-0x4DDD6 fd2_tile_blit_24x24_with_remap_table；src src/life/main.c:97-100 main | 保留 | 換色表在 `main` 開頭就載入 |
| `dat` 讀進的 bytes 與 `fd2_load_dat_resource` 載入的相同 | repo tools/timing/timing.py:411-421；src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource | 保留 | 兩者都取位移表第 N 項到第 N + 1 項之間 |
| 呼叫時傳圖像在表中的位移，即位移表第「圖像編號」項的值 | data FDSHAP.DAT[0]；ghidra 0x12B7A fd2_blit_animated_tile_at_pos；run 自寫腳本：9 個位移各等於正文所列圖像編號那一項的值 | 保留 | |
| 目的緩衝區是另一個測試緩衝區 | repo tests/timing/tile_blit_24x24_with_remap_table.md；repo tools/emu/emu.py:89-90 | 保留 | |

## L7-14 7:38abb03c849b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33 份圖塊表照屬性取到 243 張不同的圖像 | data FDSHAP.DAT[0]；data FDSHAP.DAT[1]；run 自寫腳本解碼 33 份圖塊表與屬性表：取到圖像 265 次，不同的圖像 243 張 | 修改 | 原寫「共 265 張」；265 把同一份圖塊表中被兩個圖塊取到的圖像重複計算 |
| 命令數：連續填色 5249、隔點填色 191、逐像素轉換 7959、跳過 7144 | run 自寫腳本解碼 243 張的合計 | 修改 | 原寫 5527、279、9060、8731，是重複計算圖像的合計 |
| 每列的命令都剛好扣到 24 欄；最長的圖像是 600 bytes | run 自寫腳本解碼 243 張：沒有減過頭的列，最大值 600 | 保留 | |
| 9 張涵蓋這些圖像走得到的每一條分支 | ghidra 0x4DD74, 0x4DD78, 0x4DD8A, 0x4DDA2, 0x4DDA8, 0x4DDBB, 0x4DDCA, 0x4DDD0 fd2_tile_blit_24x24_with_remap_table；run 自寫腳本統計每種命令在列中與列尾的次數：243 張出現的 7 種情形，9 張都有 | 修改 | 原寫「每一條路徑與每種圖像形狀」；只有逐像素轉換與跳過的圖像有 25 張，沒有選到，而且隔點填色結束一列的路徑沒有走到 |
| 第 N 章用第 N 份圖塊表 | src src/life/main.c:451-459；data FDFIELD.DAT[1]；run 自寫腳本：30 章的 `tile_set_id` 依序是 0～29 | 保留 | |
| 第 1 章 287 是最後一張圖像，377 bytes；279 的連續填色最多（90 個） | data FDSHAP.DAT[0]；run 自寫腳本：圖像 288 張，90 是唯一的最大值 | 保留 | |
| 第 2 章 77 是 600 bytes，每列一個 24 像素的逐像素轉換 | data FDSHAP.DAT[2]；run 自寫腳本解碼：24 列都是這樣，243 張中有 7 張是 600 bytes | 修改 | 補上共有 7 張同長 |
| 第 13 章 201 的逐像素轉換最多（72 個） | data FDSHAP.DAT[24]；run 自寫腳本解碼：77、0、72、0 個命令，72 是最大值，圖像 233 同數 | 修改 | 補上共有 2 張同數 |
| 第 27 章 225 的隔點填色最多（9 個）；33 是圖塊 32 的「編號 + 1」圖像，四種命令都有 | data FDSHAP.DAT[52]；data FDSHAP.DAT[53]；run 自寫腳本解碼：225 是 20、9、16、28 個命令，33 是 16、4、58、78 個命令，圖塊 32 的屬性是 0x88，243 張中有 8 張是 9 個隔點填色 | 修改 | 補上是哪個圖塊的圖像，以及共有 8 張同數 |
| 第 10 章 63 是圖塊 60 的「編號 + 3」圖像，也是圖塊 62 的「編號 + 1」圖像，四種命令都有，跳過最多（78 個） | data FDSHAP.DAT[18]；data FDSHAP.DAT[19]；run 自寫腳本解碼：7、4、55、78 個命令，圖塊 60、62 的屬性都是 0x88，243 張中有 10 張是 78 個跳過 | 修改 | 原來只寫「編號 + 3」，兩個圖塊都會取到它；並補上共有 10 張同數 |
| 第 29 章 161 每列一個 24 像素的連續填色；99 最短（47 bytes） | data FDSHAP.DAT[56]；run 自寫腳本解碼：161 是 24 個連續填色，47 是唯一的最小值 | 保留 | |

## L16-18 2:b4f5d8aca8f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 13 章 201、第 10 章 63、第 29 章 161 所屬的圖塊，該章地圖的初始內容沒有用到 | data FDFIELD.DAT[36]；data FDFIELD.DAT[27]；data FDFIELD.DAT[84]；run 自寫腳本讀 30 章地圖的圖塊編號，另外 6 張所屬的圖塊都有用到 | 修改 | 新增：原寫這些圖像都「會被傳進來」 |
| 9 個呼叫依序使用第 0～8 張換色表 | repo tests/timing/tile_blit_24x24_with_remap_table.md；data FDOTHER.DAT[3] | 修改 | 新增：位移欄 0x6～0x26 是位移表的第 0～8 項 |
| 沒有走到減過頭的列、長度大於 1 的隔點填色、以隔點填色結束的列 | ghidra 0x4DD8E-0x4DDA4 fd2_tile_blit_24x24_with_remap_table；run 自寫腳本解碼 243 張：191 個隔點填色的長度都是 1，沒有一個在列尾 | 修改 | 原來只寫第一種，補上另外兩種 |

## L20-24 4:b431af19e865

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `src` 指向的 0x258 bytes，涵蓋最長的圖像 | ghidra 0x4DD6F-0x4DDCA fd2_tile_blit_24x24_with_remap_table；run 自寫腳本：最長 600 bytes，9 個呼叫的雜湊內容都不同 | 保留 | |
| 資源之後的緩衝區是 0，第 1 章最後一張圖像之後的部分兩邊相同 | repo tools/emu/emu.py:90；data FDSHAP.DAT[0]；run 自寫腳本：9 個呼叫中只有圖像 287 的 0x258 bytes 超過資源結尾 | 保留 | |
| `dst`、`stride`、`remap_table` 沒有分支看它們 | ghidra 0x4DD5B, 0x4DD5E, 0x4DD61, 0x4DD64, 0x4DD82, 0x4DD98, 0x4DDB2 fd2_tile_blit_24x24_with_remap_table | 保留 | |

## L26-44 19:75253ab0127c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、6 份圖塊表、9 個呼叫的圖像與換色表、列距、指紋 | repo tools/timing/spec.md；data FDSHAP.DAT[56]；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，逐行與正文相同 | 保留 | |
