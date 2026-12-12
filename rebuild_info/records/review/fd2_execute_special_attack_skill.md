# fd2_execute_special_attack_skill

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000276ec-00027700 | src/spell/spellcin.c:1013-1044 | 行為相同 | 入口 `PUSH 0x100`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xCC` 配置框架（框架 +0 起 30 個 dword 的 `target_figani_arr`、+0x78 起 8 byte 的格屬性輸出區塊、+0x80 起 6 byte 的晃動表複本，其餘是區域變數）。cdecl、四個堆疊參數在入口 +4～+0x10（指令中的 `[ESP+0xE0]`～`[ESP+0xEC]`），呼叫者清除；第 1 個參數 `caster_idx` 載入 EBP，沒有回傳值 |
| 00027707-00027728 | src/spell/spellcin.c:1046-1049 | 行為相同 | 框架 +0x90（`pTai_resource`）、+0x98（`pBg_resource`）、+0xB4（`pCaster_figani_b`）、+0x8C（`pCaster_figani_a`）清 0，依序與 src 相同；四者之後都以「上一次的緩衝區」身分傳給 fd2_load_dat_resource（0x2789D、0x278B9、0x27A08、0x279E9） |
| 00027733-00027740 | src/spell/spellcin.c:1201-1202 | 行為相同 | `MOVSD`＋`MOVSW` 把 `data_fd2_battle_special_attack_shake_x_offset_table`（0x52549，6 byte）複製到框架 +0x80；原版只讀這份複本（0x27DCC），src 直接讀 const 全域表（btltab2.c，全遊戲沒有寫入），索引 `fade_steps` 只有 0～5，讀到的值相同 |
| 00027742-0002774a | src/spell/spellcin.c:1050-1051 | 行為相同 | byte `fade_steps`（框架 +0xC0）清 0；`palette_color_or_neg1`（+0xBC）設為 −1＝`RLE_PALETTE_OP_PASSTHROUGH` |
| 00027755-0002777f | src/spell/spellcin.c:1053-1056 | 行為相同 | 依序 `free` `data_fd2_portrait_sprite_cache`（0x53A61）、`data_fd2_graphics_work_area_ptr`（0x53A49）、`data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D），每次 `ADD ESP,4`；再把 0x53A5D 寫 0 |
| 00027789-000277b3 | src/spell/spellcin.c:1058-1060 | 行為相同 | 計數（框架 +0xB0）從 0 起，有號 `CMP 0x1E`／`JL`：`target_figani_arr[0..29]`（框架 +0 起，`[ESP+EAX*4]`）清 0，30 次＝`SPECIAL_ATTACK_FIGANI_SLOT_COUNT` |
| 000277b5-000277fa | src/spell/spellcin.c:1062-1070 | 行為相同 | 第 2 個參數 `spell_id`（`[ESP+0xE4]`）依序與 0x18、0x1C、0x1D 比相等，倍率（重用框架 +0xB0）分別設 0xF、0x14、0xC，其他設 0x12；與 `SPELL_DRAGON_BREAKER`／`SPELL_BLEAK_RADIANCE_SLASH`／`SPELL_BLAZING_BLADE` 與四個 `SPECIAL_ATTACK_MULTIPLIER_*` 的值相同 |
| 00027805-00027836 | src/spell/spellcin.c:1072-1074 | 行為相同 | `caster_char` = `data_fd2_battle_runtime_char_array_ptr`（0x53A45）+ `caster_idx`×0x50（SHL、ADD、SHL），存框架 +0xA4；`MOVSX` word +0x48（`ap`，有號延伸）`IMUL` 倍率取低 32 位元，`SAR EDX,31`／`IDIV 10` 有號除法，商存框架 +0x94＝`raw_damage_div_10` |
| 0002783d-0002785e | src/spell/spellcin.c:1076-1077 | 行為相同 | 由右而左推入框架 +0x78 的位址（`LEA` 在推入前取）、`caster_char->pos_y`（+1，MOVZX）、`pos_x`（+0，MOVZX），呼叫 fd2_read_tile_attribute_at_pos（0x12E38），`ADD ESP,0xC` 清除 |
| 00027861-0002787b | src/spell/spellcin.c:1078-1080 | 行為相同 | MOVZX 讀輸出區塊 +6（`[ESP+0x7E]`＝框架 +0x7E）存 EDI＝`tile_attr_byte`；推入 `target_idx_buf`（`[ESP+0xEC]`）與 `n_targets`（推入一個後的 `[ESP+0xEC]`＝入口 +0xC），呼叫 fd2_resolve_terrain_for_aoe_targets（0x2B5E1），`MOV ESI,EAX` 以整個 dword 接收（callee 回傳零擴展的 byte，0x2B5FB、0x2B649），`ADD ESP,8`。src 存進 uint8 `resolved_terrain` 再於 1091 行零擴展，值與整個 EAX 相同 |
| 0002787e-00027895 | src/spell/spellcin.c:1082-1085 | 行為相同 | fd2_load_dat_resource（0x111BA）參數為 `data_fd2_string_resource_filename_bg_dat`（0x52381）、`pBg_resource`（推入 EDI 後的 `[ESP+0x9C]`＝框架 +0x98）、`tile_attr_byte`（EDI）；回傳存 EBX 與框架 +0x88（`pBg_layer`／`pBg_layer_saved`）。這是第 2 層待補時要換成替身的 callee：讀檔，本函式第一次呼叫它在 0x2788B |
| 0002789c-000278b1 | src/spell/spellcin.c:1086-1088 | 行為相同 | 同一 callee，檔名 `data_fd2_string_resource_filename_tai_dat`（0x52393）、上一次的緩衝區 `pTai_resource`（框架 +0x90）、`tile_attr_byte`；回傳存回框架 +0x90 |
| 000278b8-000278cf | src/spell/spellcin.c:1089-1096 | 行為相同 | 同一 callee，BG.DAT、`pBg_resource`（框架 +0x98）、`resolved_terrain`（ESI）；回傳存 EDI（`pTai_layer`）並直接存回框架 +0x98。src 先存 `pTai_layer`、清三個全域後才 `pBg_resource = pTai_layer`，中間沒有讀 `pBg_resource`，結果相同 |
| 000278d6-00027939 | src/spell/spellcin.c:1093-1104 | 行為相同 | `data_fd2_battle_special_cinematic_bg_layers[0..2]`（0x5410B、0x5410F、0x54113）寫 0；再以 BG.DAT 依序載入資源 0、1、2（`BG_SPECIAL_CINEMATIC_LAYER_0..2`），上一次的緩衝區分別是常數 0、`[0x5410F]`、`[0x54113]`（剛寫成 0），回傳寫回各自的元素 |
| 0002793e-00027975 | src/spell/spellcin.c:1106-1108 | 行為相同 | `malloc(0xFA00)`（`SCREEN_SIZE`）存 ESI 與框架 +0xAC（`pAnimWorkBuf1`）；`malloc(0x1F400)`（`COMPOSITE_AREA_SIZE`）存框架 +0xA8（`pAnimWorkBuf2`）；`memset(pAnimWorkBuf1, 0, 0xFA00)` |
| 00027978-0002797f | src/spell/spellcin.c:1109 | 行為相同 | fd2_flash_char_hit_sprite（0x2A289）參數 `pAnimWorkBuf1`（ESI）、`caster_idx`（EBP） |
| 00027982-000279c9 | src/spell/spellcin.c:1110-1115 | 行為相同 | `spell_id` 等於 0x1C 時：fd2_rle_blit_sprite（0x4E63D）參數 `pTai_layer`（EDI）、0、0x32、`pAnimWorkBuf1`、0x140、−1，再以 `target_idx_buf[0]`（MOVZX）呼叫 fd2_flash_char_hit_sprite；否則同一 blit 用 `pBg_layer`（EBX）。每次呼叫後清除參數 |
| 000279cc-000279e6 | src/spell/spellcin.c:1117 | 行為相同 | `caster_idx`×0x50 加 0x53A45 的值，MOVZX 讀 +7（`form_id`），×3（SHL 2、SUB）存 EBX＝`portrait_x3`（`FIGANI_SHEETS_PER_FORM` = 3） |
| 000279e8-000279fd | src/spell/spellcin.c:1118-1120 | 行為相同 | fd2_load_dat_resource 參數為 `data_fd2_string_resource_filename_figani_dat`（0x52388）、`pCaster_figani_a`（推入一個後的 `[ESP+0x90]`＝框架 +0x8C）、`portrait_x3`；回傳存回框架 +0x8C |
| 00027a04-00027a1c | src/spell/spellcin.c:1121-1123 | 行為相同 | `portrait_x3 + 2`（`FIGANI_SHEET_CAST`），上一次的緩衝區 `pCaster_figani_b`（框架 +0xB4）；回傳存回框架 +0xB4 |
| 00027a23-00027a2c | src/spell/spellcin.c:1124-1125 | 行為相同 | 以剛載入的 `pCaster_figani_b`（EAX）呼叫 fd2_load_figani_sfx_bank（0x2BC9A），回傳寫 `data_fd2_audio_figani_sfx_bank_buf_ptr`（0x54117） |
| 00027a31-00027a31 | src/spell/spellcin.c:1127 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black（0x1F882），沒有參數 |
| 00027a36-00027aa1 | src/spell/spellcin.c:1129-1135 | 行為相同 | 計數 i（框架 +0xB0）從 0 起，與 `n_targets`（`[ESP+0xE8]`）有號比較 `JL`，`n_targets` ≤ 0 時 0 次；每次以 `target_idx_buf[i]`（MOVZX）的 `form_id`×3、上一次的緩衝區 `target_figani_arr[i]`（推入一個後的 `[ESP+EBX*4+4]`）呼叫 fd2_load_dat_resource（FIGANI.DAT），回傳寫回 `target_figani_arr[i]` |
| 00027aa3-00027adf | src/spell/spellcin.c:1137-1139 | 行為相同 | `SETNZ` 求 `spell_id != 0x1C`（0 或 1，另存框架 +0xB0，之後被迴圈計數覆寫）；fd2_play_char_intro_zoom_anim（0x29164）由右而左推入 `pTai_resource`（+0x90）、`pAnimWorkBuf1`（+0xAC）、`pAnimWorkBuf2`（+0xA8）、`target_figani_arr[0]`、`pCaster_figani_a`（+0x8C）、該旗標、`caster_idx`，`ADD ESP,0x1C` |
| 00027ae2-00027b16 | src/spell/spellcin.c:1140-1142 | 行為相同 | fd2_play_figani_animation_loop（0x2B659）由右而左推入 `pTai_resource`、`pBg_layer_saved`（+0x88）、`pAnimWorkBuf1`、`pAnimWorkBuf2`、`target_figani_arr[0]`、`pCaster_figani_b`（+0xB4）、`spell_id`、`caster_idx`，`ADD ESP,0x20` |
| 00027b19-00027b3b | src/spell/spellcin.c:1144 | 行為相同 | 目標迴圈：i（框架 +0xB0）從 0 起，與 `n_targets` 有號比較，`JGE` 離開到 0x27E51；0x27B26 的 `INC` 是 i++ |
| 00027b41-00027b82 | src/spell/spellcin.c:1145-1147 | 行為相同 | `memset(pAnimWorkBuf2, 0, 0x1F400)`；fd2_blit_rectangle（0x11EB0）參數 `pAnimWorkBuf2 + 0x140`、0x280、0xA0000、0x140、0x140、0xC8（`SCREEN_WIDTH`、`COMPOSITE_AREA_PITCH`、`SCREEN_BASE`、`SCREEN_PITCH`、`SCREEN_WIDTH`、`SCREEN_HEIGHT`） |
| 00027b85-00027bc6 | src/spell/spellcin.c:1148-1152 | 行為相同 | `spell_id` 不是 0x1C 時呼叫 fd2_animate_bg_zoom_transition_in（0x29C90），參數 `target_idx_buf[i]`（MOVZX）、`target_figani_arr[i]`、`pAnimWorkBuf1`、`pAnimWorkBuf2`、`pBg_resource`（+0x98），`ADD ESP,0x14` |
| 00027bc9-00027be7 | src/spell/spellcin.c:1153-1154 | 行為相同 | fd2_step_figani_pose_animation（0x2B9A1）參數 `target_figani_arr[i]`、0（`FIGANI_POSE_ANIM_REWIND`）、`pAnimWorkBuf2`、0x140 |
| 00027bea-00027c18 | src/spell/spellcin.c:1156-1158 | 行為相同 | `target_char` = 0x53A45 的值 + `target_idx_buf[i]`×0x50，存框架 +0xA4；`MOVSX` word +0x40（`hp_current`）存框架 +0xA0＝`original_HP` |
| 00027c1f-00027c3d | src/spell/spellcin.c:1159-1161 | 行為相同 | `MOVSX` word +0x4A（`dp`），`raw_damage_div_10` 減它（32 位元）；fd2_apply_damage_and_award_xp（0x1C81F）參數 `target_idx_buf[i]`、差，回傳存框架 +0x9C＝`applied_dmg` |
| 00027c44-00027c54 | src/spell/spellcin.c:1162-1164 | 行為相同 | 有號 `CMP`／`JLE`：`applied_dmg` > `original_HP` 時改成 `original_HP`，與 src 的有號 `<` 相同 |
| 00027c5b-00027c69 | src/spell/spellcin.c:1165 | 行為相同 | `original_HP` 的低 16 位元寫回 `target_char->hp_current` |
| 00027c6d-00027c89 | src/spell/spellcin.c:1167-1172 | 行為相同 | `spell_id` 等於 0x1C 時 byte `max_hits`（框架 +0xC8）設 8，否則設 1（兩個 `SPECIAL_ATTACK_DAMAGE_STEPS_*`）；byte `hit_count`（+0xC4）清 0 |
| 00027c91-00027cbd | src/spell/spellcin.c:1174-1176 | 行為相同 | `frame_iter`（框架 +0xB8）= MOVZX `pCaster_figani_b` +2；條件：MOVZX +0 的 byte 與 `frame_iter` 有號比較，`JLE`（總數 ≤ `frame_iter`）回到 0x27B26 的 i++；0x27CA5 的 `INC` 是 `frame_iter++` |
| 00027cc3-00027cdb | src/spell/spellcin.c:1177-1178 | 行為相同 | `frame_entry`（EDI）= `pCaster_figani_b` + dword [`pCaster_figani_b` + 8 + `frame_iter`×4] |
| 00027cde-00027cf6 | src/spell/spellcin.c:1179-1182 | 行為相同 | byte `frame_entry`+5 不為 0 時，fd2_play_sfx_with_handle（0x25A96）參數 `[0x54117]`、該 byte（MOVZX）、1；src 以 `int8` 讀再比 0，與 byte 比 0 相同 |
| 00027cf9-00027d6f | src/spell/spellcin.c:1183-1192 | 行為相同 | MOVZX byte +4 等於 1（`ANIM_FRAME_KIND_IMPACT`）時：`fade_steps` = 5、`palette_color_or_neg1` = 0x21（`HIT_FLASH_SILHOUETTE_COLOR`）、byte `hit_count` 加 1；`hit_count`×`applied_dmg`（IMUL 低 32 位元）以 `max_hits`（MOVZX）有號除，`original_HP` 減商，低 16 位元寫 `hp_current`；再以 `pAnimWorkBuf1`、`target_idx_buf[i]` 呼叫 fd2_flash_char_hit_sprite。src 以 `int8` 讀 +4 再比 1，結果相同 |
| 00027d72-00027d74 | src/spell/spellcin.c:1193 | 行為相同 | `sub_iter`（EBP，`caster_idx` 之後不再使用）設 0，`JMP` 到 0x27D82 的條件 |
| 00027d76-00027d81 | src/spell/spellcin.c:1193-1211 | 行為相同 | 每圈結尾（0x27E3D、0x27E4C 跳來）：`palette_color_or_neg1` 設 −1（1211 行），`sub_iter++`（`INC EBP`），落到條件 |
| 00027d82-00027d88 | src/spell/spellcin.c:1194 | 行為相同 | `sub_iter` 與 MOVZX `frame_entry`+6 有號比較，`JGE` 回到 0x27CA5 的 `frame_iter++` |
| 00027d8e-00027dbc | src/spell/spellcin.c:1196-1198 | 行為相同 | EBX = `pAnimWorkBuf2` + 0x140＝`wrkbuf`；fd2_blit_rectangle 參數 `wrkbuf`、0x280、`pAnimWorkBuf1`、0x140、0x140、0xC8 |
| 00027dbf-00027df0 | src/spell/spellcin.c:1199-1203 | 行為相同 | ESI = MOVZX `fade_steps`，MOVZX 讀晃動表複本第 `fade_steps` 個 byte（無號），`wrkbuf` 減它；fd2_step_figani_pose_animation 參數 `target_figani_arr[i]`、`palette_color_or_neg1`（+0xBC）、該位址、0x280 |
| 00027df3-00027e0e | src/spell/spellcin.c:1204-1205 | 行為相同 | fd2_blit_indexed_sprite（0x2935B）參數 `pCaster_figani_b`、`frame_iter`、`wrkbuf`、0x280、−1 |
| 00027e11-00027e30 | src/spell/spellcin.c:1206 | 行為相同 | fd2_blit_rectangle 參數 0xA0000、0x140、`wrkbuf`、0x280、0x140、0xC8 |
| 00027e33-00027e3a | src/spell/spellcin.c:1207 | 行為相同 | fd2_wait_n_bios_ticks（0x17AA9）參數 1 |
| 00027e3d-00027e4c | src/spell/spellcin.c:1208-1210 | 行為相同 | ESI（0x27DC4 讀到的 `fade_steps`，期間沒有改動）不為 0 時 byte `fade_steps` 減 1；跳回 0x27D76 |
| 00027e51-00027e7e | src/spell/spellcin.c:1216-1218 | 行為相同 | i（框架 +0xB0）從 0 起與 `n_targets` 有號比較，每次 `free(target_figani_arr[i])` |
| 00027e80-00027f1f | src/spell/spellcin.c:1219-1229 | 行為相同 | 依序 `free` `pBg_layer_saved`（+0x88）、`pBg_resource`（+0x98）、`pTai_resource`（+0x90）、再一次 `pBg_layer_saved`、`pAnimWorkBuf1`（+0xAC）、`pAnimWorkBuf2`（+0xA8）、`[0x5410B]`、`[0x5410F]`、`[0x54113]`、`pCaster_figani_a`（+0x8C）、`pCaster_figani_b`（+0xB4），與 src 的次序與對象相同（含原版重複的那一次） |
| 00027f22-00027f31 | src/spell/spellcin.c:1231-1232 | 行為相同 | fd2_play_sfx_with_handle 參數 `[0x54117]`、−1（`SFX_STOP`）、1 |
| 00027f34-00027f48 | src/spell/spellcin.c:1233-1235 | 行為相同 | `[0x54117]` 不為 0 時 `free` 它 |
| 00027f4b-00027f58 | src/spell/spellcin.c:1237 | 行為相同 | `malloc(0x25680)`（`WORK_AREA_SIZE`）寫 `data_fd2_graphics_work_area_ptr` |
| 00027f5d-00027f82 | src/spell/spellcin.c:1238-1241 | 行為相同 | MOVZX 讀 `data_fd2_tile_event_data_table_ptr`（0x53A55）指向的 +0（`tile_set_id`），另存框架 +0xB0（之後沒有讀取），×2；fd2_load_dat_resource 參數 `data_fd2_string_resource_filename_fdshap_dat`（0x51A65）、`[0x53A5D]`、該值，回傳寫 0x53A5D |
| 00027f87-00027f87 | src/spell/spellcin.c:1242 | 行為相同 | 呼叫 fd2_restore_portrait_cache_from_tmp（0x29117） |
| 00027f8c-00027f93 | src/spell/spellcin.c:1243 | 行為相同 | fd2_wait_n_bios_ticks 參數 6 |
| 00027f96-00027f96 | src/spell/spellcin.c:1244 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black |
| 00027f9b-00027fac | src/spell/spellcin.c:1245 | 行為相同 | `memset(0xA0000, 0, 0xFA00)` |
| 00027faf-00027fb6 | src/spell/spellcin.c:1246 | 行為相同 | fd2_composite_battle_frame（0x11CAC）參數 1 |
| 00027fb9-00027fb9 | src/spell/spellcin.c:1247 | 行為相同 | 呼叫 fd2_play_palette_fade_in（0x1F525） |
| 00027fbe-00027fc8 | src/spell/spellcin.c:1248-1249 | 行為相同 | 釋放 0xCC byte 框架，還原 EBP、EDI、ESI、EBX，`RET` 由呼叫者清除參數 |
