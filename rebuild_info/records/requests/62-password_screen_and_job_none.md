# 62：密碼輸入畫面、確認鍵的檢查點與職業編號 0 的名稱（第 43 張）

## 提議寫法

型別、值與內容都不變。

| 舊名 | 新名 |
|---|---|
| `fd2_render_battle_preview_screen` | `fd2_render_password_screen` |
| `fd2_fill_palette_blink_pattern_6byte` | `fd2_build_password_options` |
| `fd2_blit_24x24_tile_to_battle_grid_position` | `fd2_blit_24x24_sheet_tile_at_pos` |
| `fd2_get_orphan_packed3_table_entry` | `fd2_get_password_answer_entry` |
| `data_fd2_orphan_packed3_table` | `data_fd2_ui_password_answer_table` |
| `data_fd2_string_graphics_sprintf_fmt_02d_chapter_number`（只在 Ghidra） | `data_fd2_string_graphics_sprintf_fmt_02d_password_question_number` |
| `battle_preview_layout` | `password_screen_layout` |
| `BATTLE_PREVIEW_DIGIT_TILE_BASE` | `PASSWORD_DIGIT_TILE_BASE` |
| `BATTLE_PREVIEW_PLAYER_TILE_COUNT` | `PASSWORD_OPTION_COUNT` |
| `fd2_set_confirm_wait_done_flag` | `fd2_set_confirm_check_done_flag` |
| `data_fd2_ui_confirm_wait_done_flag` | `data_fd2_ui_confirm_check_done_flag` |
| `data_fd2_ui_confirm_wait_skip_count` | `data_fd2_ui_confirm_check_skip_count` |
| `JOB_DRAGON` | `JOB_NONE` |

參數：`fd2_render_password_screen` 的 src_framebuffer、chapter_id、player_tiles、enemy_count、enemy_tiles 改成 background、question_number、option_tiles、picked_count、picked_tiles；`fd2_build_password_options` 的 input_index、output_buffer_addr 改成 answer_tile、option_tiles。

## 理由與 asm 位址（提出者）

- 0x34010 畫的是密碼輸入畫面，不是戰鬥預覽：兩位數字、六個圖塊、已選的圖塊與游標的座標（0x34085、0x340A4、0x340CB、0x340FF、0x34132）正好落在 `FDOTHER.DAT` 第 0x61 筆底圖的「NO.」欄、三個空格與長方形面板。把原版機器碼實際執行畫出的畫面見 [`cut_content/C001.md`](../cut_content/C001.md)。
- 0x33FC1 由一個圖塊編號算出同組 8 個中連續的 6 個；0x60181 的 100 筆每筆三個值都在這六個選項之內。沒有呼叫者可以證實用途，所以標頭寫明是推論。
- 0x33FAF 只設記號，沒有等待；迴圈（0x118A3-0x118AC）是「沒通過就再檢查」。
- 職業 0 沒有任何單位使用（三條龍的 `job_id` 都是 0x1A）。第 0x96 頁「龍」是種族 0x0A 的名稱頁（0x8C + 0x0A）。移動消耗表第 0 列（0x61646）全是 1，三個使用處（0x14852、0x15699、0x159A5）都拿它當「每格消耗 1」。

## 提出者

第 43 張，條目 C001。

## 狀態

通過。

## 套用的分工

全部由第 43 張在主線做：以 `rename.py --list` 一次改名，再改正註解、參數名稱、Ghidra 的簽章與註解、紀錄與知識庫。`tools/code_emit/data/`、`tools/data_emit/data/`、`tools/src_refine/data/` 的產出紀錄維持原文。

## 受影響的函式

沒有行為或型別的改變。`FD2.EXE` 與 baseline 逐 byte 相同。
