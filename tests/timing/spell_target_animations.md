# x

```timing
snapshots idle 2
call fd2_animate_spell_projectile_paths
call fd2_show_damage_number 123 0x69 0
call fd2_animate_spell_projectile_paths
call fd2_animate_spell_impact_per_target 0 0x0D 3 buf2
call fd2_animate_spell_impact_per_target 0 0x09 1 buf2
call fd2_animate_spell_impact_per_target 0 0x19 1 buf2
call fd2_animate_spell_impact_per_target 0 0x16 0 buf2
marker delay
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
stub fd2_composite_battle_frame
stub fd2_play_sfx_with_handle
track fd2_animate_spell_projectile_paths drv mem:data_fd2_battle_spell_aoe_count_and_fx_queue_idx+0:4
track fd2_animate_spell_impact_per_target arg1:v arg2:v
epilogue fd2_animate_spell_projectile_paths
allocation fd2_animate_spell_impact_per_target
```
