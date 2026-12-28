# 是否確認框收起的逐次呼叫計數

從補拍快照 `snap/battle_march_prompt.md`（CH02 戰場，指令選單第 1 項的「決定要行軍嗎？」確認框開著，遊戲在 `fd2_dialog_yes_no_prompt_loop` 等是／否）呼叫一次 `fd2_animate_dialog_page_advance_collapse()`（`src/dialog/dialog.c`）。`fd2_field_command_menu_loop` 在確認框傳回答案後，不論選了什麼，下一步就是呼叫它（0x1704E）。

`data_fd2_battle_tile_map_ptr` 大於 1（在戰場）時先在工作區重畫一次圖塊與角色（0x1981B-0x19851），然後用 4 格把是／否兩個選項框往中間收（0x19856-0x1990D）：每格從開框時存下的畫面複本（`data_fd2_ui_slide_composed_target_buf_ptr`）還原工作區的 86 列對話框列帶、畫兩個選項框、把戰場視窗拷到畫面。最後把畫面複本的對話框列帶直接拷回畫面（0x1990F-0x1994C），選項框就消失了。格與格之間沒有等待，函式與它呼叫的函式都不等 BIOS tick，所以不需要 `marker`。

原版以 0x1994E 的 `JMP` 進入 `fd2_render_horizontal_bar_segments` 的共用結尾（0x17E03），重建版是自己的結尾，少這一條（`epilogue`）。本函式自己的指令，原版是 8934 條（其中 6 條在共用結尾），重建版是 8933 條。

這份規格沒有替身，重畫、`memmove`、畫框與拷視窗都照常執行並計入這次呼叫的計數。重畫時角色用哪一張精靈圖取決於動畫相位（0x128F5-0x1292A），相位隨 BIOS tick 推進（0x12987-0x129CD）；這張快照的檢查點不穩定（見快照規格），兩邊的相位可能不同。相位不同時，重畫的指令數也不同，指紋（第幾次呼叫）分不出來，會報 `MISMATCH`，這時要看 `report.json` 中各函式本身的計數，才知道差別是否只來自重畫。重畫的兩個函式自己的計數見 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 與 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md)。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_dialog_page_advance_collapse()` | 第幾次呼叫 | 沒有參數 |

```timing
snapshot tests/timing/snap/battle_march_prompt.md
call fd2_animate_dialog_page_advance_collapse
track fd2_animate_dialog_page_advance_collapse seq
epilogue fd2_animate_dialog_page_advance_collapse
```
