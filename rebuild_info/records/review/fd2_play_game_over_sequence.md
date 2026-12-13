# fd2_play_game_over_sequence

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022e5c-00022e66 | src/anim/aniend.c:355-357 | 行為相同 | `PUSH 0x1C`／`CALL __CHK` 是編譯器的堆疊探測；只 `PUSH EBX` 保存，沒有框架與區域堆疊槽。沒有參數、沒有回傳值（`void`），EBX 在 0x22E90 寫入前沒有被讀 |
| 00022e67-00022e70 | src/anim/aniend.c:359-361 | 行為相同 | `fd2_set_bgm_track_with_fade(BGM_TRACK_STOP, 1)`：由右往左推入 1、−1，cdecl 兩個參數 `ADD ESP,0x8`。`BGM_TRACK_STOP` 是 −1，以 32 位元立即數推入；第 2 個參數在 callee 的停止分支不被讀取 |
| 00022e73-00022e7a | src/anim/aniend.c:362 | 行為相同 | `fd2_wait_n_bios_ticks(1)`：推入 1，`ADD ESP,0x4` |
| 00022e7d | src/anim/aniend.c:363 | 行為相同 | `fd2_play_palette_fade_to_black()`：沒有參數的直接呼叫 |
| 00022e82-00022e92 | src/anim/aniend.c:364-365 | 行為相同 | `fd2_load_dat_resource(data_fd2_string_resource_filename_fdother_dat, 0, FDOTHER_GAME_OVER_SPRITES)`：由右往左推入 0x4F、0、0x51A4D（fixup 指向 `data_fd2_string_resource_filename_fdother_dat`），3 個參數 `ADD ESP,0xC`；第 2 個參數 0 表示沒有要先釋放的舊緩衝區。回傳值存進 EBX（`sprite_sheet`），到函式結束不再改變 |
| 00022e95-00022ea6 | src/anim/aniend.c:366 | 行為相同 | `memset(SCREEN_BASE, 0, SCREEN_SIZE)`：由右往左推入 0xFA00、0、0xA0000，3 個參數 `ADD ESP,0xC`，把整個 mode 13h 畫面清成調色盤第 0 色 |
| 00022ea9-00022ebd | src/anim/aniend.c:367 | 行為相同 | `fd2_blit_indexed_sprite(sprite_sheet, 0, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH)`：由右往左推入 −1、0x140、0xA0000、0、EBX，5 個參數 `ADD ESP,0x14` |
| 00022ec0 | src/anim/aniend.c:368 | 行為相同 | `fd2_play_palette_fade_in()`：沒有參數的直接呼叫 |
| 00022ec5-00022ecc | src/anim/aniend.c:369 | 行為相同 | `fd2_wait_n_bios_ticks(9)`：推入 9，`ADD ESP,0x4` |
| 00022ecf-00022ee3 | src/anim/aniend.c:370 | 行為相同 | `fd2_blit_indexed_sprite(sprite_sheet, 1, SCREEN_BASE, SCREEN_PITCH, RLE_PALETTE_OP_PASSTHROUGH)`：由右往左推入 −1、0x140、0xA0000、1、EBX，5 個參數 `ADD ESP,0x14`；中間沒有清畫面，第 1 張疊在第 0 張上 |
| 00022ee6-00022eed | src/anim/aniend.c:371 | 行為相同 | `fd2_wait_n_bios_ticks(36)`：推入 0x24，`ADD ESP,0x4` |
| 00022ef0-00022ef1 | src/anim/aniend.c:372-373 | 行為相同 | 原版 `PUSH EBX` 後 `JMP 0x15E94`，借用 fd2_cleanup_dialog_sprite_buffer 的 `CALL free`／`ADD ESP,4`／`POP EBX`／`RET`；重建版是自己的 `free(sprite_sheet)` 呼叫與結尾，釋放同一個緩衝區、還原 EBX 後返回，呼叫者不使用 EAX |
