# fd2_play_chapter_21_hidden_stage_unlock_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024336-00024343 | src/anim/aniend.c:395-399 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；沒有參數、沒有區域框架，cdecl。重建版的探測同為 0x28 |
| 00024344-0002434d | src/anim/aniend.c:401 | 行為相同 | 由右至左推入 8、0xE，呼叫 fd2_pan_cursor_and_window（0x135DD），`ADD ESP,0x8`：視窗平移到 tile (0xE, 8) |
| 00024350-0002435f | src/anim/aniend.c:402 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）呼叫 malloc（0x36D16），回傳的 `backdrop` 同時存進 ESI 與 EBP，`ADD ESP,0x4`。重建版把長期保存的那一份放在 EDI（見 0x24385 那一段） |
| 00024361-00024371 | src/anim/aniend.c:403 | 行為相同 | 由右至左推入 0xFA00（`SCREEN_SIZE`）、0xA0000（`SCREEN_BASE`）、EAX（`backdrop`），呼叫 memmove（0x373C4），`ADD ESP,0xC`：把目前畫面存進底圖 |
| 00024374-00024385 | src/anim/aniend.c:404-405 | 行為相同 | 由右至左推入 0x22（`FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM`）、0、0x51A4D（fixup，`data_fd2_string_resource_filename_fdother_dat`），呼叫 fd2_load_dat_resource（0x111BA），`ADD ESP,0xC`，回傳的精靈表 `sheet` 存進 EDI。重建版的 `sheet` 在 EBP、`backdrop` 在 EDI，兩者對調，之後每個推入這兩個值的地方（0x243A6、0x243C3、0x2444C、0x24469、0x2449F、0x244A8）跟著對調，指令數與運算相同；試過 `backdrop` 宣告成 `uint8 *` 與 `uint32`、`sheet` 宣告成 `void *`、`sprite_idx` 宣告成 `uint32` 與三個區域變數的宣告順序，都不改變這個配置 |
| 00024387-00024397 | src/anim/aniend.c:406 | 行為相同 | 由右至左推入 -1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x140（`SCREEN_PITCH`）、ESI（`backdrop`）、0、EAX（`sheet`），呼叫 fd2_blit_indexed_sprite（0x2935B），`ADD ESP,0x14`：把第 0 張精靈畫在底圖上 |
| 0002439a-0002439f | src/anim/aniend.c:408 | 行為相同 | `MOV ESI,1` 設 `sprite_idx`，`JMP` 到 0x243F9 的測試 |
| 000243a1-000243b2 | src/anim/aniend.c:409 | 行為相同 | 由右至左推入 0xFA00（`SCREEN_SIZE`）、EBP（`backdrop`）、[0x53A49]（`data_fd2_graphics_work_area_ptr` 的值），呼叫 memmove（0x373C4），`ADD ESP,0xC`：以底圖還原工作區 |
| 000243b5-000243c9 | src/anim/aniend.c:410-411 | 行為相同 | 由右至左推入 -1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x140（`SCREEN_PITCH`）、[0x53A49]、ESI（`sprite_idx`）、EDI（`sheet`），呼叫 fd2_blit_indexed_sprite（0x2935B），`ADD ESP,0x14` |
| 000243cc-000243e1 | src/anim/aniend.c:412 | 行為相同 | 由右至左推入 0xFA00（`SCREEN_SIZE`）、[0x53A49]、0xA0000（`SCREEN_BASE`），呼叫 memmove（0x373C4），`ADD ESP,0xC`：把合成好的畫格推到畫面 |
| 000243e4-000243f3 | src/anim/aniend.c:413-415 | 行為相同 | 呼叫 fd2_update_palette_cycle_anim（0x4DFCC，沒有參數）；推入 3 呼叫 fd2_wait_n_bios_ticks（0x17AA9），`ADD ESP,0x4`；呼叫 fd2_clear_keyboard_buffer（0x4E031，沒有參數） |
| 000243f8-000243fc | src/anim/aniend.c:408 | 行為相同 | `INC ESI`，`CMP ESI,0x45` 後 `JL` 回到 0x243A1：有號比較，`sprite_idx` 是 `int`；離開時 `sprite_idx` = 0x45 |
| 000243fe-00024409 | src/anim/aniend.c:418 | 行為相同 | 由右至左推入 0（按鍵不提前結束）、0xF（每畫格等待毫秒數）、0（`ANI_HIDDEN_STAGE_UNLOCK`），呼叫 fd2_play_ani_file_animation_sequence（0x20421），`ADD ESP,0xC` |
| 0002440c-0002441a | src/anim/aniend.c:419 | 行為相同 | 由右至左推入 0x3F（`VGA_DAC_COMPONENT_MAX`）、0xFF（`VGA_DAC_LAST_INDEX`）、0，呼叫 fd2_set_vga_palette_range_with_add（0x11DF2），`ADD ESP,0xC`：整個色盤成為白色 |
| 0002441d-00024424 | src/anim/aniend.c:420 | 行為相同 | 推入 0x64（100），呼叫 delay（0x375B2），`ADD ESP,0x4` |
| 00024427-00024435 | src/anim/aniend.c:421 | 行為相同 | 由右至左推入 0、0xFF（`VGA_DAC_LAST_INDEX`）、0，呼叫 fd2_set_vga_palette_range_with_add（0x11DF2），`ADD ESP,0xC`：寫回原色 |
| 00024438-00024445 | src/anim/aniend.c:422、426 | 行為相同 | 推入 0x1F4（500），呼叫 delay（0x375B2），`ADD ESP,0x4`；`JMP` 到 0x2449A 的測試，ESI 沒有重新設定：第二段沿用 `sprite_idx` = 0x45 |
| 00024447-00024458 | src/anim/aniend.c:427 | 行為相同 | 同 0x243A1：以底圖還原工作區（memmove，0x373C4） |
| 0002445b-0002446f | src/anim/aniend.c:428-429 | 行為相同 | 同 0x243B5：把第 `sprite_idx` 張精靈畫在工作區（fd2_blit_indexed_sprite，0x2935B） |
| 00024472-00024487 | src/anim/aniend.c:430 | 行為相同 | 同 0x243CC：把工作區推到畫面（memmove，0x373C4） |
| 0002448a-00024494 | src/anim/aniend.c:431-432 | 行為相同 | 推入 3 呼叫 fd2_wait_n_bios_ticks（0x17AA9），`ADD ESP,0x4`；呼叫 fd2_clear_keyboard_buffer（0x4E031）；第二段沒有調色盤循環 |
| 00024499-0002449d | src/anim/aniend.c:426 | 行為相同 | `INC ESI`，`CMP ESI,0x65` 後 `JL` 回到 0x24447：有號比較；第二段畫 0x45～0x64，進入時 `sprite_idx` 已是 0x45，至少執行一次 |
| 0002449f-000244ae | src/anim/aniend.c:435-436 | 行為相同 | 推入 EBP（`backdrop`）呼叫 free（0x37416）、`ADD ESP,0x4`；推入 EDI（`sheet`）呼叫 free、`ADD ESP,0x4` |
| 000244b1 | src/anim/aniend.c:437-438 | 行為相同 | `JMP` 0x22BB7：進入 fd2_cast_status_cure_spell 的結尾（Ghidra 的 fd2_composite_battle_frame_zero），執行 `fd2_composite_battle_frame(0)` 並以本函式保存的四個暫存器還原、`RET` 返回。重建版的這個函式在 src/anim/aniend.c，與 src/spell/spelleff.c 不在同一個編譯單位，由自己的 `fd2_composite_battle_frame(0)` 與結尾產生同一組指令，只少這一條 `JMP`（`original_compiler.md`「編譯單位」）；沒有設定 EAX，函式沒有回傳值 |
