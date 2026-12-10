# 施法前效果的逐次呼叫計數

```timing
snapshots idle 2
call fd2_play_variant_b_slide_pre_effect 1 2
call fd2_play_variant_b_slide_pre_effect 8 4
call fd2_play_rising_pre_cast_effect 0 0xf 10
call fd2_play_rising_pre_cast_effect 0 0x1e 0x10
marker delay
stub malloc eax=buf0
stub free
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_composite_battle_frame
stub fd2_render_circle_anim_row
stub fd2_render_filled_circle_band_anim
track fd2_play_variant_b_slide_pre_effect arg0:v arg1:v
track fd2_play_rising_pre_cast_effect arg0:v arg1:v arg2:v
epilogue fd2_play_rising_pre_cast_effect
```
