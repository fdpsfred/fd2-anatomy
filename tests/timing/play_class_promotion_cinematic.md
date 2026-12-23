# 轉職演出的逐次呼叫計數

`fd2_play_class_promotion_cinematic(promoting_char_idx, target_form)`（`src/anim/anispell.c`，原版 0x2A2E8）是時序敏感的一般 C 函式：9 個滑入畫格之間沒有任何等待（0x2A3ED-0x2A48C），閃光段每步只在設定色盤後以 `delay(10)` 做相對等待（0x2A4A4-0x2A4C9）。

驅動：從 CH02 待命快照直接呼叫。函式只從遊戲狀態讀要轉職單位的形態（0x2A377），乘 3 之後只當資源編號（0x2A37C-0x2A38A），不影響自己的路徑；讀檔設為 `stub`，回傳的測試緩衝區放著真實的待機姿勢表，所以路徑由姿勢表與固定的畫格數決定。

- 形態 0 轉成 32 的姿勢表（FIGANI.DAT 第 96 筆，4 個姿勢各停留 2 畫格），BIOS tick 寫成 0 與 0x1234 各一次：原版在 0x2A46D-0x2A472 讀 tick，但 0x2A475 的 `JZ` 看的是 0x2A46A `ADD ESP,0xC` 的旗標，所以 tick 是 0 時背景圖層同樣輪替，兩次的計數相同。src/ 的這個比較是與沒有指定初值的 `last_tick` 比，這一項確認編譯結果仍與原版走同一條路。
- 形態 8 的姿勢表（FIGANI.DAT 第 24 筆，只有 1 個姿勢）一次，單位索引 1、目標形態 40。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`、`delay`（`marker`） | 無 | 等 BIOS tick（0x2A3DE 與姿勢循環每畫格）與以 INT 21h 讀時間忙等（0x2A4BD） |
| `malloc` | 回傳測試緩衝區 0 | 0x2A35A 的合成工作區與 0x2A3B9 的畫面備份。兩次得到同一塊：`memset` 與 `memmove` 的長度固定，不看內容 |
| `free` | 無 | 與上一列成對 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1 | 檔案 I/O。五次載入都得到姿勢表；三個背景圖層的指標只交給不執行的繪圖函式 |
| `fd2_rle_blit_sprite`、`fd2_blit_indexed_sprite`、`fd2_blit_rectangle` | 無 | 屬於別的單位，計數各由自己的規格負責 |
| `fd2_play_palette_fade_to_black`、`fd2_play_palette_fade_in` | 無 | 屬於別的單位，沒有參數也沒有回傳值 |

`fd2_set_vga_palette_range`、`fd2_set_vga_palette_range_with_add`、`fd2_cycle_sprite_anim_with_bg_frames`、`memset`、`memmove` 照常執行並計入（`out` 不做事）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_class_promotion_cinematic` | 第幾個驅動呼叫 | 決定路徑的只有測試緩衝區 1 的姿勢表，由每個驅動呼叫之前的 `dat` 放入，兩邊同一序號的內容相同；兩個參數只變成資源編號 |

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
