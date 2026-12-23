# fd2_spell_selection_menu_main

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001cff0-0001cffe | src/spell/spellsel.c:332-345 | 行為相同 | 編譯器序言 `PUSH 0x108`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX`、`ESI`、`EDI`、`EBP` 後 `SUB ESP,0xD8` 配置框架：[ESP] 是 `targets`（0x64 byte）、[ESP+0x64] 是 `drops`（0x64 byte）、[ESP+0xC8] 是 `spell_ids`（0xC byte）、[ESP+0xD4] 是 `caster_y`，參數 `caster_idx` 在 [ESP+0xEC]。cdecl、一個堆疊參數。重建版的指令與原版逐條相同（318 條，fndiff 0），條件跳躍的號性相同；資料與呼叫目標由 fixup 填入，下列各段逐一核對 |
| 0001d004-0001d035 | src/spell/spellsel.c:348-350 | 行為相同 | 三次推入 0xFA00（`SCREEN_SIZE`）呼叫 malloc（0x36D16），依序存進 0x53C5B（`data_fd2_ui_slide_anim_accumulator_buf_ptr`）、0x53C5F（`data_fd2_ui_slide_bg_snapshot_buf_ptr`）、0x53C63（`data_fd2_ui_slide_composed_target_buf_ptr`）；兩邊都不檢查配置失敗 |
| 0001d03a-0001d04f | src/spell/spellsel.c:351 | 行為相同 | memmove（0x373C4）：目的 [0x53C5F]、來源 0xA0000（`SCREEN_BASE`）、長度 0xFA00，保存畫面 |
| 0001d052-0001d068 | src/spell/spellsel.c:352-353 | 行為相同 | memmove：目的 [0x53C63]、來源 [0x53C5F]、長度 0xFA00 |
| 0001d06b-0001d07d | src/spell/spellsel.c:354-355 | 行為相同 | 推入 [0x53C63] 與 `caster_idx`（推入 1 個後 [ESP+0xF0]），呼叫 fd2_render_status_screen_static_layout（0x17EEF） |
| 0001d080-0001d094 | src/spell/spellsel.c:356-358 | 行為相同 | 推入 [0x53C63]、−1（`SPELL_LIST_NO_HIGHLIGHT`）、`caster_idx`，呼叫 fd2_draw_spell_selection_list（0x1CEED） |
| 0001d097-0001d0bc | src/spell/spellsel.c:359-364 | 行為相同 | `frame` 在 EBX，由 0xB（`STATUS_SLIDE_FRAME_COUNT - 1`）遞減，`TEST`／`JGE` 有號，0 也執行，共 12 格；每格由右往左推入 [0x53C5F]、[0x53C63]、[0x53C5B]、`frame` 呼叫 fd2_render_status_screen_slide_frame（0x18409）。格與格之間沒有等待 |
| 0001d0be-0001d0db | src/spell/spellsel.c:366-369 | 行為相同 | `data_fd2_ui_menu_cursor_idx`（0x53C57）設 0；以 `caster_idx` 呼叫 fd2_spell_select_input_loop（0x1D51D），回傳值存 EDI（`input_result`），為 0（`SPELL_SELECT_PENDING`）時重做 |
| 0001d0dd-0001d100 | src/spell/spellsel.c:373-378 | 行為相同 | `frame` 由 0 遞增，`CMP EBX,0xB`／`JLE` 有號，共 12 格；引數與滑入相同。比較的常數是 0xB，所以寫成 `<= STATUS_SLIDE_FRAME_COUNT - 1` |
| 0001d102-0001d117 | src/spell/spellsel.c:379 | 行為相同 | memmove：目的 0xA0000、來源 [0x53C5F]、長度 0xFA00，還原畫面 |
| 0001d11a-0001d141 | src/spell/spellsel.c:380-382 | 行為相同 | 依序 free（0x37416）[0x53C5B]、[0x53C5F]、[0x53C63]；三個指標都不清成 0 |
| 0001d144-0001d14b | src/spell/spellsel.c:383-385 | 行為相同 | `CMP EDI,-1` 等值比較（`SPELL_SELECT_CANCELLED`）；相等時 `MOV EAX,EDI` 回傳同一個值 −1，即 `SPELL_MENU_CANCELLED`，跳到共用結尾 0x1D4C0 |
| 0001d150-0001d164 | src/spell/spellsel.c:387 | 行為相同 | 推入 `spell_ids` 的位址與 `caster_idx`，呼叫 fd2_build_usable_spell_list（0x1C269），回傳的個數不用。callee 不知道陣列只有 12 byte；隊員能學會的法術最多 12 個（悠妮升級成召喚師），不會溢位，依據見函式層級紀錄 |
| 0001d167-0001d17f | src/spell/spellsel.c:388 | 行為相同 | 以 [0x53C57] 為索引從 `spell_ids` 讀 1 byte、零擴展後推入，呼叫 fd2_get_spell_effect_entry（0x4E516）；回傳的 `effect` 同時放在 ESI 與 EBP，傳送術那一支用 ESI、另一支用 EBP，由編譯器配置 |
| 0001d181-0001d188 | src/spell/spellsel.c:389 | 行為相同 | `effect->area`（+4，`MOVZX`）加 2（`CURSOR_OVERLAY_AREA_0`）寫進 `data_fd2_battle_cursor_overlay_mode`（0x51A83），32 位元加法 |
| 0001d18d-0001d1aa | src/spell/spellsel.c:390-393 | 行為相同 | `effect->cast_range`（+3，`MOVZX`）放在 EAX（`cast_range`）；為 0 跳 0x1D287；重新以游標讀 `spell_ids`，不等於 0x17（`SPELL_TELEPORT`）也跳 0x1D287。都是等值比較 |
| 0001d1b0-0001d1ce | src/spell/spellsel.c:396-398 | 行為相同 | 由右往左推入 `effect->target_side`（+6）、內圈排除半徑 1、`cast_range`、`targets`、游標 y（0x53AB5）、游標 x（0x53AB1），呼叫 fd2_compute_aoe_targets（0x14818）；回傳的 `n_candidates` 留在 EAX |
| 0001d1d1-0001d1e4 | src/spell/spellsel.c:399-400 | 行為相同 | 推入 `targets`、`n_candidates`、`effect->target_side` 呼叫 fd2_wait_for_action_target_input（0x115B6）；回傳值存 `input_result`（EBP 與 EDI 各一份） |
| 0001d1e6-0001d1f1 | src/spell/spellsel.c:401 | 行為相同 | 以 [0x53A51]（`data_fd2_battle_tile_map_ptr`）呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC） |
| 0001d1f4-0001d219 | src/spell/spellsel.c:402-404 | 行為相同 | 以選定後的游標格為中心再呼叫 fd2_compute_aoe_targets：`target_side`、內圈 0、`area`（+4）、`targets`、游標 y、x；結果 `n_targets` 存 ESI。取消時也照樣執行，兩邊相同 |
| 0001d21b-0001d226 | src/spell/spellsel.c:405 | 行為相同 | 再清一次地圖標記 |
| 0001d229-0001d240 | src/spell/spellsel.c:408-411 | 行為相同 | 第一段的結果不是 −1（`TARGET_RESULT_CANCELLED`）時，推入 0（沒有候選陣列）、`targets[0]`（[ESP+4]，`MOVZX`）、6（`TARGET_SELECT_TELEPORT_DEST`）呼叫 fd2_wait_for_action_target_input，結果蓋掉 EDI |
| 0001d242-0001d282 | src/spell/spellsel.c:412-419 | 行為相同 | 結果不是 −1 時：游標 x、y 依序寫進 0x51CF9、0x51CFD（`data_fd2_battle_teleport_dest_world_x`、`_y`），疊圖模式設 0（`CURSOR_OVERLAY_NONE`），以 `caster_idx` 呼叫 fd2_pan_cursor_to_char（0x12D7B），疊圖模式設 1（`CURSOR_OVERLAY_CURSOR_ONLY`）；取消時直接到 0x1D3B6 |
| 0001d287-0001d2a0 | src/spell/spellsel.c:422-423 | 行為相同 | 再測一次 EAX（`cast_range`），為 0 跳 0x1D366；重新讀法術編號，等於 0x17 也跳 0x1D366。後一個條件走到這裡時恆不成立，src/ 照樣寫出 |
| 0001d2a6-0001d2c4 | src/spell/spellsel.c:425-427 | 行為相同 | 推入 `target_side`、內圈 0、`cast_range`、`targets`、游標 y、x，呼叫 fd2_compute_aoe_targets，以施法者的格子為中心列出可選目標，`n_candidates` 在 EAX |
| 0001d2c7-0001d2d3 | src/spell/spellsel.c:430-431 | 行為相同 | 選目標前的游標 x 存 ESI、y 存 [ESP+0xD4]。ESI 之後就是 `n_targets`（0x1D332），兩個值共用一個變數才配置成這樣；另立變數時 x、y 的位置對調，行為相同 |
| 0001d2da-0001d2eb | src/spell/spellsel.c:432-433 | 行為相同 | 推入 `targets`、`n_candidates`、`target_side` 呼叫 fd2_wait_for_action_target_input，結果存 EDI |
| 0001d2ed-0001d2f8 | src/spell/spellsel.c:434 | 行為相同 | 清地圖標記 |
| 0001d2fb-0001d30b | src/spell/spellsel.c:437 | 行為相同 | 重新以游標讀法術編號，與 0x1E（`SPELL_SONIC_BLADE`）等值比較，相等跳到後面的區塊，所以 `!=` 的那一邊寫在前面 |
| 0001d30d-0001d334 | src/spell/spellsel.c:438-441 | 行為相同 | 以選定格為中心、`area` 為範圍呼叫 fd2_compute_aoe_targets（`target_side`、內圈 0），`n_targets` 存 ESI |
| 0001d339-0001d364 | src/spell/spellsel.c:444-448 | 行為相同 | 音速刃：推入 1（收集敵方單位）、`cast_range` − 0x10（重讀 +3、`MOVZX` 後 `SUB`，32 位元）、`caster_y`、施法者的 x、`targets`、游標 y、游標 x，呼叫 fd2_scan_chars_along_line_with_team_filter（0x149F8）；`JMP 0x1D332` 共用存 `n_targets` 的指令 |
| 0001d366-0001d36e | src/spell/spellsel.c:453-454 | 行為相同 | 施法距離 0：讀回 0x51A83 減 2 得 `area`，再把疊圖模式設 1 |
| 0001d378-0001d396 | src/spell/spellsel.c:455-457 | 行為相同 | 推入 0（`TEAM_FILTER_ENEMY`）、內圈 0、`area`、`targets`、游標 y、x 呼叫 fd2_compute_aoe_targets，`n_targets` 存 ESI |
| 0001d398-0001d3a1 | src/spell/spellsel.c:458-461 | 行為相同 | EDI 先設 4（`TARGET_SELECT_MARKED_TILE`），`n_targets` 為 0 時改 5（`TARGET_SELECT_CANCEL_ONLY`） |
| 0001d3a6-0001d3b4 | src/spell/spellsel.c:462-463 | 行為相同 | 推入 `targets`、候選數 0、EDI 的模式呼叫 fd2_wait_for_action_target_input，結果存回 EDI |
| 0001d3b6-0001d3c1 | src/spell/spellsel.c:464 | 行為相同 | 三個分支的匯合點：清地圖標記 |
| 0001d3c4-0001d3ee | src/spell/spellsel.c:466-471 | 行為相同 | 結果是 −1 時：疊圖模式設 0、游標平移回施法者、疊圖模式設 1，`XOR EAX,EAX` 回傳 0（`SPELL_MENU_RETRY`）；唯一的呼叫者在 0x19017-0x19019 為 0 時再呼叫本函式 |
| 0001d3f3-0001d404 | src/spell/spellsel.c:473-474 | 行為相同 | 疊圖模式設 0，推入 0 呼叫 fd2_composite_battle_frame（0x11CAC） |
| 0001d407-0001d421 | src/spell/spellsel.c:475-477 | 行為相同 | 重新讀法術編號（`MOVZX`）：`CMP 9`／`JL`（`SPELL_DEATH_CURSE`）、`CMP 0x18`／`JZ`（`SPELL_DRAGON_BREAKER`）、`CMP 0x1B`／`JLE`（`SPELL_PARALYZE`）；`uint8` 提升成 `int`，比大小是有號比較，與原版相同 |
| 0001d423-0001d444 | src/spell/spellsel.c:478-481 | 行為相同 | 推入 `targets`、`n_targets`、重讀的法術編號、`caster_idx` 呼叫 fd2_play_spell_cast_sequence（0x2A6BD） |
| 0001d446-0001d45e | src/spell/spellsel.c:483-484 | 行為相同 | 呼叫 fd2_load_status_effect_sfx（0x1D4CB），再以重讀的法術編號呼叫 fd2_play_spell_palette_flash_with_sfx（0x1D6C8） |
| 0001d461-0001d483 | src/spell/spellsel.c:485-488 | 行為相同 | 推入 `targets`、`n_targets`、`caster_idx`，以重讀的法術編號為索引間接呼叫 `data_fd2_battle_spell_handler_table`（0x51D01）的項目，cdecl 清 0xC；再呼叫 fd2_stop_and_free_status_effect_sfx（0x1D4F6） |
| 0001d488-0001d494 | src/spell/spellsel.c:491 | 行為相同 | 推入 `drops`（[ESP+0x64]）呼叫 fd2_collect_pending_death_drops（0x1B6B7），筆數 `n_drops` 存 EBX |
| 0001d497-0001d4ae | src/spell/spellsel.c:492-493 | 行為相同 | 呼叫 fd2_play_death_animation_and_mark_dead（0x1DB65），再推入 `drops`、`n_drops`、`caster_idx` 呼叫 fd2_process_battle_drop_entries（0x1AA1D） |
| 0001d4b1-0001d4ca | src/spell/spellsel.c:494-496 | 行為相同 | 疊圖模式設 1，回傳 1（`SPELL_MENU_CAST`）；0x1D4C0 起是各條返回路徑共用的結尾：`ADD ESP,0xD8`、還原四個暫存器、RET |
