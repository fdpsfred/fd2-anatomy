# 轉職演出的逐次呼叫計數

`fd2_play_class_promotion_cinematic(promoting_char_idx, target_form)`（`src/anim/anispell.c`，原版 0x2A2E8）是時序敏感的一般 C 函式：9 個滑入畫格之間沒有任何等待（0x2A3ED-0x2A48C），閃光段的 20 步每步只在設定色盤後以 `delay(10)` 做相對等待（0x2A4A4-0x2A4C9）。

驅動：從 CH02 待命快照直接呼叫。要轉職單位的形態（0x2A377）與目標形態乘 3 之後都只當資源編號（0x2A37C-0x2A38A、0x2A39A-0x2A3A8），不影響路徑；讀檔設為 `stub`，回傳的測試緩衝區放著真實的待機姿勢表。畫格數與步數固定，所以決定路徑的輸入只有兩項：

- 姿勢表的姿勢總數與每個姿勢的停留畫格數（0x2A68E-0x2A6A8）。
- 目前的調色盤：兩個設定色盤的函式在顏色分量減到負數（0x11D95、0x11DBD、0x11DE5）或加到超過 0x3F（0x11E48、0x11E74、0x11EA0）時，執行的指令不同。用的是快照中戰場的調色盤（FDOTHER.DAT 第 0 筆），兩邊的內容相同。

驅動呼叫：

- 單位索引 0、目標形態 32，姿勢表用形態 32 的（FIGANI.DAT 第 96 筆，4 個姿勢各停留 2 畫格），BIOS tick 寫成 0 與 0x1234 各一次：原版在 0x2A46D-0x2A472 讀 tick，但 0x2A475 的 `JZ` 看的是 0x2A46A `ADD ESP,0xC` 的旗標，相加的結果不會是 0，所以 tick 是 0 時背景圖層同樣輪替，兩次的計數相同。src/ 的這個比較是與沒有指定初值的 `last_tick` 比，這一項確認編譯結果仍與原版走同一條路。
- 單位索引 1、目標形態 40，姿勢表用形態 8 的（FIGANI.DAT 第 24 筆，只有 1 個姿勢，停留 2 畫格）一次：每次換姿勢都回到姿勢 0（0x2A6AE）。

轉職前後兩張表在同一個驅動呼叫中是同一個測試緩衝區。形態 0 與 32 的表，姿勢總數與停留畫格數都相同，所以前兩次姿勢循環的路徑與遊戲中形態 0 轉成 32 時相同。轉職後的形態沒有只有 1 個姿勢的，所以第三次以單一姿勢播轉職後的 24 個畫格，是遊戲不會出現的輸入；姿勢循環的其他真實輸入由 [`cycle_sprite_anim_with_bg_frames.md`](cycle_sprite_anim_with_bg_frames.md) 涵蓋。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`、`delay`（`marker`） | 無 | 前者等 BIOS tick（0x2A3DE，以及姿勢循環每畫格的 0x2A5F4）；後者（0x2A4BD）反覆以 INT 21h 讀 DOS 時間來忙等（0x3DCFD） |
| `malloc` | 回傳測試緩衝區 0 | 0x2A35A 的合成工作區與 0x2A3B9 的畫面備份。兩次得到同一塊沒有影響：`memset` 與 `memmove` 的長度固定，路徑只與位址和長度有關，不看內容，而兩邊的位址相同 |
| `free` | 無 | 與上一列成對 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1 | 檔案 I/O。五次載入都得到姿勢表；三個背景圖層的指標只交給不執行的繪圖函式 |
| `fd2_rle_blit_sprite`、`fd2_blit_indexed_sprite`、`fd2_blit_rectangle` | 無 | 計數各由自己的規格負責（[`rle_blit_sprite.md`](rle_blit_sprite.md)、[`char_intro_slide_in.md`](char_intro_slide_in.md)、[`blit_rectangle.md`](blit_rectangle.md)）；回傳值不被使用，不影響路徑 |
| `fd2_play_palette_fade_to_black`、`fd2_play_palette_fade_in` | 無 | 沒有參數也沒有回傳值，不影響本函式的路徑。淡出的計數由 [`cinematic_playback.md`](cinematic_playback.md) 負責，淡入沒有計數規格 |

`fd2_set_vga_palette_range`、`fd2_set_vga_palette_range_with_add`、`fd2_cycle_sprite_anim_with_bg_frames`、`memset`、`memmove` 照常執行並計入（`out` 不做事）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_class_promotion_cinematic` | 第幾個驅動呼叫 | 路徑取決於測試緩衝區 1 的姿勢表與目前的調色盤。姿勢表由 `dat` 放入（第二次沿用第一次的），tick 由 `bda` 寫入，兩邊同一序號的內容相同；調色盤兩邊相同，三次驅動呼叫之間也不會改變。兩個參數只變成資源編號 |

```timing
snapshots idle 2
dat fd2_game_files/FIGANI.DAT 96 buf1     # form 32, 4 poses
bda 0x46C 0x00 0x00
call fd2_play_class_promotion_cinematic 0 32
bda 0x46C 0x34 0x12
call fd2_play_class_promotion_cinematic 0 32
dat fd2_game_files/FIGANI.DAT 24 buf1     # form 8, a single pose
call fd2_play_class_promotion_cinematic 1 40
marker fd2_wait_n_bios_ticks
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub fd2_rle_blit_sprite
stub fd2_blit_indexed_sprite
stub fd2_blit_rectangle
stub fd2_play_palette_fade_to_black
stub fd2_play_palette_fade_in
track fd2_play_class_promotion_cinematic drv
```
