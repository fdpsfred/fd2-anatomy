# 讀取戰場存檔的逐次呼叫計數

從 CH02 待命計時快照呼叫一次 `fd2_load_save_and_init_engine()`（`src/life/main.c`），存檔是真實的 `tests/saves/battle/ch02.sav`：檔案的 0x59CB byte 以 `load` 放進測試緩衝區 0，`malloc` 回傳這個緩衝區，`fread` 不執行，所以緩衝區的內容就是讀進來的存檔。之後的解密（`fd2_save_crypt_buffer`）、檢查碼（`fd2_save_compute_checksum`）、淡出（`fd2_play_palette_fade_to_black`）、`memmove`、`fd2_load_chapter_background_layers`、逐單位的迴圈（21 個單位）、9 格回合橫幅與 4 格落下都照常執行並計入。

時序敏感的是結尾的兩段動畫。橫幅的 9 格直接畫在畫面上，每格等 `delay(70)`（0x10503），最後一格再等 `delay(500)`（0x10515）。落下的 4 格各以 `fd2_blit_rectangle` 把戰場視窗拷到畫面（在 0x105A7 呼叫，照常執行），再等 1 個 BIOS tick（0x105B1）。最後重畫戰場並等 `delay(200)`（0x105FA）。

三次 `malloc`（存檔、`chapter_battle_setup`、戰場單位陣列）都得到測試緩衝區 0，也就是三塊重疊。走的路徑不受影響：

- 戰場設定的 `memmove`（0x101CF）來源與目的相同，在 0x373D4 直接返回，內容仍是存檔開頭的設定。遊戲中這裡會搬 0x8A3 byte，所以那一次搬移沒有計到。
- 單位陣列的 `memmove`（0x10311）把 21 筆共 0x690 byte 從緩衝區 +0x12A3 搬到 +0，蓋掉的是戰場設定的前段。函式在這之前已讀完設定中它要的欄位：圖塊集編號、出擊名額與出場紀錄數（0x10238、0x10283、0x1028D）。
- 名冊（+0x8A3）在 0x10121 已搬到名冊緩衝區；之後才讀的事件旗標（+0x30A3）與純量（+0x30C3）不在被蓋掉的範圍內。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`（`marker`） | 無 | 等待函式 |
| `malloc` | 回傳測試緩衝區 0 | 見上；回傳值不是 0 就走正常路徑（0x10030、0x10198、0x102C8 的檢查） |
| `free` | 無 | 釋放的是測試緩衝區與快照中原有的區塊，不影響路徑 |
| `fopen`（回傳 1）、`fread`、`fwrite`、`fclose` | 無 | 檔案 I/O（INT 21h）；函式不檢查它們的回傳值 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（FDFIELD.DAT 第 3 筆：CH02 的戰場地圖） | 六次載入（調色盤、出場位置表、本章文字、地圖、圖塊圖形、圖塊屬性）都是檔案 I/O。函式自己只讀地圖的寬與高（0x10221、0x1022A），所以放真實的地圖；其他五個指標指向的內容，照常執行的程式都不讀 |
| `fd2_load_map_sprites_to_cache` | 回傳 0 | 逐單位從 FDICON.B24 讀地圖小圖（檔案 I/O），回傳快取的格號；0 是第一格。回傳值只存進單位紀錄的 +2（0x10391） |
| `fd2_battle_reset_tile_transient_state` | 無 | 沒有回傳值，不影響路徑；計數由 [`battle_reset_tile_transient_state.md`](battle_reset_tile_transient_state.md) 負責 |
| `fd2_tick_tile_event_animations`、`fd2_composite_battle_frame`、`fd2_play_palette_fade_in` | 無 | 它們要讀剛載入的圖塊屬性、圖塊圖形與調色盤，這裡那些指標指向的是地圖，沒有正確的輸入；`fd2_composite_battle_frame` 的工作量還會隨動畫相位改變。三者都沒有回傳值，不影響路徑 |
| `fd2_set_bgm_track_with_fade` | 無 | 要從檔案載入樂曲，並進入 AIL 音效程式庫（硬體 I/O 與計時器）；沒有回傳值 |
| `fd2_alloc_and_blit_indexed_sprite_chunk`（回傳測試緩衝區 2）、`fd2_render_decimal_number_to_buffer`、`fd2_cleanup_dialog_sprite_buffer` | 無 | 橫幅與回合數的繪圖、畫面的還原；回傳值（備份區）只交給同樣不執行的還原函式 |
| `fd2_clear_keyboard_buffer` | 無 | 只改 BIOS 的鍵盤緩衝區指標，不影響路徑；計數由 [`clear_keyboard_buffer.md`](clear_keyboard_buffer.md) 負責 |

套用共用結尾紀錄（0x1061B 的 `JMP 0x22BBE`）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_load_save_and_init_engine()` | 第幾次呼叫 | 沒有參數，只呼叫一次。決定路徑的輸入兩邊相同：存檔是同一個檔；快照中的調色盤（淡出時每個減到負數的分量多執行歸零的指令，0x11D97、0x11DBF、0x11DEB-0x11DED）內容相同；要不要先釋放舊區塊所看的指標（0x1016F、0x1029F、0x10330、0x1066C、0x1068D）兩邊同樣是 0 或同樣不是 0 |

沒有走到的路徑：三個 `malloc` 失敗的出口（0x10034、0x1019C、0x102CC）、檢查碼不符時的存檔毀損對話（0x100BD-0x10105），以及 `fd2_load_chapter_background_layers` 中釋放舊背景緩衝區（0x10675、0x10696）與替第 10、18、22～26、28～30 章準備背景的部分（0x106C9-0x106CB、0x106F8-0x107D3、0x107DD-0x10849、0x1085C-0x10883；第 2 章沒有背景，比較完章號就返回）。

```timing
snapshots idle 2
load buf0 tests/saves/battle/ch02.sav
dat fd2_game_files/FDFIELD.DAT 3 buf1
call fd2_load_save_and_init_engine
marker delay
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
stub fopen eax=1
stub fread
stub fwrite
stub fclose
stub fd2_load_dat_resource eax=buf1
stub fd2_load_map_sprites_to_cache eax=0
stub fd2_set_bgm_track_with_fade
stub fd2_tick_tile_event_animations
stub fd2_composite_battle_frame
stub fd2_play_palette_fade_in
stub fd2_alloc_and_blit_indexed_sprite_chunk eax=buf2
stub fd2_render_decimal_number_to_buffer
stub fd2_cleanup_dialog_sprite_buffer
stub fd2_clear_keyboard_buffer
stub fd2_battle_reset_tile_transient_state
track fd2_load_save_and_init_engine seq
epilogue fd2_load_save_and_init_engine
```
