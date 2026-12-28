# 單色剪影圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_solid_color(src, dst, color_or_stride, unused_color)`（`src/gfx/blittile.c`，原版 0x4DDD7）把 24×24 的 RLE 精靈畫成單色剪影：填色是列距參數的低 byte，來源像素只讀過、不使用。狀態效果閃爍（`fd2_animate_status_effect_overlay_flicker`，0x1C357）與 `fd2_paint_char_sprite_at_world_with_mode` 的剪影模式（0x1DB58）呼叫它，精靈取自單位圖像快取 `data_fd2_map_sprite_cache`，也就是 FDICON.B24 的精靈。執行的指令只取決於命令串流（0x4DDF4-0x4DE49 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP`、以 8 位元的剩餘欄數決定換列；列數固定 24，0x4DDF0、0x4DE4D）；目的位址與列距只決定寫入的位址與值（0x4DDE0-0x4DDEE），第 4 個參數不讀，都不影響路徑。

計時快照停在等玩家下指令或顯示移動範圍的時候，而剪影只在施法、用道具、休息回復 HP、攻擊命中與第 27 章結尾的演出中出現，所以由規格直接呼叫這個函式。函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）；FDICON.B24 以 `load` 整個讀進測試緩衝區 0，呼叫時傳精靈在檔中的位移（位移表在檔案位移 6，`fd2_load_map_sprites_to_cache` 讀的同一張表），精靈的 bytes 與遊戲讀進快取的相同；目的緩衝區是另一個測試緩衝區。列距取遊戲傳的兩種值：`WORK_AREA_PITCH`（0x1C8，閃爍與休息回復 HP 的剪影）與 `SCREEN_PITCH`（0x140，攻擊命中，0x1EA4F）。第 4 個參數用剪影模式轉傳的 0xFD（0x1DB4E）；閃爍傳的是依法術查表的值（0x1C34B）。

FDICON.B24 的 1680 張精靈逐張解碼：每列的命令都剛好扣到 24，沒有減過頭的列，每張用掉的 bytes 剛好到下一張的起點（最長 509 bytes）；四種命令都有出現。選的 6 張（編號從 0 起算）涵蓋真實資料走得到的每一條路徑，每一張都有連續填色、逐 byte 填色與跳過，另外各涵蓋：

- 精靈 1：長度 24 的跳過（整列透明）；
- 精靈 3：1 個隔 byte 填色；
- 精靈 7：長度 24 的逐 byte 填色；
- 精靈 61：長度 24 的連續填色；
- 精靈 72、73：各 8 個隔 byte 填色，73 另有長度 24 的跳過。

1680 張精靈都沒有走到的情形：

- 長度超過 24 的命令：連續填色、逐 byte 填色與跳過最長都是 24；
- 長度大於 1 的隔 byte 填色（0x4DE1F 的 `LOOP` 跳回）；
- 以隔 byte 填色結束的列（0x4DE25 的 `JMP`）；
- 減過頭而使剩餘欄數繞回的列。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_solid_color` | `src` 指向的 0x200 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DDF4、0x4DE06、0x4DE1A、0x4DE32 讀串流，0x4DDF7-0x4DE49 依命令 byte 分支與計數），最長的真實精靈 509 bytes，雜湊長度涵蓋它，檔案在緩衝區內，不讀過緩衝區的結尾；`dst` 只當寫入位址（0x4DDE0），列距只用來算換列跳躍量與填色值（0x4DDE3-0x4DDEE），第 4 個參數不讀，沒有分支看它們 |

```timing
snapshots idle 2
load buf0 fd2_game_files/FDICON.B24
call fd2_tile_blit_24x24_solid_color buf0+0x1c0b buf1 0x1c8 0xfd
call fd2_tile_blit_24x24_solid_color buf0+0x1f8e buf1 0x1c8 0xfd
call fd2_tile_blit_24x24_solid_color buf0+0x264f buf1 0x1c8 0xfd
call fd2_tile_blit_24x24_solid_color buf0+0x7c35 buf1 0x1c8 0xfd
call fd2_tile_blit_24x24_solid_color buf0+0x8eea buf1 0x140 0xfd
call fd2_tile_blit_24x24_solid_color buf0+0x90cb buf1 0x140 0xfd
track fd2_tile_blit_24x24_solid_color arg0:h0x200 arg1:x arg2:x arg3:x
```
