# 天火術施法演出處理函式的逐次呼叫計數

`fd2_tick_cast_anim_skyfire(caster_unit_id, sprite_sheet, dst_origin, dst_stride, phase)`（`src/anim/anisummn.c`，原版 0x26795）是法術 3 的階段處理函式，屬於時序敏感的一般 C 函式：每個 FRONT 階段依序處理 12 個槽，畫格計數在 0～10 的槽各畫一個精靈（0x268B0-0x268F0），之後呼叫者把畫面推到 VGA 並等 1 個 BIOS tick。執行的指令只取決於下列輸入：

- 施法者的陣營（0x267EC）：敵方多跑一個 12 次的迴圈，把每個位置右移 0x14。
- 階段（0x26801-0x26878）。
- 五個狀態全域：畫格計數（0x268B0、0x268B9、0x26908、0x2693B、0x26970）、推進切換（0x268F8）、位置編號（經精靈組的起始編號，0x26917、0x2694A）、位置的輪替計數（0x26992，決定重播的槽拿到哪個位置）、結束旗標（0x2697D）。
- 精靈的內容（`fd2_rle_blit_sprite` 解碼的長度）。

驅動：CH02 的待命計時快照，直接呼叫。對我方施法者（0 號單位，team 2）與敵方施法者（11 號單位，team 0）各走一次完整的施法：開場段開始（0）、BACK 與 FRONT（1、2）2 格，命中段開始（3）、FRONT（5）40 格，收尾段開始（6）、FRONT（8）20 格，格數就是函式自己對 0、3、6 的回傳值；遊戲中每格也會先呼叫 BACK 階段 4 與 7，它們在 0x26878 直接跳到回傳 0，所以各只呼叫一次。這串呼叫走到函式的每一條路徑：還沒開始的槽、繪製、推進與不推進的呼叫、離開畫格 0 時有音效與沒有音效的精靈組、到達畫格 3 時有音效與沒有音效的精靈組與回傳 1、播完 11 格後換到下一個位置重播，以及收尾段設了結束旗標後不再重播、也不再繪製的槽。精靈表是 FDOTHER.DAT 中天火術的兩張（我方 0x27、敵方 0x2B），由 `fd2_play_spell_cast_sequence` 依陣營載入（0x2AAB2-0x2AAE8）。

目的位址與列距照 `fd2_play_spell_cast_sequence` 傳的值：開始階段是工作區起點與 0x140（0x2AC11-0x2AC16），其餘是起點加 0x4BA0 與 0x280（0x2AC4A、0x2AC7A-0x2AC7F）；工作區以全 0 的測試緩衝區代替。另一個呼叫者 `fd2_animate_spell_hit_cinematic`（切換目標時）用起點加 0x49C0（0x2BA4F），只有目的位址不同，不影響執行的指令，所以沒有另外驅動。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_play_sfx_with_handle`、`fd2_play_sfx_sample_from_bank` | 無 | 0x26928、0x2695B 播放音效，會進入 AIL 音效程式庫，不在這份規格的計數範圍；它們不寫本函式讀的狀態，本函式也不讀回傳值 |

指紋：

| 項目 | 理由 |
| --- | --- |
| `caster_unit_id` | 決定陣營；陣營在堆積上的單位陣列中，指紋寫不出來，兩邊的快照來自同一份存檔，同一個編號的陣營相同 |
| `sprite_sheet` | 精靈表所在的測試緩衝區；內容由同一筆 `dat` 寫入，兩邊相同 |
| `dst_origin`、`dst_stride` | 不影響執行的指令：只用來算目的位址（0x268CB-0x268DD），列距原樣傳下去 |
| `phase` | 決定走哪一個階段的處理 |
| 五個狀態全域 | 每個槽的畫格計數與位置編號、位置的輪替計數、結束旗標、推進切換，決定每個槽畫不畫、畫哪一張、播不播音效、換不換位置 |

```timing
snapshots idle 2
dat fd2_game_files/FDOTHER.DAT 0x27 buf0
dat fd2_game_files/FDOTHER.DAT 0x2B buf1
call fd2_tick_cast_anim_skyfire 0 buf0 buf2 0x140 0
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 1
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 2
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 1
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 2
call fd2_tick_cast_anim_skyfire 0 buf0 buf2 0x140 3
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 4
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 0 buf0 buf2 0x140 6
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 7
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 0 buf0 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2 0x140 0
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 1
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 2
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 1
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 2
call fd2_tick_cast_anim_skyfire 11 buf1 buf2 0x140 3
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 4
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 5
call fd2_tick_cast_anim_skyfire 11 buf1 buf2 0x140 6
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 7
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
call fd2_tick_cast_anim_skyfire 11 buf1 buf2+0x4BA0 0x280 8
stub fd2_play_sfx_with_handle
stub fd2_play_sfx_sample_from_bank
track fd2_tick_cast_anim_skyfire arg0:v arg1:a arg2:x arg3:x arg4:v mem:data_fd2_battle_cast_anim_skyfire_frame_counter_array+0:48 mem:data_fd2_battle_cast_anim_skyfire_spot_idx_array+0:48 mem:data_fd2_battle_cast_anim_skyfire_spot_rotation_counter+0:1 mem:data_fd2_battle_cast_anim_skyfire_terminate_flag+0:1 mem:data_fd2_battle_cast_anim_skyfire_odd_even_frame_toggle+0:1
```
