# fd2_animate_warp_light_rise

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022547-00022559 | src/spell/spellcin.c:742-748 | 行為相同 | `PUSH 0x2C`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。六個參數都在堆疊（cdecl，唯一的呼叫點 0x22348 之後呼叫者 `ADD ESP,0x18` 清除）。入口 +0xC（`snapshot`）載入 EBP、入口 +0x14（`circle_y`）載入 ESI，整個函式保留。重建版除了結尾（最後一段）之外 78 條指令與原版逐條相同 |
| 0002255d-00022594 | src/spell/spellcin.c:752-755 | 行為相同 | (`tile_x` − `data_fd2_battle_view_window_origin_x`（0x53AA9））× 0x18 加上 `snapshot` + 0x8088（`WORK_AREA_VIEW_OFFSET`），存 EBX；(`tile_y` − `data_fd2_battle_view_window_origin_y`（0x53AAD））以 (((d×4+d)×4−d)×64)×9 = d×0x2AC0（`TILE_SIZE * WORK_AREA_PITCH`）相乘後加 EBX，最後加 0x1C8（往下一列像素）。全是 32 位元加減乘，取低 32 位元，沒有範圍檢查，兩邊相同 |
| 00022599-000225a8 | src/spell/spellcin.c:756 | 行為相同 | `fd2_blit_sprite_with_decoded_pixels(sprite_dst, portal_sprite, WORK_AREA_PITCH)`：推入 0x1C8、入口 +0x18（推入一個參數後的 `[ESP+0x2C]`）、EAX，3 個參數 `ADD ESP,0xC`。目的地以 `snapshot` 為基底，畫進快照本身，不是工作區；被呼叫者是手寫組語函式，跨呼叫保留的值只有 EBP、ESI |
| 000225ab-000225b0 | src/spell/spellcin.c:758 | 行為相同 | `frame_iter` = 5（`WARP_LIGHT_RISE_LAST_FRAME`，EBX）後先跳到迴圈尾端 0x22635 的測試；第一次必定成立，所以 `palette_remap` 不需要初值，兩邊都沒有 |
| 000225b5-000225c1 | src/spell/spellcin.c:759-761 | 行為相同 | EDX = `data_fd2_graphics_palette_remap_tables_base`（0x53A6D）的值 p，32 位元讀 `[p+EBX*4+6]` 再加回 p，存 EDI（`palette_remap`），是第 5～0 個 256 byte 換色表的位址。每畫格重讀全域，兩邊相同 |
| 000225c3-000225d4 | src/spell/spellcin.c:763 | 行為相同 | `memmove(data_fd2_graphics_work_area_ptr, snapshot, WORK_AREA_SIZE)`：由右往左推入 0x25680、EBP、`[0x53A49]`；3 個參數 `ADD ESP,0xC`。快照已含傳送門精靈 |
| 000225d7-000225fb | src/spell/spellcin.c:767-769 | 行為相同 | `fd2_render_filled_circle_band_anim`：由右往左推入 EDI（換色表）、0xC0（`BATTLE_VIEW_HEIGHT`），接著算第 4 個引數：`circle_y` 以 `SAR EDX,0x1F`／`IDIV` 除以 5，再以 `IMUL` 乘 `frame_iter` 後推入；除法是有號的，src/ 的 `(int)circle_y` 也是有號除法，向零捨去。再推入 0xB（`WARP_CIRCLE_RADIUS`）、ESI（`circle_y`）、入口 +0x10（`circle_x`，推入五個參數後的 `[ESP+0x34]`）；6 個參數 `ADD ESP,0x18`。最後一格的起始列是 0 |
| 000225fe-00022627 | src/spell/spellcin.c:770-772 | 行為相同 | `fd2_blit_rectangle`：由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（來源列距）、重讀的 `[0x53A49]` + 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）；6 個參數 `ADD ESP,0x18` |
| 0002262a-00022631 | src/spell/spellcin.c:773 | 行為相同 | `delay(10)`（CRT，0x375B2）：1 個參數 `ADD ESP,4`；在畫面更新之後等待，每畫格一次 |
| 00022634-00022637 | src/spell/spellcin.c:758 | 行為相同 | `frame_iter--` 後與 0 做有號比較（`TEST`／`JGE`），5 到 0 固定 6 次；`frame_iter` 是 `int`，跳躍同為有號 |
| 0002263d-0002264e | src/spell/spellcin.c:776-777 | 行為相同 | `fd2_wait_n_bios_ticks(1)` 呼叫兩次，各 1 個參數 `ADD ESP,4`；src/ 也是分開的兩次呼叫，不是一次等 2 個 tick |
| 00022651-00022651 | src/spell/spellcin.c:778-779 | 行為相同 | `JMP 0x1E5B9` 進 `fd2_roll_stat_gain_and_show_message` 內相同框架的 `MOV EAX,EDI`／POP EBP、EDI、ESI、EBX／`RET` 尾段，是編譯器合併的結尾：回傳 EDI，即最後一格（第 0 個）的換色表位址，與 `return (int)palette_remap` 相同。重建版的兩個函式不在同一個編譯單位，有自己的同樣結尾，每次呼叫少這一條 `JMP`（`tests/timing/shared_epilogue.tsv`） |
