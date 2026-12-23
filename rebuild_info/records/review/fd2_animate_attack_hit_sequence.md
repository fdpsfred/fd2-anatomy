# fd2_animate_attack_hit_sequence

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e98c-0001e99d | src/anim/anicombt.c:959-967 | 行為相同 | 入口 `PUSH 0x38`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0xC`，三個堆疊區域變數是步數（原版 `[ESP+8]`）、精靈的欄（`[ESP+4]`）與列（`[ESP]`），重建版三者依序在 `[ESP]`、`[ESP+8]`、`[ESP+4]`，只差位置。cdecl、兩個堆疊參數、呼叫者清除；第 2 個參數（防禦者）載入 EBP。整個函式除了這三個位置與結尾之外，指令與原版逐條相同 |
| 0001e9a1-0001e9d6 | src/anim/anicombt.c:969-974 | 行為相同 | `PUSH 0`（`EQUIP_CLASS_WEAPON`）與攻擊者索引呼叫 0x1B83D fd2_find_equipped_item_by_kind；回傳的 EAX 整個 32 位元直接推入 0x1B722 fd2_get_inventory_slot_item_id，不檢查 −1，src/ 相同；結果推入 0x4E56C fd2_get_item_effect_entry，`MOVZX EAX,byte [EAX]` 讀 `type` 推入 0x4E52D fd2_get_attack_anim_pattern_for_weapon；回傳的腳本指標放 EDI，`step_count`（+0）零延伸後存進步數 |
| 0001e9da-0001ea0c | src/anim/anicombt.c:976-978 | 行為相同 | 防禦者索引 ×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`pos_x`（+0）零延伸後減 `[0x53aa9]` `data_fd2_battle_view_window_origin_x`、×0x18（`TILE_SIZE`）、加 4；`pos_y`（+1）零延伸後減 `[0x53aad]` `data_fd2_battle_view_window_origin_y`、×0x18，沒有加 4。乘法取低 32 位元，號性不影響 |
| 0001ea0f-0001ea11 | src/anim/anicombt.c:980 | 行為相同 | `XOR EBX,EBX`（步序）、`JMP 0x1EAA9` 先到測試 |
| 0001ea16-0001ea25 | src/anim/anicombt.c:985-987 | 行為相同 | 沒有命中：推入 1、4 後接到共用的 `PUSH [0x53b0f]` `data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr`、`CALL 0x25A96` fd2_play_sfx_with_handle、`ADD ESP,0xC`；命中的那一邊由 0x1EAD5 跳到 0x1EA1A 共用這幾條 |
| 0001ea28-0001ea41 | src/anim/anicombt.c:995 | 行為相同 | `TEST EBX,EBX`／`SETZ` 與 `CMP byte [0x53c6b],0`／`SETZ` 各得 0／1，`TEST ESI,EAX`、`JZ 0x1EADA`：步序是 0 而且命中旗標 `data_fd2_battle_last_hit_or_miss_flag` 是 0 才成立，兩邊都求值。src/ 以 `&` 連接兩個 `!`，指令相同 |
| 0001ea47-0001ea5e | src/anim/anicombt.c:996-997 | 行為相同 | 推入 0xFD、2（`CHAR_SPRITE_PAINT_SILHOUETTE`）、防禦者索引、0x140、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）呼叫 0x1DA16 fd2_paint_char_sprite_at_world_with_mode；從 0x1EA4E 起與模式 0 的呼叫共用 |
| 0001ea61-0001ea88 | src/anim/anicombt.c:1003-1005 | 行為相同 | `MOVZX EAX,byte [EDI+EAX*2+1]` 讀這一步的 `sprite_id`，依序推入它、列、欄、0x140、0xA0000（`SCREEN_BASE`）、`[0x53ad1]` `data_fd2_resource_portrait_sheet_ptr`，呼叫 0x15F0E fd2_alloc_and_blit_indexed_sprite_chunk；回傳的備份區塊位址放 ESI，清除 6 個參數 |
| 0001ea8b-0001ea92 | src/anim/anicombt.c:1006 | 行為相同 | `PUSH 0x50` 呼叫 delay（0x375B2），80 毫秒 |
| 0001ea95-0001eaa5 | src/anim/anicombt.c:1007 | 行為相同 | 推入 0x140、0xA0000、ESI（備份區塊）呼叫 0x15E71 fd2_cleanup_dialog_sprite_buffer，還原後釋放 |
| 0001eaa8-0001eaad | src/anim/anicombt.c:980 | 行為相同 | `INC EBX`；`CMP EBX,[ESP+8]`、`JGE 0x1317D`：有號，步數 0 時本體 0 次（步數是零延伸的 byte，不會是負數）。0x1317D 是 fd2_walk_step_left 本體內的共用結尾（`ADD ESP,0xC`、還原 EBP、EDI、ESI、EBX、`RET`），重建版跳到 fd2_animate_combat_hit_with_hp_drain 結尾的同一組指令（編譯器合併了兩個函式相同的結尾）。沒有回傳值 |
| 0001eab3-0001eabf | src/anim/anicombt.c:981 | 行為相同 | `MOVZX EAX,byte [EDI+EAX*2+2]` 讀這一步的 `sfx_id`，等於 0xFF（`ATTACK_ANIM_NO_SFX`）時跳過音效到 0x1EA28 |
| 0001eac5-0001ead5 | src/anim/anicombt.c:982-984 | 行為相同 | `CMP byte [0x53c6b],0`、`JNZ 0x1EA16`：命中旗標是 0 時推入 1 與已在 EAX 的 `sfx_id`，`JMP 0x1EA1A` 播放腳本的音效 |
| 0001eada-0001eaf6 | src/anim/anicombt.c:998 | 行為相同 | `MOVZX EAX,byte [0x53c6b]`／`TEST`／`SETZ` 與 `CMP EBX,1`／`SETZ` 相 AND，`JZ 0x1EA61`：步序是 1 而且命中才成立；src/ 的 `flag == 0` 產生 `MOVZX`／`TEST` |
| 0001eafc-0001eb00 | src/anim/anicombt.c:999-1000 | 行為相同 | 推入 0、0（`CHAR_SPRITE_PAINT_NORMAL`）後 `JMP 0x1EA4E`，與剪影的呼叫共用其餘參數與 `CALL`，把防禦者畫回原色 |
