# fd2_animate_warp_portal_open_at

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022470-0002247e | src/spell/spellcin.c:667-673 | 行為相同 | `PUSH 0x2C`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。三個參數都在堆疊（cdecl，唯一的呼叫點 0x222D1 之後呼叫者 `ADD ESP,0xC` 清除）。入口 +8（`tile_y`）載入 EBP，整個迴圈保留；`tile_x`、`snapshot` 每畫格從堆疊讀。沒有回傳值。重建版 64 條指令與原版逐條相同，只有 0x224C6 `LEA` 的兩個來源暫存器次序相反 |
| 00022482-00022484 | src/spell/spellcin.c:675 | 行為相同 | `frame = 0`（ESI）後先跳到迴圈尾端 0x22539 的測試 |
| 00022489-00022496 | src/spell/spellcin.c:678-681 | 行為相同 | EAX = `frame` + 0x72（`WARP_PORTAL_FIRST_SPRITE`），EDX = `data_fd2_resource_portrait_sheet_ptr`（0x53AD1）的值 p，32 位元讀 `[p+EAX*4+6]` 再加回 p，存 EDI（`portal_sprite`）；11 個畫格讀 +0x1CE～+0x1F6。精靈編號另寫成一個敘述，與原版獨立的 `LEA` 相同。每畫格重讀全域，兩邊相同 |
| 00022498-000224ac | src/spell/spellcin.c:683 | 行為相同 | `memmove(data_fd2_graphics_work_area_ptr, snapshot, WORK_AREA_SIZE)`：由右往左推入 0x25680、入口 +0xC（推入一個參數後的 `[ESP+0x20]`）、`[0x53A49]`；3 個參數 `ADD ESP,0xC` |
| 000224af-000224e9 | src/spell/spellcin.c:687-690 | 行為相同 | (`tile_x` − `data_fd2_battle_view_window_origin_x`（0x53AA9））× 0x18，加上 `[0x53A49]` + 0x8088（`WORK_AREA_VIEW_OFFSET`）存 EBX；(`tile_y` − `data_fd2_battle_view_window_origin_y`（0x53AAD））以 (((d×4+d)×4−d)×64)×9 = d×0x2AC0（`TILE_SIZE * WORK_AREA_PITCH`）相乘，加 EBX，最後加 0x1C8（往下一列像素）。全是 32 位元加減乘，取低 32 位元，沒有範圍檢查，兩邊相同。0x224C6 原版是 `LEA EBX,[EAX+EDX]`、重建版是 `[EDX+EAX]`，和相同；改變加數次序的寫法會改掉 0x224AF-0x224C1 的暫存器 |
| 000224ee-000224fa | src/spell/spellcin.c:691 | 行為相同 | `fd2_blit_sprite_with_decoded_pixels(sprite_dst, portal_sprite, WORK_AREA_PITCH)`：推入 0x1C8、EDI、EAX，3 個參數 `ADD ESP,0xC`；被呼叫者是手寫組語函式，跨呼叫保留的值在 ESI、EBP 與堆疊 |
| 000224fd-000224fd | src/spell/spellcin.c:692 | 行為相同 | `fd2_composite_all_chars_overlay()`：沒有參數、沒有回傳值 |
| 00022502-0002252b | src/spell/spellcin.c:693-695 | 行為相同 | `fd2_blit_rectangle`：由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（來源列距）、重讀的 `[0x53A49]` + 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）；6 個參數 `ADD ESP,0x18` |
| 0002252e-00022535 | src/spell/spellcin.c:696 | 行為相同 | `fd2_wait_n_bios_ticks(1)`：1 個參數 `ADD ESP,4`；在畫面更新之後等待，每畫格一次 |
| 00022538-0002253c | src/spell/spellcin.c:675 | 行為相同 | `frame++` 後與 0xB（`WARP_PORTAL_FRAME_COUNT`）做有號比較（`JL`），固定 11 次；`frame` 是 `int`，跳躍同為有號 |
| 00022542-00022546 | src/spell/spellcin.c:698 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，EAX 沒有設定 |
