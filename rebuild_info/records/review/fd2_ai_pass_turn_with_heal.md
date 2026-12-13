# fd2_ai_pass_turn_with_heal

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013fd4-00013fe0 | src/battle/btl_aitg.c:412-416 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI；一個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`）。重建版的探測大小同為 0x28，沒有堆疊區域變數 |
| 00013fe1-00013ff4 | src/battle/btl_aitg.c:418 | 行為相同 | 從入口 +4（三個 PUSH 後的 [ESP+0x10]）讀 `char_idx`，以 SHL 2、ADD、SHL 4 乘 0x50（`sizeof(runtime_char)`），再加上 0x53A45（`data_fd2_battle_runtime_char_array_ptr`）的值得角色紀錄位址放在 EBX；`&data_fd2_battle_runtime_char_array_ptr[char_idx]` 以 `uint32` 索引做同樣的 32 位元乘加，EBX 在整個函式中不再改寫 |
| 00013ff6-00013ffa | src/battle/btl_aitg.c:419-420 | 行為相同 | `MOVZX` 零擴展讀 +0x40（`hp_current`）到 EDI、+0x42（`hp_max`）到 ESI；src/ 把兩個 `uint16` 欄位指定給 `int`，同樣零擴展，值在 0～0xFFFF |
| 00013ffe-00014010 | src/battle/btl_aitg.c:422-424 | 行為相同 | 依序檢查：目前 HP 等於最大 HP（32 位元相等比較）、+0x25（`status_turns[STATUS_POISON]`）以 `MOVZX`／`TEST` 非 0、+0x26（`status_turns[STATUS_PARALYSIS]`）非 0，任一成立就跳到 0x14012；三個條件以 `\|\|` 連接，短路的先後與原版相同，麻痺為 0 時跳到 0x14018 |
| 00014012-00014017 | src/battle/btl_aitg.c:425 | 行為相同 | `XOR EAX,EAX` 回傳 0，還原 EDI、ESI、EBX 後 `RET`，不寫任何全域、不播放動畫 |
| 00014018 | src/battle/btl_aitg.c:428 | 行為相同 | 把 EAX 寫進 0x51A83（`data_fd2_battle_cursor_overlay_mode`）；EAX 是 0x1400A 讀到、已確認為 0 的麻痺值，等於 `CURSOR_OVERLAY_NONE`（0），dword 寫入 |
| 0001401d-00014026 | src/battle/btl_aitg.c:429 | 行為相同 | 推入入口 +4 的 `char_idx`（[ESP+0x10]）呼叫 fd2_pan_cursor_to_char（0x12D7B），`ADD ESP,0x4` 清除；鏡頭平移到該角色 |
| 00014029-00014030 | src/battle/btl_aitg.c:430 | 行為相同 | 推入 1 呼叫 fd2_wait_n_bios_ticks（0x17AA9），等待 1 個 BIOS tick |
| 00014033-00014042 | src/battle/btl_aitg.c:431-432 | 行為相同 | 由右至左推入 1、4（`COMMON_SFX_HEAL`）與 0x53EEC（`data_fd2_audio_fdother_sfx_bank_buf_ptr`）的值，呼叫 fd2_play_sfx_with_handle（0x25A96），`ADD ESP,0xC` 清除三個參數 |
| 00014045-00014065 | src/battle/btl_aitg.c:438-440 | 行為相同 | 由右至左推入 0xFD、2（`CHAR_SPRITE_PAINT_SILHOUETTE`）、`char_idx`（[ESP+0x18]，兩個 PUSH 後的入口 +4）、0x1C8（`WORK_AREA_PITCH`），再以 0x53A49（`data_fd2_graphics_work_area_ptr`）的值加 0x8088（`WORK_AREA_VIEW_OFFSET`）當第 1 個參數，呼叫 fd2_paint_char_sprite_at_world_with_mode（0x1DA16），`ADD ESP,0x14`；工作區指標在這裡重新讀取，src/ 每次呼叫都寫出這個運算式 |
| 00014068-00014091 | src/battle/btl_aitg.c:441-443 | 行為相同 | 由右至左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、重新讀取的工作區指標加 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18`；參數順序與原型（dst、dst_pitch、src、src_pitch、row_bytes、rows）一致 |
| 00014094-0001409b | src/battle/btl_aitg.c:444 | 行為相同 | 剪影畫格推到畫面後呼叫 fd2_wait_n_bios_ticks(1) |
| 0001409e-000140bb | src/battle/btl_aitg.c:446-448 | 行為相同 | 同 0x14045 一段，第 5 個參數 0、第 4 個參數 0（`CHAR_SPRITE_PAINT_NORMAL`），把角色畫回原色；工作區指標再讀一次 |
| 000140be-000140e7 | src/battle/btl_aitg.c:449-451 | 行為相同 | 同 0x14068 一段，把工作區戰場視窗再推到畫面一次 |
| 000140ea-000140f1 | src/battle/btl_aitg.c:452 | 行為相同 | 呼叫 fd2_wait_n_bios_ticks(1) |
| 000140f4-00014102 | src/battle/btl_aitg.c:456 | 行為相同 | `hp_max` 以 `SAR EDX,0x1F`／`IDIV` 有號除以 5，商加到 EDI（`hp_current`）；src/ 的兩個變數都是 `int`，同樣是有號除法。被除數是零擴展的 word，非負，商與無號除法相同 |
| 00014104-00014108 | src/battle/btl_aitg.c:457-459 | 行為相同 | `CMP EDI,ESI`／`JLE` 有號比較：和大於最大 HP 時改成最大 HP；`int` 的 `>` 同樣是有號比較，和最多 0xFFFF + 0x3333，不會溢位 |
| 0001410a | src/battle/btl_aitg.c:460 | 行為相同 | 以 word 把結果的低 16 bit 寫回 EBX+0x40（`hp_current`）；EBX 經 callee 依 Watcom 慣例保存，仍是同一個角色紀錄 |
| 0001410e | src/battle/btl_aitg.c:462 | 行為相同 | 以 dword 把 1（`CURSOR_OVERLAY_CURSOR_ONLY`）寫進 0x51A83（`data_fd2_battle_cursor_overlay_mode`） |
| 00014118-00014120 | src/battle/btl_aitg.c:463-464 | 行為相同 | 回傳 1，還原 EDI、ESI、EBX 後 `RET`；呼叫者都不讀回傳值（0x13BCA、0x13C14、0x13C89、0x13D5D、0x13E57、0x19087），標頭註解寫明 |
