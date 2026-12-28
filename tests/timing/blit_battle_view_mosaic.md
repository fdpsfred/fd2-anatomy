# 戰場視窗馬賽克的逐次呼叫計數

`fd2_blit_battle_view_mosaic`（`src/gfx/blitspr.c`）把 320 寬來源圖的戰場視窗（+0x504 起 0xC0 列 × 0x138 欄）畫到 320 寬的目的緩衝區，成為 block_size × block_size 的馬賽克。執行的指令只取決於 block_size 的低 byte（BL）：列數與欄數是固定的常數（0x4E830 `MOV AH,0xC0`、0x4E835 `MOV CX,0x138`），每列與每個像素走哪條分支只看兩個 byte 計數 DL、DH 何時歸 0，而它們的初值與重設值都是 BL（0x4E832、0x4E839、0x4E842、0x4E850）；像素的值只被搬移（0x4E83B-0x4E83D），不影響路徑，目的與來源的位址也只是兩個游標的起點。

兩個呼叫者 `fd2_animate_phase_banner_slide_in`（呼叫點 0x1F26C，block_size 1～0x10）與 `fd2_animate_phase_banner_slide_out`（呼叫點 0x1F34E，block_size 0x11～1）以堆積上的畫格當目的、以工作區（`data_fd2_graphics_work_area_ptr`，這時開頭存著 320 寬的畫面複本，0x1F239-0x1F245）當來源。驅動以快照中的工作區當來源、測試緩衝區 1 當目的，直接呼叫遊戲會傳的全部 17 個 block_size（1～0x11）；待命時工作區存的不是畫面複本，但像素值不影響路徑。block_size 為 1 時，兩個計數器每次都歸 0，來源每個像素、每列都前進；2 以上時，DL 在列中、DH 在列間都有歸 0 與不歸 0 兩種情形。視窗的寬（0x138）或高（0xC0）不被 block_size 整除時，最右一欄或最下一列的方塊不完整，最大的 0x11 在兩個方向都是這種情形。函式不讀遊戲狀態，只用 CH02 待命一張快照。

block_size 的低 byte 為 0 時，計數器要遞減 256 次才歸 0；遊戲不會傳這種值，所以不放進規格。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_blit_battle_view_mosaic` | 第 1 個參數的值 | 路徑只取決於 block_size（BL 是兩個計數器的初值與重設值，0x4E832、0x4E839、0x4E842、0x4E850）；目的與來源指標（0x4E810-0x4E81C 載入並加 0x504）只當游標，內容只被搬移，都不參與任何判斷，所以不列入 |

```timing
snapshots idle 2
call fd2_blit_battle_view_mosaic 1 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 2 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 3 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 4 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 5 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 6 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 7 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 8 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 9 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xA buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xB buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xC buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xD buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xE buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0xF buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0x10 buf1 *data_fd2_graphics_work_area_ptr
call fd2_blit_battle_view_mosaic 0x11 buf1 *data_fd2_graphics_work_area_ptr
track fd2_blit_battle_view_mosaic arg0:v arg1:x arg2:x
```
