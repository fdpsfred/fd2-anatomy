# RLE 圖像三種模式繪製的逐次呼叫計數

`fd2_rle_blit_sprite(rle_stream, dst_x, dst_y, dst_buf, stride, palette_op)`（`src/gfx/blitspr.c`，原版 0x4E63D）把 RLE 圖像以原色、剪影或疊色模式畫進緩衝區。執行的指令只取決於圖像標頭的寬度與列數、命令串流和 `palette_op` 選的模式：0x4E646、0x4E64E 讀標頭；0x4E679 `CMP EAX,-1` 與 0x4E67E `CMP AX,0xFF`／`JA` 選三份迴圈之一；各份迴圈依命令 byte 分派，以長度計數 `REP STOSB`／`REP MOVSB`／`LOOP`，以剩餘欄數與列數決定換列與結束。座標、列距與目的緩衝區只決定寫入的位址（0x4E656-0x4E672）；選定模式之後，`palette_op` 的位元組值只決定寫入的顏色（剪影 0x4E688，疊色 0x4E772、0x4E790-0x4E794 等），不影響路徑。

[`composite_battle_frame.md`](composite_battle_frame.md) 從計時快照畫戰場，其中呼叫這個函式的只有地形資訊面板（0x1AD86、0x1AEF8 與畫數字的 0x168AC），都是原色模式。這份規格直接呼叫，三種模式都走。函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）。圖像以 `dat` 從 BG.DAT、TAI.DAT、FIGANI.DAT 讀進測試緩衝區，目的緩衝區是另一個測試緩衝區。施法演出 `fd2_play_spell_cast_sequence`（`src/anim/anispell.c`）以同一個函式畫背景（BG.DAT）與地形底座（TAI.DAT），單位畫格（FIGANI.DAT）經 `fd2_blit_indexed_sprite` 畫，座標與列距照它的呼叫：背景 (0, 0x32)、地形底座 (0xA4, 0x9D)、單位畫格用畫格表中的座標，列距 0x140。

選的 11 張圖像：

- BG.DAT 0：320 × 100，只有連續填色；
- BG.DAT 5：連續填色與逐像素複製，長度都到 64；
- BG.DAT 34：寬度 318；
- BG.DAT 36：101 列；
- BG.DAT 11：10 × 3 的空白圖像，只有跳過；
- TAI.DAT 4：寬度 154，填色、複製與跳過；
- TAI.DAT 17、24、29：四種命令都有，隔點填色各 1、1、2 個；
- TAI.DAT 32：155 × 39，四種命令都有，隔點填色 4 個；
- FIGANI.DAT 第 343 筆的第 11 格（都從 0 起算）：150 × 118，圖像在該筆資料的 0xF883，座標 (0x16, 0x20)，四種命令都有，隔點填色 23 個、長度 1～64，讓三份迴圈中隔點填色的 `LOOP`（0x4E6BE、0x4E731、0x4E7B3）都跳回。

每張以三種 `palette_op` 各呼叫一次：

- `0xFFFFFFFF`（`RLE_PALETTE_OP_PASSTHROUGH`）：原色模式（0x4E68C 起），施法演出畫背景與地形底座時傳的值；
- `0x21`（`HIT_FLASH_SILHOUETTE_COLOR`，戰鬥與特殊攻擊演出擊中時畫目標的剪影）：低 16 位元不大於 0xFF，走剪影模式（0x4E6FB 起）；
- `0x820`、`0x2B0`：走疊色模式（0x4E772 起），這份規格的背景與單位畫格用前者、地形底座用後者。遊戲在法術命中時以這種值畫目標：低 byte 是 `SPELL_HIT_TINT_RAMP_EARLY_SPELLS` 或 `SPELL_HIT_TINT_RAMP_LATER_SPELLS`，bit 8～15 是色階的位移，每畫一次減 1，由 8 到 2 循環。

在這 11 張圖像中，連續填色、逐像素複製與跳過之後，接著下一個命令與結束一列都有出現。規格沒有走到以隔點填色結束一列（0x4E6C5、0x4E738、0x4E7BA 的 `JMP`）、命令減過頭而使剩餘欄數繞回、寬度 0、列數 0：BG.DAT、TAI.DAT 與 FIGANI.DAT 的圖像都沒有。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_rle_blit_sprite` | `rle_stream` 指向的 0x6580 bytes 的雜湊、`palette_op` 的值；其餘參數不列入 | 路徑取決於標頭與命令串流（0x4E646、0x4E64E、各份迴圈的 `LODSB` 與分派），規格中最長的圖像是 BG.DAT 5 的 25979（0x657B）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`palette_op` 在 0x4E679、0x4E67E 選迴圈；`dst_x`、`dst_y`、`dst_buf`、`stride` 只用來算位址（0x4E656-0x4E672），沒有分支看它們 |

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
dat fd2_game_files/FIGANI.DAT 343 buf11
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
call fd2_rle_blit_sprite buf11+0xf883 0x16 0x20 buf10 0x140 0xffffffff
call fd2_rle_blit_sprite buf11+0xf883 0x16 0x20 buf10 0x140 0x21
call fd2_rle_blit_sprite buf11+0xf883 0x16 0x20 buf10 0x140 0x820
track fd2_rle_blit_sprite arg0:h0x6580 arg1:x arg2:x arg3:x arg4:x arg5:v
```
