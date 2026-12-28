# 戰場總覽的逐次呼叫計數

`fd2_open_tactical_overview_zoom()`（`src/ui_menu/menufld.c`，原版 0x2000A）是時序敏感的一般 C 函式：開場 7 格與結束 6 格的縮放動畫沒有任何等待（0x2014A-0x201C5、0x20309-0x20386），動畫長度就是畫這些格的時間；等鍵的期間，距離上次重畫至少 2 個 BIOS tick（或 tick 倒退）時重畫一次方塊（0x201CC-0x202E2）。

驅動：從第 2、8、14、24 章的待命快照直接呼叫。地圖高度依序是 21、45、40、37 格，涵蓋有號比較 `CMP [0x53AC5],0x28`／`JLE`（0x20055）的兩邊與剛好等於 40 的邊界；填圖塊指標表的迴圈（0x200F0-0x20141）依各章真實的寬高執行。每一章呼叫兩次：第一次用快照中的單位；第二次之前以 `memset` 把 0 號單位的 `flags` 寫成 1（死亡）、1 號單位的 `form_id` 寫成 0x79、2 號單位的 `race_id` 寫成 0x0A，三個跳過單位的條件（0x20237-0x2024D）都成立一次。

BIOS 資料區：兩次呼叫前的 tick 寫成 0x1234 與 0x1240，讓兩次呼叫進入等鍵迴圈時的差值都不是 0 或 1。差值是 0 或 1 時會一直等 tick 前進，而模擬中 tick 不會前進。0x201E1 第一次讀到的上次重畫 tick 是還沒有寫過的堆疊殘值：第一次呼叫時是快照堆疊中原有的值（原版四章的快照都是 2），第二次呼叫時是第一次呼叫留下的 0x1234。

鍵盤緩衝區的 head（0x41A）寫成緩衝區起點 0x1E，`fd2_clear_keyboard_buffer`（0x4E031）把它複製到 tail。`fd2_check_keyboard_buffer_nonempty`（0x10620）照常比較 head 與 tail，所以迴圈先重畫一輪；畫方塊的函式的效果把 tail 寫成 0x20（一個按鍵佔 2 byte），相當於玩家在重畫期間按了一個鍵，下一次檢查就離開迴圈。

沒有走到的路徑：只重畫一輪，顏色相位從 7 變成 6，沒有越界，所以 0x202C8 的 `JLE` 跳過反向的 0x202CA-0x202D2；兩次的差值（0x1232 與 0x0C）都不小於 2，0x201E8 的 `JGE` 一定跳，所以 0x201EA-0x201EC 對差值 0、1 與負數的判斷也沒有執行。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_convert_battle_tiles_to_24px` | 回傳測試緩衝區 1 | 把整個圖塊庫解成 24×24 像素的圖塊；回傳的圖塊庫只當成算圖塊指標的基底（0x20108）與釋放的對象（0x20394），本函式不讀內容 |
| `malloc` | 回傳測試緩衝區 0 | 0x200E4 的圖塊指標表，0x4000 byte，放得下 |
| `free` | 無 | 與上兩列成對 |
| `fd2_read_tile_attribute_at_pos` | 無 | 讀一格地圖的圖塊編號與屬性；寫出的圖塊編號只變成指標的位移（0x20103-0x2011B），不影響路徑 |
| `fd2_blit_scaled_tile_map_view` | 無 | 計數由 [`blit_scaled_tile_map_view.md`](blit_scaled_tile_map_view.md) 負責；它只寫工作畫面，沒有使用回傳值 |
| `fd2_fill_screen_rect_with_byte` | 把 0x41C 的 word 寫成 0x20 | 只把一個方塊填成同一個顏色；效果代表重畫期間按下一個鍵，理由見上 |
| `int386` | 無 | `INT 16h` 不能模擬；讀出的鍵沒有被使用（0x202FF 之後不讀 REGS） |
| `fd2_composite_battle_frame` | 無 | 離開前重畫戰場，沒有使用回傳值 |

`memmove`（每格把 64000 byte 的工作畫面複製到 VGA）、`fd2_clear_keyboard_buffer` 與 `fd2_check_keyboard_buffer_nonempty` 照常執行並計入。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_open_tactical_overview_zoom` | 地圖寬、高、戰場單位數、第幾個驅動呼叫 | 沒有參數；路徑由地圖寬高（0x2012E、0x20137、0x20055）、單位數（0x2021D）與各單位的三個欄位決定。四章的寬高各不相同，所以寬高同時指認是哪一章，單位的內容由快照與前面的 `memset` 決定，兩邊相同。等鍵迴圈另外取決於 tick 與鍵盤緩衝區，由 `bda` 與替身寫成兩邊相同的值，以第幾個驅動呼叫區分 |

```timing
snapshots idle 2,8,14,24
bda 0x46C 0x34 0x12
bda 0x41A 0x1E 0x00
call fd2_open_tactical_overview_zoom
call memset *data_fd2_battle_runtime_char_array_ptr+0x05 1 1      # unit 0: CHARFLAG_DEAD
call memset *data_fd2_battle_runtime_char_array_ptr+0x57 0x79 1   # unit 1: UNIT_SWAMP_MONSTER
call memset *data_fd2_battle_runtime_char_array_ptr+0xBF 0x0A 1   # unit 2: RACE_DRAGON
bda 0x46C 0x40 0x12
call fd2_open_tactical_overview_zoom
stub fd2_convert_battle_tiles_to_24px eax=buf1
stub malloc eax=buf0
stub free
stub fd2_read_tile_attribute_at_pos
stub fd2_blit_scaled_tile_map_view
stub fd2_fill_screen_rect_with_byte 0x41C=2000
stub int386
stub fd2_composite_battle_frame
track fd2_open_tactical_overview_zoom mem:data_fd2_battle_map_width_tiles+0:4 mem:data_fd2_battle_map_height_tiles+0:4 mem:data_fd2_battle_runtime_char_count+0:4 drv
```
