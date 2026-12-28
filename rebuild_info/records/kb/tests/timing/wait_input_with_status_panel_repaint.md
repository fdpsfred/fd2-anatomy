# tests/timing/wait_input_with_status_panel_repaint.md

判斷者：agent
commit：58bc314d8

## L3-3 1:ec84636fdd2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/input/input.c`、原版 0x18B84，有一個參數 `char_idx` | src src/input/input.c:457-496 fd2_wait_input_with_status_panel_repaint；ghidra 0x18B84-0x18C68 fd2_wait_input_with_status_panel_repaint；ghidra 0x18972-0x18978 fd2_player_action_menu_loop | 保留 | |
| 有鍵之前反覆輪詢，tick 不同就重畫視窗、迷你狀態面板與地形資訊面板 | ghidra 0x18BAB-0x18C68 fd2_wait_input_with_status_panel_repaint | 修改 | 原來漏了地形資訊面板（0x18C2C）；並寫明比較的是重畫後才存下的 tick（0x18C60-0x18C65） |
| 指令只取決於游標欄是否小於 7、緩衝區是否有鍵、tick 是否等於 ESI，以及輪數 | ghidra 0x18B96-0x18BA6, 0x18BAB-0x18BC3 fd2_wait_input_with_status_panel_repaint | 修改 | 看過整個函式，條件跳躍只有 0x18B9D、0x18BB2、0x18BC3 三個；補上比較的對象在 ESI，因為下面的第一輪說明要用到 |
| `char_idx` 只在 0x18C01 推入成引數 | ghidra 0x18B92, 0x18C01 fd2_wait_input_with_status_panel_repaint | 保留 | |

## L5-9 4:aa79ea730375

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 迴圈只在有鍵時離開 | ghidra 0x18BB2, 0x18BC3, 0x18C68 fd2_wait_input_with_status_panel_repaint | 保留 | |
| 替身模擬輪詢中按下一個鍵；BIOS 存入鍵後把尾指標加 2，到尾端時回到起點 | repo tests/play/replay.c:96-119；repo tools/timing/spec.md；ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty | 修改 | 補上繞回起點，並寫明替身只改尾指標、不寫入鍵，原文看起來像是連鍵也寫了 |
| 0x1E 是緩衝區的起點，頭尾相等是空的 | ghidra 0x10634-0x10645 fd2_check_keyboard_buffer_nonempty；run 讀原版 CH01 待命快照：BIOS 資料區 0x480 的緩衝區起點是 0x1E、終點是 0x3E，頭尾都是 0x2E | 保留 | |
| `fd2_check_keyboard_buffer_nonempty` 照常執行並計入 | repo tests/timing/wait_input_with_status_panel_repaint.md；repo tools/timing/CallCount.java | 保留 | 它不在替身清單中，計數包含被呼叫的函式 |
| 第 0 個：頭尾不等，第一次檢查就返回 | ghidra 0x18BAB-0x18BB2 fd2_wait_input_with_status_panel_repaint | 保留 | |
| 第 1、2 個：第 6 欄與第 7 欄是分界的兩側，tick 0x028D，重畫一次後返回 | ghidra 0x18B96-0x18BA6, 0x18BB4-0x18C68 fd2_wait_input_with_status_panel_repaint；repo tools/timing/CallCount.java | 保留 | 模擬器的 ESI 起始是 0，與 0x028D 不等 |
| 第 3 個：tick 低 16 位元是 0，第一輪就相等而不重畫 | ghidra 0x18BBE-0x18BC3 fd2_wait_input_with_status_panel_repaint；repo tools/timing/CallCount.java | 保留 | 模擬器在每個驅動呼叫前把 EAX～EBP 寫成 0 |
| 遊戲中第二輪以後才走這條路徑；第一輪的 ESI 是呼叫者的 `runtime_char` 指標，不會等於 16 位元有號延伸的值 | ghidra 0x188D1-0x188D7, 0x188E6-0x18973 fd2_player_action_menu_loop；ghidra 0x18C65 fd2_wait_input_with_status_panel_repaint；ghidra 0x145D7-0x14623 fd2_mark_opposing_unit_tiles；ghidra 0x146DB-0x14740 fd2_mark_char_occupant_tiles_for_team；run 讀原版 CH01 待命快照：角色陣列的指標是 0x2719E8 | 保留 | 0x188D7 到 0x18973 之間呼叫的函式都保留 ESI；指標在 1 MB 以上，有號延伸的值只會小於 0x8000 或不小於 0xFFFF8000 |

## L11-11 1:433e3072914a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 個函式設為替身，本函式不使用它們的回傳值 | ghidra 0x18BB4-0x18C5D fd2_wait_input_with_status_panel_repaint | 修改 | 原寫「繪圖與調色盤函式」，漏了推進動畫相位的 `fd2_tick_map_anim_phases`；刪掉「屬於別的處理單位」，它不是設成替身的理由 |
| 畫地圖與地形資訊面板的函式依動畫相位選圖，兩邊快照的相位可能不同 | ghidra 0x121CF fd2_composite_battle_tile_map；ghidra 0x1AE54-0x1AE6E fd2_render_terrain_info_hud_panel；ghidra 0x1297D-0x129EB fd2_tick_map_anim_phases | 修改 | 原寫全部函式的工作量都隨相位改變；`fd2_blit_rectangle` 之類的並不會，改成只寫查證過的兩個並附位址 |
| 計入本函式的指令、`__CHK` 與鍵盤緩衝區的檢查 | ghidra 0x18B84-0x18B89 fd2_wait_input_with_status_panel_repaint；repo tools/timing/CallCount.java | 修改 | 補上 `__CHK`，它沒有設成替身，也算在計數內 |
| 兩邊都以條件跳躍進入別的函式的結尾，沒有多的 `JMP`，不需要 `epilogue` | ghidra 0x18BB2 fd2_wait_input_with_status_panel_repaint；ghidra 0x18B7F-0x18B83 fd2_player_action_menu_loop；run 反組譯目前建置的 FD2.EXE：本函式的 `JNE` 跳到 `fd2_wait_input_with_town_menu_blink` 結尾的 `POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` | 修改 | 原寫「重建版跳到相同的指令」，沒有說是哪裡的；補上是同一個原始檔中前一個函式的結尾 |

## L13-17 4:3e8bc979e166

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x18B96 讀游標畫面欄的 dword 決定 0x18B9D | ghidra 0x18B96-0x18B9D fd2_wait_input_with_status_panel_repaint；ghidra 0x53AB9 data_fd2_battle_cursor_screen_x | 保留 | |
| `arg0` 不影響路徑，兩邊都是 0 | ghidra 0x18B92, 0x18C01 fd2_wait_input_with_status_panel_repaint；repo tests/timing/wait_input_with_status_panel_repaint.md | 修改 | 原來列了 `arg0:v` 卻沒有寫理由 |
| 緩衝區指標與 tick 在 BIOS 資料區、不能放進指紋，由 `drv` 區分 | repo tools/timing/spec.md；repo tools/timing/timing.py | 保留 | `mem:` 只接受有名稱的全域 |

## L19-44 26:bb8fb030d0cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 起始快照是 CH01 待命；四組寫入與呼叫的值與正文相同 | run `tools/timing/timing.py` 的 `parse_spec` 讀出 1 張快照 `idle` 1 與 4 組驅動呼叫，游標欄 0、6、7、12，tick 0x028D 與 0x10000 | 保留 | |
| 八個替身就是本函式除 `__CHK` 與鍵盤緩衝區檢查以外呼叫的全部函式，追蹤行與指紋表相同 | run `parse_spec` 讀出的替身與追蹤項；ghidra 0x18BB4-0x18C58 fd2_wait_input_with_status_panel_repaint | 保留 | |
