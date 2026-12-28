# 是否確認框收起的逐次呼叫計數

從補拍快照 `snap/battle_march_prompt.md`（CH02 戰場，在指令選單選「行軍」之後的「決定要行軍嗎？」確認框開著，遊戲在 `fd2_dialog_yes_no_prompt_loop` 等是／否）呼叫一次 `fd2_animate_dialog_page_advance_collapse()`（`src/dialog/dialog.c`）。`fd2_field_command_menu_loop` 在確認框傳回答案後，不論選了什麼，下一步就是呼叫它（0x1704E）。

`data_fd2_battle_tile_map_ptr` 大於 1（在戰場）時先在工作區重畫一次圖塊與角色（0x1981B-0x19851），然後用 4 格把是／否兩個選項框往中間收（0x19856-0x1990D）：每格從開框時存下的畫面複本（`data_fd2_ui_slide_composed_target_buf_ptr`）還原工作區的 86 列對話框列帶、畫兩個選項框、把戰場視窗拷到畫面。最後把畫面複本的對話框列帶直接拷回畫面（0x1990F-0x1994C），選項框就消失了。格與格之間沒有等待，函式與它呼叫的函式都不等 BIOS tick，所以不需要 `marker`。

原版以 0x1994E 的 `JMP` 進入 `fd2_render_horizontal_bar_segments` 的共用結尾（0x17E03），重建版是自己的結尾，少這一條（`epilogue`）。本函式自己的指令，原版是 8934 條（其中 6 條在共用結尾），重建版是 8933 條。

重畫工作區的 `fd2_tick_map_anim_phases`、`fd2_composite_battle_tile_map` 與 `fd2_composite_all_chars_overlay` 設為 `stub`：它們的路徑取決於 BIOS tick 與隨 tick 推進的動畫相位（0x12987-0x129CD，例如 0x128F5-0x1292A 依相位選角色的精靈圖），這張快照的檢查點不穩定（見快照規格），兩邊的相位可能不同。三個函式都沒有回傳值，本函式沒有分支看它們的結果；後兩個自己的計數見 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 與 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md)。`memmove`、畫框與拷視窗照常執行並計入這次呼叫的計數。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_dialog_page_advance_collapse()` | 第幾次呼叫 | 沒有參數 |

```timing
snapshot tests/timing/snap/battle_march_prompt.md
call fd2_animate_dialog_page_advance_collapse
stub fd2_tick_map_anim_phases
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
track fd2_animate_dialog_page_advance_collapse seq
epilogue fd2_animate_dialog_page_advance_collapse
```
