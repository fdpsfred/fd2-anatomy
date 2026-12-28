# tests/timing/tile_blit_24x24_with_tint_offset.md

判斷者：agent
commit：5be366136

## L3-3 1:c403d7662bf6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的五個參數、所在檔案與位址；把 24 × 24 的 RLE 精靈換成 8 色色帶中的顏色畫進緩衝區 | ghidra 0x4DC34-0x4DCC5 fd2_tile_blit_24x24_with_tint_offset；src src/gfx/blittile.c:781-788 fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 唯一的呼叫者在攻擊法術與同類道具的演出中，對戰場視窗範圍內的每個目標畫它在精靈快取中的精靈，列距 0x1C8 | ghidra 0x1CDF9, 0x1CE31-0x1CE62, 0x1CDC8-0x1CDD1, 0x1CDEF fd2_animate_spell_overlay_blink；ghidra 0x20F5F-0x20F9B fd2_apply_use_effect_dispatch；ghidra 0x21263 fd2_execute_offensive_targeted_spell | 修改 | 原寫「在法術命中時對每個目標」；視窗範圍外的目標會跳過，演出在計算傷害之前、不看有沒有命中，道具也會播放 |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DC58-0x4DCB9 fd2_tile_blit_24x24_with_tint_offset | 修改 | 原寫長度只用來計數 `REP STOSB`／`LOOP`；跳過命令沒有迴圈，只把 EDI 加上長度（0x4DCB3），補上 |
| 列數固定 24 | ghidra 0x4DC54, 0x4DCBD fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 目的緩衝區與列距只決定寫入的位址 | ghidra 0x4DC3D, 0x4DC40-0x4DC50, 0x4DCBB fd2_tile_blit_24x24_with_tint_offset | 保留 | |
| 色帶起點與旋轉量只決定寫入的值 | ghidra 0x4DC46-0x4DC4E, 0x4DC6B-0x4DC6F, 0x4DC83-0x4DC87, 0x4DC9F-0x4DCA3 fd2_tile_blit_24x24_with_tint_offset | 保留 | |

## L5-5 1:ed37b89f718a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種計時快照（待命、顯示移動範圍）不會進入法術演出；函式不讀遊戲狀態，只用一張 CH02 待命快照直接呼叫 | repo tools/timing/spec.md；ghidra 0x4DC34-0x4DCC5 fd2_tile_blit_24x24_with_tint_offset；ghidra 0x1CD17 fd2_animate_spell_overlay_blink | 保留 | 呼叫鏈的上層只有使用道具與施放法術 |
| 精靈快取由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入；位移表在檔案位移 6，起訖是相鄰兩項 | ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；data FDICON.B24+0x6-0x1A49；run 自寫腳本：1680 張都從位移表的值解到下一項的值為止 | 保留 | |
| `dat` 讀進的單張精靈與快取中那一張的 bytes 相同；目的緩衝區是另一個測試緩衝區 | repo tools/timing/timing.py:411-421；ghidra 0x110B5-0x110D9, 0x1113E-0x11166 fd2_load_map_sprites_to_cache；repo tools/emu/emu.py:89-90 | 保留 | |

## L7-7 1:2fe5143d1ba8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個形態有連續 12 張精靈，呼叫者只畫第 0～2 張 | ghidra 0x1106A-0x11073 fd2_load_map_sprites_to_cache；ghidra 0x1CEA1-0x1CEB4, 0x1CDC0 fd2_animate_spell_overlay_blink；ghidra 0x129AC-0x129BB fd2_tick_map_anim_phases | 修改 | 原寫「每個肖像的第 0～2 張」；FDICON.B24 是地圖上的單位精靈，依 `form_id` 編號，不是肖像。加 2 的指令在 0x1CEB1，原來只寫到比較的範圍 |
| 選的精靈都屬於這三張 | run 自寫腳本：1、48、61、72、468、218 除以 12 的餘數是 1、0、1、0、0、2 | 保留 | |
| 色帶起點取表中出現的四個值 | ghidra 0x52006-0x52023 data_fd2_animation_spell_overlay_blink_color_base_table；ghidra 0x1CD2C-0x1CD3A, 0x1CDE9 fd2_animate_spell_overlay_blink | 修改 | 補上表的位址與四個值 |
| 遊戲實際傳入的法術編號只有 0、1、2、3、8，用到 0x20 與 0xC8 | ghidra 0x2121A, 0x2121E fd2_spell_handler_id_0_via_targeted_blink；ghidra 0x2135D fd2_spell_handler_id_1_via_targeted_blink；ghidra 0x21376 fd2_spell_handler_id_2_via_targeted_blink；ghidra 0x2138F fd2_spell_handler_id_3_via_targeted_blink；ghidra 0x214A6 fd2_spell_handler_id_8_via_targeted_blink；ghidra 0x20F5F-0x20F9B fd2_apply_use_effect_dispatch；ghidra 0x602AD data_fd2_battle_item_effect_table；run 自寫腳本讀道具表 215 筆：使用效果 0x14、0x18 的有四件，參數是 2、0、2、3 | 修改 | 新增；原文容易讀成四個值遊戲都會用到。`fd2_execute_offensive_targeted_spell_variant_b` 也呼叫演出，但沒有任何引用 |
| 旋轉量取呼叫者會傳的 0～7 之中的六個值 | ghidra 0x1CDD3-0x1CDE8 fd2_animate_spell_overlay_blink；repo tests/timing/tile_blit_24x24_with_tint_offset.md | 修改 | 原文容易讀成八個值都有；規格用 7、6、5、4、1、0，沒有 3 與 2 |

## L9-16 7:18b189dcd9ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1680 張每列都剛好扣到 24 欄；四種命令都有；隔點填色只出現在 450 張中、長度都是 1；最長的精靈 509 bytes | data FDICON.B24+0x0-0x98589；run 自寫腳本逐張解碼，數字都相符 | 保留 | |
| 選的 6 張涵蓋這個檔走得到的每一條分支 | ghidra 0x4DC5D, 0x4DC61, 0x4DC75, 0x4DC8F, 0x4DC95, 0x4DCA6, 0x4DCAA, 0x4DCB9, 0x4DCBF fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本統計每種命令在列中與列尾的次數：1680 張共出現 7 種情形，6 張都有 | 修改 | 原寫「涵蓋每一條路徑」；長度大於 1 的隔點填色與以隔點填色結束的列沒有走到 |
| 精靈 1：連續填色、逐像素上色與跳過，含一個長度 24 的跳過 | data FDICON.B24+0x1C0B；run 自寫腳本逐命令解碼：22、34、44 個命令，長度 24 的跳過一個 | 保留 | |
| 精靈 48 含一個長度 24 的逐像素上色 | data FDICON.B24+0x6922；run 自寫腳本逐命令解碼 | 修改 | 原來像是整張都是這種命令；補上只有一個 |
| 精靈 61 含一個長度 24 的連續填色，這一列以填色結束 | data FDICON.B24+0x7C35；ghidra 0x4DC73-0x4DC77 fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本逐命令解碼 | 修改 | 補上只有一個，以及它走到的 `JMP` |
| 精靈 72 四種命令都有，含 8 個隔點填色 | data FDICON.B24+0x8EEA；run 自寫腳本逐命令解碼 | 保留 | |
| 精靈 468 全部透明，每列一個長度 24 的跳過 | data FDICON.B24+0x32428；run 自寫腳本逐命令解碼：24 個命令 | 保留 | |
| 精靈 218 是 504 bytes，是所有形態的第 0～2 張中最長的 | data FDICON.B24+0x18422；run 自寫腳本：420 張中的最大值，沒有同長的 | 保留 | |
| 各精靈所屬的形態與張次 | run 自寫腳本：編號除以 12 的商與餘數 | 修改 | 原寫「肖像」，改成「形態」 |

## L18-22 4:35318a539ca3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 長度大於 1 的隔點填色沒有走到 | ghidra 0x4DC89-0x4DC8B fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本解碼 1680 張：長度都是 1 | 保留 | |
| 以隔點填色結束的列沒有走到 | ghidra 0x4DC8D-0x4DC91 fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本解碼 1680 張：沒有一個隔點填色在列尾 | 修改 | 新增；原來沒有說明這條路徑沒有走到 |
| 剩餘欄數繞回的列沒有走到 | ghidra 0x4DC68, 0x4DC7E-0x4DC80, 0x4DC9C, 0x4DCB5 fd2_tile_blit_24x24_with_tint_offset；run 自寫腳本解碼 1680 張：沒有減過頭的列 | 保留 | |

## L24-28 4:d92d0d02a68e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `rle_stream` 指向的 0x200 bytes，涵蓋最長的 509 bytes，不超過測試緩衝區 | ghidra 0x4DC58-0x4DCB9 fd2_tile_blit_24x24_with_tint_offset；repo tools/emu/emu.py:90；run 自寫腳本：最大值 509，6 張的 0x200 bytes 都不同 | 保留 | |
| 其餘四個參數只用來算位址或寫入的值，沒有分支看它們 | ghidra 0x4DC3D, 0x4DC40-0x4DC50, 0x4DCBB, 0x4DC6B-0x4DC6F, 0x4DC83-0x4DC87, 0x4DC9F-0x4DCA3 fd2_tile_blit_24x24_with_tint_offset | 保留 | |

## L30-45 16:4775cec709fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、6 張精靈、6 個呼叫的來源、列距、色帶起點與旋轉量、指紋 | repo tools/timing/spec.md；ghidra 0x4DC3A-0x4DC49 fd2_tile_blit_24x24_with_tint_offset；data FDICON.B24+0x0-0x98589；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，逐行與正文相同 | 保留 | |
