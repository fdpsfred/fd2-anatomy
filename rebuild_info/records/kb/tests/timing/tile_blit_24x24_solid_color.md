# tests/timing/tile_blit_24x24_solid_color.md

判斷者：agent
commit：a93069d22

## L3-3 1:21cf7f7f97cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案、四個參數；把 24×24 的 RLE 精靈畫成單色剪影，填色是列距參數的低 byte，來源像素讀過但不使用 | ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；src src/gfx/blittile.c:1213-1217 fd2_tile_blit_24x24_solid_color | 修改 | 只改語句：原寫「來源像素只被讀過」 |
| 呼叫者是閃爍（0x1C357）與剪影模式（0x1DB58），只有這兩處 | ghidra 0x1C357 fd2_animate_status_effect_overlay_flicker；ghidra 0x1DB43-0x1DB58 fd2_paint_char_sprite_at_world_with_mode | 保留 | |
| 精靈取自 `data_fd2_map_sprite_cache`，內容是 FDICON.B24 的精靈 | ghidra 0x1C342-0x1C348 fd2_animate_status_effect_overlay_flicker；ghidra 0x1DAED-0x1DAF6 fd2_paint_char_sprite_at_world_with_mode；ghidra 0x11033-0x111B0 fd2_load_map_sprites_to_cache | 保留 | |
| 路徑只取決於命令串流，列數固定 24；目的位址與列距只決定寫入的位址與值，第 4 個參數不讀 | ghidra 0x4DDDD-0x4DDF2, 0x4DDF4-0x4DE4F fd2_tile_blit_24x24_solid_color | 保留 | |

## L5-5 1:ee7b3d3b6a12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計時快照停在等指令或顯示移動範圍的時候，剪影不在這時出現，所以直接呼叫 | repo tools/emu/battlesnap.py:4-14；ghidra 0x20DE6, 0x210B3, 0x211D2, 0x21B54, 0x22756, 0x2289B, 0x229CC, 0x22B2C, 0x22C49, 0x22D54, 0x253FA；ghidra 0x14060 fd2_ai_pass_turn_with_heal；ghidra 0x1A393 fd2_run_full_turn_cycle；ghidra 0x1EA59 fd2_animate_attack_hit_sequence | 修改 | 原寫「兩種計時快照都不會進入剪影繪製」而沒有理由；補上剪影在哪些場合出現（閃爍的 11 個呼叫處是法術、道具與第 27 章結尾，剪影模式是休息回復 HP 與攻擊命中） |
| 函式不讀遊戲狀態，只用一張快照 | ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；repo tests/timing/_index.md | 保留 | |
| 整個檔讀進緩衝區 0，傳檔中位移；位移表在檔案位移 6，與載入函式讀的是同一張 | ghidra 0x11033-0x11063 fd2_load_map_sprites_to_cache；data FDICON.B24+0x6-0x1A49；repo tools/timing/spec.md | 保留 | |
| 精靈的 bytes 與遊戲讀進快取的相同 | ghidra 0x110B5-0x110D9, 0x1113E-0x11166 fd2_load_map_sprites_to_cache | 保留 | 載入函式只以 `fread` 讀進快取，不解碼 |
| 遊戲傳的列距是 0x1C8（閃爍、休息回復 HP）與 0x140（攻擊命中） | ghidra 0x1C350 fd2_animate_status_effect_overlay_flicker；ghidra 0x14050 fd2_ai_pass_turn_with_heal；ghidra 0x1A383 fd2_run_full_turn_cycle；ghidra 0x1EA4F fd2_animate_attack_hit_sequence | 修改 | 原寫「回合中的剪影」，看不出是什麼場合；它是休息的單位回復 HP 時的剪影 |
| 第 4 個參數用剪影模式轉傳的 0xFD；閃爍傳的是依法術查表的值 | ghidra 0x1DB4E fd2_paint_char_sprite_at_world_with_mode；ghidra 0x14045 fd2_ai_pass_turn_with_heal；ghidra 0x1A37B fd2_run_full_turn_cycle；ghidra 0x1EA47 fd2_animate_attack_hit_sequence；ghidra 0x1C34B-0x1C34F fd2_animate_status_effect_overlay_flicker；ghidra 0x51F15 data_fd2_animation_status_overlay_flicker_color_template | 修改 | 原寫「照呼叫者推入的 0xFD」；閃爍推入的是表中的值，表中沒有 0xFD |

## L7-20 11:217422ae5892

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1680 張精靈每列都剛好扣到 24，每張用掉的 bytes 剛好到下一張的起點，最長 509 bytes，四種命令都有 | data FDICON.B24+0x0-0x98589；run 自寫腳本依 asm 逐張解碼 1680 張：沒有減過頭的列，沒有一張的結尾與下一張的起點不同，最長是編號 507 的 509 bytes | 保留 | |
| 六張涵蓋真實資料走得到的每一條路徑，每一張都有連續填色、逐 byte 填色與跳過 | ghidra 0x4DDF4-0x4DE4F fd2_tile_blit_24x24_solid_color；run 自寫腳本統計每種命令「列未滿」與「列結束」兩種去向：1680 張出現的 7 種組合與 `LOOP` 跳回，六張都有 | 修改 | 原寫「涵蓋每一條路徑」；有兩條路徑連 1680 張都沒有走到，不能說每一條 |
| 各精靈另外涵蓋的命令與個數 | data FDICON.B24+0x1C0B-0x928B；run 自寫腳本由規格的位移反查編號是 1、3、7、61、72、73，解碼結果與清單相符 | 修改 | 只改語句，並說明編號從 0 起算；原寫「跳過長度到 24」等 |
| 長度超過 24 的命令沒有出現：連續填色、逐 byte 填色與跳過最長都是 24 | run 自寫腳本：1680 張中這三種命令最長都是 24 | 修改 | 原寫「四種命令最長都是 24，隔 byte 填色都是 1」，前後矛盾；最長 24 的是其餘三種 |
| 長度大於 1 的隔 byte 填色沒有出現，0x4DE1F 的 `LOOP` 不會跳回 | ghidra 0x4DE11-0x4DE1F fd2_tile_blit_24x24_solid_color；run 自寫腳本：1680 張共 818 個隔 byte 填色，長度都是 1 | 修改 | 原來只在括號中寫「都是 1」，沒有說是沒走到的路徑 |
| 沒有以隔 byte 填色結束的列，0x4DE25 的 `JMP` 不會執行 | ghidra 0x4DE21-0x4DE25 fd2_tile_blit_24x24_solid_color；run 自寫腳本：818 個隔 byte 填色之後，同一列都還有命令 | 修改 | 新增；原來沒有列出這條沒走到的路徑 |
| 減過頭而繞回的列沒有出現 | ghidra 0x4DE0B, 0x4DE21, 0x4DE38, 0x4DE47 fd2_tile_blit_24x24_solid_color；run 同上的解碼 | 保留 | |

## L22-26 4:0190a56e102c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取 `src` 的 0x200 bytes：讀串流的四個位址與依命令分支、計數的範圍 | ghidra 0x4DDF4, 0x4DE06, 0x4DE1A, 0x4DE32, 0x4DDF7-0x4DE49 fd2_tile_blit_24x24_solid_color | 保留 | |
| 0x200 涵蓋最長的精靈，也不讀過緩衝區的結尾 | data FDICON.B24+0x0-0x98589；run 自寫腳本：最長 509 bytes，六個位移加 0x200 都在檔案之內 | 保留 | |
| 目的位址、列距與第 4 個參數沒有分支看它們 | ghidra 0x4DDE0-0x4DDEE, 0x4DE4B fd2_tile_blit_24x24_solid_color | 保留 | |

## L28-38 11:81c143d592e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、載入 FDICON.B24、六個呼叫（前四個列距 0x1C8、後兩個 0x140）與指紋項，與正文相同 | ghidra 0x4DDDD-0x4DDEB fd2_tile_blit_24x24_solid_color；data FDICON.B24+0x6-0x1A49；repo tools/timing/spec.md；run `tools/timing/timing.py` 的 `parse_spec` 讀入成功，六個位移都是位移表中的值 | 保留 | |
