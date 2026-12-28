# 行走一步的逐次呼叫計數

`fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、`fd2_walk_step_right`（`src/anim/aniwalk.c`，原版 0x12EAA、0x1300D、0x13185、0x13315）是時序敏感的一般 C 函式：各自是行走一步的 6 畫格迴圈，每畫格合成戰場、複製到畫面後呼叫 `fd2_wait_one_bios_tick`，等到 BIOS tick 與上一次等待結束時記下的值不同為止（0x1346A-0x13482），所以畫格內執行的指令數會影響畫格長度。

驅動：從 30 章的待命快照，對 0 號單位依序直接呼叫上 7 次、下 7 次、左 3 次、右 6 次，最後把視窗原點 Y 寫成 0 再上 1 次（狀態從一次呼叫延續到下一次）。30 章中 0 號單位的 y 最小是 7（第 16 章）、x 最小是 3（第 13 章），右邊剩下的格數最少是 3（第 21 章），所以這 24 步在每一章都留在地圖內，結束時單位在原位置右邊 3 格、上面 1 格。各章的單位位置、視窗原點與地圖大小不同，合起來讓每個條件跳躍的兩個方向都執行到。表中的「差」是單位座標減去同一軸的視窗原點：

| 函式 | 每次呼叫的指令數（含開頭的 `__CHK`）與路徑 |
| --- | --- |
| `fd2_walk_step_down` | 295：差 ≤ 5，只移動游標（0x12EF7 跳走）；299：差 > 5 但視窗已到地圖底（0x12F0A 跳走，只有第 7 章）；307：捲動，每畫格走 0x12FC5 的 9 列分支 |
| `fd2_walk_step_left` | 300：差 ≥ 2，只移動游標（0x1305C 跳走）；302：差 < 2 但視窗原點 X 為 0（0x13065 跳走，只有第 13 章）；304：捲動 |
| `fd2_walk_step_up` | 324：差 ≥ 2，只移動游標（0x131EB 跳走）；328：捲動；295：差 < 2 但視窗原點 Y 為 0（0x131CA、0x131F4 跳走，每畫格走 0x13214 的分支，只有第 16 章）；293：視窗原點 Y 為 0 而且差 ≥ 2（0x131CA、0x131EB 跳走，不執行 0x131ED、0x131F4 兩條指令，每畫格也走 0x13214 的分支） |
| `fd2_walk_step_right` | 295：差 ≤ 10，只移動游標（0x13361 跳走）；299：差 > 10 但視窗已到地圖右緣（0x13374 跳走，只有第 21 章）；307：捲動，每畫格走 0x1342F 的 14 欄分支 |

30 章合計各路徑的呼叫次數：下 295／299／307 是 151／1／58，左 300／302／304 是 72／1／17，上 324／328／295／293 是 110／99／1／30，右 295／299／307 是 172／1／7。

最後一次向上走之前以 `set` 把視窗原點 Y 寫成 0：從 30 章的快照出發，前面 7 次向上走都沒有遇到原點為 0 而且差 ≥ 2 的情形。遊戲中視窗停在地圖最上面、單位從 y 為 2～7 的位置往上走時就是這種狀態。這一步從原位置出發，單位的 y 最小是 7，所以每一章的差都 ≥ 2。

四個函式呼叫的遊戲函式都不執行：`fd2_wait_one_bios_tick` 是 `marker`（切分畫格）；`fd2_tick_walk_step_footstep_sfx`、`fd2_update_palette_cycle_anim`、`fd2_tick_map_anim_phases`、`fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_blit_rectangle`、`fd2_check_tile_event_post_action` 設為 `stub`。這份規格只數四個函式自己的指令（含每個 `CALL` 與它前後的參數推入、堆疊調整）與開頭的 `__CHK`。四個函式都不使用這些函式的回傳值，沒有分支看它們的結果。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `char_idx` | 值 | 決定讀寫哪一個單位（0x12EC1-0x12ED5 等），並原樣傳給 `fd2_tick_walk_step_footstep_sfx` |
| 驅動呼叫的序號 | `drv` | 單位的座標（`unit->pos_x`、`unit->pos_y`）是捲動判斷中差的被減數（0x12EEE、0x13053、0x131E2、0x13358），它在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，0 號單位的起始座標相同，之後每一步各加減 1，所以同一個序號的座標兩邊相同 |
| `data_fd2_battle_view_window_origin_x`、`data_fd2_battle_view_window_origin_y` | 各 4 bytes | 捲動判斷中差的減數，在下、右兩個函式也用來判斷視窗是否已到地圖邊緣（0x12F04、0x1336E）；也是 `fd2_walk_step_up` 設定捲動列數初值（0x131C3）與選合成分支（0x132A6）的條件，以及左、上兩個函式不捲動的條件（0x1305E、0x131ED） |

不列入的輸入：

- 地圖的寬與高（0x53AC1、0x53AC5）：只在載入章節地圖時寫入（0x10224-0x1022E、0x10928-0x10932），每章固定，同一章的快照兩邊相同；視窗的寬與高（0x51A87、0x51A8B）的所有引用都是讀取，值固定是 13 與 8。
- 單位陣列指標（0x53A45）：只用來計算單位的位址。
- 工作區指標（0x53A49）、游標的地圖座標與畫面座標（0x53AB1、0x53AB5、0x53AB9、0x53ABD），以及五個捲動用的全域（0x53AED、0x53AF1、0x53AF5、0x53B07、0x53B0B）：只用來計算傳給被呼叫函式的參數，或只被更新，沒有分支看它們。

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
set data_fd2_battle_view_window_origin_y 0x00 0x00 0x00 0x00
call fd2_walk_step_up 0
marker fd2_wait_one_bios_tick
stub fd2_tick_walk_step_footstep_sfx
stub fd2_update_palette_cycle_anim
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_blit_rectangle
stub fd2_check_tile_event_post_action
track fd2_walk_step_down arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_left arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_up arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
track fd2_walk_step_right arg0:v drv mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```
