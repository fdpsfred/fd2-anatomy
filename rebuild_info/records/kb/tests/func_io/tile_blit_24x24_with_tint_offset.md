# tests/func_io/tile_blit_24x24_with_tint_offset.md

判斷者：agent
commit：fa61ecce4

## L3-8 5:8169d30580d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、五個參數與換色算式 | ghidra 0x4DC34-0x4DCC5 fd2_tile_blit_24x24_with_tint_offset；src src/gfx/blittile.c:781 fd2_tile_blit_24x24_with_tint_offset | 修改 | 補上原版位址，其餘不變 |
| 精靈取自 FDICON.B24，由 `fd2_load_map_sprites_to_cache` 讀入快取，呼叫者由快取取精靈 | ghidra 0x11033-0x111B0 fd2_load_map_sprites_to_cache；src src/life/main.c:482-486；ghidra 0x1CDC0-0x1CDD1 fd2_animate_spell_overlay_blink | 保留 | |
| 唯一的呼叫者傳的列距是 0x1C8 | ghidra 0x1CDEF-0x1CDF9 fd2_animate_spell_overlay_blink | 保留 | |
| 色帶起點依法術查表，表中的值只有 0x08、0x10、0x20、0xC8 | ghidra 0x1CD2C-0x1CD3A, 0x1CDE9 fd2_animate_spell_overlay_blink；ghidra 0x52006-0x52023 data_fd2_animation_spell_overlay_blink_color_base_table | 修改 | 補上表的位址與四個值 |
| 呼叫者會傳的旋轉量是 0～7，案例用其中六個 | ghidra 0x1CDD3-0x1CDE8 fd2_animate_spell_overlay_blink；repo tests/func_io/tile_blit_24x24_with_tint_offset.md | 修改 | 原文容易讀成 0～7 都有案例；實際是 7、6、5、4、1、0，沒有 2 與 3 |

## L10-17 7:084d8e2bf261

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈、色帶起點與旋轉量和計數規格相同；真實資料沒有走到的情形見該文件 | repo tests/timing/tile_blit_24x24_with_tint_offset.md；data FDICON.B24+0x0-0x98589；run 自寫腳本解 1680 張：隔點填色長度都是 1，每列的命令都剛好扣到 24 欄 | 改成連結 | 原本只寫路徑；改成連結，並說明案例名稱中的編號 |
| 六張精靈各走到哪些命令與長度 | ghidra 0x4DC58-0x4DCB9 fd2_tile_blit_24x24_with_tint_offset；data FDICON.B24+0x0-0x98589；run 自寫腳本由規格的位移反查編號並逐命令解碼：1 有一個長度 24 的跳過，48 有一個長度 24 的逐像素上色，61 有一個長度 24 的連續填色，72 有 8 個隔點填色且四種命令都有，468 是 24 個長度 24 的跳過 | 修改 | 原本用一句話依序列出，看不出哪一張對應哪一項；改成逐張列出 |
| 精靈 218 是呼叫者會畫的精靈（每個形態的第 0～2 張）中資料最長的 | ghidra 0x1CDC0, 0x1CEA1-0x1CEB4 fd2_animate_spell_overlay_blink；data FDICON.B24+0x6-0x1A49；run 自寫腳本：編號除以 12 餘 0～2 的精靈中 218 最長（504 bytes），沒有同長的 | 修改 | 「肖像」改成「形態」：快取以 `form_id` × 12 取精靈（0x1106A-0x11073） |

## L19-22 3:3f2cfbea7c0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳的是位移表的值，函式只讀精靈本身 | data FDICON.B24+0x6-0x1A49；ghidra 0x4DC58, 0x4DC6A, 0x4DC82, 0x4DC9E fd2_tile_blit_24x24_with_tint_offset；repo tools/func_io/func_io.py:346-353 | 保留 | |
| 緩衝區 1 清零，函式只寫不讀 | ghidra 0x4DC71, 0x4DC8A, 0x4DCA5, 0x4DCB3 fd2_tile_blit_24x24_with_tint_offset；repo tools/func_io/func_io.py:517-524 | 保留 | |
| 畫出的像素都不為 0，略過的保持 0，所以也比對到哪些像素沒有被寫 | ghidra 0x4DC6B-0x4DC6F, 0x4DC89, 0x4DCB3 fd2_tile_blit_24x24_with_tint_offset；repo tools/func_io/compare.md:13；run 自寫腳本：各案例畫出的最小值等於色帶起點，精靈 468 沒有畫出像素 | 修改 | 理由改寫得較直接，結論不變 |

## L24-24 1:640c22517e1c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，不寫遊戲全域 | ghidra 0x4DC34-0x4DCC5 fd2_tile_blit_24x24_with_tint_offset；src src/include/gfx.h:754-755 | 保留 | |
| 結束時 AH 是旋轉量，AL 是最後一個像素或結尾的跳過命令 byte | ghidra 0x4DC4C, 0x4DC58, 0x4DC6F, 0x4DCA3, 0x4DCAE-0x4DCC5 fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本：六張案例中只有精靈 61 以填色結尾，其餘以跳過命令結尾 | 修改 | 原寫「EAX 留著最後一個像素與旋轉量」；以跳過命令結尾時，AL 是 `LODSB` 讀到的命令 byte，不是像素 |

## L26-53 28:8d7008f3eae7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、不比回傳值、六個案例的精靈位移、目的、列距、色帶起點與旋轉量，參數順序與函式相同 | ghidra 0x4DC3A-0x4DC49 fd2_tile_blit_24x24_with_tint_offset；data FDICON.B24+0x0-0x98589；repo tools/func_io/func_io.py:121-255；run 以工具的 `parse_spec` 讀入成功，六個位移都是位移表中的值，編號與案例名稱相同 | 保留 | |
