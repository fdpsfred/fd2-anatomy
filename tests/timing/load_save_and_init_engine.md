# 讀取戰場存檔的逐次呼叫計數

從 CH02 待命計時快照呼叫一次 `fd2_load_save_and_init_engine()`（`src/life/main.c`），存檔是真實的 `tests/saves/battle/ch02.sav`：檔案的 0x59CB byte 以 `load` 放進測試緩衝區 0，`malloc` 回傳這個緩衝區，`fread` 不執行，所以緩衝區的內容就是讀進來的存檔。之後的解密（`fd2_save_crypt_buffer`）、檢查碼（`fd2_save_compute_checksum`，相符所以不走存檔毀損的對話）、淡出（`fd2_play_palette_fade_to_black`）、各段 `memmove`、逐單位的迴圈（21 個單位）、9 格回合橫幅與 4 格落下都照常執行並計入。

時序敏感的是結尾的兩段動畫：橫幅的 9 格之間只等 `delay(70)`（0x10503，最後一格再等 `delay(500)`，0x10515），落下的 4 格各等 1 個 BIOS tick（0x105B1），其間每格把戰場視窗拷到畫面（`fd2_blit_rectangle`，照常執行）。

三次 `malloc`（存檔、`chapter_battle_setup`、戰場單位陣列）都得到測試緩衝區 0。走的路徑不受影響：函式在配置下一塊之前已讀完前一塊中它要的欄位——圖塊集編號、出擊名額與出場紀錄數在 0x10233-0x10291 讀出，之後才配置單位陣列（0x102BB）；名冊在 0x10121 已搬到名冊緩衝區；單位陣列的 `memmove` 從緩衝區 +0x12A3 搬到 +0（最多 0x1E00 byte，重疊由 `memmove` 處理），蓋掉的是已經用完的戰場設定與名冊，之後讀的事件旗標（+0x30A3）與純量（+0x30C3）不在範圍內。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`（`marker`） | 無 | 等待函式 |
| `malloc` | 回傳測試緩衝區 0 | 見上；回傳值不是 0 就走正常路徑（0x10030、0x10198、0x102C8 的檢查） |
| `free` | 無 | 釋放的是測試緩衝區與快照中原有的區塊，不影響路徑 |
| `fopen`（回傳 1）、`fread`、`fwrite`、`fclose` | 無 | 檔案 I/O（INT 21h）；函式不檢查它們的回傳值 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（FDFIELD.DAT 第 3 筆：CH02 的戰場地圖） | 六次載入（調色盤、出場位置表、本章文字、地圖、圖塊圖形、圖塊屬性）都是檔案 I/O。函式自己只讀地圖的寬與高（0x10221、0x1022A），所以放真實的地圖；其他五個指標只交給不執行的函式 |
| `fd2_load_portrait_to_cache` | 回傳 0 | 逐單位從 FDICON.B24 讀頭像（檔案 I/O），回傳快取的格號；0 是第一格 |
| `fd2_battle_reset_tile_transient_state`、`fd2_tick_tile_event_animations`、`fd2_composite_battle_frame`、`fd2_play_palette_fade_in` | 無 | 屬於別的單位、尚未改寫或工作量隨動畫相位改變；計數由它們自己的單位與 `composite_battle_frame.md` 負責 |
| `fd2_set_bgm_track_with_fade` | 無 | 進入 AIL 音效程式庫（硬體 I/O 與計時器）；本單位的這個函式不是時序敏感函式 |
| `fd2_alloc_and_blit_indexed_sprite_chunk`（回傳測試緩衝區 2）、`fd2_render_decimal_number_to_buffer`、`fd2_cleanup_dialog_sprite_buffer` | 無 | 橫幅的繪圖與還原，屬於別的單位、指令數與原版不同；回傳值（備份區）只交給同樣不執行的還原函式 |
| `fd2_clear_keyboard_buffer` | 無 | 屬於別的單位；不影響路徑 |

套用共用結尾紀錄（0x1061B 的 `JMP 0x22BBE`）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_load_save_and_init_engine()` | 第幾次呼叫 | 沒有參數；輸入是存檔的內容，兩邊是同一個檔 |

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
stub fd2_load_portrait_to_cache eax=0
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
