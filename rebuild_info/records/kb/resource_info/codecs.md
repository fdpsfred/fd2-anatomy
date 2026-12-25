# resource_info/codecs.md

判斷者：agent
commit：d7b49e07f

## L3-12 8:fbff8cc80380

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖用三種像素編碼：RLE 4-op、dialog-pixel、raw | ghidra 0x4E63D fd2_rle_blit_sprite；ghidra 0x4E916 fd2_decode_dialog_pixel_byte；ghidra 0x4E9BB fd2_blit_sprite_raw_with_header | 保留 | |
| 本檔是唯一正本，各資源檔的文件只寫檔頭、索引與用途 | repo resource_info/_index.md | 修改 | 原來把 ANI.DAT 也列進使用這三種編碼的資源檔；它用自己的 chunk 格式，已拿掉 |
| 每張圖都以 u16 寬、u16 高開始，像素接在 +4；只有 24×24 圖塊沒有 | ghidra 0x4E643-0x4E650 fd2_rle_blit_sprite；ghidra 0x4E589-0x4E596 fd2_rle_blit_with_palette_remap；ghidra 0x4E8B6-0x4E8C3 fd2_dialog_sprite_blit_normal；ghidra 0x4E9C2-0x4E9CF fd2_blit_sprite_raw_with_header；ghidra 0x4DEE0-0x4DEF2 fd2_tile_blit_24x24_passthrough；src src/include/gfx.h:577-580 | 修改 | 原來在三節各寫一次檔頭，也沒有說地形圖塊與地圖小圖沒有檔頭；改成開頭寫一次並註明例外 |

## L14-29 12:426e8ea9fd2d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭沒有標示編碼，由繪圖的函式決定 | src src/include/gfx.h:577-580；ghidra 0x4E916 fd2_decode_dialog_pixel_byte；data FDOTHER.DAT[0x0C] | 修改 | 原寫「三種編碼互不相容，不可混用」；補上為什麼會拿錯：檔頭只有寬高 |
| 有檔頭的 RLE：BG、TAI、FIGANI 與 FDOTHER 的部分圖 | run 以自寫腳本解 BG.DAT 56 筆、TAI.DAT 56 筆、FIGANI.DAT 264 筆的 2118 張圖，全部恰好用完資料；data BG.DAT[0]；data TAI.DAT[0]；data FIGANI.DAT[0]；data FDOTHER.DAT[0x0B] | 修改 | 原來把 FDSHAP 與 FDICON 也列在 fd2_rle_blit_sprite 底下，但它們由另外 7 個函式繪製 |
| 24×24 圖塊：FDSHAP、FDICON、FDOTHER.DAT[1] | run 以自寫腳本解 FDSHAP.DAT 33 個圖集的 8256 個圖塊、FDICON.B24 的 1680 張、FDOTHER.DAT[1] 的 20 張，全部恰好用完資料；src src/gfx/blittile.c:52-60 fd2_blit_24x24_at_window_relative_pos；src src/gfx/rndscene.c:1523-1531 | 修改 | 原來沒有列出這 7 個函式，也沒有提到游標圖集 |
| dialog-pixel：DATO 與 FDOTHER 的部分圖 | run 以自寫腳本解 DATO.DAT 的 136 × 4 張，全部 80×80 且恰好用完資料；data DATO.DAT[0]；data FDOTHER.DAT[6]；data FDOTHER.DAT[9] | 保留 | |
| raw：FDOTHER 的部分圖，由兩個（與其他）函式繪製 | ghidra 0x4E9BB fd2_blit_sprite_raw_with_header；ghidra 0x4E9E4 fd2_blit_sprite_with_stride_setup；data FDOTHER.DAT[2]；data FDOTHER.DAT[0x37] | 修改 | 原來總表只列 fd2_blit_sprite_raw_with_header，補上另一個 |
| FDOTHER 的圖集常混用三種編碼 | data FDOTHER.DAT[5]；data FDOTHER.DAT[0x0C]；data FDOTHER.DAT[0x0D]；run 以自寫腳本逐張解 FDOTHER.DAT，0x05、0x0C、0x0D、0x0E、0x1D、0x3F 都含三種編碼 | 修改 | 新增；讀者拿一個圖集時要逐張判斷 |
| ANI.DAT 的畫格與 1bpp 字模不屬於這三種 | src src/anim/anidec.c:27-35；ghidra 0x4EA2A fd2_blit_glyph_1bpp_with_outline | 修改 | 新增；原來的開頭會讓人以為 ANI.DAT 也用這三種 |
| 函式都在 blitspr.c，另外註明的除外 | src src/gfx/blitspr.c:867-877 fd2_rle_blit_sprite；src src/gfx/blitspr.c:2883-2888 fd2_blit_sprite_with_stride_setup | 修改 | 原來每句附 blitspr.c 行號，都已過時；正文不寫行號 |

## L35-46 10:97d9b941bba9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 高 2 bit 是操作，低 6 bit 加 1 是長度 | ghidra 0x4E693-0x4E6A1, 0x4E6C7-0x4E6CE fd2_rle_blit_sprite | 保留 | |
| 00：下一個 byte 連寫 len 個像素 | ghidra 0x4E69E-0x4E6A7 fd2_rle_blit_sprite | 保留 | |
| 01：重複 len 次跳過一個、寫一個，用掉 2*len 欄，跳過的保持原樣 | ghidra 0x4E6B0-0x4E6BE fd2_rle_blit_sprite | 修改 | 原寫「寫到 len 個隔一格的像素」，沒說先跳過還是先寫；INC EDI 在 STOSB 之前，是先跳過 |
| 10：複製 len 個 byte | ghidra 0x4E6CB-0x4E6D3 fd2_rle_blit_sprite | 保留 | |
| 11：前進 len 個像素，不寫入 | ghidra 0x4E6DC-0x4E6E3 fd2_rle_blit_sprite | 保留 | |

## L50-57 6:5e37ccaf5151

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x627B4 是寬度，每列重新載入；只在繪圖期間有效 | ghidra 0x4E648, 0x4E68C fd2_rle_blit_sprite；ghidra 0x627B4 data_fd2_graphics_blit_width | 修改 | 原寫「目前 row 寬度」並說計數歸零；倒數的是暫存器 BX，這個全域變數本身不變 |
| 0x627B6 是剩下的列數，每列減 1 | ghidra 0x4E650, 0x4E6ED-0x4E6F4 fd2_rle_blit_sprite；ghidra 0x627B6 data_fd2_graphics_blit_row_count | 保留 | |
| 恰好扣到 0 才換列，目的位址加 stride - width | ghidra 0x4E669-0x4E672, 0x4E6A9-0x4E6AC, 0x4E6EB fd2_rle_blit_sprite | 保留 | |
| 不檢查也不裁切，超出時欄數繞回、繼續讀同一列 | ghidra 0x4E6A3-0x4E6AC, 0x4E6E3-0x4E6E9 fd2_rle_blit_sprite | 修改 | 新增；寫解碼或修改圖檔時需要知道 |
| 資源檔的每一列都恰好在寬度處結束 | run 以自寫腳本解 BG、TAI、FIGANI、FDSHAP、FDICON、FDOTHER 的全部 RLE 圖，沒有一列超出 | 修改 | 新增；逐張解過 |

## L61-72 10:3c1659b46ae1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| palette_op 是第 6 個引數，決定寫入的顏色，command 解讀不變 | ghidra 0x4E676-0x4E68A fd2_rle_blit_sprite | 保留 | |
| 0xFFFFFFFF 以 32 bit 比對，來源原樣寫入 | ghidra 0x4E679-0x4E67C, 0x4E6A6-0x4E6A7 fd2_rle_blit_sprite | 保留 | |
| 低 16 bit 大於 0xFF：((src + bit 8-15) & 7) + bit 0-7 | ghidra 0x4E67E-0x4E682, 0x4E772, 0x4E78F-0x4E796 fd2_rle_blit_sprite | 修改 | 公式原來就對；原稱 translucent overlay（半透明），但它不看目的像素，是換成 8 色漸層，改稱 tint |
| 低 16 bit 不大於 0xFF：全部寫成 bit 0-7，來源只跳過 | ghidra 0x4E688, 0x4E715-0x4E718, 0x4E746-0x4E74A fd2_rle_blit_sprite | 保留 | |
| 絕大多數呼叫用 passthrough | run 以腳本列出 src/ 中 fd2_rle_blit_sprite 與 fd2_blit_indexed_sprite 的每個呼叫，只有 anicine.c 的 3 處由變數傳入其他模式 | 保留 | |
| tint 只用在法術命中時的目標精靈 | src src/anim/anispell.c:833-844 fd2_play_spell_cast_sequence；src src/anim/anicine.c:1290-1299 fd2_step_figani_pose_animation | 修改 | 原寫「法術特效染色與章節 palette swap」；章節背景沒有任何呼叫用這個模式 |
| silhouette 用在兩個函式，被打中的一方閃成顏色 0x21 | src src/anim/anicine.c:925-927,953-957,971-976 fd2_execute_combat_hit_cinematic；src src/spell/spellcin.c:1165-1167,1179-1181 fd2_execute_special_attack_skill；src src/include/anim.h:340 | 修改 | 原寫「陰影、閃白、陣亡剪影」；程式中只有受擊的剪影 |

## L76-84 7:d1df3fee45da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭、command 與換列都和 fd2_rle_blit_sprite 相同 | ghidra 0x4E583-0x4E63C fd2_rle_blit_with_palette_remap | 保留 | |
| 每個不透明像素寫 remap_table[src]，表 256 byte | ghidra 0x4E5DB-0x4E5DF, 0x4E5F3-0x4E5F8, 0x4E60E-0x4E613 fd2_rle_blit_with_palette_remap；data FDOTHER.DAT[3] | 保留 | |
| 兩個施法動畫函式用 FDOTHER.DAT[3] 的表重畫背景與底座，閃色後逐步恢復 | ghidra 0x2B79D, 0x2B7BF fd2_play_figani_animation_loop；ghidra 0x2B371, 0x2B39D fd2_play_spell_cast_sequence；src src/anim/anicine.c:1170-1181 fd2_play_figani_animation_loop；src src/anim/anispell.c:921-933 fd2_play_spell_cast_sequence；src src/life/main.c:97-100 | 修改 | 原寫「特殊技 / 施法 cinematic 逐幀替換」；補上兩個函式與換色表的來源 |

## L88-101 12:031e5bd327a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 固定 24×24，只有 command byte，由 7 個函式繪製，規則相同 | ghidra 0x4DEE0-0x4DF45 fd2_tile_blit_24x24_passthrough；ghidra 0x4DC54-0x4DCBF fd2_tile_blit_24x24_with_tint_offset；ghidra 0x4DCDF-0x4DD4B fd2_tile_blit_24x24_remap；ghidra 0x4DD6B-0x4DDD0 fd2_tile_blit_24x24_with_remap_table；ghidra 0x4DDF0-0x4DE4F fd2_tile_blit_24x24_solid_color；ghidra 0x4DE6E-0x4DED3 fd2_tile_blit_24x24_dimmed_grayscale；ghidra 0x4DF60-0x4DFB9 fd2_tile_blit_24x24_with_dialog_bg_fill | 修改 | 新增一節；原來說 FDSHAP 與 FDICON 由 fd2_rle_blit_sprite 解碼，不對 |
| passthrough 原樣寫入 | ghidra 0x4DF04-0x4DF05, 0x4DF2C fd2_tile_blit_24x24_passthrough | 修改 | 新增（同上） |
| tint：((src + tint_offset) & 7) + color_base | ghidra 0x4DC46-0x4DC4E, 0x4DC6A-0x4DC71 fd2_tile_blit_24x24_with_tint_offset | 修改 | 新增（同上） |
| dimmed：(src & 7) + 0x18 | ghidra 0x4DE6A-0x4DE6C, 0x4DE84-0x4DE89 fd2_tile_blit_24x24_dimmed_grayscale | 修改 | 新增（同上） |
| solid_color 的顏色是 stride 引數的低 8 bit | ghidra 0x4DDEB-0x4DDEE, 0x4DE06-0x4DE09 fd2_tile_blit_24x24_solid_color | 修改 | 新增（同上） |
| with_remap_table：remap_table[src]，11 跳過 | ghidra 0x4DD81-0x4DD86, 0x4DDBF-0x4DDC6 fd2_tile_blit_24x24_with_remap_table | 修改 | 新增（同上） |
| remap：palette_remap[src]，11 把目的處的像素也換色 | ghidra 0x4DCF5-0x4DCFA, 0x4DD33-0x4DD41 fd2_tile_blit_24x24_remap | 修改 | 新增（同上） |
| with_dialog_bg_fill：11 寫入 0x49，選單清單的底色 | ghidra 0x4DFA6-0x4DFAF fd2_tile_blit_24x24_with_dialog_bg_fill；src src/include/anim.h:239 | 修改 | 新增（同上） |

## L105-113 7:3f3ef268c477

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每呼叫一次產生一個像素，記住剩下的重複數 | ghidra 0x4E916-0x4E91C fd2_decode_dialog_pixel_byte | 保留 | |
| 0x00..0xC0 是一個像素 | ghidra 0x4E91D-0x4E924 fd2_decode_dialog_pixel_byte | 保留 | |
| 0xC1..0xFF 是重複標記，畫 (b - 0xC1) + 1 個 | ghidra 0x4E925-0x4E92B fd2_decode_dialog_pixel_byte | 保留 | |
| 像素值 0xC1..0xFF 只能寫在重複標記之後 | ghidra 0x4E91E-0x4E92B fd2_decode_dialog_pixel_byte | 保留 | |
| 狀態只在整張圖開始時清除，重複可跨列 | ghidra 0x4E8C8-0x4E8DC fd2_dialog_sprite_blit_normal；ghidra 0x4E874-0x4E88E fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8FA-0x4E910 fd2_dialog_sprite_blit_mirrored；run 以自寫腳本解 DATO.DAT，有 10984 段重複跨過列尾 | 修改 | 新增；逐列解碼會解錯 |

## L115-129 11:2a52d50e2b74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有三個函式呼叫解碼函式 | ghidra 0x4E87B, 0x4E8CF, 0x4E901 | 保留 | |
| normal 照寫值 0，用於頭像、面板、捲動箭頭 | ghidra 0x4E8CF-0x4E8D5 fd2_dialog_sprite_blit_normal；src src/gfx/rndstat.c:39-43；src src/gfx/rndstat.c:131-147；src src/gfx/rndmenu.c:100-141 fd2_render_town_menu_panels；src src/save/save.c:653-657 | 修改 | 原來只寫 DATO 頭像；它也畫 FDOTHER 的面板與箭頭 |
| mirrored 照寫值 0，從第一列最右邊往左寫 | ghidra 0x4E906-0x4E90C fd2_dialog_sprite_blit_mirrored；src src/rsrc/rsrc.c:586-593 | 修改 | 補上目的位址是最右邊的像素 |
| with_decoded_pixels 的值 0 透明 | ghidra 0x4E880-0x4E886 fd2_blit_sprite_with_decoded_pixels | 保留 | |
| DATO 的頭像由前兩個函式繪製，佈局見 dato.md | src src/dialog/dialog.c:198,226,250,274 fd2_display_dialog_scene；repo resource_info/dato.md | 改成連結 | 每筆 4 個表情畫格的佈局原來在這裡重述，正本在 dato.md |
| 第三個函式畫的都是 FDOTHER 的圖：[6] 法術命中、傳送門、戰鬥面板 | src src/anim/anicombt.c:187-212 fd2_animate_spell_impact_per_target；src src/gfx/rndscene.c:512-555 fd2_composite_chars_with_spell_effect_overlay；src src/spell/spellcin.c:678-691 fd2_animate_warp_portal_open_at；src src/anim/anicombt.c:1057-1068 fd2_animate_combat_panels_open；ghidra 0x15F77, 0x1C60A, 0x1CC14, 0x224F5, 0x225A3 | 修改 | 原寫「8 個 caller：法術命中／彈道／疊染特效、傳送門…」；沒有彈道，改為依圖集列出，並補戰鬥面板 |
| FDOTHER[5]：傷害數字、陣亡動畫、回合數與敵我回合的橫幅 | src src/anim/anicombt.c:560-579 fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:639-654 fd2_animate_floating_damage_queue；src src/anim/anicombt.c:1153-1158 fd2_animate_phase_banner_slide_in；src src/battle/btl_turn.c:750-753 fd2_run_full_turn_cycle；ghidra 0x1DDCD, 0x1DE3A, 0x1E0B0 | 修改 | 原來沒有寫圖集，也沒有提到橫幅 |
| FDOTHER[9]：新角色登場的閃光 | src src/anim/aniui.c:663-664,677,698 fd2_animate_party_addition_with_appear_effect；ghidra 0x32AB5 | 修改 | 原稱「爆炸 sprite」；程式與資源的名稱是登場的閃光 |

## L133-147 11:be01b14e43ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭之後是 width × height 個未壓縮的 byte，逐列緊接 | ghidra 0x4E9C8-0x4E9DF fd2_blit_sprite_raw_with_header；run 以自寫腳本解 FDOTHER.DAT[2] 的 78 張，長度都等於 4 + 寬 × 高 | 保留 | |
| raw_with_header 全部寫入，用於對話框、狀態面板小圖、金幣 | ghidra 0x4E9D8 fd2_blit_sprite_raw_with_header；src src/dialog/dialog.c:543-593 fd2_assemble_dialog_frame_layered；src src/gfx/rndstat.c:247-257；src src/gfx/rndmenu.c:798-800 fd2_render_revive_members_grid | 修改 | 補上用途 |
| stride_setup 的值 0 透明，用於十字選單、是／否、城鎮選單的選項與對話框滑動的圖 | ghidra 0x4EA18-0x4EA20 fd2_blit_sprite_with_stride_loop；src src/ui_menu/menucfg.c:180-181 fd2_open_cross_menu_with_slide；src src/dialog/dialog.c:955,1063 fd2_dialog_yes_no_prompt_loop；src src/dialog/dialog.c:386-391 fd2_play_dialog_open_animation；src src/anim/aniui.c:385-390 fd2_animate_town_menu_options_spread | 修改 | 補上用途 |
| 金錢數字從選單圖集的數字長條取，不看寬高 | src src/gfx/blitspr.c:341-357 fd2_blit_money_digit_sprite；data FDOTHER.DAT[0x0C] | 修改 | 新增；它不經過上面的函式 |
| 波動背景從 0x0F 或 0x37 的 320×200 圖複製，不看寬高 | ghidra 0x4EB96-0x4EBD2 fd2_blit_buffer_with_per_row_offset；src src/rsrc/rsrc.c:123-131,183-188 fd2_load_chapter_background_layers；data FDOTHER.DAT[0x0F]；data FDOTHER.DAT[0x37] | 修改 | 新增；它不經過上面的函式 |
| 0x4E445 與 0x4EAE6 也讀 raw 圖，但不會執行到 | ghidra 0x4E445 fd2_blit_palette_remap_with_sprite_mask；ghidra 0x4EAE6 fd2_blit_sprite_scaled_with_skip；run Ghidra 交叉參照：0x4E445 只由 0x21D0D 呼叫，0x21D0D 所在的 0x21BD0 與 0x4EAE6 都沒有參照 | 修改 | 新增 |

## L149-153 4:2f54f7eab4c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 解碼程式在 rle_decoder.py，三個函式的分工 | repo tools/decoders/rle_decoder.py:140-205；run `python tools/decoders/rle_decoder.py --self-test`，PASS | 修改 | 補上哪個函式用於有檔頭、哪個用於沒有檔頭的圖 |
| 用法見 tools/decoders/_index.md | repo tools/decoders/_index.md | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有檔頭的圖都經 fd2_rle_blit_sprite 或換色表版本畫到畫面 | ghidra 0x4E8AF fd2_dialog_sprite_blit_normal；ghidra 0x4E9BB fd2_blit_sprite_raw_with_header | 刪除 | 原在 A 節開頭；總表已列出哪些資源用哪個函式，這句沒有增加資訊 |
| 忽略來源 byte 的模式照樣讀掉 byte 以維持 stream 同步 | ghidra 0x4E715, 0x4E746 fd2_rle_blit_sprite | 刪除 | 原在 palette_op 一節；併入 silhouette 那一列的「只跳過，不使用」 |
| 重複標記是 portrait 大面積純色背景的壓縮手段 | infer 設計用意沒有第一手證據 | 刪除 | 原在 B 節；用意無從證實 |
| 解碼函式的回傳值打包成 (run_remain << 8) \| pixel，由呼叫端當 state 續傳 | ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte | 刪除 | 原在 B 節；這是函式介面，讀編碼不需要，改用一句話說明 |
