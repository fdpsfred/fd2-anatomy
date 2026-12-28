# 原色 24 × 24 圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_passthrough(src, dst, stride)`（`src/gfx/blittile.c`，原版 0x4DEDA）把 24 × 24 的 RLE 精靈照原色畫進緩衝區。執行的指令只取決於命令串流（0x4DEF2-0x4DF3F 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`／`REP MOVSB` 或移動 EDI、以 BH 的剩餘欄數決定換列）；列數固定 24（0x4DEEE、0x4DF43）；目的緩衝區與列距只決定寫入的位址（0x4DEE3、0x4DEE6-0x4DEE9、0x4DF41），不影響路徑。

戰場一格重繪中畫圖塊與單位精靈的呼叫，由 [`composite_battle_frame.md`](composite_battle_frame.md) 以 30 章的兩種計時快照計數；這份規格直接呼叫選定的精靈，確保四種命令都走到。函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）。畫單位精靈的呼叫者（例如 `fd2_paint_char_sprite_at_world_pos` 的 0x1295A、`fd2_composite_chars_with_spell_effect_overlay` 的 0x1CD0D、`fd2_render_terrain_info_hud_panel` 的 0x1AE86）從精靈快取取串流，精靈快取的內容由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入，所以以 `dat` 把 FDICON.B24 的單張精靈讀進測試緩衝區，與快取中那一張的 bytes 相同；目的緩衝區是另一個測試緩衝區。列距取呼叫者會傳的三種值：0x1C8（`WORK_AREA_PITCH`，工作區）、0x140（`SCREEN_PITCH`，招募畫面 0x31F63、0x31FD2）、0x18（`TILE_SIZE`，`fd2_convert_battle_tiles_to_24px` 建立的圖塊庫 0x13A1E）。

選的 6 張精靈（數字是在檔中的編號，從 0 起算）涵蓋 FDICON.B24 走得到的每一條分支：

- 精靈 1：連續填色、字面複製與跳過；
- 精靈 48：含一個長度 24 的字面複製；
- 精靈 61：含一個長度 24 的連續填色；
- 精靈 72：四種命令都有，含 8 個長度 1 的隔點填色，另以列距 0x140 與 0x18 各畫一次；
- 精靈 468：全部透明，每列一個長度 24 的跳過；
- 精靈 218：504 bytes，是每個單位面向下方的三張（12 張中的第 0～2 張）裡最長的。

這份規格沒有走到的情形：

- 長度大於 1 的隔點填色（0x4DF19 的 `LOOP` 跳回）：FDICON.B24 沒有這種命令，但本函式也畫的戰場圖塊有，FDSHAP.DAT 第 50、56、58 項（第 26、29、30 章的圖塊表）共 5 個，長度都是 2。`fd2_convert_battle_tiles_to_24px` 會畫圖塊表的每一張圖塊，所以在這三章執行時會走到。
- 以隔點填色結束的列（0x4DF1F 的 `JMP`）：FDICON.B24 與 FDSHAP.DAT 的圖塊都沒有。
- 命令減過頭而使剩餘欄數繞回的列：FDICON.B24 與 FDSHAP.DAT 的圖塊都沒有。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_passthrough` | `src` 指向的 0x200 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DEF2-0x4DF3F），FDICON.B24 最長的精靈是 509（0x1FD）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`dst`、`stride` 只用來算位址（0x4DEE3、0x4DEE6-0x4DEE9、0x4DF41），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/FDICON.B24 1 buf0
dat fd2_game_files/FDICON.B24 48 buf1
dat fd2_game_files/FDICON.B24 61 buf2
dat fd2_game_files/FDICON.B24 72 buf3
dat fd2_game_files/FDICON.B24 468 buf4
dat fd2_game_files/FDICON.B24 218 buf5
call fd2_tile_blit_24x24_passthrough buf0 buf10 0x1c8
call fd2_tile_blit_24x24_passthrough buf1 buf10 0x1c8
call fd2_tile_blit_24x24_passthrough buf2 buf10 0x1c8
call fd2_tile_blit_24x24_passthrough buf3 buf10 0x1c8
call fd2_tile_blit_24x24_passthrough buf3 buf10 0x140
call fd2_tile_blit_24x24_passthrough buf3 buf10 0x18
call fd2_tile_blit_24x24_passthrough buf4 buf10 0x1c8
call fd2_tile_blit_24x24_passthrough buf5 buf10 0x1c8
track fd2_tile_blit_24x24_passthrough arg0:h0x200 arg1:x arg2:x
```
