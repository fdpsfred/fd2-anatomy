# 行走一步的逐次呼叫計數

`fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、`fd2_walk_step_right`（`src/anim/aniwalk.c`，原版 0x12EAA、0x1300D、0x13185、0x13315）是時序敏感的一般 C 函式：各自是行走一步的 6 畫格迴圈，每畫格合成戰場、複製到畫面後以 `fd2_wait_one_bios_tick` 等一個 tick，畫格內的指令數計入畫格長度。

驅動：從 30 章的待命快照，對 0 號單位依序直接呼叫上 7 次、下 7 次、左 3 次、右 6 次（狀態從一次呼叫延續到下一次）。30 章中 0 號單位的 y 最小是 7、x 最小是 3，往右最多還有 3 格（第 21 章），所以這 23 步在每一章都留在地圖內，結束時單位在原位置右邊 3 格。各章的單位位置、視窗原點與地圖大小不同，合起來走到每個函式的每個分支：

| 函式 | 每次呼叫的指令數（含 `__CHK`）與路徑 |
| --- | --- |
| `fd2_walk_step_down` | 295：與視窗原點的差 ≤ 5，只移動游標（0x12EF7 跳走）；299：差 > 5 但視窗已到地圖底（0x12F0A 跳走，第 7 章）；307：捲動，每畫格走 0x12FC5 的 9 列分支 |
| `fd2_walk_step_left` | 300：差 ≥ 2，只移動游標（0x1305C 跳走）；302：差 < 2 但視窗原點 X 為 0（0x13065 跳走，第 13 章）；304：捲動 |
| `fd2_walk_step_up` | 324：差 ≥ 2，只移動游標（0x131EB 跳走）；328：捲動；295：視窗原點 Y 為 0（0x131CA、0x131F4 跳走，每畫格走 0x13214 的分支，第 16 章） |
| `fd2_walk_step_right` | 295：差 ≤ 10，只移動游標（0x13361 跳走）；299：差 > 10 但視窗已到地圖右緣（0x13374 跳走，第 21 章）；307：捲動，每畫格走 0x1342F 的 14 欄分支 |

被呼叫的函式都不執行：`fd2_wait_one_bios_tick` 是 `marker`（等待 BIOS tick，切分畫格）；`fd2_tick_walk_step_footstep_sfx`、`fd2_update_palette_cycle_anim`、`fd2_tick_chapter_palette_animation`、`fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_blit_rectangle`、`fd2_check_tile_event_post_action` 設為 `stub`。它們是各自的處理單位，這份規格只數四個函式自己的指令（含每個 `CALL` 前後的推入與收尾）；它們的回傳值本函式都不用，沒有分支看它們的結果。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `char_idx` | 值 | 決定讀寫哪一個單位（0x12EC1-0x12ED5 等），並原樣傳給 `fd2_tick_walk_step_footstep_sfx` |
| 驅動呼叫的序號 | `drv` | 單位的座標（`unit->pos_x`、`unit->pos_y`）是捲動判斷的一邊（0x12EEE、0x13053、0x131E2、0x13358），它在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，0 號單位的起始座標相同，之後每一步各加減 1，所以同一個序號的座標兩邊相同 |
| `data_fd2_battle_view_window_origin_x`、`data_fd2_battle_view_window_origin_y` | 各 4 bytes | 捲動判斷的另一邊，也是 `fd2_walk_step_up` 選合成分支的條件（0x131C3、0x132A6）與左、上兩個函式不捲動的條件（0x1305E、0x131ED） |

不列入的輸入：

- 地圖的寬與高（0x53AC1、0x53AC5）：每章固定，同一張快照兩邊相同；視窗的寬與高（0x51A87、0x51A8B）是唯讀常數。
- 工作區指標、游標座標與四個捲動用的全域：只被讀出傳給被呼叫的函式或被寫入，沒有分支看它們。

```timing
snapshots idle 1-30
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_up 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_down 0
call fd2_walk_step_left 0
call fd2_walk_step_left 0
call fd2_walk_step_left 0
call fd2_walk_step_right 0
call fd2_walk_step_right 0
call fd2_walk_step_right 0
call fd2_walk_step_right 0
call fd2_walk_step_right 0
call fd2_walk_step_right 0
marker fd2_wait_one_bios_tick
stub fd2_tick_walk_step_footstep_sfx
stub fd2_update_palette_cycle_anim
stub fd2_tick_chapter_palette_animation
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
track fd2_walk_step_down arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_left arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_up arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_right arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```

結果（30 章待命快照，每張 23 次呼叫）：兩邊各 690 次呼叫（下 210、左 90、上 210、右 180），690 種指紋全部是兩邊共同的，計數全部相等；字串重複都是 0 次。各路徑的次數：下 295／299／307 是 151／1／58，左 300／302／304 是 72／1／17，上 324／328／295 是 110／99／1，右 295／299／307 是 172／1／7。
