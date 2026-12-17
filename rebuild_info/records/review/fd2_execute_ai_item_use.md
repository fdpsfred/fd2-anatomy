# fd2_execute_ai_item_use

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 15055-1507a | src/battle/btl_ai.c:386-397 | 行為相同 | 整個函式：cdecl 堆疊呼叫（`PUSH 0x54`／`CALL __CHK` 序言、保存 EBX/ESI/EDI/EBP，`SUB ESP,0x24`；第 1 個參數 `[ESP+0x38]` 是 caster_idx，第 2 個 `[ESP+0x3C]` 是 team）；框架 −0x34 起 0x20 byte 是 target_idxs[32]，−0x14 是 range_code byte；EBP 一直是 caster_idx，ESI 是 item，EDI 先是 caster 指標、0x1511C 後是 n_targets。這段以 caster_idx*0x50 加 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）得 caster，與 `&array_ptr[caster_idx]` 的 80 byte 步距相同。 |
| 1507c-15099 | src/battle/btl_ai.c:398-400 | 行為相同 | 推入 `data_fd2_battle_ai_best_item_slot`（0x53C3F）與 caster_idx 呼叫 fd2_get_inventory_slot_item_id（0x1B722），結果寫入 `data_fd2_ui_menu_cursor_idx`（0x53C57）並以同一個 EAX 推給 fd2_get_item_effect_entry（0x4E56C），結果存 ESI；呼叫者清堆疊。 |
| 1509b-150b5 | src/battle/btl_ai.c:402-410 | 行為相同 | team 整個 dword 與 0（`TEAM_ENEMY`）比較；為 0 時 `target_side`（item_effect +0x11，byte 零擴展）為 0（`TEAM_FILTER_ENEMY`）得 1（`TEAM_FILTER_NOT_ENEMY`），否則得 0；非 0 時直接取 `target_side`。結果在 EBX，只有範圍型分支在 0x150FB 推入。 |
| 150b9-150c5 | src/battle/btl_ai.c:412-413 | 行為相同 | fd2_pan_cursor_to_char（0x12D7B）參數 caster_idx；之後讀 `cast_range`（+0x10）的 byte 存進框架 range_code。 |
| 150c9-150f9 | src/battle/btl_ai.c:415-423 | 行為相同 | range_code 零擴展後與 0xF 有號比較、JLE 跳到範圍型（uint8 提升為 int，`> RANGE_CODE_STRAIGHT_BASE - 1` 編出同一條比較，範圍 0-255 內有號無號結果相同）。直線型推入 0、range_code−0x10、caster `pos_y`（+1）、`pos_x`（+0）零擴展、target_idxs 位址、目標 y、x，呼叫 fd2_scan_chars_along_line_with_team_filter（0x149F8），`ADD ESP,0x1C` 後跳到 0x1511C。 |
| 150fb-1511c | src/battle/btl_ai.c:424-430 | 行為相同 | 範圍型推入 team_filter（EBX）、0、`area`（+0x12）零擴展、target_idxs 位址、目標 y、x，呼叫 fd2_compute_aoe_targets（0x14818），`ADD ESP,0x18`；兩條路徑的回傳值都在 0x1511C 存入 EDI 當 n_targets。 |
| 1511e-15140 | src/battle/btl_ai.c:432-434 | 行為相同 | fd2_battle_reset_tile_transient_state 參數 `data_fd2_battle_tile_map_ptr`（0x53A51）；delay(200)（0x375B2）；`data_fd2_battle_cursor_overlay_mode`（0x51A83）寫入 `area`+2（`CURSOR_OVERLAY_AREA_0`）。 |
| 15145-15163 | src/battle/btl_ai.c:436-439 | 行為相同 | range_code 零擴展後與 0x10 有號比較、JGE 到直線型演出；否則以目標 x、y 呼叫 fd2_pan_cursor_to_tile_animated（0x12CEA）後跳到 0x152E5。 |
| 15168-151b4 | src/battle/btl_ai.c:441-447 | 行為相同 | 直線型：fd2_face_char_toward_target（0x1F04A）參數 caster_idx 與 target_idxs[0] 零擴展（不檢查 n_targets，與原版同樣讀框架 −0x34 的 byte）；fd2_composite_battle_frame(1)、fd2_wait_n_bios_ticks(1)、(2)；fd2_play_figani_char_intro_animation（0x28784）參數 caster_idx，呼叫時 EDI 仍是 n_targets；fd2_play_rising_pre_cast_effect（0x2189A）參數 caster_idx、0x50、−4；delay(200)。 |
| 151b7-151db | src/battle/btl_ai.c:448-452 | 行為相同 | brighten 從 0x40（`VGA_DAC_LEVEL_COUNT`）起，先判斷再執行，`>= 0` 有號 JGE，共 0x41 次；每次 fd2_set_vga_palette_range_with_add（0x11DF2）參數 0、0xFF（`VGA_DAC_LAST_INDEX`）、brighten，接 delay(4)。 |
| 151dd-151e7 | src/battle/btl_ai.c:453-456 | 行為相同 | overlay 模式寫 6（`CURSOR_OVERLAY_CLEAR_MARK`）；框架的 range_code byte 就地減 0x10。 |
| 151ec-15224 | src/battle/btl_ai.c:457-468 | 行為相同 | x：先算 target_x − `data_fd2_battle_cursor_world_x`（0x53AB1），乘以零擴展的 range_code（IMUL，32 位元低位結果有號無號相同），加上 cursor_world_x 寫回 target_x（0x53C37）；與 `data_fd2_battle_map_width_tiles`（0x53AC1）有號比較，`>=` 時寫寬度−1，否則 `< 0` 有號時寫 0。 |
| 1522e-15267 | src/battle/btl_ai.c:469-480 | 行為相同 | y：同 x 的寫法，target_y（0x53C3B）、cursor_world_y（0x53AB5）、`data_fd2_battle_map_height_tiles`（0x53AC5）；`(uint32)range_code * (差)` 的運算元順序編出原版 0x1523A-0x1523F 的 EBX/EAX 配置。 |
| 15271-1529e | src/battle/btl_ai.c:482-487 | 行為相同 | `data_fd2_battle_tile_map_anim_frame_counter`（0x53C1F）寫 0；以新目標 x、y 呼叫 fd2_pan_cursor_to_tile_animated；overlay 模式寫 0（`CURSOR_OVERLAY_NONE`）；burst_frame 初值 1。 |
| 152a0-152be | src/battle/btl_ai.c:487-491 | 行為相同 | 迴圈先判斷 `< 9` 有號 JL，burst_frame 1 到 8 共 8 次：寫入 anim frame counter、fd2_composite_battle_frame(1)、fd2_wait_n_bios_ticks(1)。 |
| 152c0-152e2 | src/battle/btl_ai.c:492-494 | 行為相同 | fd2_battle_reset_tile_transient_state(tile_map_ptr)、fd2_wait_n_bios_ticks(2)、fd2_pan_cursor_to_char(target_idxs[0] 零擴展)，同樣不檢查 n_targets。 |
| 152e5-15310 | src/battle/btl_ai.c:497-503 | 行為相同 | 兩條路徑會合：fd2_apply_use_effect_dispatch（0x20C6F）參數 caster_idx、`data_fd2_battle_ai_best_item_slot`、n_targets（EDI）、target_idxs 位址（ESP），`ADD ESP,0x10`；fd2_clear_all_chars_facing（0x134E4）；`data_fd2_battle_pending_xp_credit`（0x53EC8）寫 0；`XOR EAX,EAX` 回傳 0（`return 0`，兩個呼叫點都不讀）；結尾還原堆疊與暫存器、不帶位元組數的 RET。 |
