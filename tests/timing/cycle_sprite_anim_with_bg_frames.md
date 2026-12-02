# 轉職演出姿勢循環的逐次呼叫計數

`fd2_cycle_sprite_anim_with_bg_frames(pose_sheet, composite, frame_total)`（`src/anim/anispell.c`，原版 0x2A5D0）是時序敏感的一般 C 函式：唯一的呼叫者 `fd2_play_class_promotion_cinematic` 以轉職前形態的待機姿勢表播 16 個畫格（0x2A498）、以轉職後形態的待機姿勢表播 24 個畫格（0x2A54A），每個畫格畫完才等 1 個 BIOS tick。

驅動：直接呼叫。函式只讀姿勢表、寫合成工作區，不讀其他遊戲狀態，所以起點只需要一張能執行程式碼的快照（CH02 待命）；姿勢表以 `dat` 從 FIGANI.DAT 讀進測試緩衝區，與遊戲以 `fd2_load_dat_resource` 載入的 bytes 相同，合成工作區用另一個測試緩衝區（函式每畫格以 `memset` 清掉 `COMPOSITE_AREA_SIZE` bytes）。

- 三組真實的轉職（CH07 城鎮選單案例的三位：形態 0 → 32、9 → 59、4 → 36，資源編號是形態 × `FIGANI_SHEETS_PER_FORM`）：各以轉職前的表呼叫一次 16 畫格、轉職後的表呼叫一次 24 畫格。這六張表都是 4 個姿勢、每個停留 2 畫格。
- 只有 1 個姿勢的待機姿勢表（形態 8，資源 24，停留 2 畫格）16 畫格：每 2 畫格就走一次「回到姿勢 0」（0x2A6AE-0x2A6B0）。
- `frame_total` 為 0 與 −1 各一次：0x2A606 的有號比較直接離開，一個畫格都不畫。
- `frame_total` 為 1 一次：只畫一個畫格，停留計數還沒到就離開。

FIGANI.DAT 的 125 張非空待機姿勢表只有兩種檔頭：90 張是 4 個姿勢各停留 2 畫格，35 張是 1 個姿勢停留 2 畫格（資源 0、3、6…逐一讀出），上面兩類都有涵蓋。

三個繪圖函式 `fd2_rle_blit_sprite`、`fd2_blit_indexed_sprite`、`fd2_blit_rectangle` 設為 `stub`：它們是各自的處理單位，而且背景圖層指標在這張快照中沒有載入；這份規格數的是本函式自己的指令（含三個 `CALL` 與之後的收尾）與 `memset`。`fd2_wait_n_bios_ticks` 設為 `marker`（等 BIOS tick 的忙等在模擬器中不會結束）。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `pose_sheet` | 位址記號 | 每次呼叫用不同的測試緩衝區，位址記號就指認是哪一張表；表的內容兩邊都來自同一個檔案。決定路徑的是表中的姿勢總數（0x2A6A2）與每個姿勢的停留畫格數（0x2A692） |
| `composite` | 位址記號 | 只當 `memset` 與三個繪圖函式的參數（0x2A613、0x2A63B、0x2A659、0x2A676），沒有分支看它 |
| `frame_total` | 值 | 迴圈上界（0x2A602-0x2A606） |

不列入的輸入：`data_fd2_battle_special_cinematic_bg_layers` 的三個指標（0x2A643）只推入當參數，繪圖函式不執行，所以不影響計數。

```timing
snapshots idle 2
dat fd2_game_files/FIGANI.DAT 0 buf0      # form 0, before promotion
dat fd2_game_files/FIGANI.DAT 96 buf1     # form 32, after promotion
dat fd2_game_files/FIGANI.DAT 27 buf2     # form 9
dat fd2_game_files/FIGANI.DAT 177 buf3    # form 59
dat fd2_game_files/FIGANI.DAT 12 buf4     # form 4
dat fd2_game_files/FIGANI.DAT 108 buf5    # form 36
dat fd2_game_files/FIGANI.DAT 24 buf6     # form 8: a single pose
call fd2_cycle_sprite_anim_with_bg_frames buf0 buf8 0x10
call fd2_cycle_sprite_anim_with_bg_frames buf1 buf8 0x18
call fd2_cycle_sprite_anim_with_bg_frames buf2 buf8 0x10
call fd2_cycle_sprite_anim_with_bg_frames buf3 buf8 0x18
call fd2_cycle_sprite_anim_with_bg_frames buf4 buf8 0x10
call fd2_cycle_sprite_anim_with_bg_frames buf5 buf8 0x18
call fd2_cycle_sprite_anim_with_bg_frames buf6 buf8 0x10
call fd2_cycle_sprite_anim_with_bg_frames buf0 buf9 0
call fd2_cycle_sprite_anim_with_bg_frames buf0 buf10 0xffffffff
call fd2_cycle_sprite_anim_with_bg_frames buf0 buf11 1
marker fd2_wait_n_bios_ticks
stub fd2_rle_blit_sprite
stub fd2_blit_indexed_sprite
stub fd2_blit_rectangle
track fd2_cycle_sprite_anim_with_bg_frames arg0:a arg1:a arg2:v
```

原版每次呼叫的指令數（含 `__CHK` 的 11 條與 `memset`；`memset` 清一次工作區是 56034 條，兩邊是同一份 CRT）：畫格數 0 與 −1 是 33，1 個畫格是 56115，4 個姿勢的表 16 畫格是 897389、24 畫格是 1346067，單一姿勢的表 16 畫格是 897401。本函式自己的指令是序言到進入條件判斷 13 條、條件判斷 3 條、每個畫格另 45 條、換下一個姿勢多 5 條、回到姿勢 0 再多 2 條、離開 6 條。

以 WCC386 建置的重建版在這份規格上有 8 次呼叫不相等（每個畫格少 1 條、回到姿勢 0 再少 1 條），只有畫格數 0 與 −1 相等：差異來自編譯器與 fd2_rle_blit_sprite 的宣告，不是 src/ 的寫法（`rebuild_info/records/functions/fd2_cycle_sprite_anim_with_bg_frames.md`「痕跡候選」）。
