# program_info/gfx.md

判斷者：agent
commit：fb835e5ab

## L3-4 2:9e3f09a1158a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/gfx/` 的工作範圍 | src src/gfx/rndscene.c:92-117 fd2_composite_battle_frame；src src/gfx/rndstat.c:711-725 fd2_render_terrain_info_hud_panel；src src/gfx/rndmenu.c:192-215 fd2_render_town_screen；src src/gfx/palette.c:75-90 fd2_set_vga_palette_range | 保留 | |
| mode 13h，畫面在 0xA0000 | ghidra 0x25D66-0x25D7B main；ghidra 0x11D12-0x11D36 fd2_composite_battle_frame | 保留 | |

## L6-13 8:9b89ee2c3ed2

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個原始檔的內容 | src src/gfx/rndscene.c:92-117 fd2_composite_battle_frame；src src/gfx/blitspr.c:112-130 fd2_blit_rectangle；src src/gfx/blittile.c:183-200 fd2_blit_scaled_tile_map_view；src src/gfx/palette.c:316-330 fd2_tick_map_anim_phases；src src/gfx/rndmenu.c:272-280 fd2_render_shop_item_grid；src src/gfx/rndstat.c:944-950 fd2_render_title_menu_options | 修改 | 原本散在「驗證對象」清單，與後面各節重複；改成一張只說明檔案內容的表，並補上 palette.c 的動畫相位與 blittile.c 的縮放 |

## L15-15 1:a2dfba491ce4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖的編碼與解碼函式的差別 | repo resource_info/codecs.md | 改成連結 | 原本在這裡重寫 RLE 4-op 的操作碼、換列與三種調色模式，與 codecs.md 重複 |

## L19-25 6:b8f450ac736d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列距 320、456、640 與名稱 | src src/include/gfx.h:10-330；ghidra 0x11D12-0x11D36 fd2_composite_battle_frame | 保留 | |
| 640 是左右並排兩個畫面，移動複製起點就左右滑動，共 128,000 bytes | ghidra 0x29CDB-0x29CFF；ghidra 0x29D92 | 修改 | 原本只寫有這個寬度，沒有說明用途 |

## L27-33 7:5ea66069fc0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工作區 153,216 bytes | ghidra 0x25D42-0x25D4F main | 保留 | |
| 0x53A5D 是戰場的圖磚圖 | ghidra 0x20103-0x2011B fd2_open_tactical_overview_zoom；repo resource_info/fdshap.md | 改成連結 | 原本只寫檔名 FDSHAP.DAT，格式改連到 fdshap.md |
| 基本調色盤 256 色、每色 3 bytes、值 0～63 | ghidra 0x286EB-0x28766 fd2_interpolate_palette_range_toward_color；data FDOTHER.DAT[0] | 修改 | 原寫 0x53A65 本身是 768 bytes 的標準調色盤；它是指向載入內容的指標 |
| 兩塊背景緩衝區 | src src/gfx/rndscene.c:1389-1537 fd2_composite_battle_tile_map；repo program_info/rsrc.md | 改成連結 | 原本第二塊只寫簡稱 `animated_bg_buffer`，並以 chapter_id 列章；內容的正本是 rsrc.md |

## L35-35 1:85d1fd852b89

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入式對話框的三塊緩衝區 | repo program_info/dialog.md | 改成連結 | 原寫 `render_workspace_a/b/c`，沒有這些名稱；它們是滑入式對話框專用的 |

## L39-45 6:b3c48ef0e623

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 456×336 像素，整塊都是像素，`main` 啟動時配置 | ghidra 0x25D42-0x25D4F main；src src/include/gfx.h:10-330 | 修改 | 補上列數 |
| 視窗 312×192，左上角在 +0x8088；邊緣供圖超出視窗 | ghidra 0x11CC8-0x11CE8 fd2_composite_battle_frame；ghidra 0x12937 fd2_paint_char_sprite_at_world_pos；src src/gfx/rndscene.c:265-357 fd2_paint_char_sprite_at_world_pos | 修改 | 原把 0x8088 說成工作區的起點；它是第 72 列第 72 欄。0x138、0xC0 原說成裁切，其實是視窗的寬與高 |
| 顯示在螢幕第 4 列第 4 欄 | ghidra 0x11D12-0x11D36 fd2_composite_battle_frame | 修改 | 原寫「HUD strip 之後」，那裡沒有這種長條 |
| 螢幕座標的原點在 +0x7964，或減 4 後從 +0x8088 算，例如戰鬥面板 | ghidra 0x1E64F-0x1E6BC fd2_render_combat_combatant_panels | 修改 | 原本沒有寫，補上 |

## L47-48 2:aac3685842df

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 縮放畫面以列距 320 借用工作區開頭的 64,000 bytes | ghidra 0x1F5E5-0x1F5FC fd2_blit_scaled_tile_map_view；ghidra 0x2FBD5-0x2FBE3 fd2_blit_scaled_town_picture；ghidra 0x201AA-0x201BA fd2_open_tactical_overview_zoom | 修改 | 原本沒有寫，補上 |
| 使用的場合 | run 列出 0x1F558 與 0x2FB9F 的交叉參考：0x201A2、0x20363、0x216D0，以及 0x2D228、0x2E648、0x2FF46、0x309BC | 修改 | 同上 |

## L52-64 13:2948f9e2c6d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_blit_rectangle` 的參數與作用 | src src/gfx/blitspr.c:112-130 fd2_blit_rectangle；ghidra 0x11D12-0x11D36 fd2_composite_battle_frame | 保留 | |
| 兩個 RLE 4-op 解碼函式 | src src/gfx/blitspr.c:560-600 fd2_rle_blit_sprite；repo resource_info/codecs.md | 保留 | |
| `fd2_blit_indexed_sprite_rle` 從 +6 的表取圖，原樣畫出 | ghidra 0x16891-0x168AC fd2_blit_indexed_sprite_rle | 修改 | 原表沒有列 |
| `fd2_blit_indexed_sprite` 用於 FIGANI 格式，每格自帶位置 | ghidra 0x2936D-0x29393 fd2_blit_indexed_sprite；repo resource_info/figani.md | 修改 | 原寫一般的圖集；它的位移表在 +8，每格前有 x、y |
| `fd2_blit_sheet_sprite_at_offset` 畫 raw 的圖 | ghidra 0x16867-0x1687C fd2_blit_sheet_sprite_at_offset；repo resource_info/codecs.md | 修改 | 原表沒有列 |
| 0x4DEDA 原樣畫；0x4DCC6 只用於範圍內的圖磚 | ghidra 0x121FA-0x12220 fd2_composite_battle_tile_map；run 列出 0x4DCC6 的交叉參考，只有 0x12220 | 保留 | |
| 0x15E9E 與 0x15F0E 先存下被蓋住的畫面 | src src/gfx/blitspr.c:157-215 fd2_blit_indexed_sprite_with_alloc；ghidra 0x15F1F-0x15F77 fd2_alloc_and_blit_indexed_sprite_chunk | 修改 | 原寫「含 malloc 的 wrapper」，沒有說明配置的用途 |
| 0x15E71 貼回畫面再釋放 | ghidra 0x15E7C-0x15E94 fd2_cleanup_dialog_sprite_buffer | 修改 | 原寫「配對 free」，漏了貼回畫面 |

## L66-67 2:ea6c09c0ddb1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頭像的兩個繪製函式，與敵友無關 | ghidra 0x165A2 fd2_paint_portrait_to_dialog_area；src src/gfx/rndstat.c:29-46 fd2_paint_portrait_to_dialog_area；repo program_info/dialog.md | 改成連結 | 原寫翻轉的版本用於「盟友面向左」；實際上依頭像的位置決定 |

## L71-71 1:9cbe37c43e31

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重畫戰場時呼叫，依序執行 | ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame | 修改 | 原寫「幾乎每個 UI 狀態變更後都被呼叫」，說法含糊 |

## L73-79 7:8b901680cbbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個步驟與順序 | ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame | 保留 | |
| 參數不是 0 時略過調色盤循環 | ghidra 0x11CBC-0x11CC3 fd2_composite_battle_frame | 修改 | 刪去「呼叫端自行掌控 palette 時序」，見下方刪除 |

## L81-81 1:f3a1514566ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前六步不碰螢幕像素，只有第 2 步改變螢幕的顏色 | ghidra 0x11CC8-0x11D0A fd2_composite_battle_frame；ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim | 修改 | 原寫最後才複製到螢幕，補上調色盤立即生效 |

## L85-85 1:4135322c0c2a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依 BIOS tick 推進，只在重畫時檢查 | ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases；ghidra 0x11EFF-0x11F1E, 0x1210F-0x12141 fd2_composite_battle_tile_map | 修改 | 原把圖磚動畫說成「每隔一 frame」；是每次看到 tick 改變 |

## L87-93 7:9ee1a654c673

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走路相位每次前進，環境相位至少 5 tick | ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases | 保留 | |
| 圖磚動畫的旗標在 tick 改變時翻轉 | ghidra 0x11EFF-0x11F1E fd2_composite_battle_tile_map | 修改 | 原寫每隔一 frame 翻轉 |
| 波動背景 0～15，tick 改變時前進 | ghidra 0x11F23-0x11FD9 fd2_composite_battle_tile_map | 保留 | |
| 範圍變色 0～19，至少 3 tick | ghidra 0x1210F-0x12141 fd2_composite_battle_tile_map | 修改 | 原寫 0..0x14；到 0x14 就回到 0，所以最大是 19 |

## L95-95 1:5dc14c819d16

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相位與圖的對應 | ghidra 0x128F5-0x1290F fd2_paint_char_sprite_at_world_pos；repo resource_info/fdicon.md | 改成連結 | 原本沒有寫，正本是 fdicon.md |

## L99-99 1:a564ff26d343

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 背景在圖磚之前畫，圖磚的透明處露出它 | ghidra 0x11F23-0x12220 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1389-1537 fd2_composite_battle_tile_map | 保留 | |

## L101-105 5:27648d9f69ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 10、25、26、29、30 章波動，位移 0～4 像素 | ghidra 0x11F23-0x11FD9 fd2_composite_battle_tile_map；ghidra 0x4EB90-0x4EBD8 fd2_blit_buffer_with_per_row_offset；ghidra 0x627C8 | 修改 | 原以 chapter_id 當章號，改成從 1 起算的章號；補上位移的方式 |
| 第 18、22、23、28 章的背景移動較慢，每格橫 3 像素、縱 2 列 | ghidra 0x11FDE-0x12094 fd2_composite_battle_tile_map | 修改 | 同上；原本沒有寫移動的比例 |
| 第 24 章往下捲，底部繞回頂端 | ghidra 0x12096-0x120FE fd2_composite_battle_tile_map；ghidra 0x24D59-0x24DDE fd2_scroll_map_bg_down_by_rows | 修改 | 只改章號的寫法 |

## L107-107 1:56590a79e02f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他章節沒有背景 | ghidra 0x11F23-0x120FE fd2_composite_battle_tile_map；repo resource_info/fdother.md | 改成連結 | 原寫「靜態背景」；其他章節不畫任何背景。各章的圖改連到 fdother.md |

## L109-110 2:56d388489b55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數與捲動列數，初值 1，結束場景加到 14 | ghidra 0x24D22-0x24DDE fd2_scroll_map_bg_down_by_rows；ghidra 0x24C82, 0x24CF3 | 修改 | 原本只寫參數 0，補上另一種用法 |

## L112-112 1:04c4e90c7839

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚動畫與屬性位元 | ghidra 0x121CB-0x121E2, 0x12250 fd2_composite_battle_tile_map；repo resource_info/fdshap.md | 改成連結 | 原本重列三個位元，與 fdshap.md 重複 |

## L114-117 4:fbb84aac4c1b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0xFF 原樣畫，其他值換色，透明處換背景的色 | ghidra 0x121FA-0x12220 fd2_composite_battle_tile_map；ghidra 0x4DD3A-0x4DD41 fd2_tile_blit_24x24_remap | 修改 | 補上透明處也換色 |
| `range_mark` 的寫入 | repo program_info/pathfind.md | 改成連結 | 原本在這裡重述開戰時設成 0xFF；寫入者的正本是 pathfind.md |
| 換色表的來源與 20 項索引，第 0 張最亮 | ghidra 0x12164-0x1217C fd2_composite_battle_tile_map；ghidra 0x51A97；data FDOTHER.DAT[3] | 修改 | 原本沒有寫效果是忽亮忽暗 |
| 一輪至少 60 tick | ghidra 0x1210F-0x12141 fd2_composite_battle_tile_map | 修改 | 同上；20 項、每項至少 3 個 tick |
| 重畫蓋住單位的圖磚時也換色 | ghidra 0x12C00 fd2_blit_animated_tile_at_pos；src src/gfx/rndscene.c:379-420 fd2_redraw_terrain_tiles_under_chars | 修改 | 原本沒有寫，補上 |

## L119-121 3:d608d79b4eaa

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x51A93 沒有作用 | ghidra 0x12106, 0x1215A fd2_composite_battle_tile_map；run 列出 0x51A93 的交叉參考，只有這兩個讀取 | 保留 | |
| 電腦使用直線範圍的道具時改寫計數 | ghidra 0x151DD-0x152BE fd2_execute_ai_item_use | 修改 | 原本沒有寫，補上 |
| 固定亮度的設定見 C006 | repo cut_content/code.md | 改成連結 | 新增的連結 |

## L125-125 1:df2957df855b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x51A83 決定畫什麼 | ghidra 0x122DC-0x12337 fd2_paint_cursor_overlay_pattern | 修改 | 原本只有「游標高亮／範圍指示」一句 |

## L127-134 8:b30e55b5840d

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各個值的畫法 | src src/gfx/rndscene.c:148-205 fd2_paint_cursor_overlay_pattern；ghidra 0x122DC-0x126F1 fd2_paint_cursor_overlay_pattern；data FDOTHER.DAT[1] | 修改 | 原本沒有寫，補上 |
| 值是效果範圍加 2 | ghidra 0x15139-0x15140 fd2_execute_ai_item_use | 修改 | 同上 |
| 6 只改 `range_mark` | ghidra 0x126D0-0x126F1 fd2_paint_cursor_overlay_pattern | 修改 | 同上 |
| 7、9、11 不畫，電腦施放範圍 5、7、9 的法術時出現 | ghidra 0x153AA-0x153B1 fd2_execute_ai_offensive_spell；ghidra 0x122E6-0x126F6 fd2_paint_cursor_overlay_pattern；ghidra 0x61A43-0x61A57 data_fd2_battle_spell_effect_table；src src/include/battle.h:32-45 | 修改 | 補上，原本只列到 6；範圍大於 3 的只有法術 0x0A～0x0C，道具的範圍最大是 4，得到 6 |

## L136-136 1:29ea80f2f471

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 視窗外不畫 | ghidra 0x126F7 | 修改 | 原本沒有寫，補上 |
| 游標圖是 FDOTHER.DAT[1] | ghidra 0x25C7D-0x25C92 main | 保留 | |

## L140-140 1:131d2bfbc869

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依陣列順序畫活著的單位 | ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay | 保留 | |

## L142-144 3:b28e5b1487cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 高 6 像素；走路每步 4 像素 | ghidra 0x12937, 0x1288F-0x128B2 fd2_paint_char_sprite_at_world_pos | 修改 | 原本沒有寫，補上 |
| 麻痺的單位固定第 0 格並抖動 | ghidra 0x127F9-0x12810, 0x128E7-0x128EF, 0x12914-0x1291C fd2_paint_char_sprite_at_world_pos | 修改 | 同上 |
| 已行動的單位變灰暗 | ghidra 0x12945-0x12970 fd2_paint_char_sprite_at_world_pos | 修改 | 同上 |

## L146-147 2:e178efc41069

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重畫所在格、上面一格與正要走進的格子 | ghidra 0x129EC-0x12C20 fd2_redraw_terrain_tiles_under_chars；src src/gfx/rndscene.c:379-420 fd2_redraw_terrain_tiles_under_chars | 修改 | 原本只說重畫蓋住角色的圖塊，補上是哪些格子 |
| 飛行與死亡的單位略過，但可能被別的單位帶到 | ghidra 0x127D9 fd2_composite_all_chars_overlay；src src/gfx/rndscene.c:379-420 fd2_redraw_terrain_tiles_under_chars | 修改 | 同上；重畫在所有單位都畫完之後，而且不分格子上是哪個單位的圖 |

## L151-152 2:fd16bb68a672

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 面板的內容 | src src/gfx/rndstat.c:711-800 fd2_render_terrain_info_hud_panel | 修改 | 原本只有名稱，補上內容 |
| 沼澤怪物與友軍的龍不顯示 | repo assets/races.md | 改成連結 | 原本沒有寫，補上結論；完整的例外清單在 races.md |

## L154-154 1:44b39e436283

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 面板避開游標的條件 | ghidra 0x1AD2A-0x1AD5A fd2_render_terrain_info_hud_panel | 修改 | 原本沒有寫，補上 |

## L156-156 1:d009bf4d13de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個旗標都不是 0 才畫 | ghidra 0x1AD0C-0x1AD24 fd2_render_terrain_info_hud_panel | 修改 | 同上 |

## L158-161 4:6d736d2676b6

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x51AAB 是玩家的選項 | ghidra 0x17306, 0x173BA fd2_game_options_menu_loop | 修改 | 同上 |
| 0x51AAC 只有這裡讀，以及設成 0 的場合 | run 列出 0x51AAC 的交叉參考，1 個讀取、14 個寫入；ghidra 0x25DDE-0x25E5E main；ghidra 0x25F04-0x25F2E, 0x260DE-0x26112 fd2_main_menu_dispatcher；ghidra 0x135B4-0x135D4 fd2_check_all_player_acted_or_incapacitated；ghidra 0x170BA-0x17163, 0x1726B-0x17277 fd2_field_command_menu_loop | 修改 | 同上 |

## L165-165 1:fc8d6510f0b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以基本調色盤計算後寫入 0x3C8、0x3C9，不改動它 | src src/gfx/palette.c:75-90 fd2_set_vga_palette_range；ghidra 0x286BD-0x28783 fd2_interpolate_palette_range_toward_color | 修改 | 原本只對 0x11D40 寫了埠號 |

## L167-177 10:a5a1c139ebc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 減去與加上，最低 0、最高 63 | src src/gfx/palette.c:75-160 fd2_set_vga_palette_range；ghidra 0x11D40-0x11E60 | 修改 | 補上相加的函式 |
| 與指定的顏色混合，不含結束編號 | ghidra 0x286D3-0x28779 fd2_interpolate_palette_range_toward_color；ghidra 0x1FC7B, 0x1FD64, 0x28413, 0x284EF, 0x28538 | 修改 | 原表沒有列 |
| 混色公式與 `blend` 的意義，只改寫一次調色盤 | src src/gfx/palette.c:462-479 fd2_interpolate_palette_range_toward_color；ghidra 0x286BD fd2_interpolate_palette_range_toward_color | 修改 | 公式原本寫在 anim.md，移到這裡 |
| 淡出 64 步，每步 2 毫秒 | ghidra 0x1F503-0x1F524；src src/gfx/palette.c:550-560 fd2_play_palette_fade_to_black | 保留 | |
| 淡入 65 步，每步 2 毫秒 | ghidra 0x1F530-0x1F554 fd2_play_palette_fade_in | 修改 | 原表沒有列 |
| 0x25052 由亮還原，只用在第 27 章結束 | ghidra 0x2505E-0x25088 fd2_palette_overbright_settle_step_loop；run 列出 0x25052 的交叉參考，6 個都在 fd2_chapter_27_end | 修改 | 原表沒有列 |

## L179-180 2:0d633bfac29e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x203BD 把 256 色設成同一色 | src src/gfx/palette.c:117-135 fd2_set_full_vga_palette_to_color | 修改 | 原表沒有列 |
| 0x4DB9C 改的是緩衝區的像素 | ghidra 0x4DB9C-0x4DBB8 fd2_apply_palette_remap_run | 修改 | 同上 |

## L184-185 2:246beafd5a20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 至少 2 tick 一步，16 步，改寫 0xE0～0xEF | ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim | 修改 | 原本只寫「16-color top-range 循環」，補上範圍與速度 |

## L187-187 1:6748f2427ebd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 31 色都是相近的藍色 | ghidra 0x60003 | 修改 | 原寫用於水、熔岩與火；表裡沒有紅色或黃色 |
| 主要用在水面與第 29、30 章的背景 | data FDOTHER.DAT[55]；run 自寫腳本掃描每張地圖實際擺放的圖磚與各張背景用到的顏色（FDSHAP.DAT、FDFIELD.DAT、FDOTHER.DAT），並畫出第 1、3、6、15、17、28 章的地圖檢視 | 修改 | 同上 |

## L189-189 1:9ba4791b5661

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待按鍵與走路時也呼叫 | ghidra 0x11ABC, 0x12F74, 0x13095, 0x13286, 0x133DE, 0x12DC1, 0x16D00, 0x178BA, 0x18BB4 | 修改 | 原本沒有寫，補上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不推進循環時由「呼叫端自行掌控 palette 時序」 | ghidra 0x11CBC-0x11CC3 fd2_composite_battle_frame | 刪除 | 程式只是略過這一步；沒有證據說每個呼叫者都是為了這個原因 |
| 每章 19～76 格不是 0xFF，第 1 章 30 格換色、84 格原樣 | ghidra 0x121FA-0x12220 fd2_composite_battle_tile_map | 刪除 | 某次執行的統計，不影響對機制的了解，也沒有可引用的來源 |
| 角色圖庫在 FDSHAP.DAT | repo resource_info/fdicon.md；repo resource_info/fdshap.md | 刪除 | 不對：FDSHAP.DAT 只有圖磚，單位的圖在 FDICON.B24 |
