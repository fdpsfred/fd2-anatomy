# fd2_execute_special_attack_skill

判斷者：agent

## 輸入

- 第 1 個參數（施法者索引 `caster_idx`，EBP；0x27805-0x27815 與 0x279CC-0x279DC 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`，無號）：0、1、2。函式讀它的 `ap`（+0x48，MOVSX 有號，0x2781E）、座標（+0、+1，0x27849、0x27855）與 `form_id`（+7，0x279DC）。單位 1、2 的 `ap` 以 `patch` 改寫：單位 1 是 0xFFF0（−16，檢查 MOVSX 與有號 `IDIV 10` 對負值向零截斷，基礎傷害為負），單位 2 是 0x7FFF（乘 0x14 仍在 32 位元內，基礎傷害大到打倒目標）；單位 0 用快照的值。
- 第 2 個參數（法術編號 `spell_id`，0x277B5、0x277CC、0x277E3、0x27982、0x27AA3、0x27B85、0x27C6D 比相等）：0x18、0x1C、0x1D、0x1E、0x1F，就是唯一呼叫者 fd2_play_spell_cast_sequence 會傳入的值；四種倍率、0x1C 的 8 段扣血與其他法術的 1 段都走到。
- 第 3 個參數（目標數 `n_targets`，0x27A9A、0x27B34、0x27E77 的有號比較；也傳給 fd2_resolve_terrain_for_aoe_targets，它先減 1 再以 `JL` 判斷）：0、1、3、0xFFFFFFFF。0 與負值讓三個迴圈都不執行（0x27AA1 的 `JL`、0x27B3B 的 `JGE`、0x27E7E 的 `JL` 有號）；3 走完測試緩衝區的三個目標。0x80000000 不取：fd2_resolve_terrain_for_aoe_targets 減 1 後變成 0x7FFFFFFF，迴圈會讀到緩衝區之外（0x2B60B），兩邊都跑不到返回，比不出結果；負值的有號判斷由 0xFFFFFFFF 涵蓋。
- 第 4 個參數（目標索引 byte 陣列 `target_idx_buf`，0x27A43-0x27A51、0x27BAF-0x27BBD、0x27BEA-0x27BF8、0x27D51-0x27D5F 以 `[基底+i]` 逐 byte 讀，0x279B8 讀第 0 項）：測試緩衝區 `buf3`，內容 0x0B、0x0C、0x14。呼叫者傳的是目標索引陣列的位址，函式只逐 byte 讀它，以緩衝區代替不改變受測的計算。
  - 單位 0x0C 的 `hp_current`（+0x40）改成 1：fd2_apply_damage_and_award_xp 的回傳大於攻擊前 HP，走 0x27C4D 的截斷。
  - 單位 0x14 的 `dp`（+0x4A）改成 0x7FFF：0x27C31 的 `base_damage - dp` 為負，fd2_apply_damage_and_award_xp 收到負的傷害（它的規格涵蓋負值），實際傷害為負，命中畫格的 `hp_before - hits * applied_damage / damage_steps`（0x27D1C-0x27D42，有號 `IDIV`）以負值計算。
  - 單位 0x0B 用快照的值。
- 亂數：fd2_apply_damage_and_award_xp（0x27C35）每個目標抽一次；種子 0、1 讓浮動部分取兩個不同的值。
- 起始快照：CH02（0～10 是玩家與 NPC、11～20 是敵方）與 CH26（16～20 是敵方，有四位數 HP 的單位，同一組參數會出現沒打倒的情形）的戰場起點。施法者與目標的 `form_id` 依快照，各自從真實的 FIGANI.DAT 載入姿勢表，命中姿勢的個數（決定扣血的次數）與保持的 tick 數取自遊戲資料。
- 照常執行的 callee（計算或寫入要比對的狀態）：fd2_read_tile_attribute_at_pos（0x27859，寫 `caster_tile`）、fd2_resolve_terrain_for_aoe_targets（0x27874）、fd2_apply_damage_and_award_xp（0x27C35，寫 HP 與經驗值）、fd2_step_figani_pose_animation（0x27BE2、0x27DEB，推進目標姿勢表的計數並畫進合成工作區）、`memset`（0x27970、0x27B4F、0x27FA7）。
- 替身（每個都只畫面、調色盤、音效、等待或讀檔，不寫本函式之後讀的位置；回傳值有用到的只有載入與配置兩類，由工具提供）：
  - `malloc`（0x27943、0x27959、0x27F50）：`alloc`。
  - `free`（0x2775B、0x27769、0x27777、0x27E61、0x27E87-0x27F1A 的 11 次、0x27F43）：配置區的區塊不是 Watcom 堆積的區塊。釋放的對象與順序由替身呼叫的比對涵蓋（含原版重複釋放的 `caster_bg`）。
  - fd2_load_dat_resource（0x2788B、0x278A9、0x278C5、0x278FD、0x27917、0x27931、0x279F5、0x27A14、0x27A81、0x27F7A）：`dat`，從 `fd2_game_files/` 取出真實資源；這是待補第 2 層登記的那個 callee。
  - fd2_load_figani_sfx_bank（0x27A24）：讀 FDOTHER 的音效庫。不寫 `eax=`，回傳值是呼叫時的 EAX（剛載入的 `cast_sheet`），兩邊相同；之後只當 fd2_play_sfx_with_handle 的參數與 0x27F34 的非 0 判斷、`free` 的對象。
  - fd2_flash_char_hit_sprite（0x2797A、0x279C4、0x27D6A）：把狀態小面板畫進 `screen_buf`。
  - fd2_rle_blit_sprite（0x27999、0x279B0）、fd2_blit_rectangle（0x27B7D、0x27DB7、0x27E2B）、fd2_blit_indexed_sprite（0x27E09）：畫面複製與繪製。
  - fd2_animate_bg_scroll_right_transition（0x27BC1）、fd2_play_char_intro_slide_in_anim（0x27ADA）、fd2_play_figani_animation_loop（0x27B11）：過場動畫。
  - fd2_play_palette_fade_to_black（0x27A31、0x27F96）、fd2_play_palette_fade_in（0x27FB9）：調色盤淡出淡入。
  - fd2_play_sfx_with_handle（0x27CF1、0x27F2C）：音效。
  - fd2_wait_n_bios_ticks（0x27E35、0x27F8E）：等待 BIOS tick。
  - fd2_restore_portrait_cache_from_tmp（0x27F87）：從暫存檔讀回頭像快取。
  - fd2_composite_battle_frame（0x27FB1）：合成並送出戰場畫面。
  替身的參數不在比對之內（呼叫順序在），各參數由靜態 review 對照。
- 堆積擁有者與指標欄位：函式讀出並當基底的堆積指標全域 `data_fd2_battle_runtime_char_array_ptr`（0x2780F、0x279D6、0x27A5E、0x27C06）、`data_fd2_tile_event_data_table_ptr`（0x27F5D），以及被釋放或改寫的 `data_fd2_portrait_sprite_cache`、`data_fd2_graphics_work_area_ptr`、`data_fd2_battle_scene_tile_gfx_ptr`，與 callee 讀的 `data_fd2_battle_tile_map_ptr`、`data_fd2_tile_attribute_flags_buffer_ptr`（fd2_read_tile_attribute_at_pos）。
- 回傳值：沒有（0x27FB9 之後不設定 EAX），`returns void`。結果是目標的 HP 與經驗值、亂數種子、各全域指標與 `data_fd2_battle_special_cinematic_bg_layers`、`data_fd2_audio_figani_sfx_bank_buf_ptr` 的寫入，由遊戲資料寫入的比對涵蓋。

每章 3 × 5 × 4 × 2 = 120 次執行。

```emu
function fd2_execute_special_attack_skill
returns void
snapshots 2,26
arg 0-2
arg 0x18,0x1C,0x1D,0x1E,0x1F
arg 0,1,3,0xFFFFFFFF
arg buf
seed 0-1
patch buf3+0=0b0c14                                            # targets: units 0x0B, 0x0C, 0x14
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x98=f0ff        # unit 1: ap = -16
patch *data_fd2_battle_runtime_char_array_ptr+0xe8=ff7f        # unit 2: ap = 0x7FFF
patch *data_fd2_battle_runtime_char_array_ptr+0x400=0100       # unit 0x0C: hp_current = 1
patch *data_fd2_battle_runtime_char_array_ptr+0x68a=ff7f       # unit 0x14: dp = 0x7FFF
stub malloc alloc
stub free
stub fd2_load_dat_resource dat
stub fd2_load_figani_sfx_bank
stub fd2_flash_char_hit_sprite
stub fd2_rle_blit_sprite
stub fd2_blit_rectangle
stub fd2_blit_indexed_sprite
stub fd2_animate_bg_scroll_right_transition
stub fd2_play_char_intro_slide_in_anim
stub fd2_play_figani_animation_loop
stub fd2_play_palette_fade_to_black
stub fd2_play_palette_fade_in
stub fd2_play_sfx_with_handle
stub fd2_wait_n_bios_ticks
stub fd2_restore_portrait_cache_from_tmp
stub fd2_composite_battle_frame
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
