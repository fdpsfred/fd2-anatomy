# RLE 圖像三種模式繪製的逐次呼叫計數

`fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)`（`src/gfx/blitspr.c`，原版 0x4E63D）把 RLE 圖像以原色、剪影或疊色模式畫進緩衝區。執行的指令只取決於圖像標頭的寬度與列數、命令串流和 `palette_op` 選的模式（0x4E646、0x4E64E 讀標頭；0x4E679 `CMP EAX,-1` 與 0x4E67E `CMP AX,0xFF`／`JA` 選三份迴圈之一；各份迴圈依命令 byte 分派、以長度計數 `REP STOSB`／`REP MOVSB`／`LOOP`、以剩餘欄數與列數決定換列與結束）；座標、列距與目的緩衝區只決定讀寫的位址（0x4E656-0x4E672），`palette_op` 的位元組值在剪影與疊色模式只決定寫入的顏色（0x4E688、0x4E772、0x4E790-0x4E794 等），不影響路徑。

`tests/timing/composite_battle_frame.md` 從計時快照畫戰場，只走得到原色模式。這份規格直接呼叫，三種模式都走：函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）；圖像以 `dat` 從 BG.DAT、TAI.DAT 讀進測試緩衝區（施法演出以同一個函式畫這兩個檔的背景與地形底座，`src/anim/anispell.c`），目的緩衝區是另一個測試緩衝區，座標與列距照施法演出的兩種呼叫：背景 (0, 0x32)、地形底座 (0xA4, 0x9D)，列距 0x140。

選的 10 張圖像同 `rle_blit_with_palette_remap.md`，涵蓋每一種命令與圖像形狀：只有連續填色的 BG.DAT 0、連續填色與逐像素複製長度都到 64 的 BG.DAT 5、寬度 318 的 BG.DAT 34、101 列的 BG.DAT 36、10 × 3 只有跳過的 BG.DAT 11、寬度 154 的 TAI.DAT 4（填色、複製與跳過）、用到隔點填色的 TAI.DAT 17、24、29（遊戲資料中只有這三張）、155 × 39 的 TAI.DAT 32。每張以三種 `palette_op` 各呼叫一次：

- `0xFFFFFFFF`（`RLE_PALETTE_OP_PASSTHROUGH`）：原色模式（0x4E68C 起）；
- `0x21`（`HIT_FLASH_SILHOUETTE_COLOR`，戰鬥與施法演出受擊閃爍的剪影）：低 16 位元不大於 0xFF，走剪影模式（0x4E6FB 起）；
- `0x820`、`0x2B0`（施法演出受擊時傳的疊色：低 byte 是 `SPELL_HIT_TINT_RAMP_EARLY_SPELLS`、`SPELL_HIT_TINT_RAMP_LATER_SPELLS`，bit 8～15 是 8～2 的震動量）：走疊色模式（0x4E772 起），背景用前者、地形底座用後者。

真實資料沒有走到的情形：減過頭而繞回的列、寬度 0 與列數 0（會跑到指令上限，不放進規格）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_rle_blit_sprite` | `rle_stream` 指向的 0x6580 bytes 的雜湊、`palette_op` 的值；其餘參數不列入 | 路徑取決於標頭與命令串流（0x4E646、0x4E64E、各份迴圈的 `LODSB` 與分派），最長的真實圖像是 BG.DAT 5 的 25979（0x657B）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`palette_op` 在 0x4E679、0x4E67E 選迴圈；`dst_x`、`dst_y`、`dst_buf`、`stride` 只用來算位址（0x4E656-0x4E672），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/BG.DAT 0 buf0
dat fd2_game_files/BG.DAT 5 buf1
dat fd2_game_files/BG.DAT 34 buf2
dat fd2_game_files/BG.DAT 36 buf3
dat fd2_game_files/BG.DAT 11 buf4
dat fd2_game_files/TAI.DAT 4 buf5
dat fd2_game_files/TAI.DAT 17 buf6
dat fd2_game_files/TAI.DAT 24 buf7
dat fd2_game_files/TAI.DAT 29 buf8
dat fd2_game_files/TAI.DAT 32 buf9
call fd2_rle_blit_sprite buf0 0 0x32 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf1 0 0x32 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf2 0 0x32 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf3 0 0x32 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf4 0 0x32 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf5 0xa4 0x9d buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf6 0xa4 0x9d buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf7 0xa4 0x9d buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf8 0xa4 0x9d buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf9 0xa4 0x9d buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf0 0 0x32 buf10 0x140 0x21
call fd2_rle_blit_sprite buf1 0 0x32 buf10 0x140 0x21
call fd2_rle_blit_sprite buf2 0 0x32 buf10 0x140 0x21
call fd2_rle_blit_sprite buf3 0 0x32 buf10 0x140 0x21
call fd2_rle_blit_sprite buf4 0 0x32 buf10 0x140 0x21
call fd2_rle_blit_sprite buf5 0xa4 0x9d buf10 0x140 0x21
call fd2_rle_blit_sprite buf6 0xa4 0x9d buf10 0x140 0x21
call fd2_rle_blit_sprite buf7 0xa4 0x9d buf10 0x140 0x21
call fd2_rle_blit_sprite buf8 0xa4 0x9d buf10 0x140 0x21
call fd2_rle_blit_sprite buf9 0xa4 0x9d buf10 0x140 0x21
call fd2_rle_blit_sprite buf0 0 0x32 buf10 0x140 0x820
call fd2_rle_blit_sprite buf1 0 0x32 buf10 0x140 0x820
call fd2_rle_blit_sprite buf2 0 0x32 buf10 0x140 0x820
call fd2_rle_blit_sprite buf3 0 0x32 buf10 0x140 0x820
call fd2_rle_blit_sprite buf4 0 0x32 buf10 0x140 0x820
call fd2_rle_blit_sprite buf5 0xa4 0x9d buf10 0x140 0x2b0
call fd2_rle_blit_sprite buf6 0xa4 0x9d buf10 0x140 0x2b0
call fd2_rle_blit_sprite buf7 0xa4 0x9d buf10 0x140 0x2b0
call fd2_rle_blit_sprite buf8 0xa4 0x9d buf10 0x140 0x2b0
call fd2_rle_blit_sprite buf9 0xa4 0x9d buf10 0x140 0x2b0
track fd2_rle_blit_sprite arg0:h0x6580 arg1:x arg2:x arg3:x arg4:x arg5:v
```
