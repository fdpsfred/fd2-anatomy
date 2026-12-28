# 暗色圖塊繪製的逐次呼叫計數

`fd2_tile_blit_24x24_dimmed_grayscale(src, dst, stride)`（`src/gfx/blittile.c`，原版 0x4DE56）把 24 × 24 的 RLE 精靈畫進緩衝區，每個畫出的像素換成從色盤 0x18 起的 8 色色帶中的一色。兩個呼叫者都畫精靈快取中的單位精靈：`fd2_paint_char_sprite_at_world_pos`（0x127E0）在戰場上畫本回合已行動的單位，列距 0x1C8（`WORK_AREA_PITCH`，0x12961）；`fd2_render_recruitment_select_screen`（0x31E80）在選擇出戰隊員的畫面上畫沒有選取的隊員，列距 0x140（`SCREEN_PITCH`，0x31FEF）。執行的指令只取決於命令串流（0x4DE72-0x4DECD 依命令 byte 分派、以長度計數 `REP STOSB`／`LOOP` 或移動 EDI、以 BH 的剩餘欄數決定換列）；列數固定 24（0x4DE6E、0x4DED1）；目的緩衝區與列距只決定寫入的位址（0x4DE5F-0x4DE65、0x4DECF），色帶的遮罩與起點是函式內的常數（0x4DE6A、0x4DE6C），都不影響路徑。

函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH02 待命）直接呼叫，讓每次呼叫的命令串流固定是選定的精靈。精靈快取的內容由 `fd2_load_map_sprites_to_cache` 從 FDICON.B24 讀入（位移表在檔案位移 6，每張精靈的起訖是表中相鄰兩項），所以以 `dat` 把 FDICON.B24 的單張精靈讀進測試緩衝區，與快取中那一張的 bytes 相同；目的緩衝區是另一個測試緩衝區。戰場的呼叫者以方向 × 3 + 動畫畫格取單位所屬精靈槽的 12 張之一，選擇畫面只取朝下的三張。列距取兩個呼叫者傳的 0x1C8 與 0x140。

FDICON.B24 的 1680 張精靈逐張解碼的結果：每列的命令都剛好扣到 24 欄，沒有減過頭的列；四種命令都有出現，隔點填色只出現在 450 張中，長度都是 1，而且都不在列尾；最長的精靈是 509 bytes。選的 6 張（數字是在檔中的編號，從 0 起算）涵蓋這些精靈走得到的每一條分支：

- 精靈 1：連續填色、逐像素上色與跳過，跳過含一個長度 24 的；
- 精靈 48：含一個長度 24 的逐像素上色；
- 精靈 61：含一個長度 24 的連續填色；
- 精靈 72：四種命令都有，含 8 個隔點填色；
- 精靈 468：全部透明，每列一個長度 24 的跳過；
- 精靈 729：509 bytes，是整個檔最長的長度（共有 5 張），四種命令都有，含 2 個隔點填色。

真實資料沒有走到的情形：減過頭而繞回的列、長度大於 1 的隔點填色（0x4DEA1 的 `LOOP` 跳回），以及以隔點填色結束的列（0x4DEA7 的 `JMP`）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_dimmed_grayscale` | `src` 指向的 0x200 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DE72-0x4DECD），FDICON.B24 最長的精靈是 509（0x1FD）bytes，雜湊長度涵蓋它而不超過測試緩衝區；`dst`、`stride` 只用來算位址（0x4DE5F-0x4DE65、0x4DECF），沒有分支看它們 |

```timing
snapshots idle 2
dat fd2_game_files/FDICON.B24 1 buf0
dat fd2_game_files/FDICON.B24 48 buf1
dat fd2_game_files/FDICON.B24 61 buf2
dat fd2_game_files/FDICON.B24 72 buf3
dat fd2_game_files/FDICON.B24 468 buf4
dat fd2_game_files/FDICON.B24 729 buf5
call fd2_tile_blit_24x24_dimmed_grayscale buf0 buf10 0x1c8
call fd2_tile_blit_24x24_dimmed_grayscale buf1 buf10 0x140
call fd2_tile_blit_24x24_dimmed_grayscale buf2 buf10 0x1c8
call fd2_tile_blit_24x24_dimmed_grayscale buf3 buf10 0x140
call fd2_tile_blit_24x24_dimmed_grayscale buf4 buf10 0x1c8
call fd2_tile_blit_24x24_dimmed_grayscale buf5 buf10 0x1c8
track fd2_tile_blit_24x24_dimmed_grayscale arg0:h0x200 arg1:x arg2:x
```
