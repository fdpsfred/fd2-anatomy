# fd2_cast_screen_wide_spell_with_fade

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024618-00024629 | src/spell/spellcin.c:878-887 | 行為相同 | `PUSH 0x34`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,8` 是兩個圓心座標。四個參數都在堆疊（cdecl，呼叫者 `ADD ESP,0x10` 清除），EAX、EDX 在讀取前先被寫入、ECX 不讀。第 3 個參數 `radius` 載入 ESI，整個迴圈就地累加。沒有回傳值。重建版 90 條指令與原版逐條相同，兩個區域變數的位移也相同 |
| 0002462d-0002462d | src/spell/spellcin.c:889 | 行為相同 | `fd2_load_spell_sfx_bank()`：沒有參數，在計算座標之前呼叫；載入的音效庫存在 0x53B13 |
| 00024632-0002463a | src/spell/spellcin.c:893 | 行為相同 | `IMUL EAX,[ESP+0x1C],0x18`：第 1 個參數 × `TILE_SIZE` + 0xC，存 [ESP+4]（`circle_x`）；取低 32 位元，有號與無號結果相同 |
| 0002463e-00024646 | src/spell/spellcin.c:894 | 行為相同 | 第 2 個參數 × `TILE_SIZE` + 0x10，存 [ESP]（`circle_y`） |
| 00024649-00024656 | src/spell/spellcin.c:896 | 行為相同 | `malloc(WORK_AREA_SIZE)`（0x25680），1 個參數 `ADD ESP,4`；回傳值存 EBP（`snapshot`），兩邊都不檢查 0 |
| 00024658-00024678 | src/spell/spellcin.c:897-900 | 行為相同 | `fd2_composite_battle_tile_map`：由右往左推入 `[0x53AAD]`（視窗原點 Y）、`[0x53AA9]`（視窗原點 X）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、快照 + 0x8088（`WORK_AREA_VIEW_OFFSET`）；6 個參數 `ADD ESP,0x18` |
| 0002467b-0002468a | src/spell/spellcin.c:901 | 行為相同 | `fd2_play_sfx_with_handle([0x53B13], 0xB, 1)`：由右往左推入 1、0xB、音效庫指標；3 個參數 `ADD ESP,0xC` |
| 0002468d-00024692 | src/spell/spellcin.c:903 | 行為相同 | `frame_iter = 9`（EBX）後先跳到迴圈尾端 0x2470A 的測試 |
| 00024694-000246a0 | src/spell/spellcin.c:906-908 | 行為相同 | EDX = `data_fd2_graphics_palette_remap_tables_base`（0x53A6D）的值 p，32 位元讀 `[p+EBX*4+6]` 再加回 p，存 EDI（`palette_remap`）；依序取換色表 9～1，每畫格重讀全域 |
| 000246a2-000246b3 | src/spell/spellcin.c:910 | 行為相同 | `memmove(data_fd2_graphics_work_area_ptr, snapshot, WORK_AREA_SIZE)`：由右往左推入 0x25680、EBP、`[0x53A49]`；3 個參數 `ADD ESP,0xC` |
| 000246b6-000246cc | src/spell/spellcin.c:911-912 | 行為相同 | `fd2_render_filled_circle_band_anim`：由右往左推入 EDI（換色表）、0xC0（`BATTLE_VIEW_HEIGHT`，結束列）、0（起始列）、ESI（`radius`）、推入四個參數後的 `[ESP+0x10]`（入口 −0x18，`circle_y`）、再推一個後的 `[ESP+0x18]`（入口 −0x14，`circle_x`）；6 個參數 `ADD ESP,0x18` |
| 000246cf-000246f8 | src/spell/spellcin.c:913-915 | 行為相同 | `fd2_blit_rectangle`：由右往左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（來源列距）、重讀的 `[0x53A49]` + 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）；6 個參數 `ADD ESP,0x18` |
| 000246fb-000246fb | src/spell/spellcin.c:916 | 行為相同 | `ADD ESI,[ESP+0x28]`：`radius` 加第 4 個參數（`radius_increment`），32 位元加法，負值也相同；在畫完之後加，所以第一格用的是傳入的半徑 |
| 000246ff-00024706 | src/spell/spellcin.c:917 | 行為相同 | `delay(5)`：1 個參數 `ADD ESP,4`；每畫格一次，最後一格也等 |
| 00024709-0002470c | src/spell/spellcin.c:903 | 行為相同 | `frame_iter--` 後 `TEST EBX,EBX`／`JG`（有號）大於 0 才繼續，固定 9 次；`frame_iter` 是 `int`，跳躍同為有號 |
| 0002470e-00024714 | src/spell/spellcin.c:920 | 行為相同 | `free(snapshot)`，1 個參數 `ADD ESP,4` |
| 00024717-00024721 | src/spell/spellcin.c:921 | 行為相同 | `delay(0x1F4)`，即 500 毫秒 |
| 00024724-00024726 | src/spell/spellcin.c:923 | 行為相同 | `brightness_add = 0`（EBX）後先跳到迴圈尾端 0x24745 的測試 |
| 00024728-00024735 | src/spell/spellcin.c:924 | 行為相同 | `fd2_set_vga_palette_range_with_add(0, 0xFF, EBX)`：由右往左推入加亮量、`VGA_DAC_LAST_INDEX`、0；3 個參數 `ADD ESP,0xC`；副作用是寫 VGA 色盤 |
| 00024738-0002473f | src/spell/spellcin.c:925 | 行為相同 | `delay(4)`，1 個參數 `ADD ESP,4` |
| 00024742-00024748 | src/spell/spellcin.c:923 | 行為相同 | 每步加 2，與 0x40（`VGA_DAC_LEVEL_COUNT`）做有號比較（`JL`），固定 32 次，加亮量 0、2、…、0x3E；`brightness_add` 是 `int`，跳躍同為有號 |
| 0002474a-0002474a | src/spell/spellcin.c:928 | 行為相同 | 再呼叫一次 `fd2_load_spell_sfx_bank()`；兩邊都不先釋放開頭載入的那一份，也不把色盤寫回原色 |
| 0002474f-0002474f | src/spell/spellcin.c:929 | 行為相同 | `JMP 0x10B46` 進入別的函式本體內的共用結尾（`ADD ESP,8`、還原 EBP、EDI、ESI、EBX、`RET`）；重建版同樣以一條 `JMP` 進入同一個檔中的相同結尾。EAX 沒有設定 |
