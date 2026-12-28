# fd2_play_spell_cast_sequence

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引，0x2A87F-0x2A898 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`）：0x0B，並以 `patch` 把它的隊伍（+0x376）設成 0（`TEAM_ENEMY`），讓兩張快照都走 0x2AAC1 的敵方效果表與 0x2A907 對調地形的分支。不是敵方的施法者不放進規格：各參數是全組合，配上法術 9 時 0x2AACB 會讀到 [ESP+0xC5] 沒有寫入的 byte，載入的資源編號是隨機的。隊伍只決定讀哪一張效果表與兩個地形編號的用途（0x2A907、0x2AABD），由靜態 review 與時序計數規格負責。
- 第 2 個參數（法術編號，0x2A6D1）：0～9 是本體演出的全部法術（處理函式表 0x523B9 只有 10 項）；0x18、0x1C、0x1F 走 0x2A7DB-0x2A7FB 轉交 fd2_execute_special_attack_skill，0x20 走 0x2A7B3-0x2A7CE 轉交 fd2_execute_summon_spell_cast。0x0A～0x17、0x19～0x1B 不放：本體沒有範圍檢查，會讀出表外的處理函式。
- 第 3 個參數（目標數，有號比較 0x2AAA9、0x2B096）：1 與 3，走到與不走 0x2B02C 的換目標演出。0 不放：0x2B18B 會讀 `target_sheets[-1]`。
- 第 4 個參數（目標清單，`arg buf`）：單位 0x0C、0x14、2。以 `patch` 把 0x0C 的 HP 設成 1（一擊歸 0）、0x14 設成 0x7FFF（有號 16 位元的最大值，0x2B107、0x2B128 以 `MOVSX` 讀），2 用快照的值；HP 的分段下降（0x2AEDA-0x2AF08）因此有三種大小。
- 亂數（fd2_advance_rng_state：fd2_calc_magic_damage 的命中與浮動、0x2AF40 的震動方向、處理函式的散布）：種子 0～3。
- 起始快照：CH02 與 CH26 的戰場起點，兩章的 `data_fd2_chapter_combat_cinematic_default_terrain_table` 與單位不同。
- 堆積擁有者與指標欄位：本函式釋放、重新配置或讀寫的五個指標（0x2A83A-0x2A864、0x2A890、0x2B346-0x2B350、0x2B569-0x2B59A），以及取地形的函式讀的地圖、圖塊屬性與事件資料。處理函式表的 10 項是函式位址，兩邊不同，所以也宣告成指標欄位。
- 沒有回傳值。結果是目標的 `runtime_char` 欄位、經驗值累計、亂數種子與上述指標全域。

## 替身

全部只產生畫面、聲音、等待或配置記憶體，不寫遊戲資料；兩邊的呼叫順序由比對檢查。

| callee | 受測函式中的呼叫位址 | 不影響比對的理由 |
| --- | --- | --- |
| malloc、free | 0x2A94E、0x2A964、0x2B56E；0x2A840-0x2A85C、0x2B4E5-0x2B561 | 替身配置新的區塊；內容只給繪圖函式 |
| fd2_load_dat_resource | 0x2A91C、0x2A93A、0x2A9EE、0x2AA0D、0x2AA38、0x2AA54、0x2AA9D、0x2AAE0、0x2B592 | 以真實遊戲檔的同一筆資源代替檔案 I/O |
| fd2_execute_summon_spell_cast、fd2_execute_special_attack_skill | 0x2A7CE、0x2A7FB | 有自己的規格；這裡只比轉交的參數與之後直接返回 |
| fd2_render_mini_char_status_panel_by_team、fd2_rle_blit_sprite、fd2_rle_blit_with_palette_remap、fd2_blit_rectangle、fd2_blit_indexed_sprite | 0x2A986、0x2A9AF、0x2AB8E、0x2AB6C、0x2B371 等 | 只畫進工作區或 VGA 畫面 |
| fd2_play_char_intro_slide_in_anim、fd2_play_figani_animation_loop | 0x2AB12、0x2AB43 | 演出的畫面，沒有使用回傳值 |
| fd2_play_palette_fade_to_black、fd2_play_palette_fade_in、fd2_composite_battle_frame、fd2_restore_map_sprite_cache_from_tmp | 0x2AA63、0x2B5AE、0x2B5D1、0x2B5C9、0x2B59F | 調色盤、合成畫面與讀檔 |
| fd2_play_sfx_with_handle、fd2_play_sfx_sample_from_bank | 0x2B4D7 與處理函式 | 播音效 |
| fd2_wait_n_bios_ticks、delay | 0x2ACBC、0x2AFC4、0x2B1E4、0x2B3F6、0x2B5A6；0x2ABF3 | 等待 |
| cos、sin | fd2_tick_cast_anim_thunderclap（0x26FBB、0x2700D） | 內部的 `FCOS`、`FSIN` 模擬器沒有實作；只決定精靈座標。兩邊連結同一個數學庫 |

```emu
function fd2_play_spell_cast_sequence
returns void
snapshots 2,26
arg 0x0B
arg 0-9,0x18,0x1C,0x1F,0x20
arg 1,3
arg buf
seed 0-3
patch buf3+0=0c1402                                        # targets: units 0x0C, 0x14, 2
patch *data_fd2_battle_runtime_char_array_ptr+0x376=00     # unit 0x0B: team
patch *data_fd2_battle_runtime_char_array_ptr+0x400=0100   # unit 0x0C: hp_current 1
patch *data_fd2_battle_runtime_char_array_ptr+0x680=ff7f   # unit 0x14: hp_current 0x7FFF
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
owner data_fd2_battle_scene_tile_gfx_ptr
pointer data_fd2_battle_scene_tile_gfx_ptr+0
owner data_fd2_battle_tile_map_ptr
pointer data_fd2_battle_tile_map_ptr+0
owner data_fd2_graphics_work_area_ptr
pointer data_fd2_graphics_work_area_ptr+0
owner data_fd2_map_sprite_cache
pointer data_fd2_map_sprite_cache+0
owner data_fd2_graphics_palette_remap_tables_base
pointer data_fd2_graphics_palette_remap_tables_base+0
owner data_fd2_tile_attribute_table_ptr
pointer data_fd2_tile_attribute_table_ptr+0
owner data_fd2_chapter_battle_setup_ptr
pointer data_fd2_chapter_battle_setup_ptr+0
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x0
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x4
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x8
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0xC
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x10
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x14
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x18
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x1C
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x20
pointer data_fd2_battle_spell_cast_cinematic_phase_handler_table+0x24
stub malloc alloc
stub free
stub fd2_load_dat_resource dat
stub delay
stub fd2_execute_summon_spell_cast
stub fd2_execute_special_attack_skill
stub fd2_render_mini_char_status_panel_by_team
stub fd2_rle_blit_sprite
stub fd2_rle_blit_with_palette_remap
stub fd2_blit_rectangle
stub fd2_blit_indexed_sprite
stub fd2_play_char_intro_slide_in_anim
stub fd2_play_figani_animation_loop
stub fd2_play_palette_fade_to_black
stub fd2_play_palette_fade_in
stub fd2_play_sfx_with_handle
stub fd2_play_sfx_sample_from_bank
stub fd2_wait_n_bios_ticks
stub fd2_restore_map_sprite_cache_from_tmp
stub fd2_composite_battle_frame
stub cos eax=0
stub sin eax=0
maxsteps 20000000
```
