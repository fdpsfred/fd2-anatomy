# tests/timing/composite_battle_frame.md

判斷者：agent
commit：bdd6dcfad

## L3-3 1:5cdfc29543f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 30 章的兩種計時快照各呼叫一次 `fd2_composite_battle_frame(0)`；檔案與位址 | ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame；src src/gfx/rndscene.c:92-119 fd2_composite_battle_frame；repo tests/timing/composite_battle_frame.md；run 以 `parse_spec` 解析：60 張快照、1 個 `call`、參數 0 | 修改 | 補上原版位址與「各」 |
| 依序推進動畫相位與調色盤循環、畫圖塊、游標、角色與遮住角色的地形、地形資訊面板，再拷到 VGA | ghidra 0x11CB7-0x11D36 fd2_composite_battle_frame；ghidra 0x127C2-0x127D9 fd2_composite_all_chars_overlay；ghidra 0x1297D fd2_tick_map_anim_phases；ghidra 0x4DFCC fd2_update_palette_cycle_anim | 修改 | 原來只寫「調色盤動畫」與「所有角色精靈」；漏了推進動畫相位與畫完角色後重畫的地形，而且死亡或視窗外的角色不畫 |

## L5-7 3:c2771ee2d50a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| passthrough 畫範圍外的圖塊、游標、角色精靈、遮住角色的地形，以及面板中的圖塊與單位精靈；兩種快照都會走到 | ghidra 0x1220C fd2_composite_battle_tile_map；ghidra 0x1279C fd2_blit_24x24_at_window_relative_pos；ghidra 0x1295A fd2_paint_char_sprite_at_world_pos；ghidra 0x12BE9 fd2_blit_animated_tile_at_pos；ghidra 0x1ADC4, 0x1AE0A-0x1AE47, 0x1AE86 fd2_render_terrain_info_hud_panel；run 自寫腳本讀 60 張原版快照：游標都在視窗內、30 張待命快照的游標位置都沒有單位、30 張移動範圍快照的游標都在 0 號單位（我方）上、每張都有視窗內的單位、兩種快照都有單位旁的遮蓋地形是未標記的格 | 修改 | 原寫這個函式只畫一般圖塊，角色精靈與游標由 `fd2_rle_blit_sprite` 畫，不對；並寫明面板的單位精靈只有移動範圍快照會走到 |
| `fd2_rle_blit_sprite` 在這個畫格中只用來畫地形資訊面板的底圖、加減號圖示與數字 | ghidra 0x1AD72-0x1AD86, 0x1ADE4, 0x1AE02, 0x1AEA4 fd2_render_terrain_info_hud_panel；ghidra 0x1AEBC-0x1AEF8, 0x1AF14 fd2_render_signed_modifier_with_icon；ghidra 0x18822, 0x18879 fd2_render_decimal_number_to_buffer；ghidra 0x168AC fd2_blit_indexed_sprite_rle；run 自寫腳本讀 60 張原版快照：面板的兩個顯示旗標都是 1 | 修改 | 原寫它畫角色精靈與游標；查它的全部 37 個呼叫位置，這個畫格走得到的只有這三處 |
| `remap` 只有移動範圍快照會走到；依 `range_mark` 是否為 0xFF 選函式 | ghidra 0x121FA-0x12220 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1392-1540 fd2_composite_battle_tile_map；run 自寫腳本讀 60 張原版快照的視窗：待命都沒有標記的格，移動範圍各有 9～54 格 | 修改 | 補上欄位名稱 `range_mark` 與位址，意思不變 |

## L9-9 1:67d4674bf0e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不保證每一種命令與模式都走到，其他路徑由三份直接呼叫的規格涵蓋 | repo tests/timing/tile_blit_24x24_passthrough.md；repo tests/timing/tile_blit_24x24_remap.md；repo tests/timing/rle_blit_sprite.md；ghidra 0x1AD7D, 0x1AEE9, 0x1689D | 修改 | 新增：這個畫格的 `fd2_rle_blit_sprite` 只有原色模式，說明其他模式由哪裡涵蓋 |

## L11-17 6:2fa59b9e1ec5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式的參數與規格的指紋項相同 | src src/include/gfx.h:692-694,746-747,756-757；repo tests/timing/composite_battle_frame.md；run 以 `parse_spec` 解析 3 個 `track`，與表格相同 | 修改 | 「行寬」改稱列距，與其他規格一致；刪掉「指紋依各函式的參數決定」這句沒有資訊的話 |
| 目的地只用來算寫入的位址 | ghidra 0x4DEE3 fd2_tile_blit_24x24_passthrough；ghidra 0x4DCCF, 0x4DD3A-0x4DD3C fd2_tile_blit_24x24_remap；ghidra 0x4E65C-0x4E667 fd2_rle_blit_sprite | 修改 | 補上位址，也補上 `fd2_rle_blit_sprite` 的目的地為何不列入 |

## L19-19 1:576ed50fd5a1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑只取決於串流與 `palette_op` 的模式；列距與座標只算位址，兩邊的值相同 | ghidra 0x4DEE6-0x4DEE9, 0x4DEF2-0x4DF45 fd2_tile_blit_24x24_passthrough；ghidra 0x4DCD2-0x4DCD8, 0x4DCE3-0x4DD4B fd2_tile_blit_24x24_remap；ghidra 0x4E646-0x4E68A fd2_rle_blit_sprite | 修改 | 原寫執行路徑取決於串流「與行寬」；沒有分支看列距 |
| `fd2_rle_blit_sprite` 不裁切；這個畫格的呼叫座標都是 (0, 0)、模式都是原色 | ghidra 0x4E656-0x4E672 fd2_rle_blit_sprite；ghidra 0x1AD7D-0x1AD86 fd2_render_terrain_info_hud_panel；ghidra 0x1AEE9-0x1AEF8 fd2_render_signed_modifier_with_icon；ghidra 0x1689D-0x168AC fd2_blit_indexed_sprite_rle；src src/include/gfx.h:188-194 | 修改 | 原寫座標「決定裁切」；函式沒有裁切，座標只加進起點位址 |
| 雜湊長度涵蓋最長的真實輸入：圖塊 624、精靈 509、面板圖像 679 bytes | run 自寫腳本逐命令解碼：FDSHAP.DAT 33 個圖塊表的 8256 個圖塊最長 624，FDICON.B24 的 1680 張最長 509，游標圖最長 251，快照中面板會用的圖像最長的是 69 × 34 的底圖，679 bytes | 修改 | 新增：說明 1024 與 4096 bytes 為什麼足夠 |

## L21-21 1:90255fae16e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 換色表由動畫計數查表選出，計數隨 tick 推進，兩邊快照的 tick 通常不同 | ghidra 0x1210F-0x1217C fd2_composite_battle_tile_map；ghidra 0x53C1F data_fd2_battle_tile_map_anim_frame_counter；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup；run 自寫腳本讀兩邊各 60 張快照的 0x46C：59 張不同 | 修改 | 原寫「tile-anim palette phase 表」與「常常不同」；改用實際的名稱，表是否不同改寫成「可能」 |
| 分支只看 `CL`、`BH`、`BL` 與 `LOOP` 的 `ECX`；`CL` 只由剛讀到的串流 byte 設定 | ghidra 0x4DCE1-0x4DCEC, 0x4DCFC-0x4DCFE, 0x4DD12-0x4DD1C, 0x4DD2B-0x4DD2F, 0x4DD41-0x4DD4B fd2_tile_blit_24x24_remap | 修改 | 補上之後只有移位與加 1 |
| 查表的結果只由 `STOSB` 寫出，讀到的目的地 byte 只拿來查表，所以與換色表、目的地內容無關 | ghidra 0x4DCF6-0x4DCFA, 0x4DD0C-0x4DD11, 0x4DD26-0x4DD2A, 0x4DD3A-0x4DD40 fd2_tile_blit_24x24_remap | 修改 | 原寫結果「被 `STOSB` 寫出或被下一個 `LODSB` 蓋掉」；四處的結果都會寫出。結論也去掉「與行寬」 |

## L23-23 1:40e08b8731f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這個畫格中沒有等待 tick 的呼叫 | ghidra 0x11CB7-0x11D36 fd2_composite_battle_frame；ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases；ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim；ghidra 0x4DFC0 fd2_read_bios_midnight_tick；ghidra 0x11EFF-0x12158 fd2_composite_battle_tile_map；ghidra 0x127F1-0x12810 fd2_paint_char_sprite_at_world_pos | 保留 | 讀 tick 的只有這些函式，都是讀了就往下走，沒有迴圈 |

## L25-33 9:fa6bc1a50613

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：60 張快照、1 個 `call`、3 個 `track`、步數上限，與正文相同 | repo tests/timing/composite_battle_frame.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析成功：60 張快照、1 個 `call`、3 個 `track`、`maxsteps` 20000000 | 保留 | |
