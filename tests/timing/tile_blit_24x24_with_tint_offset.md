# 法術命中標示圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_with_tint_offset(rle_stream, dst_buf, stride, color_base, tint_offset)`（`src/gfx/blittile.c`，原版 0x4DC34）把 24 × 24 的 RLE 精靈畫進緩衝區，每個畫出的像素換成 8 色色帶中的一色。唯一的呼叫者 `fd2_animate_spell_overlay_blink`（0x1CD17）在法術命中時對每個目標畫它在精靈快取中的精靈，列距 0x1C8（`WORK_AREA_PITCH`）。執行的指令只取決於命令串流（0x4DC58-0x4DCB9 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`、以剩餘欄數決定換列；列數固定 24，0x4DC54、0x4DCBD）；目的緩衝區與列距只決定寫入的位址（0x4DC3D、0x4DC40-0x4DC50、0x4DCBB），色帶起點與旋轉量只決定寫入的值（0x4DC46-0x4DC4E 與三處 `ADD AL,AH`／`AND AL,DH`／`ADD AL,DL`），不影響路徑。

兩種計時快照都不會進入法術演出，所以直接呼叫。函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）。精靈快取的內容由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入（位移表在檔案位移 6，每張精靈的起訖是表中相鄰兩項），所以以 `dat` 把 FDICON.B24 的單張精靈讀進測試緩衝區，與快取中那一張的 bytes 相同；目的緩衝區是另一個測試緩衝區。呼叫者畫的是每個肖像的第 0～2 張（0x1CEA1 以精靈槽 × 12、0x1CEA4-0x1CEB4 與 0x1CDC0 加上動畫相位，相位 3 改取第 2 張），選的精靈都是肖像的第 0～2 張；色帶起點取 `data_fd2_animation_spell_overlay_blink_color_base_table` 中出現的四個值，旋轉量取呼叫者會傳的 0～7。

FDICON.B24 的 1680 張精靈逐張解碼：每列的命令都剛好扣到 24 欄，沒有減過頭的列；四種命令都有出現，隔點填色只出現在 450 張中、長度都是 1；最長的精靈 509 bytes，肖像第 0～2 張中最長的 504 bytes。選的 6 張涵蓋每一條路徑：

- 精靈 1（肖像 0 第 1 張）：連續填色、逐像素上色與長度 24 的跳過；
- 精靈 48（肖像 4 第 0 張）：長度 24 的逐像素上色；
- 精靈 61（肖像 5 第 1 張）：長度 24 的連續填色；
- 精靈 72（肖像 6 第 0 張）：四種命令都有，含 8 個隔點填色；
- 精靈 468（肖像 39 第 0 張）：全部透明，每列一個長度 24 的跳過；
- 精靈 218（肖像 18 第 2 張）：肖像第 0～2 張中最長的 504 bytes。

真實資料沒有走到的情形：減過頭而繞回的列、長度大於 1 的隔點填色。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_with_tint_offset` | `rle_stream` 指向的 0x200 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DC58-0x4DCB9），FDICON.B24 最長的精靈是 509（0x1FD）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`dst_buf`、`stride` 只用來算位址（0x4DC3D、0x4DC40-0x4DC50、0x4DCBB），`color_base`、`tint_offset` 只參與寫入值的運算（0x4DC46-0x4DC4E、0x4DC6B-0x4DC6F、0x4DC83-0x4DC87、0x4DC9F-0x4DCA3），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/FDICON.B24 1 buf0
dat fd2_game_files/FDICON.B24 48 buf1
dat fd2_game_files/FDICON.B24 61 buf2
dat fd2_game_files/FDICON.B24 72 buf3
dat fd2_game_files/FDICON.B24 468 buf4
dat fd2_game_files/FDICON.B24 218 buf5
call fd2_tile_blit_24x24_with_tint_offset buf0 buf10 0x1c8 0x20 7
call fd2_tile_blit_24x24_with_tint_offset buf1 buf10 0x1c8 0x08 6
call fd2_tile_blit_24x24_with_tint_offset buf2 buf10 0x1c8 0xc8 5
call fd2_tile_blit_24x24_with_tint_offset buf3 buf10 0x1c8 0x10 4
call fd2_tile_blit_24x24_with_tint_offset buf4 buf10 0x1c8 0x20 1
call fd2_tile_blit_24x24_with_tint_offset buf5 buf10 0x1c8 0x08 0
track fd2_tile_blit_24x24_with_tint_offset arg0:h0x200 arg1:x arg2:x arg3:x arg4:x
```
