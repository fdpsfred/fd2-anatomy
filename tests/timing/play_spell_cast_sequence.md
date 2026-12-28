# 法術演出的逐次呼叫計數（命中）

`fd2_play_spell_cast_sequence(caster_idx, spell_id, target_count, target_ids)`（`src/anim/anispell.c`，原版 0x2A6BD）是時序敏感的一般 C 函式。咒殺術的施法者滑出的 11 個畫格（0x2AB54-0x2ABE9）與滑回的 8 個畫格（0x2B27A-0x2B309）彼此之間沒有任何等待，快慢完全取決於指令數。本函式其餘的畫格畫完才以 `fd2_wait_n_bios_ticks(1)` 從當時的 tick 起算等待，所以繪圖花的時間會加進畫格長度；只有最後一格（0x2B4C5）之後是釋放、重新載入資源，再等 8 個 tick（0x2B5A6）。未命中的路徑由 `play_spell_cast_sequence_miss.md` 負責。

驅動：從 CH02 待命快照直接呼叫。目標清單放在 `data_fd2_battle_combat_panel_pos_pair`，這裡只借用它的空間：遊戲中只有 `fd2_animate_combat_panels_open` 直接引用它，其他函式都從這個函式回傳的位址讀取，而這份規格不會呼叫到這個函式，本函式只經由第 4 個參數讀它。清單的內容是快照中真實的單位 12、20（敵方）與 2（我方）。

- 第一次呼叫是單位 1（我方）施放法術 0；接著由敵方單位 11 施放法術 0～9 各一次，目標數輪流 1、2、3；再由單位 1 施放法術 0～8 各一次，目標數錯開。不是敵方的施法者不放法術 9：精靈表編號陣列（框架 +0xBC）只設定 0～8 項，遊戲中也只有敵方單位會用這個法術。
- 第一次呼叫時測試緩衝區 1 全是 0，施法精靈表的前兩個 byte 是 0，走 0x2AA4C 改載攻擊姿勢表的分支；之後放入 FIGANI.DAT 第 96 筆，由 0x2AA4A 跳過改載。
- 每次先寫入亂數種子，讓階段處理函式與震動方向（0x2AF40-0x2AF58）兩邊從相同的亂數開始。
- 法術 0x18、0x1C、0x1F、0x20 由單位 1 各施放一次，走兩個轉交分支（0x2A7B3-0x2A800）：0x20 以上轉交召喚，0x18 與 0x1C～0x1F 轉交劍技。
- 沒有走到的情形：施法者或目標會飛時改用章節預設地形的分支（0x2A8D8-0x2A8DA 與 `fd2_resolve_terrain_for_aoe_targets` 的 0x2B645-0x2B647），因為 CH02 快照中沒有會飛的單位。
- 效果精靈表的替身只有 4 個姿勢，所以炎龍術的效果動畫推進與遊戲中不同，說明見 [`play_spell_cast_sequence_miss.md`](play_spell_cast_sequence_miss.md)。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`、`delay`（`marker`） | 無 | 等 BIOS tick（0x2ACBC、0x2AFC4、0x2B1E4、0x2B3F6、0x2B5A6，以及 `fd2_animate_spell_hit_cinematic` 的 0x2BB19、0x2BC26）與反覆呼叫 INT 21h 的忙等（0x2ABF3） |
| `malloc`、`free` | `malloc` 回傳測試緩衝區 0 | 0x2A94E、0x2A964、0x2B56E 的配置。前兩塊的內容只由 `memset`（0x2A976，長度固定）與不執行的繪圖函式讀寫，第三塊只存進全域 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1 | 檔案 I/O（0x2A91C-0x2AAE0、0x2B592）。本函式只讀施法精靈表的前兩個 byte（0x2AA45、0x2AC02）；`fd2_animate_spell_hit_cinematic`、`fd2_step_figani_pose_animation` 與炎龍術的 `fd2_tick_sprite_animation_step` 也會從精靈表讀姿勢數、位移或停留格數。各種精靈表在這裡都是同一個緩衝區，兩邊內容相同 |
| `cos`、`sin` | `EAX` 設為 0 | 只有轟雷術的階段處理函式呼叫，理由見 [`summon_anim_variant_c_radial.md`](summon_anim_variant_c_radial.md) |
| `fd2_calc_magic_damage` | 回傳 40，把清單中三個單位的 HP 寫成 1、0、5 | 0x2B114。本函式只從它得到兩件事：回傳值是否為 0（0x2B11C）與目標的 HP（0x2B128）。HP 只進算術與寫回，不影響路徑 |
| `fd2_execute_summon_spell_cast`、`fd2_execute_special_attack_skill` | 無 | 0x2A7CE、0x2A7FB 轉交後本函式就結束 |
| `fd2_render_mini_char_status_panel_by_team`、`fd2_rle_blit_sprite`、`fd2_rle_blit_with_palette_remap`、`fd2_blit_rectangle`、`fd2_blit_indexed_sprite`、`fd2_play_char_intro_slide_in_anim`、`fd2_play_figani_animation_loop`、`fd2_play_palette_fade_to_black`、`fd2_play_palette_fade_in`、`fd2_restore_map_sprite_cache_from_tmp`、`fd2_composite_battle_frame` | 無 | 繪圖、調色盤淡入淡出與讀回地圖小圖快取，本函式不用它們的回傳值，也不讀它們畫出的內容 |
| `fd2_play_sfx_with_handle`、`fd2_play_sfx_sample_from_bank` | 無 | 音效（0x2B4D7 與階段處理函式），不用回傳值 |

`fd2_read_tile_attribute_at_pos`、`fd2_check_char_is_flying`、`fd2_resolve_terrain_for_aoe_targets`、`fd2_advance_rng_state`、`fd2_animate_spell_hit_cinematic`、`fd2_step_figani_pose_animation`、十個階段處理函式、炎龍術用的 `fd2_tick_sprite_animation_step`、轟雷術用的 `__CHP`、C 函式入口的 `__CHK` 與 `memset` 照常執行並計入。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_spell_cast_sequence` | 施法者、法術、目標數與第幾個驅動呼叫 | 前三個是決定路徑的參數；第 4 個參數是位址，每次都指向同一份目標清單。亂數種子與測試緩衝區由每個驅動呼叫之前的 `set`、`dat` 決定，兩邊同一序號相同 |

```timing
snapshots idle 2
set data_fd2_battle_combat_panel_pos_pair 0x0C 0x14 0x02 0x00     # the target list
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 0 1 &data_fd2_battle_combat_panel_pos_pair
dat fd2_game_files/FIGANI.DAT 96 buf1     # form 32, 4 poses
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 0 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 1 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 2 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 3 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 4 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 5 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 6 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 7 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 8 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 9 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 0 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 1 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 2 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 1 3 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 4 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 5 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 6 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 7 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 1 8 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 24 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 28 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 31 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 32 1 &data_fd2_battle_combat_panel_pos_pair
marker fd2_wait_n_bios_ticks
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub cos eax=0
stub sin eax=0
stub fd2_calc_magic_damage eax=40 *data_fd2_battle_runtime_char_array_ptr+0x400=0100 *data_fd2_battle_runtime_char_array_ptr+0x680=0000 *data_fd2_battle_runtime_char_array_ptr+0xE0=0500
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
stub fd2_restore_map_sprite_cache_from_tmp
stub fd2_composite_battle_frame
track fd2_play_spell_cast_sequence arg0:v arg1:v arg2:v drv
```
