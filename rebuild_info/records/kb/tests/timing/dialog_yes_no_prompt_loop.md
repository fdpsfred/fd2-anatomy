# tests/timing/dialog_yes_no_prompt_loop.md

判斷者：agent
commit：a3747fce9

## L3-3 1:8904bfacee85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照是 CH02 戰場，在指令選單選「行軍」之後的確認框開著 | ghidra 0x16FF4-0x17047 fd2_field_command_menu_loop；data FDTXT.DAT[0]+0x10CC；run 讀原版快照的呼叫鏈：`fd2_field_command_menu_loop` 在 0x17047 呼叫 `fd2_dialog_yes_no_prompt_loop`，還沒返回；repo tests/timing/snap/battle_march_prompt.md | 修改 | 原寫「出擊」確認框；遊戲顯示的文字是「決定要行軍嗎？」；選單的項目以名稱「行軍」（游標值 1）指明，不用第幾項 |
| 函式沒有參數，所在檔案 | src src/dialog/dialog.c:884-1098 fd2_dialog_yes_no_prompt_loop；ghidra 0x19953 fd2_dialog_yes_no_prompt_loop | 保留 |  |
| 從頭再開一次，走完初始化與 4 格展開後讀到 Enter 返回 | ghidra 0x19953-0x19B0E, 0x19D61-0x19DA8 fd2_dialog_yes_no_prompt_loop；run 以 x86 模擬器從原版快照執行規格：返回，回傳值 1，畫框 8 次、拷視窗 4 次 | 保留 |  |

## L5-5 1:5d0f3d485c03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 展開動畫的範圍、4 格、沒有等待 | ghidra 0x19A44-0x19B05 fd2_dialog_yes_no_prompt_loop | 保留 |  |
| 每格從畫面複本還原 86 列、畫兩個框、把戰場視窗拷到畫面 | ghidra 0x19A51-0x19A92, 0x19A98-0x19AC0, 0x19AC2-0x19AE6 fd2_dialog_yes_no_prompt_loop；ghidra 0x53C63 data_fd2_ui_slide_composed_target_buf_ptr | 保留 |  |
| 輪詢迴圈等 tick 多 2 以上或倒退才步進，所以不驅動 | ghidra 0x19B19-0x19B2E fd2_dialog_yes_no_prompt_loop | 修改 | 原寫「每 2 個 BIOS tick 才步進一次」；差值是負的時也步進（0x19B2C-0x19B2E） |

## L7-7 1:9c96f2f6fb30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只在讀到確認或取消鍵後返回 | ghidra 0x19D7C-0x19DF2 fd2_dialog_yes_no_prompt_loop | 保留 |  |

## L9-14 6:ccb373f54886

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 查鍵盤緩衝區：非 0 就去讀鍵；頭尾不相等時回傳 1 | ghidra 0x19B07-0x19B0E fd2_dialog_yes_no_prompt_loop；ghidra 0x1062D-0x1064C fd2_check_keyboard_buffer_nonempty | 保留 |  |
| `int386`：功能號寫進 AH、讀回掃描碼、0x1C 時回傳 1 | ghidra 0x19D61-0x19DA3 fd2_dialog_yes_no_prompt_loop；ghidra 0x53A8D data_fd2_input_int16_regs；src src/include/input.h:25 | 保留 |  |
| 戰場重畫在展開之前，只做一次 | ghidra 0x19A09-0x19A3F fd2_dialog_yes_no_prompt_loop | 保留 |  |
| 兩邊的 tick 與動畫相位可能不同，重畫的工作量可能不同 | ghidra 0x12987-0x129E1 fd2_tick_map_anim_phases；ghidra 0x11EFF-0x11F1E, 0x1210F-0x12164 fd2_composite_battle_tile_map；repo tests/timing/snap/battle_march_prompt.md | 保留 |  |
| 後兩個函式自己的計數有各自的規格 | repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_all_chars_overlay.md | 修改 | 原寫圖塊層的計數由 `composite_battle_frame.md` 比對；那一份只追蹤圖塊與精靈的繪製函式，不追蹤這兩個函式 |
| 三個函式不影響本函式之後的路徑 | ghidra 0x19A12-0x19A44, 0x19AC2-0x19AE6 fd2_dialog_yes_no_prompt_loop；ghidra 0x11ECE-0x11EE7 fd2_blit_rectangle | 修改 | 原寫它們不寫本函式之後讀的狀態、展開動畫只讀畫面複本等；重畫寫的工作區會被拷到畫面，只是不影響路徑 |
| 亂數有號對 30 取餘數加 2 當眨眼倒數，只在步進中使用 | ghidra 0x1997C-0x1998D, 0x19BFB-0x19C00 fd2_dialog_yes_no_prompt_loop | 保留 |  |
| 亂數函式是手寫組語，回傳零擴展的 16 位元種子，0 在值域內 | ghidra 0x4E893-0x4E8AE fd2_advance_rng_state；repo tests/timing/advance_rng_state.md | 修改 | 原寫「屬於別的單位」，改成連到它的計數規格 |

## L16-16 1:e31a4ad1c13f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 與拷視窗的工作量固定 | ghidra 0x1999C-0x199AC, 0x199C8-0x19A07, 0x19A51-0x19A92, 0x19AC2-0x19AE6 fd2_dialog_yes_no_prompt_loop；ghidra 0x11ECE-0x11EE7 fd2_blit_rectangle | 保留 |  |
| 畫框的函式也照常執行，工作量由圖決定，圖來自 FDOTHER.DAT 第 2 項 | ghidra 0x19A98-0x19AB4 fd2_dialog_yes_no_prompt_loop；ghidra 0x4E9FF-0x4EA29 fd2_blit_sprite_with_stride_loop；ghidra 0x25C97-0x25CAC main | 修改 | 新增；原來漏寫這個照常執行並計入的函式 |
| 自己的指令兩邊都是 10959 條，原版其中 6 條是共用尾段 | ghidra 0x19DA8 fd2_dialog_yes_no_prompt_loop；ghidra 0x13FCC-0x13FD3 fd2_ai_advance_to_nearest_team_target；run 以 x86 模擬器執行原版與目前建置的 FD2.EXE 中的這個函式（被呼叫的函式都直接返回，按鍵是 Enter）：兩邊都是 10959 條，原版從快照執行規格也是 10959 條，其中 0x13FCC 起 6 條 | 保留 |  |

## L18-20 3:1aed55db8699

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是第幾次呼叫，函式沒有參數 | src src/dialog/dialog.c:884 fd2_dialog_yes_no_prompt_loop；repo tools/timing/spec.md | 保留 |  |

## L22-32 11:b95835ce10d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、驅動呼叫、六個替身與追蹤的函式，與正文相同 | repo tools/timing/spec.md；repo tests/timing/snap/battle_march_prompt.md；run 以 `timing.py` 的解析程式讀規格並從原版快照執行：六個替身各被呼叫一次，驅動呼叫返回 | 保留 |  |
