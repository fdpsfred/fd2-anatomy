# fd2_execute_special_attack_skill

這份規格是 `tools/emu/` 的驗收輸入：確認過場類的計算類函式能以替身在兩邊跑到返回並比對。它不是逐函式改寫時的判斷者紀錄（`rebuild_info/records/emulation/`）：輸入範圍只取到能跑通的最小集合，替身的取捨也沒有逐一依 asm 論證，這個函式自己的單位改寫時要另寫。

輸入：CH02 戰場起點；施法者 0～1 × 必殺技 0x1C、0x1D × 一個目標（單位 11，以 `patch buf3+0` 放進目標陣列）× 種子 0，共 4 次執行，每次約 11 萬步。

替身：`malloc` 由工具配置、`fd2_load_dat_resource` 由工具載入真實的 DAT 資源、`free` 與畫面、調色盤、音效、等待 BIOS tick、讀 FDICON 的 callee 直接返回。計算 HP 的 fd2_apply_damage_and_award_xp、fd2_read_tile_attribute_at_pos、fd2_resolve_terrain_for_aoe_targets、fd2_step_figani_pose_animation 與 `memset` 照常執行。堆積擁有者與指標欄位是函式讀到的堆積指標全域。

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
stub fd2_flash_char_hit_sprite
stub fd2_load_figani_sfx_bank
stub fd2_play_char_intro_slide_in_anim
stub fd2_play_figani_animation_loop
stub fd2_play_palette_fade_in
stub fd2_play_palette_fade_to_black
stub fd2_play_sfx_with_handle
stub fd2_restore_portrait_cache_from_tmp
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
owner data_fd2_portrait_sprite_cache
pointer data_fd2_portrait_sprite_cache+0
owner data_fd2_tile_attribute_flags_buffer_ptr
pointer data_fd2_tile_attribute_flags_buffer_ptr+0
owner data_fd2_tile_event_data_table_ptr
pointer data_fd2_tile_event_data_table_ptr+0
maxsteps 20000000
```
