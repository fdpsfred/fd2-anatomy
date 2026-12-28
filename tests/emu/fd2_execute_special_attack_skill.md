# fd2_execute_special_attack_skill

這份規格是 `tools/emu/` 的驗收輸入，用來確認過場類的計算類函式能以替身在兩邊都執行到返回，並且比對得出結果。輸入只取能跑通的最小集合，不能當這個函式（0x276EC）的關卡規格。關卡用的是 [`rebuild_info/records/emulation/fd2_execute_special_attack_skill.md`](../../rebuild_info/records/emulation/fd2_execute_special_attack_skill.md)，那一份的輸入範圍較大，並依 asm 說明輸入怎麼取。

輸入：從 CH02 戰場起點出發，施法者取單位 0、1，劍技取 0x1C（淒煌斬）、0x1D（熾炎刀），目標只有單位 11 一個（以 `patch buf3+0` 寫進目標陣列），種子取 0，共 4 次執行，每次約 11 萬步。

替身與堆積擁有者、指標欄位都和關卡用的規格相同，每個替身的呼叫位址與不影響比對的理由見那一份：

- `malloc` 由工具配置記憶體，`fd2_load_dat_resource` 由工具載入真實的 DAT 資源。
- 其餘替身直接返回：`free`，畫面、調色盤、音效與等待 BIOS tick 的函式，從 `FDOTHER.DAT` 載入音效庫的 `fd2_load_figani_sfx_bank`，以及從 `FD2.TMP` 讀回地圖小圖快取的 `fd2_restore_map_sprite_cache_from_tmp`。
- 照常執行的是：計算傷害並改寫 HP 的 `fd2_apply_damage_and_award_xp`、`fd2_read_tile_attribute_at_pos`、`fd2_resolve_terrain_for_aoe_targets`、`fd2_step_figani_pose_animation` 與 `memset`。
- 堆積擁有者與指標欄位，是函式本身和照常執行的 callee 會讀到的堆積指標全域。

```emu
function fd2_execute_special_attack_skill
returns void
snapshots 2
arg 0-1
arg 0x1C-0x1D
arg 1
arg buf
patch buf3+0=0b
stub malloc alloc
stub free
stub fd2_load_dat_resource dat
stub fd2_animate_bg_scroll_right_transition
stub fd2_blit_indexed_sprite
stub fd2_blit_rectangle
stub fd2_composite_battle_frame
stub fd2_render_mini_char_status_panel_by_team
stub fd2_load_figani_sfx_bank
stub fd2_play_char_intro_slide_in_anim
stub fd2_play_figani_animation_loop
stub fd2_play_palette_fade_in
stub fd2_play_palette_fade_to_black
stub fd2_play_sfx_with_handle
stub fd2_restore_map_sprite_cache_from_tmp
stub fd2_rle_blit_sprite
stub fd2_wait_n_bios_ticks
seed 0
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
owner data_fd2_tile_attribute_table_ptr
pointer data_fd2_tile_attribute_table_ptr+0
owner data_fd2_chapter_battle_setup_ptr
pointer data_fd2_chapter_battle_setup_ptr+0
maxsteps 20000000
```
