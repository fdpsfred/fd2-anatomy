# 是否確認框收起的逐次呼叫計數

從補拍快照 `snap/battle_march_prompt.md`（CH02 戰場，指令選單的「出擊」確認框開著，遊戲在 `fd2_dialog_yes_no_prompt_loop` 等是／否）呼叫一次 `fd2_animate_dialog_page_advance_collapse()`（`src/dialog/dialog.c`）：確認框收到答案後 `fd2_field_command_menu_loop` 的下一步。

`data_fd2_battle_tile_map_ptr` 大於 1（在戰場）時先重畫一次圖塊與角色，然後 4 格把是／否兩個選項框往中間收：每格從開框時存下的緩衝區（`data_fd2_ui_slide_composed_target_buf_ptr`）拷回對話框帶、畫兩個選項框、整塊拷到畫面；最後把整個對話框帶拷回畫面。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。原版以 0x1994E 的 `JMP` 進入 `fd2_render_horizontal_bar_segments` 的共用結尾（0x17E03），重建版是自己的結尾，少這一條（`epilogue`）。

這張快照的檢查點不穩定（確認框等待時會抽亂數，見快照規格），兩邊快照的 BIOS tick 與隨 tick 推進的動畫相位可能不同，重畫圖塊的工作量因此可能不同；圖塊層的計數由 `composite_battle_frame.md` 以指紋比對，這裡只追蹤本函式。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_dialog_page_advance_collapse()` | 第幾次呼叫 | 沒有參數 |

```timing
snapshot tests/timing/snap/battle_march_prompt.md
call fd2_animate_dialog_page_advance_collapse
track fd2_animate_dialog_page_advance_collapse seq
epilogue fd2_animate_dialog_page_advance_collapse
```
