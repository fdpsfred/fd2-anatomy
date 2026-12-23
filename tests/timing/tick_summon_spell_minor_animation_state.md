# 咒殺術施放演出處理函式的逐次呼叫計數

`fd2_tick_summon_spell_minor_animation_state(caster_unit_id, sprite_sheet, dst_origin, dst_stride, phase)`（`src/anim/anisummn.c`，原版 0x275D6）是法術施放演出處理表的第 9 項（咒殺術），`fd2_play_spell_cast_sequence` 每個畫格呼叫它兩次，畫完才把畫面拷到 VGA 並等 1 個 BIOS tick，所以是時序敏感的一般 C 函式。執行的指令取決於階段碼的低 byte（0x275E0）、隔次繪製的翻轉旗標（0x27617）、畫格計數（0x2769F、0x276B5、0x276D9、0x276DE），以及所畫精靈的命令串流。

驅動：從 CH02 待命快照直接呼叫。精靈表以 `dat` 從 FDOTHER.DAT 讀進測試緩衝區，是遊戲為這個法術載入的那一筆（`FDOTHER_SPELL_DEATH_CURSE_ENEMY_SPRITES`，44，31 個精靈）；目的是另一個測試緩衝區，列距 0x280 是呼叫者在繪圖階段推入的合成區列距（0x2ACFF）。

| 驅動呼叫 | 涵蓋 |
| --- | --- |
| 階段 0 | 清旗標、計數設 1，回傳 0x14 |
| 階段 1 兩次、7 兩次 | 旗標 0（畫精靈 0）與 1（不畫）各一次 |
| 階段 2、8、9 | 沒有處理的階段碼，走到最後回傳 0 |
| 階段 3、6 | 直接回傳畫格數 |
| 階段 4 | 每次都畫精靈 0 |
| 階段 5，計數 1、6、0x0F、0x10、0x24、0x2A、0x2B、0x3C | 不播音效、兩個音效各一次、推進後的計數在 0x10／0x11 與 0x2B／0x2C 兩個邊界的兩邊、一段最後一格（精靈 30） |
| 階段 0x100 | 高位不為 0 而低 byte 是 0：原版當成階段 0 |

計數以 `set` 直接寫入，都是一段 0x3C 畫格的演出中會出現的值（0x275F0 設 1，每格 0x276CC 加 1）。

`fd2_play_sfx_with_handle` 與 `fd2_play_sfx_sample_from_bank` 設為 `stub`：它們呼叫音效驅動，而這張快照沒有載入這個法術的音效庫；兩者沒有回傳值，本函式也不讀它們留下的狀態。`fd2_blit_indexed_sprite` 照常執行並計入。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `caster_unit_id` | 不列入 | 函式不讀 |
| `sprite_sheet`、`dst_origin` | 位址記號 | 原樣傳給繪圖函式；內容兩邊來自同一個檔案 |
| `dst_stride`、`phase` | 值 | 列距原樣傳出；階段碼決定分支 |
| 翻轉旗標、畫格計數 | 各 1 byte | 0x27617 的分支；0x2767B 選精靈，0x2769F-0x276E1 的分支 |

```timing
snapshots idle 2
dat fd2_game_files/FDOTHER.DAT 44 buf0
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 0
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 1
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 1
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 2
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 3
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 4
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
set data_fd2_battle_summon_minor_anim_state5_frame_counter 0x06
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
set data_fd2_battle_summon_minor_anim_state5_frame_counter 0x0F
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
set data_fd2_battle_summon_minor_anim_state5_frame_counter 0x24
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
set data_fd2_battle_summon_minor_anim_state5_frame_counter 0x2A
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
set data_fd2_battle_summon_minor_anim_state5_frame_counter 0x3C
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 5
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 6
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 7
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 7
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 8
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 9
call fd2_tick_summon_spell_minor_animation_state 0 buf0 buf1 0x280 0x100
stub fd2_play_sfx_with_handle
stub fd2_play_sfx_sample_from_bank
track fd2_tick_summon_spell_minor_animation_state arg0:x arg1:a arg2:a arg3:v arg4:v mem:data_fd2_battle_summon_minor_anim_alternating_blit_toggle+0:1 mem:data_fd2_battle_summon_minor_anim_state5_frame_counter+0:1
```
