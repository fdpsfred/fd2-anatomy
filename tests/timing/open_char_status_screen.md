# 角色狀態畫面的逐次呼叫計數

`fd2_open_char_status_screen(char_idx)`（`src/ui_menu/status.c`，原版 0x17AED）顯示一個單位的狀態畫面，是時序敏感的一般 C 函式：下方面板滑下（0x17B3A-0x17BB8）與滑上（0x17C65-0x17CE2）各 7 格、整個畫面滑出 12 格（0x17CF2-0x17D2E），格與格之間沒有等待，動畫長度取決於每格合成與複製執行的指令數。

從 CH02 待命快照直接呼叫兩次，走遍函式的兩條路徑（0x17B1C 測試已學法術數）：0 號單位沒有學會法術，跳過法術面板（0x17B1E `JZ 0x17CEE`）；1 號單位學會一個法術，執行下方面板的滑下、畫法術清單與滑上。

照常執行並計入的有 `fd2_open_status_screen_with_slide_in`、`fd2_build_usable_spell_list`、`fd2_draw_spell_selection_list`、三個面板函式、`fd2_render_status_screen_slide_frame`、靜態版面與背包格的繪製函式，以及 `malloc`、`free`、`memmove`。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 0x17F28 讀單位的肖像，要做檔案 I/O；函式取回傳資源的第 1 個 byte 當位移（0x17F35）後畫出 |
| `fd2_wait_for_input_dialog_with_blink` | 回傳 1 | 等待按鍵（0x17B06、0x17CE6）；回傳的掃描碼不被讀取，1 是 Esc |
| `fd2_play_sfx_with_handle`、`fd2_clear_keyboard_buffer` | 無 | 音效驅動與鍵盤緩衝區；不影響路徑 |
| `fd2_blit_sheet_sprite_at_offset`、`fd2_render_hp_or_mp_bar_proportional` | 無 | 屬於別的單位、指令數與原版不同的繪圖函式；只寫像素，都只在畫格迴圈之外畫靜態版面與法術清單時被呼叫 |

套用的紀錄：`fd2_open_char_status_screen` 的共用結尾（0x17D6A）、`fd2_build_usable_spell_list` 的共用結尾（0x1C2D5）、`fd2_display_dialog_scene` 的共用結尾（0x164E3）、`fd2_assemble_dialog_frame_layered` 的暫存器搬移（0x16900）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_open_char_status_screen` | `char_idx` 的值 | 唯一的參數；單位的已學法術與數值由它決定，兩邊快照的單位資料相同，畫格數固定 |

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_open_char_status_screen 0
call fd2_open_char_status_screen 1
stub fd2_load_dat_resource eax=buf1
stub fd2_wait_for_input_dialog_with_blink eax=1
stub fd2_play_sfx_with_handle
stub fd2_clear_keyboard_buffer
stub fd2_blit_sheet_sprite_at_offset
stub fd2_render_hp_or_mp_bar_proportional
track fd2_open_char_status_screen arg0:v
epilogue fd2_open_char_status_screen
epilogue fd2_build_usable_spell_list
epilogue fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```
