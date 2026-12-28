# 色盤循環動畫的逐次呼叫計數

`fd2_update_palette_cycle_anim()`（`src/gfx/palette.c`）在目前的 BIOS tick 與上一次前進時的 tick 相差至少 2（16 位元無號差值）時，把色盤循環的畫格索引前進一格，並把 VGA DAC 的 0xE0～0xEF 共 16 個色盤項目改寫成 RGB 表 `data_fd2_animation_palette_cycle_rgb_table` 中的 48 byte。執行的指令只取決於三個值：0x46C 的 tick（經 `fd2_read_bios_midnight_tick`，0x4DFCE）與 `data_fd2_animation_palette_cycle_last_tick` 的 16 位元無號差值是否小於 2（0x4DFD3 `SUB AX,[0x60000]`、0x4DFDA `CMP AX,2`、小於時 0x4DFDE 的 JB 跳到 0x4E02E 的 POPAD），以及 `data_fd2_animation_palette_cycle_frame_idx` 遞增後是否等於 16（0x4DFE6、0x4DFED JNE，相等時多執行 0x4DFEF 的歸 0）；寫 DAC 的迴圈固定 16 次（0x4E009 `MOV ECX,0x10`、0x4E021 LOOP），RGB 表的內容只決定送出的值。沒有參數。

用 CH01 待命快照，直接呼叫。tick 與兩個全域由計時器推進，兩邊快照的值不同，所以除了第 3 個以外，每個驅動呼叫之前都以 `bda 0x46C` 與 `set` 把它們在兩邊寫成同一組值；值都是遊戲執行中會出現的（tick 在 0 與歸零前的 0x1800AF 之間，上一次的 tick 是先前讀到的 tick 的低 16 位元，畫格索引在 0～15）。0x028D 與畫格 9 取自一份原版 CH01 待命快照，重拍的快照中這些值可能不同，不影響計數。各組值與輸入輸出差分規格 [`tests/func_io/palette_cycle_anim.md`](../func_io/palette_cycle_anim.md) 相同，寫入的全域與送往 DAC 的值由那份規格比對。各個驅動呼叫的值與路徑如下，編號從 0 起算：

- 第 0、1 個：tick 0x028D、0x028E，上一次 0x028D（差 0、1），畫格 9：0x4DFDE 跳走，提早返回。
- 第 2 個：tick 0x028F、上一次 0x028D（差 2），畫格 9：前進成 0x0A，不歸 0，寫 16 項並存回 tick；第 3 個之前不再以 `bda`、`set` 寫入，延續第 2 個存回的值，差 0、畫格 0x0A，提早返回。
- 第 4 個：tick 0x0292、上一次 0x028D（差 5），畫格 0x0F：前進後等於 16，多走 0x4DFEF 的歸 0。
- 第 5 個：tick 0x00010001、上一次 0xFFFF（16 位元差值 2，低 16 位元已從 0xFFFF 進位），畫格 0x0E：前進成 0x0F，不歸 0。
- 第 6 個：tick 0x00010000、上一次 0xFFFF（16 位元差值 1），畫格 0x0E：提早返回。
- 第 7 個：午夜歸零後的 tick 0、上一次 0x00AF（歸零前最後一個值 0x1800AF 的低 16 位元），16 位元差值 0xFF51：無號比較不小於 2，前進，畫格 3 變成 4。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_update_palette_cycle_anim` | `mem:data_fd2_animation_palette_cycle_last_tick+0:2`、`mem:data_fd2_animation_palette_cycle_frame_idx+0:1`、`drv` | 0x4DFD3 讀上一次的 tick 的 word、0x4DFE0／0x4DFE6 讀畫格索引的 byte，決定 0x4DFDE 與 0x4DFED 的跳躍；0x46C 的 tick 是 BIOS 資料區、沒有名稱，放不進指紋，由 `drv` 區分各組（兩邊同一個驅動呼叫之前寫的是同一組 bytes，第 3 個延續第 2 個的結果）；迴圈次數固定，RGB 表只決定送出的值 |

```timing
snapshots idle 1
bda 0x46C 0x8D 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
bda 0x46C 0x8E 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
bda 0x46C 0x8F 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
call fd2_update_palette_cycle_anim
bda 0x46C 0x92 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x0F
call fd2_update_palette_cycle_anim
bda 0x46C 0x01 0x00 0x01 0x00
set data_fd2_animation_palette_cycle_last_tick 0xFF 0xFF
set data_fd2_animation_palette_cycle_frame_idx 0x0E
call fd2_update_palette_cycle_anim
bda 0x46C 0x00 0x00 0x01 0x00
set data_fd2_animation_palette_cycle_last_tick 0xFF 0xFF
set data_fd2_animation_palette_cycle_frame_idx 0x0E
call fd2_update_palette_cycle_anim
bda 0x46C 0x00 0x00 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0xAF 0x00
set data_fd2_animation_palette_cycle_frame_idx 0x03
call fd2_update_palette_cycle_anim
track fd2_update_palette_cycle_anim mem:data_fd2_animation_palette_cycle_last_tick+0:2 mem:data_fd2_animation_palette_cycle_frame_idx+0:1 drv
```
