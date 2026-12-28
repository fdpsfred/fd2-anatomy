# 城鎮清單面板頭像格繪製的逐次呼叫計數

`fd2_tile_blit_24x24_with_dialog_bg_fill(rle_stream, dst_buf, stride)`（`src/gfx/blittile.c`，原版 0x4DF4C）把一張 24 × 24 的角色圖示畫進城鎮清單面板的頭像格，透明處填成面板底色 0x49。五個呼叫點（0x2DC43、0x2EBAF、0x2ECBE、0x30BFA、0x311AC）都傳入地圖小圖快取 `data_fd2_map_sprite_cache` 中某一格的第 0～2 張圖像（內容來自 FDICON.B24），列距都是 `SCREEN_PITCH`（0x140）。執行的指令只取決於命令串流（0x4DF64-0x4DFB3 依命令 byte 分派、以長度計數 `REP STOSB`／`REP MOVSB`／`LOOP`、以 BH 的剩餘欄數決定換列）；列數固定 24（0x4DF60 的 `MOV BL,0x18`、0x4DFB7 的 `DEC BL`）；目的位址與列距只決定寫入的位址（0x4DF55-0x4DF5B 載入、0x4DFB5 換列），不影響路徑。

函式不讀遊戲狀態，只用一張能執行程式碼的快照（CH01 待命）直接呼叫。FDICON.B24 以 `load` 整個讀進測試緩衝區（624010 bytes），呼叫時傳「緩衝區 + 圖像的檔案位移」，指到的圖像與 `fd2_load_map_sprites_to_cache` 讀進快取的 bytes 相同。檔案位移取自檔頭的位移表：表在檔案位移 6，第 i 張圖像的位移存在 6 + 4 × i。測試緩衝區不在快照 RAM 內，運算式讀不到它，所以位移寫成字面值，各張的位移列在 [`tests/func_io/tile_blit_24x24_with_dialog_bg_fill.md`](../func_io/tile_blit_24x24_with_dialog_bg_fill.md)。目的緩衝區是另一個測試緩衝區。

FDICON.B24 以形態分組，一個形態 12 張圖像，第 p 個形態的第 f 張是檔案中的第 12 × p + f 張（都從 0 起算）；快取的一格放一個形態。140 個形態的第 0～2 張共 420 張逐張解碼的結果：每列的命令都剛好扣到 24 欄，沒有減過頭的列；四種命令都有出現（連續填色 10182、隔點填色 209、逐像素複製 14845、填底色 16850 個命令），隔點填色的長度都是 1，而且都不在列尾；最長的圖像是 504（0x1F8）bytes。選的 9 張涵蓋這些圖像走得到的每一條分支，「最多」「最長」「最短」都是在這 420 張中比較：

- 形態 85 第 2 張：連續填色（51 個）與逐像素複製（61 個）最多；
- 形態 6 第 0 張：隔點填色最多（8 個，共有 10 張同數），四種命令都有；
- 形態 13 第 0 張：填底色最多（54 個，共有 3 張同數）；
- 形態 18 第 2 張：最長的 504 bytes；
- 形態 39 第 0 張：最短的 24 bytes（共有 45 張同長），每列一個 24 像素的填底色，整張是空白的；
- 形態 0 第 0、1、2 張：檔案的第一個形態，三張動畫畫格；
- 形態 139 第 2 張：檔案中最後一個形態的第 2 張，也是空白的。

真實資料沒有走到的情形：減過頭而繞回的列、長度大於 1 的隔點填色（0x4DF8B 的 `LOOP` 跳回），以及以隔點填色結束的列（0x4DF91 的 `JMP`）。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_tile_blit_24x24_with_dialog_bg_fill` | `rle_stream` 指向的 0x1F8 bytes 的雜湊；其餘參數不列入 | 路徑只取決於命令串流（0x4DF64-0x4DFB3），最長的真實圖像是 504（0x1F8）bytes，雜湊長度涵蓋它；形態 139 第 2 張之後不足 0x1F8 bytes 就到檔尾，測試緩衝區在檔案之後是 0，所以兩邊的雜湊仍相同。`dst_buf` 只載入 EDI（0x4DF55），`stride` 只算出換列跳躍量（0x4DF58、0x4DF5B、0x4DFB5），沒有分支看它們 |

```timing
snapshots idle 1
load buf0 fd2_game_files/FDICON.B24
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x6419d buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x8eea buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x119c9 buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x18422 buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x32428 buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1a4a buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1c0b buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x1dcd buf1 0x140
call fd2_tile_blit_24x24_with_dialog_bg_fill buf0+0x9849a buf1 0x140
track fd2_tile_blit_24x24_with_dialog_bg_fill arg0:h0x1f8 arg1:x arg2:x
```
