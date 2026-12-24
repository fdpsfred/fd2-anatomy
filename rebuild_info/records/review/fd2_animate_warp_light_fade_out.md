# fd2_animate_warp_light_fade_out

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022656-00022668 | src/spell/spellcin.c:794-804 | 行為相同 | `PUSH 0x2C`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。七個參數都在堆疊（cdecl，唯一的呼叫點 0x2244E 之後呼叫者 `ADD ESP,0x1C` 清除）。入口 +0xC（`snapshot`）載入 EDI、+0x14（`circle_y`）載入 EBP，整個迴圈保留，src/ 以兩個區域變數寫出；第 1、2、6、7 個參數沒有指令讀取。沒有回傳值。重建版 48 條指令與原版逐條相同 |
| 0002266c-0002266e | src/spell/spellcin.c:806 | 行為相同 | `frame = 0`（EBX）後先跳到迴圈尾端 0x226E0 的測試 |
| 00022670-0002267c | src/spell/spellcin.c:808-809 | 行為相同 | EDX = `data_fd2_graphics_palette_remap_tables_base`（0x53A6D）的值 p，32 位元讀 `[p+EBX*4+6]` 再加回 p，存 ESI（`frame_remap`）；10 個畫格依序取換色表 0～9。每畫格重讀全域，兩邊相同 |
| 0002267e-0002268f | src/spell/spellcin.c:810 | 行為相同 | `memmove(data_fd2_graphics_work_area_ptr, background, WORK_AREA_SIZE)`：由右往左推入 0x25680、EDI、`[0x53A49]`；3 個參數 `ADD ESP,0xC` |
| 00022692-000226a6 | src/spell/spellcin.c:811-812 | 行為相同 | `fd2_render_filled_circle_band_anim`：由右往左推入 ESI（換色表）、0xC0（`BATTLE_VIEW_HEIGHT`，結束列）、0（起始列）、0xB（`WARP_CIRCLE_RADIUS`）、EBP（圓心列）、入口 +0x10（圓心欄，推入五個參數後的 `[ESP+0x34]`）；6 個參數 `ADD ESP,0x18`。除了換色表，每畫格的引數都相同 |
| 000226a9-000226d2 | src/spell/spellcin.c:813-815 | 行為相同 | `fd2_blit_rectangle`：由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（來源列距）、重讀的 `[0x53A49]` + 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）；6 個參數 `ADD ESP,0x18` |
| 000226d5-000226dc | src/spell/spellcin.c:816 | 行為相同 | `fd2_wait_n_bios_ticks(1)`：1 個參數 `ADD ESP,4`；在畫面更新之後等待，每畫格一次 |
| 000226df-000226e3 | src/spell/spellcin.c:806 | 行為相同 | `frame++` 後與 0xA 做有號比較（`JL`），固定 10 次；`frame` 是 `int`，跳躍同為有號 |
| 000226e5-000226e9 | src/spell/spellcin.c:818 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，EAX 沒有設定 |
