# tests/timing — 逐次呼叫計數的驗收規格

`tools/timing/` 的驗收輸入：比較[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)試做的手寫組語函式與存檔加解密共 17 個函式在組語版與原版上相同輸入的每次呼叫計數；src/ 已有組語版的函式（`tests/asm_align/functions.tsv` 的 `asm` 列）以正式建置（`rebuild` 邊）比對，其餘以 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版比對。其中 4 個 ANI 區塊處理函式遊戲中不會執行，沒有真實輸入（見 `ani_decode.md`）。規格寫法與結果見 `tools/timing/_index.md`。

這裡也是改動 src/ 後時序關卡用的規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）；時序敏感的一般 C 函式的規格也寫在這裡，新增的規格加進下表。

| 檔案 | 驅動 | 追蹤的函式 |
| --- | --- | --- |
| `composite_battle_frame.md` | 30 章兩種計時快照各呼叫一次 `fd2_composite_battle_frame(0)` | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | ANI.DAT 9 段動畫共 289 格逐格解碼 | `fd2_ani_decoder_decode_frame_bytes` 與會被執行到的 6 個區塊處理函式 |
| `save_compute_checksum.md` | 30 份真實存檔各算一次校驗 | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | 30 份真實存檔各解密一次、再加密解出的明文一次 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | 30 章待命快照，施法特效用的 10 張換色表各換一列 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍快照 `snap/battle_march_prompt.md`，直接呼叫三個繪製函式：死亡動畫 12 格、兩張狀態面板、已載入肖像的四格（正向與鏡像各一次） | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`、`fd2_decode_dialog_pixel_byte` |
| `close_settings_dialog_with_slide.md` | 補拍快照 `snap/battle_field_menu.md`，以選單自己的兩個陣列呼叫一次 `fd2_close_settings_dialog_with_slide` | `fd2_close_settings_dialog_with_slide`、`fd2_restore_dialog_area_from_buffer` |
| `animate_dialog_page_advance_collapse.md` | 補拍快照 `snap/battle_march_prompt.md`，呼叫一次 `fd2_animate_dialog_page_advance_collapse` | `fd2_animate_dialog_page_advance_collapse` |
| `dialog_yes_no_prompt_loop.md` | 補拍快照 `snap/battle_march_prompt.md`，呼叫一次 `fd2_dialog_yes_no_prompt_loop`；鍵盤以 `stub` 的效果代替（有鍵、掃描碼 Enter），初始化的戰場重畫、畫框的 `fd2_blit_sprite_with_stride_setup` 與 `fd2_advance_rng_state` 設為 `stub` | `fd2_dialog_yes_no_prompt_loop` |
| `animate_chapter_intro_dialog_wings.md` | 補拍快照 `snap/town_shop_menu.md`，呼叫一次 `fd2_animate_chapter_intro_dialog_wings(1)` | `fd2_animate_chapter_intro_dialog_wings` |
| `cycle_sprite_anim_with_bg_frames.md` | CH02 待命快照，以 FIGANI.DAT 的七張待機姿勢表直接呼叫 `fd2_cycle_sprite_anim_with_bg_frames` 十次（三組真實轉職的 16 與 24 畫格、單一姿勢的表、畫格數 0、−1、1）；三個繪圖函式設為 `stub` | `fd2_cycle_sprite_anim_with_bg_frames` |
| `blit_animated_tile_at_pos.md` | 30 章兩種計時快照各呼叫一次 `fd2_redraw_terrain_tiles_under_chars()`，再以視窗外的五個座標與視窗內的 13 × 8 格直接呼叫；兩個繪圖函式設為 `stub` | `fd2_blit_animated_tile_at_pos` |
| `blit_money_digit_sprite.md` | 補拍快照 `snap/town_shop_menu.md`，以測試緩衝區為目的直接呼叫五次（數字條的第一列、捲動中的一列、中段、最後一格，以及列距 1） | `fd2_blit_money_digit_sprite` |
| `blit_rectangle.md` | CH01 待命計時快照，以測試緩衝區直接呼叫 16 次（呼叫者實際傳的四種形狀、列數 0 與 -1、每列 0～7 bytes、來源與目的重疊的三種先後） | `fd2_blit_rectangle` |
| `walk_step.md` | 30 章待命快照，對 0 號單位直接呼叫上 7 次、下 7 次、左 3 次、右 6 次；被呼叫的函式都不執行 | `fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、`fd2_walk_step_right` |
| `movement_range_floodfill.md` | 5 章待命快照，照遊戲的順序清標記、標出擋路的單位後從游標所在格填充，四種消耗列與步數；另有不清標記與不標單位各一次 | `fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |
| `load_save_and_init_engine.md` | CH02 待命快照，以真實存檔 `tests/saves/battle/ch02.sav` 呼叫一次 `fd2_load_save_and_init_engine()`；檔案 I/O、配置、別的單位的繪圖與戰場重畫設為 `stub` | `fd2_load_save_and_init_engine` |
| `dialog_scene.md` | CH02 待命快照，直接呼叫 `fd2_display_dialog_scene` 十一次（共用文字的人名、勝敗條件與四張訊息頁，本章劇情文字第 1～4 頁）與 `fd2_play_dialog_open_animation` 三次；肖像以 DATO.DAT 的真實資源代替檔案讀取 | `fd2_display_dialog_scene`、`fd2_play_dialog_open_animation` |
| `status_screens.md` | CH02 待命快照，呼叫 `fd2_equip_unequip_inventory_menu(0)`（讀到 Esc 離開）與 `fd2_open_party_status_overview_screen()`（有鍵離開） | `fd2_open_status_screen_with_slide_in`、`fd2_equip_unequip_inventory_menu`、`fd2_open_party_status_overview_screen` |
| `spell_target_animations.md` | CH02 待命快照，`fd2_animate_spell_projectile_paths()` 在空佇列與排入一筆三位數飄字後各呼叫一次，`fd2_animate_spell_impact_per_target` 以四個法術直接呼叫 | `fd2_animate_spell_projectile_paths`、`fd2_animate_spell_impact_per_target` |
| `spell_pre_cast_effects.md` | CH02 待命快照，以呼叫者實際傳的半徑直接呼叫兩個施法前效果各兩次 | `fd2_play_variant_b_slide_pre_effect`、`fd2_play_rising_pre_cast_effect` |
| `cinematic_playback.md` | CH02 待命快照，以 ANI.DAT 的三段動畫當畫格資料緩衝區，呼叫 `fd2_play_ani_file_animation_sequence` 兩次、`fd2_load_and_fade_in_cinematic_image` 兩次、`fd2_play_palette_fade_to_black` 一次；檔案 I/O 與解碼器設為 `stub` | `fd2_play_ani_file_animation_sequence`、`fd2_load_and_fade_in_cinematic_image`、`fd2_play_palette_fade_to_black` |

`shared_epilogue.tsv` 是共用結尾的判斷者紀錄：原版與別的函式共用結尾、重建版卻有自己的結尾（或反過來多一條 `JMP`）的函式，每一處一列，附 asm 依據；計數規格以 `epilogue 函式` 套用。格式、判準與工具的核對見 `tools/timing/_index.md`「與別的函式共用的結尾」。

`register_move.tsv`（有紀錄時才存在）是暫存器搬移的判斷者紀錄：同一句 C 在兩邊因暫存器配置而差一條 `MOV`、又找不到自然寫法重現原版的地方，每一處一列；計數規格以 `allocation 函式` 套用。條件與格式見 `tools/timing/_index.md`「多一條暫存器搬移」。

計時快照呼叫不到的函式從 `tools/state_snap/` 補拍的狀態快照出發；補拍規格與它們的情境列在 `snap/_index.md`。

執行：

```
python tools/timing/timing.py snap
python tools/timing/timing.py count tests/timing/save_crypt_buffer.md --sides orig,rebuild
python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md
python tools/timing/timing.py count tests/timing/close_settings_dialog_with_slide.md --sides orig,rebuild
```

追蹤的函式在 src/ 還只有可攜 C 時，先以 `python tools/src_ghidra_refine/proto_asmalign_build.py asm` 建置試做組語版，再把它當成 `名稱=EXE,MAP` 邊（`proto_asmalign_build.side_text("asm")` 給出這個字串；含逗號，所以邊之間用 `;` 分隔）拍快照，然後以 `--sides orig,asm` 計數。
