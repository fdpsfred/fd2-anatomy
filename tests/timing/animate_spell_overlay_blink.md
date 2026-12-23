# 法術命中閃爍動畫的逐次呼叫計數

`fd2_animate_spell_overlay_blink(caster_idx, spell_id, target_count, target_idx_array)`（`src/anim/anicombt.c`，原版 0x1CD17）演出 10 個畫格，每格還原工作區、把每個目標的精靈以法術的 8 色色帶畫一次、把戰場視窗拷到畫面、等 1 個 BIOS tick（0x1CD93）。動畫的長度是每格的工作取整到 tick 邊界，所以是時序敏感函式。執行的指令取決於目標數（0x1CE02）、每個目標是否在視窗範圍內（0x1CE39、0x1CE48、0x1CE52、0x1CE62 四個邊界）、待命畫格計數是否為 3（0x1CEA4），以及目標精靈的命令串流（`fd2_tile_blit_24x24_with_tint_offset`，0x4DC34）。

兩種計時快照都不會進入法術演出，所以從 CH02 待命快照直接呼叫。目標索引陣列是內容全 0 的測試緩衝區 2，也就是每個目標都是 0 號單位，它在 (20, 14)；精靈是快照的精靈快取中已經載入的那一張。法術編號取遊戲會傳入的 0、1、2、3、8（攻擊法術與以它們為參數的道具）。

| 驅動呼叫 | 涵蓋 |
| --- | --- |
| 0～3 | 視窗原點 (10, 13)，待命畫格計數 0、1、2、3 各一次，一個目標；計數 3 改取第 2 張（0x1CEB1 加 2 後多一條 `JMP`） |
| 4 | 三個目標，內層迴圈走三次 |
| 5 | 零個目標，內層迴圈 0 次 |
| 6～9 | 視窗原點依序設成 (22, 13)、(6, 13)、(10, 16)、(10, 4)：目標落在左、右、上、下邊界之外，依序由 0x1CE39、0x1CE48、0x1CE52、0x1CE62 跳過 |

待命畫格計數由計時器推進，兩邊快照的值不同，所以以 `set` 寫成同一組值，取的是它循環的 0～3。視窗原點只當成比較與減法的輸入（0x1CE31-0x1CE60、0x1CE64、0x1CE79）；(22, 13) 與 (10, 16) 是為了讓同一個單位落在左、上邊界之外而取的值，不保證是這張地圖上游標移動得到的原點。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動 |
| `malloc` | 回傳測試緩衝區 0 | 0x1CD41 配置 0x25680 byte 的工作區備份；快照的 heap 不夠時 CRT 以 INT 31h 要記憶體，模擬器停在那裡。回傳值沒有檢查，位址是哪裡不影響路徑 |
| `free` | 無 | 釋放上一列的區塊（0x1C4BC） |

`memmove`、`fd2_tile_blit_24x24_with_tint_offset`、`fd2_blit_rectangle` 都照常執行並計入。

指紋：

| 項目 | 理由 |
| --- | --- |
| 法術編號、目標數 | 目標數是內層迴圈次數；法術編號只選出寫入的色號（0x1CDE9），列入是為了區分各次呼叫。第 1 個參數不讀，陣列內容固定 |
| 待命畫格計數 4 bytes | 0x1CEA4 與 3 比較，並選出精靈（0x1CDC0） |
| 視窗原點 X、Y 各 4 bytes | 四個邊界判斷的另一邊；視窗的寬與高是唯讀常數 |

```timing
snapshots idle 2
set data_fd2_battle_view_window_origin_x 0x0A 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x0D 0x00 0x00 0x00
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x00 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 0 1 buf2
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x01 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 1 1 buf2
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x02 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 2 1 buf2
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x03 0x00 0x00 0x00
call fd2_animate_spell_overlay_blink 0 3 1 buf2
set data_fd2_graphics_chapter_ambient_palette_anim_idx 0x00 0x00 0x00 0x00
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
track fd2_animate_spell_overlay_blink arg0:x arg1:v arg2:v arg3:x mem:data_fd2_graphics_chapter_ambient_palette_anim_idx+0:4 mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
```
