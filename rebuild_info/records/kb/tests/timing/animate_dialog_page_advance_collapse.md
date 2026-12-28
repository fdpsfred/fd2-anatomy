# tests/timing/animate_dialog_page_advance_collapse.md

判斷者：agent
commit：5c25ae1b9

## L3-3 1:9390b157d847

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是 CH02 戰場，在指令選單選「行軍」之後的確認框開著，遊戲在等是／否 | ghidra 0x16FF4-0x17047 fd2_field_command_menu_loop；data FDTXT.DAT[0]+0x10CC；repo tests/timing/snap/battle_march_prompt.md；run 還原原版快照的呼叫鏈：`fd2_field_command_menu_loop` 呼叫 `fd2_dialog_yes_no_prompt_loop`，還沒返回 | 修改 | 原稱「出擊」確認框；遊戲顯示的文字是「決定要行軍嗎？」。選單的值從 0 起算，行軍是值 1、左邊的那一項，所以寫名稱而不寫第幾項 |
| 函式沒有參數，所在檔案 | src src/dialog/dialog.c:770-836 fd2_animate_dialog_page_advance_collapse；ghidra 0x197E5-0x1994E fd2_animate_dialog_page_advance_collapse | 保留 | |
| 確認框傳回答案後，不論選了什麼，下一步就是呼叫它 | ghidra 0x17047-0x17056 fd2_field_command_menu_loop；src src/ui_menu/menu.c:73 fd2_field_command_menu_loop | 保留 | |

## L5-5 1:134a510ab2a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖指標大於 1 時先重畫一次圖塊與角色 | ghidra 0x1981B-0x19851 fd2_animate_dialog_page_advance_collapse；src src/dialog/dialog.c:788-795 fd2_animate_dialog_page_advance_collapse | 保留 | |
| 4 格，每格把兩個框的位移往中間移 | ghidra 0x1980B-0x19813, 0x19856-0x1990D fd2_animate_dialog_page_advance_collapse | 保留 | |
| 每格還原 86 列對話框列帶、畫兩個選項框、把戰場視窗拷到畫面 | ghidra 0x1985D-0x1989F, 0x198A5-0x198CD, 0x198CF-0x198F3 fd2_animate_dialog_page_advance_collapse；ghidra 0x51EE5 data_fd2_dialog_advance_collapse_template | 修改 | 原寫「整塊拷到畫面」；拷的是 0x138 × 0xC0 的戰場視窗，還原的對象是工作區 |
| 緩衝區是開框時存下的畫面複本 | ghidra 0x1999C-0x199AC fd2_dialog_yes_no_prompt_loop；ghidra 0x53C63 data_fd2_ui_slide_composed_target_buf_ptr | 保留 | |
| 最後把畫面複本的對話框列帶直接拷回畫面，選項框消失 | ghidra 0x1990F-0x1994C fd2_animate_dialog_page_advance_collapse | 保留 | |
| 沒有等待 BIOS tick 的呼叫，所以不需要 `marker` | ghidra 0x197E5-0x1994E fd2_animate_dialog_page_advance_collapse；ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases；run 以 x86 模擬器從原版快照執行規格，tick 固定不動，驅動呼叫仍然返回 | 保留 | |

## L7-7 1:9d95c870de7f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版以 0x1994E 的 `JMP` 進入 0x17E03 的共用結尾，重建版是自己的結尾 | ghidra 0x1994E fd2_animate_dialog_page_advance_collapse；ghidra 0x17E03-0x17E0A fd2_render_horizontal_bar_segments；repo tests/timing/shared_epilogue.tsv:14 | 保留 | |
| 本函式自己的指令，原版 8934 條（共用結尾 6 條），重建版 8933 條 | run 以 x86 模擬器執行原版與目前建置的 FD2.EXE 中的這個函式（被呼叫的函式都直接返回，地圖指標大於 1）：8934 與 8933 條，逐條的指令名稱到 `JMP` 之前相同，原版從快照執行規格也是 8934 條，其中 0x17E03 起 6 條 | 修改 | 新增；原來只寫少一條，沒有數字 |

## L9-9 1:313c78ae9508

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重畫工作區的三個函式設為替身，因為路徑取決於 tick 與動畫相位；其餘照常執行並計入 | repo tools/timing/output.md；repo tools/timing/spec.md；ghidra 0x1981B-0x19851 fd2_animate_dialog_page_advance_collapse；run 以自寫的 Unicorn 腳本從原版 `battle_march_prompt.md` 快照執行規格的 1 個驅動呼叫：三個替身各呼叫 1 次，本函式的每條指令都走到 | 修改 | 原來沒有替身，兩邊相位不同時會報 `MISMATCH` |
| 角色用哪一張精靈圖取決於動畫相位 | ghidra 0x128F5-0x1292A fd2_paint_char_sprite_at_world_pos；ghidra 0x53C0B data_fd2_graphics_ambient_anim_phase；ghidra 0x53C07 data_fd2_graphics_walk_anim_phase | 修改 | 原來只說重畫圖塊的工作量可能不同；重畫角色也會 |
| 相位隨 BIOS tick 推進 | ghidra 0x12987-0x129CD fd2_tick_map_anim_phases | 保留 | |
| 檢查點不穩定，兩邊的相位可能不同 | repo tests/timing/snap/battle_march_prompt.md；repo tools/state_snap/spec.md | 保留 | |
| 重畫的兩個函式自己的計數有各自的規格 | repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_all_chars_overlay.md | 修改 | 原寫由 `composite_battle_frame.md` 比對；那一份只追蹤圖塊與精靈的繪製函式，不追蹤這兩個函式 |
| 三個函式都沒有回傳值，本函式沒有分支看它們的結果 | ghidra 0x1981B-0x19856 fd2_animate_dialog_page_advance_collapse；src src/gfx/rndscene.c:441 | 修改 | 新增；說明替身不影響路徑 |

## L11-13 3:bc56b37b40d9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是第幾次呼叫，函式沒有參數 | src src/dialog/dialog.c:770 fd2_animate_dialog_page_advance_collapse；repo tools/timing/spec.md | 保留 | |

## L15-23 9:6d0fed6c0cd2

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、驅動呼叫、替身、追蹤的函式與 `epilogue`，與正文相同 | repo tools/timing/spec.md；repo tests/timing/snap/battle_march_prompt.md；repo tests/timing/shared_epilogue.tsv:14；run 以自寫的 Unicorn 腳本從原版 `battle_march_prompt.md` 快照執行規格的 1 個驅動呼叫：返回 | 修改 | 加上三行 `stub` |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相位不同時會報 `MISMATCH`，要看 `report.json` 中各函式本身的計數 | repo tools/timing/output.md | 刪除 | 重畫的函式改成替身，計數不再隨相位改變 |
