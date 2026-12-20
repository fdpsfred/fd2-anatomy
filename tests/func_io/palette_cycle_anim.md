# 色盤循環動畫

`fd2_update_palette_cycle_anim()`（`src/gfx/palette.c`）在 BIOS tick 比上一次前進時晚了至少 2 個 tick 時，把色盤循環的畫格索引前進一格，並把 VGA DAC 的 0xE0～0xEF 共 16 個色盤項目改寫成 RGB 表中從「畫格索引 × 3」起的 48 byte。輸入是 CH01 待命快照，函式讀的 RGB 表 `data_fd2_animation_palette_cycle_rgb_table`（93 byte 唯讀表）兩邊相同，由工具的 live-in 檢查比對；沒有參數與緩衝區。

路徑只取決於三個值：0x46C 的 tick（經 `fd2_read_bios_midnight_tick`，0x4DFCE）、`data_fd2_animation_palette_cycle_last_tick`（0x4DFD3 `SUB AX,[0x60000]`，16 位元無號相減，0x4DFDA `CMP AX,2`、0x4DFDE JB 跳到 0x4E02E 的 POPAD）與 `data_fd2_animation_palette_cycle_frame_idx`（0x4DFE0 INC 後 0x4DFE6 與 0x10 比較，相等時 0x4DFEF 歸 0）。tick 與這兩個全域由計時器推進，兩邊快照的值不同，所以每個案例以 `bda 0x46C` 寫入 tick 的雙字組、以 `set` 寫入兩個全域，值都是遊戲執行中會出現的：tick 介於 0 與歸零前的 0x1800AF 之間，上一次的 tick 是先前讀到的 tick 的低 16 位元，畫格索引在 0～15；0x028D 是原版 CH01 待命快照中的 tick。

- `early_same_tick`：tick 0x0000028D、上一次 0x028D（差 0），畫格 9：0x4DFDE 跳走，不寫任何東西、不送出 OUT。
- `early_one_tick`：tick 0x0000028E、上一次 0x028D（差 1），畫格 9：同上提早返回，確認門檻是 2 而不是 1。
- `advance_then_early`：tick 0x0000028F、上一次 0x028D（差 2，正好到門檻），畫格 9：畫格變成 0x0A，從表的第 30 byte 起送出 16 項，每項是 0x3C8 一次、0x3C9 三次，共 64 次 OUT（0x4E016、0x4E01A、0x4E01C、0x4E01E，0x4E021 LOOP 16 次），結束時把重新讀到的 tick 0x028F 存回（0x4E023-0x4E028）；同一個案例接著再呼叫一次，差 0，提早返回，確認存回的是 tick。
- `wrap`：tick 0x00000292、上一次 0x028D（差 5），畫格 0x0F：遞增成 0x10 後歸 0（0x4DFEF），從表的第 0 byte 起送出 64 次 OUT。
- `last_frame_tick_carry`：tick 0x00010001（低 16 位元剛從 0xFFFF 進位）、上一次 0xFFFF，16 位元差值 2：前進，畫格 0x0E 變成 0x0F，讀表的第 45～92 byte，正好讀到 93 byte 表的最後一個 byte；64 次 OUT。
- `early_tick_carry`：tick 0x00010000、上一次 0xFFFF，16 位元差值 1：提早返回。
- `midnight_reset`：tick 在午夜歸零後的 0x00000000、上一次是歸零前最後一個值 0x001800AF 的低 16 位元 0x00AF：16 位元差值 0xFF51，無號比較不小於 2（0x4DFDE 是 JB），前進；畫格 3 變成 4，64 次 OUT。有號比較的寫法在這裡會提早返回。

`returns fd2_update_palette_cycle_anim void`：函式沒有回傳值，原版以 PUSHAD／POPAD 保存全部暫存器。兩個全域的寫入由工具依名稱比對，另以 `global` 讀出結束時的值；`fd2_read_bios_midnight_tick` 照常執行。

```funcio
snapshot idle 1
returns fd2_update_palette_cycle_anim void
global data_fd2_animation_palette_cycle_frame_idx 1
global data_fd2_animation_palette_cycle_last_tick 2
case early_same_tick
bda 0x46C 0x8D 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
case early_one_tick
bda 0x46C 0x8E 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
case advance_then_early
bda 0x46C 0x8F 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x09
call fd2_update_palette_cycle_anim
call fd2_update_palette_cycle_anim
case wrap
bda 0x46C 0x92 0x02 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0x8D 0x02
set data_fd2_animation_palette_cycle_frame_idx 0x0F
call fd2_update_palette_cycle_anim
case last_frame_tick_carry
bda 0x46C 0x01 0x00 0x01 0x00
set data_fd2_animation_palette_cycle_last_tick 0xFF 0xFF
set data_fd2_animation_palette_cycle_frame_idx 0x0E
call fd2_update_palette_cycle_anim
case early_tick_carry
bda 0x46C 0x00 0x00 0x01 0x00
set data_fd2_animation_palette_cycle_last_tick 0xFF 0xFF
set data_fd2_animation_palette_cycle_frame_idx 0x0E
call fd2_update_palette_cycle_anim
case midnight_reset
bda 0x46C 0x00 0x00 0x00 0x00
set data_fd2_animation_palette_cycle_last_tick 0xAF 0x00
set data_fd2_animation_palette_cycle_frame_idx 0x03
call fd2_update_palette_cycle_anim
```
