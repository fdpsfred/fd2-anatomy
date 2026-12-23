# fd2_open_char_status_screen

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017aed-00017af7 | src/ui_menu/status.c:273-276 | 行為相同 | 入口 `PUSH 0x18`、`CALL __CHK`（0x36CD7）是堆疊探測；`PUSH EBX` 保存 EBX，三個迴圈的畫格計數 `frame` 都放在 EBX，沒有堆疊上的區域變數。cdecl、一個堆疊參數在入口 +4，沒有回傳值。重建版的指令除結尾的 0x17D6A 外與原版逐條相同 |
| 00017af8-00017b0b | src/ui_menu/status.c:278-279 | 行為相同 | 推入參數（`[ESP+8]`，PUSH EBX 之後是入口 +4）呼叫 fd2_open_status_screen_with_slide_in（0x17E0B）；推入 0 呼叫 fd2_wait_for_input_dialog_with_blink（0x16C57），回傳的掃描碼不讀。兩個都是 cdecl，呼叫者清除 |
| 00017b0e-00017b1e | src/ui_menu/status.c:281 | 行為相同 | 推入 0（沒有輸出緩衝區）與參數（`[ESP+0xC]`）呼叫 fd2_build_usable_spell_list（0x1C269，cdecl 兩個參數）；`TEST EAX,EAX`、`JZ 0x17CEE`：數目為 0 時跳過整個法術區塊 |
| 00017b24-00017b33 | src/ui_menu/status.c:282-283 | 行為相同 | 推入 1、6（`COMMON_SFX_PANEL_SLIDE_OUT`）、0x53EEC `data_fd2_audio_fdother_sfx_bank_buf_ptr` 的值呼叫 fd2_play_sfx_with_handle（0x25A96，cdecl 三個參數） |
| 00017b36-00017b38 | src/ui_menu/status.c:288 | 行為相同 | `XOR EBX,EBX` 把 `frame` 設為 0，`JMP 0x17BB5` 先到測試 |
| 00017b3a-00017b50 | src/ui_menu/status.c:289-290 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、0x53C5F `data_fd2_ui_slide_bg_snapshot_buf_ptr` 的值、0x53C5B `data_fd2_ui_slide_anim_accumulator_buf_ptr` 的值呼叫 memmove（0x373C4）：背景快照複製到工作緩衝區 |
| 00017b53-00017b66 | src/ui_menu/status.c:291-293 | 行為相同 | 推入 0x53C63 `data_fd2_ui_slide_composed_target_buf_ptr` 的值、0x53C5B 的值、5 呼叫 fd2_paint_status_panel_layer_left（0x182AD，cdecl 三個參數） |
| 00017b69-00017b7c | src/ui_menu/status.c:294-296 | 行為相同 | 推入 0x53C63 的值、0x53C5B 的值、7 呼叫 fd2_paint_status_panel_layer_right（0x18312，cdecl 三個參數） |
| 00017b7f-00017b99 | src/ui_menu/status.c:297-299 | 行為相同 | 推入 0x53C63 的值、0x53C5B 的值、`EBX << 4` 加 0x5E 呼叫 fd2_slide_panel_up_partial_step（0x1839B，cdecl 三個參數）；`frame` 為 0～6 時是 0x5E～0xBE |
| 00017b9c-00017bb1 | src/ui_menu/status.c:300-301 | 行為相同 | 推入 0xFA00、0x53C5B 的值、0xA0000（`SCREEN_BASE`）呼叫 memmove：工作緩衝區複製到畫面 |
| 00017bb4-00017bb8 | src/ui_menu/status.c:288 | 行為相同 | `INC EBX`、`CMP EBX,6`、`JLE 0x17B3A`：有號，`frame` 0～6 共 7 次，與 src/ 的 `frame <= (int)STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1` 相同 |
| 00017bba-00017bd0 | src/ui_menu/status.c:306-307 | 行為相同 | 推入 0xFA00、0x53C5F 的值、0x53C5B 的值呼叫 memmove |
| 00017bd3-00017be6 | src/ui_menu/status.c:308-310 | 行為相同 | 推入 0x53C63 的值、0x53C5B 的值、5 呼叫 fd2_paint_status_panel_layer_left |
| 00017be9-00017bfc | src/ui_menu/status.c:311-313 | 行為相同 | 推入 0x53C63 的值、0x53C5B 的值、7 呼叫 fd2_paint_status_panel_layer_right |
| 00017bff-00017c14 | src/ui_menu/status.c:314-315 | 行為相同 | 推入 0xFA00、0x53C5B 的值、0xA0000 呼叫 memmove：沒有下方面板的一格複製到畫面 |
| 00017c17-00017c35 | src/ui_menu/status.c:317-324 | 行為相同 | EAX = 0x53A81 `data_fd2_ui_anim_sprite_sheet_ptr` 的值加上它 +0x5A 處的 32 位元位移（位移表第 0x15 項）；推入 0x140（`SCREEN_PITCH`）、這個位址、0x53C63 的值加 0x7585（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x5E)`）呼叫 fd2_dialog_sprite_blit_normal（0x4E8AF，cdecl 三個參數） |
| 00017c38-00017c49 | src/ui_menu/status.c:325-326 | 行為相同 | 推入 0x53C63 的值、−1（`SPELL_LIST_NO_HIGHLIGHT`）、參數（`[ESP+0x10]`，前兩次推入之後是入口 +4）呼叫 fd2_draw_spell_selection_list（0x1CEED，cdecl 三個參數） |
| 00017c4c-00017c5b | src/ui_menu/status.c:328-329 | 行為相同 | 推入 1、5（`COMMON_SFX_PANEL_SLIDE_IN`）、0x53EEC 的值呼叫 fd2_play_sfx_with_handle |
| 00017c5e-00017c63 | src/ui_menu/status.c:330 | 行為相同 | `MOV EBX,6`（`STATUS_LOWER_PANEL_SLIDE_FRAME_COUNT - 1`）後 `JMP 0x17CE0` 先到測試 |
| 00017c65-00017c7b | src/ui_menu/status.c:331-332 | 行為相同 | 與 0x17B3A-0x17B50 相同：背景快照複製到工作緩衝區 |
| 00017c7e-00017c91 | src/ui_menu/status.c:333-335 | 行為相同 | 與 0x17B53-0x17B66 相同：左上面板畫在欄 5 |
| 00017c94-00017ca7 | src/ui_menu/status.c:336-338 | 行為相同 | 與 0x17B69-0x17B7C 相同：右上面板畫在列 7 |
| 00017caa-00017cc4 | src/ui_menu/status.c:339-341 | 行為相同 | 與 0x17B7F-0x17B99 相同：下方面板畫在列 `frame * 0x10 + 0x5E` |
| 00017cc7-00017cdc | src/ui_menu/status.c:342-343 | 行為相同 | 與 0x17B9C-0x17BB1 相同：工作緩衝區複製到畫面 |
| 00017cdf-00017ce2 | src/ui_menu/status.c:330 | 行為相同 | `DEC EBX`、`TEST EBX,EBX`、`JGE 0x17C65`：有號，`frame` 6 到 0 共 7 次 |
| 00017ce4-00017ceb | src/ui_menu/status.c:346 | 行為相同 | 推入 0 呼叫 fd2_wait_for_input_dialog_with_blink，回傳值不讀 |
| 00017cee-00017cf0 | src/ui_menu/status.c:350 | 行為相同 | `XOR EBX,EBX`、`JMP 0x17D0E` 先到測試；沒有法術時從 0x17B1E 跳到這裡 |
| 00017cf2-00017d0d | src/ui_menu/status.c:355-359 | 行為相同 | 推入 0x53C5F 的值、0x53C63 的值、0x53C5B 的值、EBX 呼叫 fd2_render_status_screen_slide_frame（0x18409，cdecl 四個參數），`INC EBX` |
| 00017d0e-00017d11 | src/ui_menu/status.c:350 | 行為相同 | `CMP EBX,0xB`、`JG 0x17D30`：有號，`frame` 0～0xB 共 12 次，與 src/ 的 `frame <= (int)STATUS_SLIDE_FRAME_COUNT - 1` 相同 |
| 00017d13-00017d2e | src/ui_menu/status.c:351-354 | 行為相同 | `TEST EBX,EBX`、`JZ`；`CMP EBX,7`、`JNZ 0x17CF2`：`frame` 是 0 或 7 時推入 1、6（`COMMON_SFX_PANEL_SLIDE_OUT`）、0x53EEC 的值呼叫 fd2_play_sfx_with_handle，再 `JMP 0x17CF2` 畫這一格 |
| 00017d30-00017d45 | src/ui_menu/status.c:362-363 | 行為相同 | 推入 0xFA00、0x53C5F 的值、0xA0000 呼叫 memmove：還原開啟狀態畫面前的畫面 |
| 00017d48-00017d61 | src/ui_menu/status.c:364-365 | 行為相同 | 依序以 0x53C5B、0x53C5F 的值呼叫 free（0x37416）；指標不清成 0 |
| 00017d64-00017d6a | src/ui_menu/status.c:366-367 | 行為相同 | 推入 0x53C63 的值，`JMP 0x15E94` 進入 fd2_cleanup_dialog_sprite_buffer 本體內的結尾（`CALL free`、`ADD ESP,4`、`POP EBX`、`RET`），是編譯器合併相同結尾的結果；重建版中那個函式在 src/dialog/dialog.c，本函式有自己的同樣四條指令，只差這一條 `JMP`（記在 `tests/timing/shared_epilogue.tsv`） |
