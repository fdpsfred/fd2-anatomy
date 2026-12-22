# 顯示移動範圍時等待按鍵的逐次呼叫計數

`fd2_wait_input_with_status_panel_repaint(char_idx)`（`src/input/input.c`，原版 0x18B84）在 BIOS 鍵盤緩衝區有鍵之前反覆輪詢，tick 與上次重畫時不同就重畫戰場視窗與迷你狀態面板一次。執行的指令只取決於四件事：游標畫面欄是否小於 7（0x18B96 `CMP`、0x18B9D `JGE`；小於時多走 0x18BA4 的 `JMP`）、每一輪開頭緩衝區是否有鍵（0x18BB2 `JNZ`）、tick 是否等於上次重畫的 tick（0x18BC1 `CMP`、0x18BC3 `JZ`），以及輪數。`char_idx` 只在 0x18C01 推入成引數，不影響路徑。

這個迴圈只在有鍵時離開，所以由 `fd2_update_palette_cycle_anim` 的替身效果模擬「輪詢中按下一個鍵」：BIOS 在尾指標 0x41C 所指的位置存入一個鍵後把它加 2。每個驅動呼叫之前以 `bda 0x41A` 把頭、尾指標寫成同一組值（0x1E 是緩衝區的起點，頭尾相等是空的），`fd2_check_keyboard_buffer_nonempty` 照常執行並計入。用 CH01 待命快照直接呼叫，各組值與路徑：

- 第 0 個：游標在第 0 欄，頭 0x1E、尾 0x20（呼叫前已經有鍵）：第一次檢查就返回，迴圈本體執行 0 次。
- 第 1、2 個：游標在第 6 欄與第 7 欄（分界的兩側），緩衝區是空的，tick 0x028D：第一輪 0x18BC1 不相等，重畫一次，第二次檢查有鍵而返回。
- 第 3 個：游標在第 12 欄，緩衝區是空的，tick 的低 16 位元是 0：驅動呼叫的暫存器都是 0，第一輪的 ESI 等於 tick，0x18BC3 跳回 0x18BAB，不重畫，第二次檢查有鍵而返回。遊戲中走這條路徑的是同一個 tick 之內的第二輪以後（ESI 是 0x18C65 存的 tick）；第一輪的 ESI 是呼叫者留下的 `runtime_char` 指標（0x188D7），不會等於 16 位元有號延伸的值。

繪圖與調色盤函式都設為 `stub`：它們沒有回傳值給本函式使用，屬於別的處理單位，工作量隨兩邊快照不同的動畫相位改變；這份規格數的是本函式自己的指令（含每個 `CALL` 前的推入與之後的清堆疊）與鍵盤緩衝區的檢查。原版從 0x18BB2 直接跳到 `fd2_player_action_menu_loop` 的共用尾段 0x18B7F，重建版跳到相同的指令，兩邊都沒有多的 `JMP`，不需要 `epilogue`。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_wait_input_with_status_panel_repaint` | `arg0:v`、`mem:data_fd2_battle_cursor_screen_x+0:4`、`drv` | 0x18B96 讀游標畫面欄的 dword 決定 0x18B9D；鍵盤緩衝區指標與 tick 在 BIOS 資料區、沒有名稱，放不進指紋，由 `drv` 區分各組（兩邊同一個驅動呼叫之前寫的是同一組 bytes） |

```timing
snapshots idle 1
bda 0x46C 0x8D 0x02 0x00 0x00
bda 0x41A 0x1E 0x00 0x20 0x00
set data_fd2_battle_cursor_screen_x 0x00 0x00 0x00 0x00
call fd2_wait_input_with_status_panel_repaint 0
bda 0x41A 0x1E 0x00 0x1E 0x00
set data_fd2_battle_cursor_screen_x 0x06 0x00 0x00 0x00
call fd2_wait_input_with_status_panel_repaint 0
bda 0x41A 0x1E 0x00 0x1E 0x00
set data_fd2_battle_cursor_screen_x 0x07 0x00 0x00 0x00
call fd2_wait_input_with_status_panel_repaint 0
bda 0x46C 0x00 0x00 0x01 0x00
bda 0x41A 0x1E 0x00 0x1E 0x00
set data_fd2_battle_cursor_screen_x 0x0C 0x00 0x00 0x00
call fd2_wait_input_with_status_panel_repaint 0
stub fd2_update_palette_cycle_anim 0x41C=20
stub fd2_tick_chapter_palette_animation
stub fd2_composite_battle_tile_map
stub fd2_paint_cursor_overlay_pattern
stub fd2_composite_all_chars_overlay
stub fd2_render_mini_char_status_panel
stub fd2_render_terrain_info_hud_panel
stub fd2_blit_rectangle
track fd2_wait_input_with_status_panel_repaint arg0:v mem:data_fd2_battle_cursor_screen_x+0:4 drv
```
