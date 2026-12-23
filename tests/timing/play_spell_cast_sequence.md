# 法術演出的逐次呼叫計數（命中）

`fd2_play_spell_cast_sequence(caster_idx, spell_id, target_count, target_ids)`（`src/anim/anispell.c`，原版 0x2A6BD）是時序敏感的一般 C 函式：死亡之咒的施法者滑出 11 個畫格（0x2AB54-0x2ABEC）與滑回 8 個畫格（0x2B27A-0x2B309）之間沒有任何等待，其餘每個畫格以 `fd2_wait_n_bios_ticks(1)` 做相對等待。未命中的路徑由 `play_spell_cast_sequence_miss.md` 負責。

驅動：從 CH02 待命快照直接呼叫。目標清單放在 `data_fd2_battle_combat_speech_bubble_pos_pairs`，本函式與它呼叫的函式都不讀寫這個全域；內容是快照中真實的單位 12、20、2。

- 施法者是敵方單位 11，法術 0～9 各一次，目標數輪流 1、2、3；再以單位 1（不是敵方）施放法術 0～8，目標數錯開。不是敵方的施法者不放法術 9：精靈表編號陣列（框架 +0xBC）只設定 0～8 項，遊戲中也只有敵方會用。
- 第一次呼叫時測試緩衝區 1 全是 0，施法精靈表的前兩個 byte 是 0，走 0x2AA4C 改載攻擊姿勢表的分支；之後放入 FIGANI.DAT 第 96 筆，走 0x2AA4A 跳過的分支。
- 每次先寫入亂數種子，讓階段處理函式與震動方向（0x2AF40-0x2AF58）兩邊從相同的亂數開始。
- 法術 0x18、0x1C、0x1F、0x20 各一次：兩個轉交分支（0x2A7B3-0x2A800）與它們的邊界。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`、`delay`（`marker`） | 無 | 等 BIOS tick（0x2ACBC、0x2AFC4、0x2B1E4、0x2B3F6、0x2B5A6）與以 INT 21h 讀時間忙等（0x2ABF3） |
| `malloc`、`free` | `malloc` 回傳測試緩衝區 0 | 0x2A94E、0x2A964、0x2B56E 的配置。內容只交給 `memset`（0x2A976，長度固定）與不執行的繪圖函式 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1 | 檔案 I/O（0x2A91C-0x2AAE0、0x2B592）。本函式只讀施法精靈表的前兩個 byte（0x2AA45、0x2ABFB） |
| `cos`、`sin` | `EAX` 設為 0 | 轟雷術的階段處理函式呼叫，以 `FCOS`、`FSIN` 計算，模擬器沒有實作；結果只決定精靈座標（`summon_anim_variant_c_radial.md`） |
| `fd2_calc_magic_damage` | 回傳 40，把清單中三個單位的 HP 寫成 1、0、5 | 0x2B114。本函式只從它得到兩件事：回傳值是否為 0（0x2B11C）與目標的 HP（0x2B128）。HP 只進算術與寫回，不影響路徑。它屬於別的單位，而且重建版的指令數與原版不同：原版先把整張職業抗性表複製到堆疊（0x1C76E-0x1C77A） |
| `fd2_step_figani_pose_animation` | 無 | 沒有回傳值；它推進的兩個全域本函式與照常執行的函式都不讀。它屬於別的單位，每次呼叫的指令數與原版不同（原版 0x2B9ED-0x2B9FE 先歸零再換姿勢） |
| `fd2_execute_summon_spell_cast`、`fd2_execute_special_attack_skill` | 無 | 0x2A7CE、0x2A7FB 轉交後就結束，屬於別的單位 |
| `fd2_flash_char_hit_sprite`、`fd2_rle_blit_sprite`、`fd2_rle_blit_with_palette_remap`、`fd2_blit_rectangle`、`fd2_blit_indexed_sprite`、`fd2_play_char_intro_slide_in_anim`、`fd2_play_figani_animation_loop`、`fd2_play_palette_fade_to_black`、`fd2_play_palette_fade_in`、`fd2_restore_portrait_cache_from_tmp`、`fd2_composite_battle_frame` | 無 | 屬於別的單位的繪圖函式，本函式不用回傳值，計數各由自己的規格負責 |
| `fd2_play_sfx_with_handle`、`fd2_play_sfx_sample_from_bank` | 無 | 音效（0x2B4D7 與階段處理函式），不用回傳值 |

`fd2_read_tile_attribute_at_pos`、`fd2_check_char_is_flying`、`fd2_resolve_terrain_for_aoe_targets`、`fd2_advance_rng_state`、`fd2_animate_spell_hit_cinematic`、十個階段處理函式與 `memset` 照常執行並計入。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_spell_cast_sequence` | 施法者、法術、目標數與第幾個驅動呼叫 | 前三個是決定路徑的參數；第 4 個參數是位址，每次都指向同一份目標清單。亂數種子與測試緩衝區由每個驅動呼叫之前的 `set`、`dat` 決定，兩邊同一序號相同 |

```timing
snapshots idle 2
set data_fd2_battle_combat_speech_bubble_pos_pairs 0x0C 0x14 0x02 0x00     # the target list
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 0 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
dat fd2_game_files/FIGANI.DAT 96 buf1     # form 32, 4 poses
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 0 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 1 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 2 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 3 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 4 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 11 5 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 11 6 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 11 7 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 11 8 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 11 9 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 0 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 1 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 2 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 1 3 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 4 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 5 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 6 2 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 7 3 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x85 0x58
call fd2_play_spell_cast_sequence 1 8 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x00 0x00
call fd2_play_spell_cast_sequence 1 24 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x01 0x00
call fd2_play_spell_cast_sequence 1 28 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x3B 0x03
call fd2_play_spell_cast_sequence 1 31 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
set data_fd2_shared_rng_seed 0x49 0xA6
call fd2_play_spell_cast_sequence 1 32 1 &data_fd2_battle_combat_speech_bubble_pos_pairs
marker fd2_wait_n_bios_ticks
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub cos eax=0
stub sin eax=0
stub fd2_calc_magic_damage eax=40 *data_fd2_battle_runtime_char_array_ptr+0x400=0100 *data_fd2_battle_runtime_char_array_ptr+0x680=0000 *data_fd2_battle_runtime_char_array_ptr+0xE0=0500
stub fd2_step_figani_pose_animation
stub fd2_execute_summon_spell_cast
stub fd2_execute_special_attack_skill
stub fd2_flash_char_hit_sprite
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
stub fd2_restore_portrait_cache_from_tmp
stub fd2_composite_battle_frame
track fd2_play_spell_cast_sequence arg0:v arg1:v arg2:v drv
```
