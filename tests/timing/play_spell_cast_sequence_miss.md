# 法術演出的逐次呼叫計數（未命中）

`fd2_play_spell_cast_sequence`（`src/anim/anispell.c`，原版 0x2A6BD）在 `fd2_calc_magic_damage` 回傳 0 時，受擊段的每個畫格走 0x2AF61-0x2AF94：目標不震動、不染色，HP 也不下降。一份規格中替身的回傳值是固定的，所以與命中的 [`play_spell_cast_sequence.md`](play_spell_cast_sequence.md) 分成兩份；時序敏感的理由見該檔。

驅動：從 CH02 待命快照直接呼叫，目標清單與輪流使用的五個亂數種子同 `play_spell_cast_sequence.md`。

- 敵方單位 11 施放法術 0～9 各一次，目標數輪流 2、3、1；單位 1（我方）施放法術 0～8 各一次，目標都只有一個。
- 測試緩衝區 1 在第一次呼叫之前就放入 FIGANI.DAT 第 96 筆，所以每次都由 0x2AA4A 跳過改載攻擊姿勢表的分支。
- 種子只供電擊術與落雷術的階段處理函式選精靈編號（0x26A55、0x26BC8、0x26C7F、0x26D85）；未命中時本函式自己不取亂數。
- 這份規格沒有走到、由 `play_spell_cast_sequence.md` 走到的情形：改載攻擊姿勢表（0x2AA4C）、兩個轉交分支（0x2A7B8、0x2A7E5），以及我方施法時換下一個目標的演出（`fd2_animate_spell_hit_cinematic` 的 0x2BA73 跳躍）。
- 兩份都沒有走到的情形：施法者或目標會飛時改用章節預設地形的分支（0x2A8D8-0x2A8DA、0x2B645-0x2B647），因為施法者與目標都不會飛。
- 效果精靈表也以這個 4 個姿勢的緩衝區代替。炎龍術的 `fd2_tick_sprite_animation_step` 依精靈表的停留格數推進（0x2677B-0x26790），編號 4 以上會讀到位移表之外，因此炎龍術的效果動畫推進與遊戲中不同；兩邊讀到的內容相同，仍可比對。

不執行的函式與理由、照常執行並計入的函式同 [`play_spell_cast_sequence.md`](play_spell_cast_sequence.md)，只有下列兩項不同：

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_calc_magic_damage` | 回傳 0，不改 HP | 0x2B114。原版沒有命中時也是回傳 0、不改 HP（0x1C816）。本函式只從它得到回傳值是否為 0（0x2B11C）與目標的 HP（0x2B128），未命中時 HP 只是原值寫回（0x2B13A） |
| `fd2_execute_summon_spell_cast`、`fd2_execute_special_attack_skill` | 無 | 這份規格只施放法術 0～9，不會呼叫到它們 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_spell_cast_sequence` | 施法者、法術、目標數與第幾個驅動呼叫 | 前三個是決定路徑的參數；第 4 個參數是位址，每次都指向同一份目標清單。亂數種子與測試緩衝區由驅動呼叫之前的 `set`、`dat` 決定，兩邊同一序號相同 |

```timing
snapshots idle 2
set data_fd2_battle_combat_panel_pos_pair 0x0C 0x14 0x02 0x00     # the target list
dat fd2_game_files/FIGANI.DAT 96 buf1     # form 32, 4 poses
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 0 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 1 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 2 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 3 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 4 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 5 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 6 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 7 3 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 8 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 9 2 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 0 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 1 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 2 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 3 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 1 4 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 5 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 6 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 7 1 &data_fd2_battle_combat_panel_pos_pair
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 8 1 &data_fd2_battle_combat_panel_pos_pair
marker fd2_wait_n_bios_ticks
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub cos eax=0
stub sin eax=0
stub fd2_calc_magic_damage eax=0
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
