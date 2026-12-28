# 新單位出場動畫的逐次呼叫計數

`fd2_animate_party_addition_with_appear_effect(spawn_group)`（`src/anim/aniui.c`，原版 0x32999）是時序敏感的一般 C 函式：12 個畫格，每格以 `memmove` 還原工作區、在視窗附近的每個新單位上畫閃光精靈、把戰場視窗拷到畫面，再等 1 個 BIOS tick（0x32BA7-0x32BA9）；第 6、7、8 畫格（從 0 起算）另外重畫場景並存回備份。

驅動：從第 1 章待命快照直接呼叫。快照中有 12 個單位，以下以單位陣列的索引稱為 0 號～11 號；9 號已死亡（`flags` 位元 0）。每次呼叫前把 `data_fd2_battle_runtime_char_count` 寫成較小的值，放置單位的 `fd2_place_spawn_group_and_dump_tmp` 的替身再把它寫回 12，所以從寫入的值到 11 號的單位就是「新單位」，與原版在 0x329F8 先記下人數、呼叫後再讀人數的用法相同。11 號單位的欄座標由同一個替身從 5 改成 0x0E：視窗寬 13 格（`data_fd2_battle_view_window_width_tiles`），快照中所有單位的欄座標都在 11 以下，不改的話，原點欄是 0 時沒有單位落在右邊界之外。

新單位的座標（單位編號：欄, 列）：4：(1, 4)、5：(2, 2)、6：(4, 2)、7：(6, 1)、8：(3, 18)、9：(4, 23)、10：(2, 18)、11：(14, 19)。

| 驅動呼叫 | 原有人數 | 視窗原點 | 涵蓋 |
| --- | --- | --- | --- |
| 0 | 8 | (0, 15) | 11 號在右邊界之外（0x32A54） |
| 1 | 8 | (1, 15) | 11 號正好在右邊界上，畫出 |
| 2 | 8 | (4, 15) | 10 號在左邊界之外（0x32A45），8 號正好在左邊界上，畫出 |
| 3 | 8 | (0, 14) | 9 號正好在下邊界上，畫出 |
| 4 | 8 | (0, 13) | 9 號在下邊界之外（0x32A6C） |
| 5 | 8 | (1, 19) | 8、10 號在上邊界之外（0x32A5C），11 號正好在上邊界上，畫出 |
| 6 | 4 | (0, 15) | 8 個新單位；4～7 號在上邊界之外 |
| 7 | 10 | (0, 15) | 已死亡的 9 號改由原有單位的迴圈跳過（0x32B2E、0x32C58） |

其餘 7 次呼叫中，已死亡的單位由新單位的迴圈跳過（0x32B6A、0x32C94）；閃光精靈不看死亡位元，照樣畫。八次呼叫合起來，本函式的每條指令都執行到，每個條件跳躍的兩個方向也都走過。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 0 | 讀檔需要 DOS。緩衝區 0 放 FDOTHER.DAT 第 9 筆（閃光精靈表，0x329BE）；另一次載入的音效庫（0x329AA）只傳給下一列的播放函式與 `free`，內容不影響路徑 |
| `fd2_play_sfx_with_handle` | 無 | 進入 AIL 音效程式庫；沒有回傳值，也不寫會影響本函式路徑的狀態 |
| `malloc` | 回傳測試緩衝區 1 | 0x329D8 配置工作區備份；快照的 heap 中沒有這麼大（0x25680 bytes）的空閒區塊，CRT 會以 INT 31h 要記憶體（0x3D465），模擬器無法執行。`memmove` 依來源與目的位址的先後選擇路徑（0x373D2-0x373DD），測試緩衝區在兩邊都位於工作區之後，所以走同一條路徑 |
| `free` | 無 | 釋放上面三個緩衝區 |
| `fd2_place_spawn_group_and_dump_tmp` | 寫人數與 11 號單位的欄座標 | 讀寫檔案需要 DOS；效果見「驅動」 |
| `fd2_paint_char_sprite_at_world_pos`、`fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_redraw_terrain_tiles_under_chars` | 無 | 工作量隨兩邊快照不同的 BIOS tick 與動畫相位改變；各有自己的計數規格，沒有回傳值，也不寫會影響本函式路徑的狀態 |

`memmove`、`fd2_blit_sprite_with_decoded_pixels`、`fd2_blit_rectangle`、`fd2_clear_keyboard_buffer` 照常執行並計入。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_party_addition_with_appear_effect(spawn_group)` | 驅動呼叫的序號、原有人數、視窗原點 | 原有人數分開兩段迴圈（0x32B15、0x32B4D），視窗原點決定哪些新單位畫閃光精靈（0x32A3D-0x32A6C）；單位資料兩邊相同。參數只轉傳給替身（0x329FE），不影響路徑 |

```timing
snapshots idle 1
dat fd2_game_files/FDOTHER.DAT 9 buf0
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x00 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0F 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x01 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x04 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x00 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0E 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0D 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x08 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x01 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x13 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x04 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_x 0x00 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0F 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
set data_fd2_battle_runtime_char_count 0x0A 0x00 0x00 0x00
call fd2_animate_party_addition_with_appear_effect 2
marker fd2_wait_n_bios_ticks
stub fd2_load_dat_resource eax=buf0
stub fd2_play_sfx_with_handle
stub malloc eax=buf1
stub free
stub fd2_place_spawn_group_and_dump_tmp &data_fd2_battle_runtime_char_count=0C000000 *data_fd2_battle_runtime_char_array_ptr+0x370=0E
stub fd2_paint_char_sprite_at_world_pos
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_redraw_terrain_tiles_under_chars
track fd2_animate_party_addition_with_appear_effect arg0:x drv mem:data_fd2_battle_runtime_char_count+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```
