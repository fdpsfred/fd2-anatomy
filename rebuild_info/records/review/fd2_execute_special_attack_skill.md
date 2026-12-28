# fd2_execute_special_attack_skill

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000276ec-00027700 | src/spell/spellcin.c:1000-1037 | 行為相同 | 入口 `PUSH 0x100`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,0xCC` 配置框架。框架位置以 `SUB ESP,0xCC` 之後的 ESP 為 0 計（入口 ESP = 框架 +0xDC）。原版的版面：+0～+0x77 `target_sheets`、+0x78～+0x7F `caster_tile`、+0x80～+0x87 區域陣列 `shake_x`（6 byte，佔 8 byte）、+0x88 `caster_bg`、+0x8C `caster_idle_sheet`、+0x90 `platform`、+0x94 `base_damage`、+0x98 `target_bg`、+0x9C `applied_damage`、+0xA0 `hp_before`、+0xA4 `unit`、+0xA8 `composite`、+0xAC `screen_buf`、+0xB0 `i`、+0xB4 `cast_sheet`、+0xB8 `frame_idx`、+0xBC `palette_op`，byte `shake_step` +0xC0、`hits` +0xC4、`damage_steps` +0xC8。重建版除了三個 byte 變數的位置互換（`damage_steps` +0xC0、`shake_step` +0xC4、`hits` +0xC8），其餘相同；三者都只以 byte 讀寫、各自只有一個位置，互換不改變行為。 cdecl，四個堆疊參數在入口 +4～+0x10（指令中的 `[ESP+0xE0]`～`[ESP+0xEC]`），呼叫者清除；`caster_idx` 載入 EBP，沒有回傳值。重建版的框架也是 0xCC、探測也是 0x100 |
| 00027707-00027728 | src/spell/spellcin.c:1010-1013 | 行為相同 | 框架 +0x90（`platform`）、+0x98（`target_bg`）、+0xB4（`cast_sheet`）、+0x8C（`caster_idle_sheet`）寫 0，就是四個宣告的初值；之後都以「上一次的緩衝區」傳給 fd2_load_dat_resource（0x2787F、0x2789D、0x27A08、0x279E9） |
| 00027733-00027740 | src/spell/spellcin.c:1021 | 行為相同 | `LEA EDI,[ESP+0x80]`、`MOV ESI,0x52549`、`MOVSD`、`MOVSW`：把 6 byte 初值 `00 04 09 0E 12 0E` 複製到框架 +0x80，就是區域陣列 `shake_x` 的初值 `{ 0, 4, 9, 14, 18, 14 }`（Ghidra 標籤 `data_fd2_battle_special_attack_shake_x_offset_table`，請求第 33 則）。重建版同樣在第一個呼叫之前以 MOVSD、MOVSW 從自己的 `_DATA` 複製 |
| 00027742-0002774a | src/spell/spellcin.c:1039-1040 | 行為相同 | byte `shake_step` 寫 0；`palette_op`（+0xBC）寫 −1＝`RLE_PALETTE_OP_PASSTHROUGH` |
| 00027755-0002777f | src/spell/spellcin.c:1042-1045 | 行為相同 | 依序 `free` `data_fd2_map_sprite_cache`（0x53A61）、`data_fd2_graphics_work_area_ptr`（0x53A49）、`data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D），每次 `ADD ESP,4`；再把 0x53A5D 寫 0 |
| 00027789-000277b3 | src/spell/spellcin.c:1047-1049 | 行為相同 | `i`（+0xB0）從 0 起，有號 `CMP 0x1E`／`JL`：`target_sheets[0..29]`（`[ESP+EAX*4]`）寫 0，30 次＝`SPECIAL_ATTACK_FIGANI_SLOT_COUNT`（比較寫成 `(int)` 常數，有號，與 `JL` 一致） |
| 000277b5-000277fa | src/spell/spellcin.c:1054-1062 | 行為相同 | `spell_id`（`[ESP+0xE4]`）依序與 0x18、0x1C、0x1D 比相等（`SPELL_DRAGON_BREAKER`、`SPELL_BLEAK_RADIANCE_SLASH`、`SPELL_BLAZING_BLADE`），倍率寫進 `i` 的位置 +0xB0：0xF、0x14、0xC，其他 0x12，即四個 `SPECIAL_ATTACK_MULTIPLIER_*` |
| 00027805-00027836 | src/spell/spellcin.c:1064-1065 | 行為相同 | `unit` = `data_fd2_battle_runtime_char_array_ptr`（0x53A45）+ `caster_idx`×0x50（SHL 2、ADD、SHL 4），存 +0xA4；`MOVSX` word +0x48（`ap`）`IMUL` `[+0xB0]`（`i`，倍率）取低 32 位元，`SAR EDX,31`／`IDIV 10` 有號除法，商存 +0x94＝`base_damage` |
| 0002783d-0002785e | src/spell/spellcin.c:1067 | 行為相同 | 由右而左推入 `&caster_tile`（+0x78，LEA 在推入前取）、`unit->pos_y`（+1，MOVZX）、`unit->pos_x`（+0，MOVZX），`unit` 每次從 +0xA4 重讀；呼叫 fd2_read_tile_attribute_at_pos（0x12E38），`ADD ESP,0xC`。callee 只寫 +0x78～+0x7F，不碰 `shake_x` |
| 00027861-0002787b | src/spell/spellcin.c:1068-1069 | 行為相同 | MOVZX 讀 +0x7E（`caster_tile.attr.cinematic_terrain`，tile_info +4 的 tile_attribute 再 +2）存 EDI＝`bg_id`；推入 `target_idx_buf`、`n_targets`，呼叫 fd2_resolve_terrain_for_aoe_targets（0x2B5E1），整個 EAX 存 ESI＝`terrain`（callee 回傳零擴展的 byte），`ADD ESP,8` |
| 0002787e-00027895 | src/spell/spellcin.c:1073-1074 | 行為相同 | fd2_load_dat_resource（0x111BA）參數 `data_fd2_string_resource_filename_bg_dat`（0x52381）、推入 EDI 後的 `[ESP+0x9C]`＝+0x98（`target_bg`，此時是 0）、`bg_id`；回傳存 EBX 與 +0x88＝`caster_bg`。這是第 2 層要換成替身的 callee，本函式第一次呼叫它在 0x2788B |
| 0002789c-000278b1 | src/spell/spellcin.c:1075-1076 | 行為相同 | 同一 callee，`data_fd2_string_resource_filename_tai_dat`（0x52393）、`platform`（+0x90）、`bg_id`；回傳存回 +0x90 |
| 000278b8-000278cf | src/spell/spellcin.c:1077-1078 | 行為相同 | 同一 callee，BG.DAT、`target_bg`（+0x98）、`terrain`（ESI）；回傳存 EDI 與 +0x98＝`target_bg` |
| 000278d6-00027939 | src/spell/spellcin.c:1080-1090 | 行為相同 | `data_fd2_battle_special_cinematic_bg_layers[0..2]`（0x5410B、0x5410F、0x54113）寫 0；以 BG.DAT 依序載入 `BG_SPECIAL_CINEMATIC_LAYER_0..2`（0、1、2），上一次的緩衝區分別是常數 0、`[0x5410F]`、`[0x54113]`（剛寫成 0），回傳寫回各自的元素 |
| 0002793e-00027975 | src/spell/spellcin.c:1092-1094 | 行為相同 | `malloc(0xFA00)`（`SCREEN_SIZE`）存 ESI 與 +0xAC＝`screen_buf`；`malloc(0x1F400)`（`COMPOSITE_AREA_SIZE`）存 +0xA8＝`composite`；`memset(screen_buf, 0, 0xFA00)` |
| 00027978-0002797f | src/spell/spellcin.c:1095 | 行為相同 | fd2_render_mini_char_status_panel_by_team（0x2A289）參數 `screen_buf`（ESI）、`caster_idx`（EBP） |
| 00027982-000279c9 | src/spell/spellcin.c:1096-1101 | 行為相同 | `spell_id` 等於 0x1C 時跳到 0x279A3：fd2_rle_blit_sprite（0x4E63D）參數 `target_bg`（EDI）、0、0x32、`screen_buf`、0x140（`SCREEN_PITCH`）、−1（`RLE_PALETTE_OP_PASSTHROUGH`），再以 `target_idx_buf[0]`（MOVZX）呼叫 fd2_render_mini_char_status_panel_by_team；不等於時同一 blit 用 `caster_bg`（EBX）。src 的 `!=` 先寫不等的一邊，區塊順序與原版相同 |
| 000279cc-000279e6 | src/spell/spellcin.c:1103-1104 | 行為相同 | `caster_idx`×0x50 加 0x53A45 的值，MOVZX 讀 +7（`form_id`），×3（SHL 2、SUB）存 EBX＝`sheet_id`（`FIGANI_SHEETS_PER_FORM`）。重建版索引乘積放在 EDX（`LEA EDX,[EAX+EBP]`、`SHL EDX,4`、`MOV EAX,[指標]`），原版放在 EAX（`ADD EAX,EBP`、`SHL EAX,4`、`MOV EDX,[指標]`），定址與結果相同；試過索引轉成 `int`，指令不變 |
| 000279e8-000279fd | src/spell/spellcin.c:1105-1106 | 行為相同 | fd2_load_dat_resource 參數 `data_fd2_string_resource_filename_figani_dat`（0x52388）、`caster_idle_sheet`（推入一個後的 `[ESP+0x90]`＝+0x8C）、`sheet_id`；回傳存回 +0x8C |
| 00027a04-00027a1c | src/spell/spellcin.c:1107-1109 | 行為相同 | `sheet_id + 2`（`FIGANI_SHEET_CAST`，`ADD EBX,2`），上一次的緩衝區 `cast_sheet`（+0xB4）；回傳存回 +0xB4 |
| 00027a23-00027a2c | src/spell/spellcin.c:1110 | 行為相同 | 以剛載入的 `cast_sheet`（EAX）呼叫 fd2_load_figani_sfx_bank（0x2BC9A），回傳寫 `data_fd2_audio_figani_sfx_bank_buf_ptr`（0x54117） |
| 00027a31-00027a31 | src/spell/spellcin.c:1112 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black（0x1F882），沒有參數 |
| 00027a36-00027aa1 | src/spell/spellcin.c:1114-1119 | 行為相同 | `i` 從 0 起與 `n_targets`（`[ESP+0xE8]`）有號比較 `JL`，`n_targets` ≤ 0 時 0 次；每次以 `target_idx_buf[i]`（MOVZX）的 `form_id`×3、`target_sheets[i]`（推入一個後的 `[ESP+EBX*4+4]`）呼叫 fd2_load_dat_resource（FIGANI.DAT），回傳寫回 `target_sheets[i]`。重建版索引乘積放在 EDX、原版放在 EAX（0x27A59-0x27A5E），定址與結果相同 |
| 00027aa3-00027adf | src/spell/spellcin.c:1121-1124 | 行為相同 | `SETNZ`／`MOVZX` 求 `spell_id != 0x1C`（0 或 1）；原版另存 +0xB0（0x27AB1，之後被迴圈的 `i = 0` 覆寫），重建版省略這次沒有讀取的寫入。fd2_play_char_intro_slide_in_anim（0x29164）由右而左推入 `platform`（地形底座）、`screen_buf`、`composite`、`target_sheets[0]`、`caster_idle_sheet`、該旗標（EAX，`skip_other_unit`）、`caster_idx`，`ADD ESP,0x1C` |
| 00027ae2-00027b16 | src/spell/spellcin.c:1125-1126 | 行為相同 | fd2_play_figani_animation_loop（0x2B659）由右而左推入 `platform`、`caster_bg`（+0x88）、`screen_buf`、`composite`、`target_sheets[0]`、`cast_sheet`、`spell_id`、`caster_idx`，`ADD ESP,0x20` |
| 00027b19-00027b3b | src/spell/spellcin.c:1128 | 行為相同 | 目標迴圈：`i` 從 0 起與 `n_targets` 有號比較，`JGE` 離開到 0x27E51；0x27B26 的 `INC` 是 `i++` |
| 00027b41-00027b82 | src/spell/spellcin.c:1129-1131 | 行為相同 | `memset(composite, 0, 0x1F400)`；fd2_blit_rectangle（0x11EB0）參數 `composite + 0x140`、0x280、0xA0000、0x140、0x140、0xC8（`SCREEN_WIDTH`、`COMPOSITE_AREA_PITCH`、`SCREEN_BASE`、`SCREEN_PITCH`、`SCREEN_WIDTH`、`SCREEN_HEIGHT`） |
| 00027b85-00027bc6 | src/spell/spellcin.c:1132-1135 | 行為相同 | `spell_id` 不是 0x1C 時呼叫 fd2_animate_bg_scroll_right_transition（0x29C90），參數 `target_idx_buf[i]`（MOVZX）、`target_sheets[i]`、`screen_buf`、`composite`、`target_bg`（+0x98），`ADD ESP,0x14` |
| 00027bc9-00027be7 | src/spell/spellcin.c:1136-1137 | 行為相同 | fd2_step_figani_pose_animation（0x2B9A1）參數 `target_sheets[i]`、0（`FIGANI_POSE_ANIM_REWIND`）、`composite`、0x140（`SCREEN_PITCH`） |
| 00027bea-00027c18 | src/spell/spellcin.c:1141-1143 | 行為相同 | MOVZX `target_idx_buf[i]` 存 EDX＝`target_idx`（之後 0x27C34 直接推入）；`unit` = 0x53A45 的值 + `target_idx`×0x50，存 +0xA4；`MOVSX` word +0x40（`hp_current`）存 +0xA0＝`hp_before`。重建版索引乘積放在 EAX、`unit` 放在 EBX，原版乘積放在 EBX（`LEA EBX,[EDX+EAX]`）、`unit` 放在 EAX，位址與讀到的值相同 |
| 00027c1f-00027c3d | src/spell/spellcin.c:1144-1145 | 行為相同 | `MOVSX` word +0x4A（`dp`），`base_damage`（+0x94）減它（32 位元）；fd2_apply_damage_and_award_xp（0x1C81F）參數 `target_idx`（EDX）、差，回傳存 +0x9C＝`applied_damage`。原版從 +0xA4 重讀 `unit`，重建版沿用 EBX 中的同一個值 |
| 00027c44-00027c54 | src/spell/spellcin.c:1146-1148 | 行為相同 | 有號 `CMP`／`JLE`：`applied_damage` > `hp_before` 時改成 `hp_before` |
| 00027c5b-00027c69 | src/spell/spellcin.c:1149 | 行為相同 | `hp_before` 的低 16 位元寫回 `unit->hp_current` |
| 00027c6d-00027c89 | src/spell/spellcin.c:1151-1156 | 行為相同 | `spell_id` 不是 0x1C 時 byte `damage_steps` 寫 1（`SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT`），是時寫 8（`SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH`），區塊順序與原版相同；byte `hits` 寫 0 |
| 00027c91-00027cbd | src/spell/spellcin.c:1158-1159 | 行為相同 | `frame_idx`（+0xB8）= MOVZX `cast_sheet->first_part_frame_count`（+2）；條件：MOVZX `cast_sheet->frame_count`（+0）與 `frame_idx` 有號比較，`JLE`（總數 ≤ `frame_idx`）回到 0x27B26 的 `i++`；0x27CA5 的 `INC` 是 `frame_idx++` |
| 00027cc3-00027cdb | src/spell/spellcin.c:1160 | 行為相同 | `frame`（EDI）= `cast_sheet` + dword [`cast_sheet` + 8 + `frame_idx`×4]（`frame_offsets[frame_idx]`，有號位移） |
| 00027cde-00027cf6 | src/spell/spellcin.c:1161-1164 | 行為相同 | byte `frame->sfx_index`（+5）不為 0 時，fd2_play_sfx_with_handle（0x25A96）參數 `[0x54117]`、該 byte（MOVZX）、1 |
| 00027cf9-00027d6f | src/spell/spellcin.c:1165-1171 | 行為相同 | MOVZX `frame->kind`（+4）等於 1（`ANIM_FRAME_KIND_IMPACT`）時：`shake_step` = 5（`shake_x` 的最後一個索引）、`palette_op` = 0x21（`HIT_FLASH_SILHOUETTE_COLOR`）、byte `hits` 加 1；MOVZX `hits` × `applied_damage`（IMUL 低 32 位元）以 MOVZX `damage_steps` 有號除（`SAR EDX,31`／`IDIV`），`hp_before` 減商，低 16 位元寫 `unit->hp_current`（`unit` 從 +0xA4 讀）；再以 `screen_buf`、`target_idx_buf[i]` 呼叫 fd2_render_mini_char_status_panel_by_team |
| 00027d72-00027d74 | src/spell/spellcin.c:1176 | 行為相同 | `tick`（EBP，`caster_idx` 之後不再使用）寫 0，`JMP` 到 0x27D82 的條件 |
| 00027d76-00027d81 | src/spell/spellcin.c:1176-1190 | 行為相同 | 每圈結尾（0x27E3F、0x27E4C 跳來）：`palette_op` 寫 −1（1190 行），`tick++`（`INC EBP`），落到條件 |
| 00027d82-00027d88 | src/spell/spellcin.c:1176 | 行為相同 | `tick` 與 MOVZX `frame->hold_count`（+6）有號比較，`JGE` 回到 0x27CA5 的 `frame_idx++` |
| 00027d8e-00027dbc | src/spell/spellcin.c:1177-1178 | 行為相同 | fd2_blit_rectangle 參數 `composite + 0x140`、0x280、`screen_buf`、0x140、0x140、0xC8；`composite + SCREEN_WIDTH` 在推入右邊的引數之後算進 EBX，之後三個呼叫沿用 |
| 00027dbf-00027df0 | src/spell/spellcin.c:1179-1181 | 行為相同 | ESI = MOVZX `shake_step`；MOVZX 讀框架 +0x80 + `shake_step`（推入一次後的 `[ESP+ESI+0x84]`，即 `shake_x[shake_step]`，無號），EBX 減它；fd2_step_figani_pose_animation 參數 `target_sheets[i]`、`palette_op`、該位址、0x280 |
| 00027df3-00027e0e | src/spell/spellcin.c:1182-1183 | 行為相同 | fd2_blit_indexed_sprite（0x2935B）參數 `cast_sheet`、`frame_idx`、EBX、0x280、−1 |
| 00027e11-00027e30 | src/spell/spellcin.c:1184-1185 | 行為相同 | fd2_blit_rectangle 參數 0xA0000、0x140、EBX、0x280、0x140、0xC8 |
| 00027e33-00027e3a | src/spell/spellcin.c:1186 | 行為相同 | fd2_wait_n_bios_ticks（0x17AA9）參數 1 |
| 00027e3d-00027e4c | src/spell/spellcin.c:1187-1189 | 行為相同 | ESI（0x27DC4 讀到的 `shake_step`，期間沒有寫入）不為 0 時 byte `shake_step` 減 1；跳回 0x27D76 |
| 00027e51-00027e7e | src/spell/spellcin.c:1195-1197 | 行為相同 | `i` 從 0 起與 `n_targets` 有號比較，每次 `free(target_sheets[i])` |
| 00027e80-00027f1f | src/spell/spellcin.c:1198-1208 | 行為相同 | 依序 `free` `caster_bg`（+0x88）、`target_bg`（+0x98）、`platform`（+0x90）、再一次 `caster_bg`、`screen_buf`（+0xAC）、`composite`（+0xA8）、`[0x5410B]`、`[0x5410F]`、`[0x54113]`、`caster_idle_sheet`（+0x8C）、`cast_sheet`（+0xB4），次序與對象相同（含原版重複的那一次） |
| 00027f22-00027f31 | src/spell/spellcin.c:1210 | 行為相同 | fd2_play_sfx_with_handle 參數 `[0x54117]`、−1（`SFX_STOP`）、1 |
| 00027f34-00027f48 | src/spell/spellcin.c:1211-1213 | 行為相同 | `[0x54117]` 不為 0 時 `free` 它 |
| 00027f4b-00027f58 | src/spell/spellcin.c:1215 | 行為相同 | `malloc(0x25680)`（`WORK_AREA_SIZE`）寫 `data_fd2_graphics_work_area_ptr` |
| 00027f5d-00027f82 | src/spell/spellcin.c:1216-1220 | 行為相同 | MOVZX 讀 `data_fd2_chapter_battle_setup_ptr`（0x53A55）所指的 +0（`tile_set_id`），存 `i`（+0xB0），×2（`ADD EAX,EAX`）；fd2_load_dat_resource 參數 `data_fd2_string_resource_filename_fdshap_dat`（0x51A65）、`[0x53A5D]`、該值，回傳寫 0x53A5D |
| 00027f87-00027f87 | src/spell/spellcin.c:1221 | 行為相同 | 呼叫 fd2_restore_map_sprite_cache_from_tmp（0x29117） |
| 00027f8c-00027f93 | src/spell/spellcin.c:1222 | 行為相同 | fd2_wait_n_bios_ticks 參數 6 |
| 00027f96-00027f96 | src/spell/spellcin.c:1223 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black |
| 00027f9b-00027fac | src/spell/spellcin.c:1224 | 行為相同 | `memset(0xA0000, 0, 0xFA00)`（`SCREEN_BASE`、`SCREEN_SIZE`） |
| 00027faf-00027fb6 | src/spell/spellcin.c:1225 | 行為相同 | fd2_composite_battle_frame（0x11CAC）參數 1 |
| 00027fb9-00027fb9 | src/spell/spellcin.c:1226 | 行為相同 | 呼叫 fd2_play_palette_fade_in（0x1F525） |
| 00027fbe-00027fc8 | src/spell/spellcin.c:1227 | 行為相同 | 釋放 0xCC byte 框架，還原 EBP、EDI、ESI、EBX，`RET`，由呼叫者清除參數 |
