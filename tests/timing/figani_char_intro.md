# 使用道具前單位演出的逐次呼叫計數

`fd2_play_figani_char_intro_animation(char_idx)`（`src/anim/anicine.c`，原版 0x28784）是時序敏感的一般 C 函式：攻擊姿勢的每個畫格先合成、推到畫面，之後才等 `hold_count` 個 BIOS tick（0x288FD-0x2895C）。等待從當時的 tick 起算，所以合成的指令時間直接加進畫格的長度。

迴圈的畫格索引沒有初值：原版從 0x288FB 直接跳到測試 0x28960，起點是呼叫者留在 `EDI` 的值；唯一的呼叫者 `fd2_execute_ai_item_use` 在那裡放目標數（0x1511C）。所以除了直接呼叫，也經由呼叫者呼叫，驗證重建版的呼叫者同樣把目標數留在 `EDI`、兩邊播放同樣的畫格。

驅動：CH02 待命快照，畫格編號從 0 起算。讀檔設為 `stub`，回傳的測試緩衝區放著真實的攻擊姿勢表，所以路徑由姿勢表與入口的 `EDI` 決定。

- 直接呼叫（`EDI` 是 0）：形態 1 的攻擊姿勢表（FIGANI.DAT 第 4 筆，7 格，第 2 格有音效），全部 7 格都播放。
- 經由 `fd2_execute_ai_item_use(0, 0)`，目標數 4：同一張表從第 4 格播到第 6 格；形態 94 的攻擊姿勢表（第 283 筆，4 格）目標數等於畫格數，一格都不播放。

經由呼叫者時，道具是光束炮（編號 0x4F），唯一走直線型路徑（0x15168）的道具。`fd2_load_figani_sfx_bank` 照常執行並計入，它的讀檔同樣得到測試緩衝區 1，音效庫因此不是 0，走釋放音效庫的分支（0x28A51）。沒有音效庫而跳過釋放的分支（0x28A4F）沒有走到：遊戲檔的攻擊姿勢表 `sfx_bank_id` 都不是 0（3 bytes 的空資源除外）。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `fd2_wait_n_bios_ticks`、`delay`（`marker`） | 無 | 等 BIOS tick（0x28957、0x28A0B，以及呼叫者的 0x15182、0x1518C、0x152B2、0x152D0）與反覆呼叫 INT 21h 的忙等（呼叫者的 0x15131、0x151AF、0x151D0） |
| `malloc` | 回傳測試緩衝區 0 | 0x287E4、0x287F9、0x289D8 的背景、工作緩衝區與戰場工作區，三次得到同一塊也不影響路徑：只有背景交給照常執行的 `memset`，它的長度固定、不看內容 |
| `free` | 無 | 與上一列成對 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1 | 檔案 I/O。每次載入都得到攻擊姿勢表；地形底座、待機表與背景圖的指標只交給不執行的函式，戰場圖塊組的指標只存進全域 |
| `fd2_render_mini_char_status_panel_by_team`、`fd2_play_char_intro_slide_in_anim`、`fd2_rle_blit_sprite`、`fd2_blit_indexed_sprite`、`fd2_blit_rectangle`、`fd2_composite_battle_frame` | 無 | 只畫圖，回傳值不被使用，畫出的內容也不影響路徑 |
| `fd2_play_palette_fade_to_black`、`fd2_play_palette_fade_in`、`fd2_play_sfx_with_handle` | 無 | 寫 DAC 與音效驅動，回傳值不被使用，不影響路徑 |
| `fd2_get_inventory_slot_item_id` | 回傳 0x4F | 呼叫者的 0x15083 取要使用的道具；0x4F 是唯一 `cast_range`（0x1F）不小於 0x10 的道具 |
| `fd2_scan_chars_along_line_with_team_filter` | 回傳 4 | 呼叫者的目標數，存進 `EDI`（0x1511C） |
| `fd2_pan_cursor_to_char`、`fd2_pan_cursor_to_tile_animated`、`fd2_face_char_toward_target`、`fd2_play_rising_pre_cast_effect`、`fd2_apply_use_effect_dispatch` | 無 | 呼叫者的其他步驟，不影響入口的 `EDI`：目標數存進 `EDI` 之後、呼叫這個函式之前，這一列中只有 `fd2_face_char_toward_target` 會被呼叫（呼叫的指令在 0x1516E），它會保存 `EDI`；`fd2_pan_cursor_to_char` 在那之前，其餘三個在這個函式返回之後 |

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_figani_char_intro_animation` | `char_idx`、入口的 `EDI`、第幾個驅動呼叫 | `EDI` 是畫格索引的起點；姿勢表由每個驅動呼叫之前的 `dat` 放入，兩邊同一序號的內容相同 |

```timing
snapshots idle 2
dat fd2_game_files/FIGANI.DAT 4 buf1      # form 1, attack: 7 frames
call fd2_play_figani_char_intro_animation 0
call fd2_execute_ai_item_use 0 0
dat fd2_game_files/FIGANI.DAT 283 buf1    # form 94, attack: 4 frames
call fd2_execute_ai_item_use 0 0
marker fd2_wait_n_bios_ticks
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub fd2_render_mini_char_status_panel_by_team
stub fd2_play_char_intro_slide_in_anim
stub fd2_rle_blit_sprite
stub fd2_blit_indexed_sprite
stub fd2_blit_rectangle
stub fd2_composite_battle_frame
stub fd2_play_palette_fade_to_black
stub fd2_play_palette_fade_in
stub fd2_play_sfx_with_handle
stub fd2_get_inventory_slot_item_id eax=0x4F
stub fd2_scan_chars_along_line_with_team_filter eax=4
stub fd2_pan_cursor_to_char
stub fd2_pan_cursor_to_tile_animated
stub fd2_face_char_toward_target
stub fd2_play_rising_pre_cast_effect
stub fd2_apply_use_effect_dispatch
track fd2_play_figani_char_intro_animation arg0:v reg:EDI:v drv
```
