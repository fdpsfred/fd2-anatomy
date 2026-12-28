# 死亡動畫的逐次呼叫計數

`fd2_play_death_animation_and_mark_dead()`（`src/anim/anicombt.c`，原版 0x1DB65）是時序敏感的一般 C 函式。它先收集視窗範圍內剛倒下（HP 為 0、還沒標記死亡）的單位；一個都沒有時不演出，只把 HP 為 0 的單位標記死亡（0x1DC32-0x1DC61）。有的話就演出 13 個原地轉向的畫格加 12 個死亡精靈的畫格，每格把戰場視窗拷到畫面、等 1 個 BIOS tick（0x1DCA0、0x1DE0A、0x1DE77），所以每格的長度是工作取整到 tick 邊界。執行的指令取決於戰場單位數（0x1DB7D），每個單位的死亡旗標（0x1DBA2、0x1DCFB）與 HP 是否為 0（0x1DBAC、0x1DC5D、0x1DD05、0x1DD48），位置是否在視窗範圍內（0x1DBB9、0x1DBC9、0x1DBD4、0x1DBE5 四個邊界），以及死亡精靈的命令串流（`fd2_blit_sprite_with_decoded_pixels`，0x4E85B）。

驅動：CH02 待命快照（21 個單位，視窗原點 (10, 13)，收集範圍是 x 9～23、y 12～22）。`fd2_kill_runtime_chars_from_index_to_end(n)`（0x35BBA）是第 23、27、28、30 章的首領事件與第 29 章的章末處理用來讓單位倒下的函式：它把第 n 號以後的單位 HP 設成 0，再呼叫本函式。依序由後往前呼叫，每次倒下的是還沒標記死亡的那幾個單位。

| 驅動呼叫 | 倒下的單位 | 涵蓋 |
| --- | --- | --- |
| 0 | 無 | 沒有 HP 為 0 的單位：收集 0 個，標記迴圈不寫旗標 |
| 1 | 17～20 | 都在左邊界外（0x1DBB9）：不演出、直接標記（0x1DC61） |
| 2 | 14～16 | 三個都在視窗內：完整演出，17～20 號由死亡旗標跳過，其餘單位 HP 不為 0 |
| 3 | 11～13 | 視窗原點 y 改成 4（收集範圍 y 3～13）：11 號在 (9, 17)，由下邊界跳過（0x1DBE5）；另兩個在左邊界外 |
| 4 | 10 | 視窗原點 y 改回 13：10 號在 (23, 6)，由上邊界跳過（0x1DBD4） |
| 5 | 7～9 | 7 號在 (9, 12)，正好在左上角的邊界上：演出一個；另兩個在左邊界外 |
| 6 | 4～6 | 4 號在 (24, 15)，由右邊界跳過（0x1DBC9）；5、6 號演出 |
| 7 | 0～3 | 四個都演出，1、3 號的 x 正好是右邊界 23；全部單位倒下 |

視窗原點在本函式中只當成比較與減法的輸入（0x1DBB0-0x1DBE3、0x1DBEA、0x1DC05），另外在 0x1DCB2 與 0x1DD65 原樣傳給不執行的 `fd2_composite_battle_tile_map`。

八次呼叫走過本函式的每條指令與每個條件跳躍的兩個方向。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `malloc` | 回傳測試緩衝區 0 | 0x1DD57 配置 0x25680 byte；這張快照的 heap 沒有這麼大的空閒區塊，CRT 會以 INT 31h 要記憶體（0x3D465），模擬器停在那裡。本函式不檢查回傳值。`memmove` 依來源與目的位址的先後選擇路徑（0x373D2-0x373DD），測試緩衝區在兩邊都位於工作區之後，所以走同一條路徑 |
| `free` | 無 | 0x1DEA4 釋放 `malloc` 那一列的緩衝區，它不是真的 heap 區塊 |
| `fd2_play_sfx_with_handle` | 無 | 進入 AIL 音效程式庫（0x1DDAA），沒有回傳值 |
| `fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_composite_battle_frame`、`fd2_paint_char_sprite_at_world_pos`、`fd2_redraw_terrain_tiles_under_chars` | 無 | 畫出的內容與工作量隨 tick 與動畫相位改變，各有自己的計數規格；沒有回傳值，也不寫會影響本函式路徑的狀態 |

`fd2_blit_sprite_with_decoded_pixels`、`fd2_blit_rectangle` 與 `memmove` 照常執行並計入。精靈表是 `main` 在遊戲啟動時從 FDOTHER.DAT 第 5 筆載入的 `data_fd2_ui_anim_sprite_sheet_ptr`（0x25CE5-0x25CFA），死亡動畫固定用其中編號 0x44～0x4F 的 12 張（0x1DDB6、0x1DE23），兩邊內容相同，所以不必放進指紋。

指紋：

| 項目 | 理由 |
| --- | --- |
| 驅動呼叫的序號 `drv` | 單位的位置、HP 與旗標在堆積上的單位陣列中，指紋寫不出來；兩邊的快照來自同一份存檔與同一串按鍵，之後的改變只來自同一串驅動呼叫，所以同一個序號的單位狀態兩邊相同 |
| `data_fd2_battle_runtime_char_count` 4 bytes | 迴圈次數 |
| 視窗原點 X、Y 各 4 bytes | 四個邊界判斷的另一邊；視窗的寬 13 與高 8 是程式中沒有任何地方改寫的常數（0x51A87、0x51A8B） |

```timing
snapshots idle 2
set data_fd2_battle_view_window_origin_x 0x0A 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0D 0x00 0x00 0x00
call fd2_play_death_animation_and_mark_dead
call fd2_kill_runtime_chars_from_index_to_end 17
call fd2_kill_runtime_chars_from_index_to_end 14
# below the view
set data_fd2_battle_view_window_origin_y 0x04 0x00 0x00 0x00
call fd2_kill_runtime_chars_from_index_to_end 11
# above the view
set data_fd2_battle_view_window_origin_y 0x0D 0x00 0x00 0x00
call fd2_kill_runtime_chars_from_index_to_end 10
call fd2_kill_runtime_chars_from_index_to_end 7
call fd2_kill_runtime_chars_from_index_to_end 4
call fd2_kill_runtime_chars_from_index_to_end 0
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
stub fd2_play_sfx_with_handle
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_composite_battle_frame
stub fd2_paint_char_sprite_at_world_pos
stub fd2_redraw_terrain_tiles_under_chars
track fd2_play_death_animation_and_mark_dead drv mem:data_fd2_battle_runtime_char_count+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```
