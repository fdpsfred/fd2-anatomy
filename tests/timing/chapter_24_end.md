# CH24 結尾畫面的逐次呼叫計數

`fd2_chapter_24_end()`（`src/field/chend2.c`，原版 0x24C1E）是時序敏感的一般 C 函式：本體有兩組雙層的畫格迴圈，第一組 8 × 30 格（0x24C61-0x24C8C），第二組 5 × 12 格（0x24CC1-0x24CFD），每格重畫戰場後等 1 個 BIOS tick。

驅動：遊戲中只由章節結束處理表的 CH24 項間接呼叫，函式沒有參數，所以從 CH24 待命快照直接呼叫一次就走完整個本體；四個條件跳躍都是固定次數迴圈的判斷（0x24C79、0x24C7F、0x24CEA、0x24CF0），本體沒有分支取決於遊戲狀態。

`fd2_scroll_map_bg_down_by_rows`（參數是 2～14，不為 0，所以只存下列數）、`fd2_set_vga_palette_range`、`memset` 與 `fd2_save_runtime_char_to_template` 照常執行並計入。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`（`marker`） | 無 | 等 BIOS tick 前進，模擬器中 tick 不會動；每格呼叫一次（0x24C6D、0x24CDD），用來切分畫格 |
| `fd2_display_dialog_scene` | 無 | 模擬器不能執行：這裡的兩頁對話（第 2、3 頁）都以 INT 21h 讀說話者的肖像（0x162A2），還要等按鍵（0x16246）。回傳值不使用（0x24C51、0x24CB2），它自己的計數由 [`dialog_scene.md`](dialog_scene.md) 負責 |
| `fd2_composite_battle_frame` | 無 | 重畫的工作量隨 BIOS tick 與動畫相位改變，兩邊快照的這些值不一定相同；沒有回傳值。其中的圖塊層由 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 計數，畫格中的手寫組語繪製函式由 [`composite_battle_frame.md`](composite_battle_frame.md) 計數，背景往下捲由 [`scroll_static_bg_down.md`](scroll_static_bg_down.md) 計數 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_chapter_24_end` | 無 | 沒有參數，本體也沒有分支讀取全域，而且只呼叫一次。計入的函式有取決於快照內容的分支：`fd2_set_vga_palette_range` 把減成負數的顏色分量改成 0（0x11D93-0x11D97、0x11DBB-0x11DBF、0x11DE3-0x11DEB），`fd2_save_runtime_char_to_template` 逐一比對戰場單位與隊伍名冊（0x11519-0x11570），複製後再依單位的狀態旗標決定是否補滿 HP（0x11592-0x1159F），並由 `fd2_recompute_runtime_char_total_stats` 逐格判斷道具是否已裝備（0x114AD-0x114B0）。它們讀的調色盤、戰場單位與名冊，在兩邊的 CH24 待命快照中內容相同，所以不必列入指紋 |

```timing
snapshots idle 24
call fd2_chapter_24_end
marker fd2_wait_n_bios_ticks
stub fd2_display_dialog_scene
stub fd2_composite_battle_frame
track fd2_chapter_24_end
```
