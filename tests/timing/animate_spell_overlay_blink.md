# 法術命中閃爍動畫的逐次呼叫計數

`fd2_animate_spell_overlay_blink(caster_idx, spell_id, target_count, target_idx_array)`（`src/anim/anicombt.c`，原版 0x1CD17）演出 10 個畫格，每格還原工作區、把每個目標的精靈以法術的 8 色色帶畫一次、把戰場視窗拷到畫面、等 1 個 BIOS tick（0x1CD93）。動畫的長度是每格的工作取整到 tick 邊界，所以是時序敏感函式。執行的指令取決於目標數（0x1CE02）、每個目標是否在視窗範圍內（0x1CE39、0x1CE48、0x1CE52、0x1CE62 四個邊界判斷）、待命畫格計數是否為 3（0x1CEAB），以及目標精靈的命令串流（由 `fd2_tile_blit_24x24_with_tint_offset`（0x4DC34）解碼）。

兩種計時快照都不會進入法術演出，所以從 CH02 待命快照直接呼叫。目標索引陣列是內容全 0 的測試緩衝區 2，也就是每個目標都是 0 號單位，它在 (20, 14)；精靈是快照的精靈快取中已經載入的那幾張，它們的命令串流沒有隔點填色，也沒有以連續填色結尾的列；這兩種情形由 [`tile_blit_24x24_with_tint_offset.md`](tile_blit_24x24_with_tint_offset.md) 涵蓋。法術編號取遊戲會傳入的全部五個值 0、1、2、3、8：五個攻擊法術的處理函式各傳自己的編號，使用時也播放這段動畫的道具傳的是其中的 0、2、3。

| 驅動呼叫 | 涵蓋 |
| --- | --- |
| 0～3 | 視窗原點 (10, 13)，待命畫格計數 0、1、2、3 各一次，一個目標；計數 0～2 取同號的精靈，計數 3 也取 2 號（0x1CEB1 加 2 之後多執行一條 `JMP`） |
| 4 | 三個目標，內層迴圈走三次 |
| 5 | 零個目標，內層迴圈 0 次 |
| 6～9 | 視窗原點依序設成 (22, 13)、(6, 13)、(10, 16)、(10, 4)：目標落在左、右、上、下邊界之外，依序由 0x1CE39、0x1CE48、0x1CE52、0x1CE62 跳過 |

待命畫格計數依 BIOS tick 推進（0x12987-0x129BB），快照中的值隨拍攝時刻而定、兩邊不一定相同，所以以 `set` 寫成同一組值，取的是它循環的 0～3。視窗原點只當成比較與減法的輸入（0x1CE31-0x1CE60、0x1CE64、0x1CE79）；(22, 13) 與 (10, 16) 是為了讓同一個單位落在左、上邊界之外而刻意取的值：這張地圖是 27 × 21 格，游標捲動最遠只到原點 (14, 13)（0x11C1B-0x11C29、0x11BBC-0x11BCA）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `malloc` | 回傳測試緩衝區 0 | 0x1CD41 配置 0x25680 bytes 的工作區備份；原版快照的 heap 中最大的空閒區塊不到這個大小，CRT 要以 INT 31h 向 DOS extender 要記憶體，模擬器會停在那裡。回傳值沒有檢查。`memmove` 依來源與目的位址的先後選擇路徑（0x373D2-0x373DD），測試緩衝區在兩邊都位於工作區之後，所以走同一條路徑 |
| `free` | 無 | 釋放上一列的區塊（0x1CEE8 跳到 0x1C4BC 的共用結尾）；替身給的測試緩衝區不是 heap 的區塊 |

`memmove`、`fd2_tile_blit_24x24_with_tint_offset`、`fd2_blit_rectangle` 都照常執行並計入。

指紋：

| 項目 | 理由 |
| --- | --- |
| 法術編號、目標數 | 目標數是內層迴圈次數；法術編號只選出寫入的色號（0x1CDE9），列入是為了區分各次呼叫。第 1 個參數不讀；第 4 個參數每次都指向同一個內容固定的陣列 |
| 待命畫格計數 4 bytes | 0x1CEA4 與 3 比較，不是 3 時加進精靈編號（0x1CDC0） |
| 視窗原點 X、Y 各 4 bytes | 四個邊界判斷的另一邊；視窗的寬與高（13 × 8 格）從不改寫 |

```timing
snapshots idle 2
set data_fd2_battle_view_window_origin_x 0x0A 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0D 0x00 0x00 0x00
set data_fd2_graphics_ambient_anim_phase 0x00 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 0 1 buf2
set data_fd2_graphics_ambient_anim_phase 0x01 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 1 1 buf2
set data_fd2_graphics_ambient_anim_phase 0x02 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 2 1 buf2
set data_fd2_graphics_ambient_anim_phase 0x03 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 3 1 buf2
set data_fd2_graphics_ambient_anim_phase 0x00 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 8 3 buf2
call fd2_animate_spell_overlay_blink 0 8 0 buf2
# the target beyond the left, right, top and bottom edge of the view
set data_fd2_battle_view_window_origin_x 0x16 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 8 1 buf2
set data_fd2_battle_view_window_origin_x 0x06 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 8 1 buf2
set data_fd2_battle_view_window_origin_x 0x0A 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x10 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 8 1 buf2
set data_fd2_battle_view_window_origin_y 0x04 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 8 1 buf2
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
track fd2_animate_spell_overlay_blink arg0:x arg1:v arg2:v arg3:x mem:data_fd2_graphics_ambient_anim_phase+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```
