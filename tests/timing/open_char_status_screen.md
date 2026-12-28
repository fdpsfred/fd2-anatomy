# 角色狀態畫面的逐次呼叫計數

`fd2_open_char_status_screen(char_idx)`（`src/ui_menu/status.c`，原版 0x17AED）顯示一個單位的狀態畫面，是時序敏感的一般 C 函式：下方面板滑下（0x17B3A-0x17BB8）與滑上（0x17C65-0x17CE2）各 7 格、整個畫面滑出 12 格（0x17CF2-0x17D2E），格與格之間沒有等待，動畫長度取決於每格合成與複製執行的指令數。

從 CH02 待命快照直接呼叫兩次，走遍函式的兩條路徑（0x17B1C 測試已學法術數）：

- 0 號單位沒有學會法術，跳過法術面板（0x17B1E `JZ 0x17CEE`），等一次按鍵後滑出；
- 1 號單位只會火炎術，執行下方面板的滑下、畫法術清單與滑上，再等一次按鍵後滑出。

`fd2_open_char_status_screen` 自己的指令全部執行到。畫面內容中沒有走到的路徑：能力上升的數字顏色（0x18101、0x1812E、0x18178）、敵方的旗標（0x18251）、異常狀態的圖示（0x18288-0x182AB）、兩個單位都沒有帶的道具種類（0x1864D-0x186DC）、選取中的道具與法術的文字顏色（0x18549、0x1CFE6；這裡傳入的選取編號都是 -1）、負數與超過位數上限的數字（0x187FF、0x1880F-0x1882A、0x18838-0x1883A）、`fd2_display_dialog_scene` 的換行、換頁與開關對話框等對話指令、顯示文字時已有按鍵（0x10647、0x1648F）與肖像的眨眼動畫（0x164A2），以及兩個繪圖函式在這裡用不到的模式：`fd2_blit_glyph_1bpp_with_outline` 的底色填滿（0x4EA74-0x4EA94）、`fd2_rle_blit_sprite` 的單色與色階（0x4E67E-0x4E68A、0x4E6FB-0x4E7F7）。

照常執行並計入的有：

- 開啟畫面：`fd2_open_status_screen_with_slide_in`（12 格滑入，它自己的規格是 [`status_screens.md`](status_screens.md)）；
- 靜態版面與文字：`fd2_render_status_screen_static_layout`、`fd2_assemble_dialog_frame_layered`、`fd2_dialog_sprite_blit_normal`、`fd2_render_full_char_stat_panel`、`fd2_render_inventory_item_grid`、`fd2_display_dialog_scene`；
- 法術：`fd2_build_usable_spell_list`、`fd2_draw_spell_selection_list`；
- 滑動的畫格：`fd2_render_status_screen_slide_frame`、`fd2_paint_status_panel_layer_left`、`fd2_paint_status_panel_layer_right`、`fd2_slide_panel_up_partial_step`；
- `malloc`、`free`、`memmove`，以及上面各函式呼叫的其他函式（下表的除外）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 0x17F28 讀單位的肖像，要做檔案 I/O；函式取回傳資源的第 1 個 byte 當位移（0x17F35）後畫出。第 0 筆是 0 號單位的肖像；1 號單位在遊戲中用第 9 筆，這裡也畫第 0 筆，兩邊畫的是同一張圖 |
| `fd2_wait_for_input_dialog_with_blink` | 回傳 1 | 等待按鍵（0x17B06、0x17CE6）；回傳的掃描碼不被讀取，1 是 Esc |
| `fd2_play_sfx_with_handle`、`fd2_clear_keyboard_buffer` | 無 | 播放滑動的音效，以及滑入之後清鍵盤緩衝區（0x17EE8）；呼叫者不用回傳值，不影響路徑 |
| `fd2_blit_sheet_sprite_at_offset`、`fd2_render_hp_or_mp_bar_proportional` | 無 | 只寫像素的繪圖函式；都只在畫格迴圈之外，畫靜態版面與法術清單時被呼叫 |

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
