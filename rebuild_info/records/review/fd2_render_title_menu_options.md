# fd2_render_title_menu_options

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001ff79-0001ff7e | src/gfx/rndstat.c:919-922 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，不保存暫存器、沒有堆疊框架。cdecl 堆疊參數：入口 +4 是 `sheet`、+8 是 `selected_option`、+0xC 是 `option_count`，整個函式都從堆疊讀，不載入暫存器。`sprite` 是放在 EAX 的區域變數 |
| 0001ff83-0001ff8f | src/gfx/rndstat.c:924-927 | 行為相同 | `MOV EAX,0x1` 是 `sprite = TITLE_MENU_SPRITE_NEW_GAME`；`CMP dword ptr [ESP+0x8],0x0`／`JNZ` 是 `selected_option == 0` 的相等比較（號性無關，0xFFFFFFFF 的 `TITLE_MENU_NO_HIGHLIGHT` 不相等），相等時 `MOV EAX,0x2` 是 `TITLE_MENU_SPRITE_NEW_GAME_SELECTED` |
| 0001ff94-0001ffa8 | src/gfx/rndstat.c:928 | 行為相同 | 由右而左推入 `sprite`（EAX）、`sheet`（推入一個值後 `[ESP+0x8]` 即入口 +4）、`SCREEN_PITCH`（0x140）、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 164)` = 0xA0000 + 164×0x140 + 129 = 0xACD81，`CALL 0x16886` 呼叫 fd2_blit_indexed_sprite_rle（cdecl 4 個 dword 參數），`ADD ESP,0x10` 由呼叫者清除，回傳值不用 |
| 0001ffab-0001ffb0 | src/gfx/rndstat.c:930 | 行為相同 | `CMP dword ptr [ESP+0xc],0x1`／`JLE 0x1FFDA` 是 `option_count > 1` 的有號比較（int32 參數），不成立時跳過第 1 個選項；`option_count` 在 0x80000000 以上時不畫，與原版一致 |
| 0001ffb2-0001ffbe | src/gfx/rndstat.c:931-934 | 行為相同 | `MOV EAX,0x3` 是 `TITLE_MENU_SPRITE_LOAD_SLOT`；`CMP [ESP+0x8],0x1`／`JNZ` 是 `selected_option == 1`，相等時 `MOV EAX,0x4` 是 `TITLE_MENU_SPRITE_LOAD_SLOT_SELECTED` |
| 0001ffc3-0001ffd7 | src/gfx/rndstat.c:935 | 行為相同 | 推入 `sprite`、`sheet`（`[ESP+0x8]`）、0x140、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 173)` = 0xAD8C1，呼叫 fd2_blit_indexed_sprite_rle 後清除 0x10 |
| 0001ffda-0001ffdf | src/gfx/rndstat.c:938 | 行為相同 | `CMP dword ptr [ESP+0xc],0x2`／`JLE 0x20009` 是 `option_count > 2` 的有號比較，不成立時跳到 RET |
| 0001ffe1-0001ffed | src/gfx/rndstat.c:939-942 | 行為相同 | `MOV EAX,0x5` 是 `TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE`；`CMP [ESP+0x8],0x2`／`JNZ` 是 `selected_option == 2`，相等時 `MOV EAX,0x6` 是 `TITLE_MENU_SPRITE_LOAD_BATTLE_SAVE_SELECTED` |
| 0001fff2-00020006 | src/gfx/rndstat.c:943 | 行為相同 | 推入 `sprite`、`sheet`（`[ESP+0x8]`）、0x140、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 129, 182)` = 0xAE401，呼叫 fd2_blit_indexed_sprite_rle 後清除 0x10 |
| 00020009-00020009 | src/gfx/rndstat.c:945 | 行為相同 | `RET` 不帶 byte 數（cdecl 由呼叫者清除參數），不設定 EAX，沒有回傳值 |
