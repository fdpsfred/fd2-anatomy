# tests/func_io/tile_blit_24x24_solid_color.md

判斷者：agent
commit：3a6760625

## L3-3 1:56182bdfe728

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、四個參數；把 24 × 24 的 RLE 精靈畫成單色剪影，填色是列距參數的低 byte | ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；src src/gfx/blittile.c:1076-1136 fd2_tile_blit_24x24_solid_color | 修改 | 補上原版位址，其餘不變 |
| 精靈取自 FDICON.B24，由遊戲讀進 `data_fd2_map_sprite_cache` 後傳給這個函式 | ghidra 0x11033-0x111B0 fd2_load_map_sprites_to_cache；ghidra 0x1DAED-0x1DAF6 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x1C342-0x1C348 fd2_animate_status_effect_overlay_flicker | 保留 | |

## L5-12 7:33a124541021

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 精靈與列距和計數規格相同；案例名稱的數字是精靈編號 | repo tests/timing/tile_blit_24x24_solid_color.md；data FDICON.B24+0x6-0x1A49 | 改成連結 | 原本只寫路徑，改成連結，並說明編號 |
| 六張精靈各走到哪些命令、長度與次數 | ghidra 0x4DDF4-0x4DE49 fd2_tile_blit_24x24_solid_color；data FDICON.B24+0x0-0x98589；run 自寫腳本由規格的位移反查編號並逐命令解碼：1、3、7、61、72、73 都相符，每張都有連續填色、逐 byte 填色與跳過，1、73 各有一個長度 24 的跳過，7 有兩個長度 24 的逐 byte 填色，61 有一個長度 24 的連續填色，隔 byte 填色在 3 有 1 個、72 與 73 各 8 個 | 修改 | 原本用一句話依序列出路徑，看不出哪一張對應哪一項；改成逐張列出 |

## L14-14 1:7277a0b9f770

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 長度大於 1 的隔 byte 填色、以隔 byte 填色結束的列與剩餘欄數繞回的列沒有案例，FDICON.B24 的 1680 張也都沒有 | ghidra 0x4DE11-0x4DE25 fd2_tile_blit_24x24_solid_color；data FDICON.B24+0x0-0x98589；run 自寫腳本：818 個隔 byte 填色長度都是 1，之後同一列都還有命令，每列的命令都剛好扣到 24 欄 | 修改 | 新增；原文沒有說明這三種情形沒有走到 |

## L16-16 1:076038ca6e81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲傳的列距只有 0x1C8（填色 0xC8）與 0x140（填色 0x40），後者只在 0x1EA4F 傳入 | ghidra 0x4DDEB-0x4DDEE fd2_tile_blit_24x24_solid_color；ghidra 0x1C350 fd2_animate_status_effect_overlay_flicker；ghidra 0x14050 fd2_ai_pass_turn_with_heal；ghidra 0x1A383 fd2_run_full_turn_cycle；ghidra 0x1EA4F fd2_animate_attack_hit_sequence | 修改 | 補上 0x140 由誰傳入 |
| 第 4 個參數函式不讀；0xFD 是剪影模式轉傳的值，閃爍函式傳的是依法術查表的值 | ghidra 0x4DDDD-0x4DDEB fd2_tile_blit_24x24_solid_color；ghidra 0x1DB4E fd2_paint_char_sprite_at_world_with_mode；ghidra 0x14045 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B fd2_run_full_turn_cycle；ghidra 0x1EA47 fd2_animate_attack_hit_sequence；ghidra 0x1C34B-0x1C34F fd2_animate_status_effect_overlay_flicker；ghidra 0x51F15 data_fd2_animation_status_overlay_flicker_color_template | 修改 | 原寫「照呼叫者推入的 0xFD」；兩個呼叫者中只有剪影模式是 0xFD，閃爍函式傳的是表中的值（多數是 0xC0，沒有一個是 0xFD） |

## L18-21 3:b3c628bfa85a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳的是檔案位移 6 的位移表的值，函式只讀精靈本身 | data FDICON.B24+0x6-0x1A49；ghidra 0x4DDF4, 0x4DE06, 0x4DE1A, 0x4DE32 fd2_tile_blit_24x24_solid_color；repo tools/func_io/func_io.py:346-360 | 保留 | |
| 緩衝區 1 清零，函式只寫不讀 | ghidra 0x4DE09, 0x4DE1E, 0x4DE35, 0x4DE43 fd2_tile_blit_24x24_solid_color | 保留 | |
| 填色不為 0，略過的像素保持 0，比對內容時也比對到哪些像素沒有被寫 | ghidra 0x4DDEE, 0x4DE1D, 0x4DE43 fd2_tile_blit_24x24_solid_color；repo tools/func_io/func_io.py:517-524；repo tools/func_io/compare.md:13 | 修改 | 補上填色不為 0 這個前提；結論不變 |

## L23-23 1:9177b97f812d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，不寫遊戲全域 | ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；src src/include/gfx.h:752-753 | 保留 | |
| 結束時 AH 是填色值，AL 是填色值或結尾的跳過命令 byte | ghidra 0x4DDEE, 0x4DDF4, 0x4DE07, 0x4DE1B, 0x4DE33, 0x4DE3E-0x4DE49 fd2_tile_blit_24x24_solid_color；run 自寫腳本：1680 張中 1570 張以跳過命令結尾，六張案例中只有精靈 61 以填色結尾 | 修改 | 原寫「EAX 留著填色值與最後一個命令 byte」；以填色命令結尾時 AL 已被填色值蓋掉，不是命令 byte |

## L25-52 28:b772d6b11532

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、不比回傳值、六個案例的精靈位移、目的、列距與第 4 個參數；參數順序是來源、目的、列距、不讀的參數 | ghidra 0x4DDDD-0x4DDEB fd2_tile_blit_24x24_solid_color；data FDICON.B24+0x0-0x98589；repo tools/func_io/func_io.py:121-255；run 以工具的 `parse_spec` 讀入成功，六個位移都是位移表中的值，編號與案例名稱相同 | 保留 | |
