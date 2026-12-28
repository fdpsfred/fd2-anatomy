# 是否確認框展開的逐次呼叫計數

從補拍快照 `snap/battle_march_prompt.md`（CH02 戰場，在指令選單選「行軍」之後的「決定要行軍嗎？」確認框開著）呼叫一次 `fd2_dialog_yes_no_prompt_loop()`（`src/dialog/dialog.c`）：從頭再開一次確認框，走完初始化與 4 格展開動畫後讀到 Enter 返回。

時序敏感的是展開動畫（0x19A44-0x19B05）：4 格之間沒有等待，每格從畫面複本（`data_fd2_ui_slide_composed_target_buf_ptr`）還原 86 列對話框列帶、畫兩個框、把戰場視窗拷到畫面。之後的輪詢迴圈要等 BIOS tick 比上一次步進多 2 以上（或倒退）才步進一次（0x19B19-0x19B2E），速度不取決於指令數，所以不驅動它。

函式只在讀到確認或取消鍵後返回，所以用 `stub` 的效果代替鍵盤：

| stub | 效果 | 理由 |
| --- | --- | --- |
| `fd2_check_keyboard_buffer_nonempty` | 回傳 1 | 0x19B07-0x19B0E：回傳值非 0 就離開輪詢去讀鍵（0x19D61）。原函式回傳「BIOS 鍵盤緩衝區的頭尾不相等」，有鍵時就是 1 |
| `int386` | 把 0x1C 寫進 `data_fd2_input_int16_regs` 的 AH（+1） | 0x19D61 把功能號 0x10 寫進 AH 後呼叫 INT 16h，BIOS 把掃描碼放回 AH；0x19D7C 讀回它，0x19D8F 等於 0x1C（Enter）時回傳 1（0x19DA3）。玩家在確認框按 Enter 時就是這個值 |
| `fd2_tick_map_anim_phases`、`fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay` | 無 | 0x19A12-0x19A3F：在戰場時初始化重畫一次戰場，在展開動畫之前、只做一次。這張快照的檢查點不穩定（見快照規格），兩邊的 BIOS tick 與隨 tick 推進的動畫相位可能不同，重畫的工作量因此可能不同；後兩個函式自己的計數見 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 與 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md)。三個函式都沒有回傳值被讀取；重畫的只是工作區的像素，展開動畫把它們拷到畫面（0x19AC2-0x19AE6），沒有分支看工作區的像素 |
| `fd2_advance_rng_state` | 回傳 0 | 0x1997C：抽一次亂數，有號對 30 取餘數加 2 當眨眼倒數（EBP，0x19983-0x1998D）。倒數只在輪詢迴圈的步進中使用（0x19BFB），這次呼叫不進步進，所以回傳值不影響走的路徑。原函式是手寫組語函式，計數見 [`advance_rng_state.md`](advance_rng_state.md)，回傳 16 位元的新種子（零擴展）；0 在它的值域內（種子加常數後左旋 3 位是 16 位元上的一對一對應） |

`memmove`、`fd2_blit_rectangle` 與畫框的 `fd2_blit_sprite_with_stride_setup` 照常執行並計入：前兩個的工作量由固定的列數與每列 byte 數決定，畫框的工作量由框的圖決定，圖來自同一個遊戲檔（FDOTHER.DAT 第 2 項）。本函式自己的指令兩邊都是 10959 條（原版其中 6 條是 0x13FCC 的共用尾段，計在 `fd2_ai_advance_to_nearest_team_target` 名下）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_dialog_yes_no_prompt_loop()` | 第幾次呼叫 | 沒有參數 |

```timing
snapshot tests/timing/snap/battle_march_prompt.md
call fd2_dialog_yes_no_prompt_loop
stub fd2_check_keyboard_buffer_nonempty eax=1
stub int386 &data_fd2_input_int16_regs+1=1C
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_advance_rng_state eax=0
track fd2_dialog_yes_no_prompt_loop seq
```
