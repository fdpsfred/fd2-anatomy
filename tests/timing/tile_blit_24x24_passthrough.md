# 原色 24 × 24 圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_passthrough(src, dst, stride)`（`src/gfx/blittile.c`，原版 0x4DEDA）把 24 × 24 的 RLE 精靈照原色畫進緩衝區。執行的指令只取決於命令串流（0x4DEF2-0x4DF3F 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`／`REP MOVSB`、以剩餘欄數決定換列；列數固定 24，0x4DEEE、0x4DF43）；目的緩衝區與列距只決定寫入的位址（0x4DEE3、0x4DEE6-0x4DEE9、0x4DF41），不影響路徑。

戰場圖塊與角色精靈在一格戰場重繪中的呼叫由 `composite_battle_frame.md` 以 30 章的兩種計時快照計數；這份規格以直接呼叫補上四種命令都要走到的要求。函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）。呼叫者中 `fd2_composite_chars_with_spell_effect_overlay`（0x1CD0D）與 `fd2_render_terrain_info_hud_panel`（0x1AE86）從精靈快取取串流，精靈快取的內容由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入，所以以 `dat` 把 FDICON.B24 的單張精靈讀進測試緩衝區，與快取中那一張的 bytes 相同；目的緩衝區是另一個測試緩衝區。列距取呼叫者會傳的三種值：0x1C8（`WORK_AREA_PITCH`，戰場工作區）、0x140（`SCREEN_PITCH`，招募畫面 0x31F63）、0x18（`TILE_SIZE`，`fd2_convert_battle_tiles_to_24px` 建立的圖塊庫 0x13A1E）。

FDICON.B24 的精靈每列的命令都剛好扣到 24 欄，沒有減過頭的列。選的 6 張涵蓋每一條路徑：

- 精靈 1：連續填色、字面複製與跳過；
- 精靈 48、61：長度 24 的字面複製與連續填色；
- 精靈 72：四種命令都有，含 8 個隔點填色，另以列距 0x140 與 0x18 各畫一次；
- 精靈 468：全部透明，每列一個長度 24 的跳過；
- 精靈 218：肖像第 0～2 張中最長的 504 bytes。

真實資料沒有走到的情形：減過頭而繞回的列、長度大於 1 的隔點填色。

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
