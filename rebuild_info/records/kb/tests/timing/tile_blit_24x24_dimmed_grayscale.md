# tests/timing/tile_blit_24x24_dimmed_grayscale.md

判斷者：agent
commit：7bf284fb9

## L3-3 1:0884634300f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；把 24 × 24 的 RLE 精靈畫進緩衝區，像素換成從 0x18 起的 8 色色帶中的一色 | ghidra 0x4DE56-0x4DED9 fd2_tile_blit_24x24_dimmed_grayscale；src src/gfx/blittile.c:1722-1776 fd2_tile_blit_24x24_dimmed_grayscale | 保留 | |
| 呼叫者只有兩個，畫的都是精靈快取中的單位精靈 | ghidra 0x1292C-0x12970 fd2_paint_char_sprite_at_world_pos；ghidra 0x31FC3-0x31FFD fd2_render_recruitment_select_screen | 修改 | 「精靈」寫明是單位精靈 |
| 戰場上畫本回合已行動的單位，列距 0x1C8 | ghidra 0x12945-0x12970 fd2_paint_char_sprite_at_world_pos；src src/include/common.h:75；src src/include/gfx.h:47 | 保留 | |
| 選擇出戰隊員的畫面上畫沒有選取的隊員，列距 0x140 | ghidra 0x31FC3-0x31FD0, 0x31FEF-0x31FFD fd2_render_recruitment_select_screen；src src/gfx/rndmenu.c:1006-1020 fd2_render_recruitment_select_screen | 修改 | 原寫「沒有選取的肖像」；畫的是 `data_fd2_map_sprite_cache` 的單位精靈，不是肖像 |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DE72-0x4DECD fd2_tile_blit_24x24_dimmed_grayscale | 修改 | 原寫長度只用來計數 `REP STOSB`／`LOOP`；跳過命令沒有迴圈，只把 EDI 加上長度（0x4DEC7），補上 |
| 列數固定 24；目的緩衝區、列距、色帶的遮罩與起點不影響路徑 | ghidra 0x4DE5F-0x4DE65, 0x4DE6A, 0x4DE6C, 0x4DE6E, 0x4DECF, 0x4DED1 fd2_tile_blit_24x24_dimmed_grayscale | 保留 | |

## L5-5 1:424d2ff16cbc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不讀遊戲狀態，只用一張 CH02 待命快照直接呼叫 | ghidra 0x4DE56-0x4DED9 fd2_tile_blit_24x24_dimmed_grayscale；repo tests/timing/tile_blit_24x24_dimmed_grayscale.md | 保留 | |
| 精靈快取由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入，位移表在檔案位移 6，相鄰兩項是一張的起訖；與 `dat` 讀進的 bytes 相同 | ghidra 0x11033-0x1105E, 0x110B5-0x110FD, 0x1113E-0x11196 fd2_load_map_sprites_to_cache；repo tools/timing/timing.py:411-421；data FDICON.B24+0x6-0x1A49 | 保留 | |
| 目的緩衝區是另一個測試緩衝區 | repo tests/timing/tile_blit_24x24_dimmed_grayscale.md；repo tools/emu/emu.py:89-90 | 保留 | |
| 戰場的呼叫者以方向 × 3 + 動畫畫格取精靈槽的 12 張之一 | ghidra 0x128F5-0x12935 fd2_paint_char_sprite_at_world_pos | 修改 | 刪掉「所以每張都可能被畫到」：asm 只證明取的是單位所屬精靈槽的 12 張之一，不能推出檔中 1680 張都會用到 |
| 選擇畫面只取朝下的三張 | ghidra 0x31F03-0x31F0E, 0x31FBB-0x31FC9 fd2_render_recruitment_select_screen；src src/include/common.h:45 | 修改 | 新增；編號是精靈槽 × 12 + 畫格，沒有加方向 |
| 列距取兩個呼叫者傳的 0x1C8 與 0x140 | ghidra 0x12961 fd2_paint_char_sprite_at_world_pos；ghidra 0x31FEF fd2_render_recruitment_select_screen | 保留 | |

## L7-14 7:c61234c811a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1680 張每列都剛好扣到 24 欄，四種命令都有出現，隔點填色在 450 張中、長度都是 1，最長 509 bytes | data FDICON.B24+0x0-0x98589；run 自寫腳本逐張解碼 1680 張，數字都相符，每張用掉的 bytes 也等於位移表的長度 | 保留 | |
| 隔點填色都不在列尾 | data FDICON.B24+0x0-0x98589；run 自寫腳本：818 個隔點填色沒有一個使剩餘欄數變成 0 | 修改 | 新增 |
| 6 張涵蓋這些精靈走得到的每一條分支 | ghidra 0x4DE77, 0x4DE7B, 0x4DE8D, 0x4DEA5, 0x4DEAB, 0x4DEBE, 0x4DECD, 0x4DED3 fd2_tile_blit_24x24_dimmed_grayscale；run 自寫腳本統計每種命令在列中與列尾的次數：1680 張共出現 7 種情形，6 張都有 | 修改 | 原寫「涵蓋每一條路徑」；長度大於 1 的隔點填色與以隔點填色結束的列沒有走到 |
| 精靈 1、48、61、72、468 各走到的命令與長度 | data FDICON.B24+0x0-0x98589；run 自寫腳本逐命令解碼：1、48、61 分別有一個長度 24 的跳過、逐像素上色、連續填色，72 有 8 個隔點填色，468 是 24 個長度 24 的跳過 | 修改 | 原來的寫法像是整張只有長度 24 的命令，改成「含一個」 |
| 精靈 729 是 509 bytes，整個檔最長的長度，共有 5 張；四種命令都有，含 2 個隔點填色 | data FDICON.B24+0x0-0x98589；run 自寫腳本：最長的是 507、513、666、723、729 | 修改 | 原寫「整個檔最長的 509 bytes」，像是只有一張；補上張數與四種命令 |

## L16-16 1:a53796f666c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到減過頭的列、長度大於 1 的隔點填色、以隔點填色結束的列 | ghidra 0x4DE96-0x4DEA7 fd2_tile_blit_24x24_dimmed_grayscale；data FDICON.B24+0x0-0x98589；run 自寫腳本解碼 1680 張，三種情形都沒有 | 修改 | 原來只寫前兩種，補上第三種與位址 |

## L18-22 4:253a329d4cb8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `src` 指向的 0x200 bytes，涵蓋最長的 509 bytes | ghidra 0x4DE72-0x4DECD fd2_tile_blit_24x24_dimmed_grayscale；data FDICON.B24+0x0-0x98589；repo tools/emu/emu.py:90；run 自寫腳本：6 張補 0 到 0x200 bytes 後的內容都不同 | 保留 | |
| `dst`、`stride` 只用來算位址，沒有分支看它們 | ghidra 0x4DE5F-0x4DE65, 0x4DECF fd2_tile_blit_24x24_dimmed_grayscale | 保留 | |

## L24-39 16:79964cb1e2c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、6 張精靈、6 個呼叫的來源與列距、指紋 | repo tools/timing/spec.md；data FDICON.B24+0x0-0x98589；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，逐行與正文相同 | 保留 | |
