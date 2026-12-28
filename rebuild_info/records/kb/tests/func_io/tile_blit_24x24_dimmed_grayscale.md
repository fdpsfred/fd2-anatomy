# tests/func_io/tile_blit_24x24_dimmed_grayscale.md

判斷者：agent
commit：3a6760625

## L3-3 1:f86a9f061aab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、三個參數；把 24 × 24 的 RLE 精靈畫進緩衝區，畫出的像素是 `(來源像素 & 7) + 0x18` | ghidra 0x4DE56-0x4DED9 fd2_tile_blit_24x24_dimmed_grayscale；src src/gfx/blittile.c:1722-1776 fd2_tile_blit_24x24_dimmed_grayscale | 修改 | 補上原版位址，其餘不變 |
| 精靈快取由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入 | ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-290 fd2_load_map_sprites_to_cache | 保留 | |
| 呼叫者只有兩個，列距 0x1C8 在 0x12961、0x140 在 0x31FEF 傳入 | ghidra 0x12961-0x12970 fd2_paint_char_sprite_at_world_pos；ghidra 0x31FEF-0x31FFD fd2_render_recruitment_select_screen | 保留 | |

## L5-12 7:99dca0741d2b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈與列距和計數規格相同；案例名稱的數字是精靈編號 | repo tests/timing/tile_blit_24x24_dimmed_grayscale.md；data FDICON.B24+0x6-0x1A49 | 改成連結 | 原本只寫路徑，改成連結，並說明編號 |
| 六張精靈各走到哪些命令、長度與張數 | ghidra 0x4DE72-0x4DECD fd2_tile_blit_24x24_dimmed_grayscale；data FDICON.B24+0x0-0x98589；run 自寫腳本由規格的位移反查編號並逐命令解碼：1、48、61、72、468、729 都相符，1、48、61 分別有一個長度 24 的跳過、逐像素上色、連續填色，72 有 8 個隔點填色，468 是 24 個長度 24 的跳過，729 有 2 個隔點填色 | 修改 | 原本用一句話依序列出路徑，看不出哪一張對應哪一項；改成逐張列出 |
| 精靈 729 是 509 bytes，整個檔最長的長度，共有 5 張 | data FDICON.B24+0x0-0x98589；run 自寫腳本數 1680 張的長度：最長 509 bytes，是 507、513、666、723、729 | 修改 | 原寫「整個檔最長的一張」；同樣長的有 5 張 |

## L14-14 1:365ca22b130b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 長度大於 1 的隔點填色、以隔點填色結束的列與剩餘欄數繞回的列沒有案例，FDICON.B24 的 1680 張也都沒有 | ghidra 0x4DE91-0x4DEA7 fd2_tile_blit_24x24_dimmed_grayscale；data FDICON.B24+0x0-0x98589；run 自寫腳本：隔點填色出現在 450 張，長度都是 1，沒有一列以隔點填色結束，每列的命令都剛好扣到 24 欄 | 修改 | 新增；原文沒有說明這三種情形沒有走到 |

## L16-19 3:286eed73cfb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳的是位移表的值，函式只讀精靈本身 | data FDICON.B24+0x6-0x1A49；ghidra 0x4DE72, 0x4DE84, 0x4DE9A, 0x4DEB4 fd2_tile_blit_24x24_dimmed_grayscale；repo tools/func_io/func_io.py:346-360 | 保留 | |
| 緩衝區 1 清零，函式只寫不讀 | ghidra 0x4DE89, 0x4DEA0, 0x4DEB9, 0x4DEC7 fd2_tile_blit_24x24_dimmed_grayscale | 保留 | |
| 畫出的像素在 0x18～0x1F，略過的保持 0，比對內容時也比對到哪些像素沒有被寫 | ghidra 0x4DE6A-0x4DE6C, 0x4DE85-0x4DE87 fd2_tile_blit_24x24_dimmed_grayscale；repo tools/func_io/func_io.py:517-524；repo tools/func_io/compare.md:13 | 保留 | |

## L21-21 1:9af6e4beebe8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，不寫遊戲全域 | ghidra 0x4DE56-0x4DED9 fd2_tile_blit_24x24_dimmed_grayscale；src src/include/gfx.h:748-749 | 保留 | |
| 結束時 AH 是 7，AL 是最後畫出的顏色，或結尾的跳過命令 byte | ghidra 0x4DE6A, 0x4DE72, 0x4DE87, 0x4DEB7, 0x4DEC2-0x4DECD fd2_tile_blit_24x24_dimmed_grayscale；run 自寫腳本：1680 張中 1570 張以跳過命令結尾，六張案例中只有精靈 61 以填色結尾 | 修改 | 原寫「EAX 留著最後一個像素與遮罩 7」；跳過命令的 byte 也經 `LODSB` 讀進 AL，之後沒有再改，所以多數精靈結束時 AL 是命令 byte；函式也沒有設定 EAX 的高 16 位元 |

## L23-50 28:fa819556b1f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、不比回傳值、六個案例的精靈位移、目的與列距；參數順序是來源、目的、列距 | ghidra 0x4DE5C-0x4DE62 fd2_tile_blit_24x24_dimmed_grayscale；data FDICON.B24+0x0-0x98589；repo tools/func_io/func_io.py:121-255；run 以工具的 `parse_spec` 讀入成功，六個位移都是位移表中的值，編號與案例名稱相同 | 保留 | |
