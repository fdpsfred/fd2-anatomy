# main

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025bf4-00025c00 | src/life/main.c:55-61 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，0x25BFE-0x25C00 保存 EBX、ESI、EDI；沒有框架區域，四個區域變數都放在暫存器（`menu_result` 在 EDI、`play_result` 與迴圈計數在 ESI、暖身次數在 EDI）。__CMain 推入的 argc、argv（0x45D80、0x45D86）本體完全不讀；原版連結了 `__Init_Argv`（0x46114），所以 main 有參數，src/ 宣告為 `void main(int argc, char **argv)`，個數與型別是推論。原版不設定回傳值，返回時 EAX 是最後一次 int386 留下的值，__CMain 在 0x45D94 推入當結束碼；重建版在同一個 int386 之後只有 `ADD ESP`／`POP`／`RET`，EAX 相同，結束碼一致。重建版整個本體的指令除了結尾以外與原版逐條相同（`fndiff.py` 原版 174 條、差異 5 條，全在最後一段） |
| 00025c01-00025c01 | src/life/main.c:62 | 行為相同 | `CALL 0x379EE`：`AIL_startup()`，沒有參數 |
| 00025c06-00025c26 | src/life/main.c:64-70 | 行為相同 | `AIL_install_MDI_INI`（0x3A722）的回傳值寫進 0x53ED8 `data_fd2_audio_bgm_driver_handle`；`TEST EAX,EAX`／`JE` 是指標非 NULL 的判斷。成立時 0x25C16 以 byte 寫 1 到 0x53EF0 `data_fd2_audio_bgm_driver_available_flag`，再以 EAX 推入呼叫 `AIL_allocate_sequence_handle`（0x3A953，呼叫者以 `ADD ESP,4` 清除），回傳值寫進 0x53ED0 `data_fd2_audio_bgm_sequence_handle` |
| 00025c2b-00025c5e | src/life/main.c:72-81 | 行為相同 | `AIL_install_DIG_INI`（0x38D3B）的回傳值寫進 0x53EDC `data_fd2_audio_sfx_dig_driver_handle`；非 NULL 時 0x25C3B 以 byte 寫 1 到 0x53EF1 `data_fd2_audio_sfx_driver_available_flag`，呼叫兩次 `AIL_allocate_sample_handle`（0x38F80），第一次推入 EAX、第二次重讀 0x53EDC 推入，值相同；結果依序寫進 0x53EE4 `data_fd2_audio_sfx_sample_handle_0` 與 0x53EE8 `data_fd2_audio_sfx_sample_handle_1` |
| 00025c63-00025c78 | src/life/main.c:83-88 | 行為相同 | `fd2_load_dat_resource`（0x111BA，參數由右到左推入、呼叫者 `ADD ESP,0xC`）：資源編號 0x1F 是 `FDOTHER_COMMON_SFX_BANK`，第 2 個參數是 0x53EEC 現在的值，第 1 個參數 0x51A4D 是 `data_fd2_string_resource_filename_fdother_dat`；回傳值寫回 0x53EEC `data_fd2_audio_fdother_sfx_bank_buf_ptr` |
| 00025c7d-00025c92 | src/life/main.c:89-92 | 行為相同 | 同上一段的呼叫形式：資源編號 1 是 `FDOTHER_CURSOR_SPRITES`，讀寫 0x53A4D `data_fd2_cursor_highlight_sprite_sheet_ptr`，檔名 0x51A4D |
| 00025c97-00025cac | src/life/main.c:93-96 | 行為相同 | 資源編號 2 是 `FDOTHER_MENU_DIALOG_BOX_SPRITES`，讀寫 0x53A89 `data_fd2_menu_dialog_box_sprite_sheet_ptr`，檔名 0x51A4D |
| 00025cb1-00025cc6 | src/life/main.c:97-100 | 行為相同 | 資源編號 3 是 `FDOTHER_PALETTE_REMAP_TABLES`，讀寫 0x53A6D `data_fd2_graphics_palette_remap_tables_base`，檔名 0x51A4D |
| 00025ccb-00025ce0 | src/life/main.c:101-104 | 行為相同 | 資源編號 4 是 `FDOTHER_CHINESE_FONT`，讀寫 0x53A75 `data_fd2_chinese_font_sheet`，檔名 0x51A4D |
| 00025ce5-00025cfa | src/life/main.c:105-108 | 行為相同 | 資源編號 5 是 `FDOTHER_UI_ANIM_SPRITES`，讀寫 0x53A81 `data_fd2_ui_anim_sprite_sheet_ptr`，檔名 0x51A4D |
| 00025cff-00025d14 | src/life/main.c:109-112 | 行為相同 | 資源編號 0 是 `FDTXT_ALL_GAME_TEXT`，讀寫 0x53A7D `data_fd2_all_game_text_ptr`，檔名是 0x51A43 `data_fd2_string_resource_filename_fdtxt_dat` |
| 00025d19-00025d2e | src/life/main.c:113-116 | 行為相同 | 資源編號 6 是 `FDOTHER_EFFECT_SPRITES`，讀寫 0x53AD1 `data_fd2_resource_effect_sheet_ptr`，檔名 0x51A4D |
| 00025d33-00025d61 | src/life/main.c:118-120 | 行為相同 | 三次 `malloc`（0x36D16，一個堆疊參數、呼叫者 `ADD ESP,4`）：0x20 是 `CHAPTER_EVENT_STATE_SIZE`，結果寫進 0x53AD5 `data_fd2_chapter_event_state_ptr`；0x25680 是 `WORK_AREA_SIZE`，寫進 0x53A49 `data_fd2_graphics_work_area_ptr`；0xA00 是 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`（0x20 × 0x50），寫進 0x53BF7 `data_fd2_shared_menu_party_roster_buffer_ptr`。三個結果都不檢查 NULL，與原版相同 |
| 00025d66-00025d80 | src/life/main.c:122-123 | 行為相同 | 0x25D66 以 word 寫 0x13（`VIDEO_MODE_VGA_320X200`）到 0x53A8D，即 `data_fd2_input_int16_regs.w.ax`；`int386`（0x36D98）的三個參數由右到左推入：輸出與輸入暫存器區塊都是 0x53A8D `&data_fd2_input_int16_regs`，中斷號 0x10 是 `INT_BIOS_VIDEO`；呼叫者 `ADD ESP,0xC`，回傳值不用 |
| 00025d83-00025d8b | src/life/main.c:125-126 | 行為相同 | `MOV EAX,0x46c`、`MOVSX EAX,word ptr [EAX]`：`BIOS_TICK_WORD` 讀 BIOS 計時器 tick 的低 16 位元一次，轉成 `int16` 後有號擴展，寫進 0x53C0F `data_fd2_graphics_ambient_anim_tick_latch`。FD2_REPLAY 建置的 `BIOS_TICK_WORD` 是虛擬時鐘，這次讀取在 `fd2_replay_init` 把它歸 0 之前，不影響之後的 tick 序列 |
| 00025d90-00025daf | src/life/main.c:127-134 | 行為相同 | `rand()`（0x3C92D）的結果以 `SAR EDX,0x1F`／`IDIV` 對 0x100 做有號取餘數，與 `int` 的 `rand() % 0x100` 相同，存進 EDI 只算一次；迴圈計數 ESI 從 0 起，`CMP ESI,EDI`／`JL` 是有號比較，先跳到測試，次數為 0 時不呼叫；每圈呼叫 `fd2_advance_rng_state`（0x4E893）一次，亂數抽取次數就是餘數。FD2_REPLAY 建置的次數是 0 |
| 00025db1-00025dba | src/life/main.c:139-140 | 行為相同 | 外層迴圈開頭：`fd2_set_bgm_track_with_fade`（0x25977）推入 0（`BGM_LOOP_FOREVER`）與 0x12（`BGM_TRACK_TITLE`），呼叫者 `ADD ESP,8` |
| 00025dbd-00025dc8 | src/life/main.c:141-142 | 行為相同 | `fd2_main_menu_dispatcher`（0x25EBB）的回傳值存進 EDI（`menu_result`）；`TEST EAX,EAX`／`JNE` 不是 `MAIN_MENU_PLAY`（0）時跳到 0x25E88 |
| 00025dce-00025dd3 | src/life/main.c:143-144 | 行為相同 | 內層迴圈開頭：`fd2_game_main_loop`（0x117E7）的回傳值存進 ESI（`play_result`） |
| 00025dd5-00025e00 | src/life/main.c:145-150 | 行為相同 | 0x53ECC `data_fd2_battle_end_code` 以 dword 與 1（`BATTLE_END_DEFEAT`）比相等；成立時以 byte 寫 0 到 0x51AAC `data_fd2_ui_play_active_flag`、呼叫 `fd2_play_game_over_sequence`（0x22E5C）、寫回 1、把結束碼寫 0（`BATTLE_END_CONTINUE`），ESI 設 1（`PLAY_LOOP_TO_TITLE`）後跳到內層迴圈的測試 |
| 00025e02-00025e1b | src/life/main.c:151-153 | 行為相同 | 不是敗北時再與 2（`BATTLE_END_VICTORY`）比相等，不成立直接到內層迴圈的測試；成立時以 byte 寫 0 到 `data_fd2_ui_play_active_flag`，`fd2_set_bgm_track_with_fade` 推入 1 與 −1（`BGM_TRACK_STOP`） |
| 00025e1e-00025e23 | src/life/main.c:154-155 | 行為相同 | 以 0x53C03 `data_fd2_chapter_current_chapter_id` 為索引，間接呼叫 0x51DE9 `data_fd2_chapter_end_handler_table` 的那一項；章號沒有範圍檢查，與原版相同 |
| 00025e2a-00025e33 | src/life/main.c:156-158 | 行為相同 | `fd2_chapter_transition_menu`（0x2CAD7）的回傳值存進 ESI（`play_result`），`TEST`／`JNE` 非 0 時跳到 0x25E59 |
| 00025e35-00025e57 | src/life/main.c:159-163 | 行為相同 | 回傳 0 時重讀章號，間接呼叫 0x51D71 `data_fd2_chapter_init_handler_table` 的那一項；接著推入 ESI（此時是 0，即 `BGM_LOOP_FOREVER`）與 `MOVZX` 讀出的 0x51E63 `data_fd2_audio_per_chapter_player_turn_bgm_track[章號]`，呼叫 `fd2_set_bgm_track_with_fade` |
| 00025e59-00025e59 | src/life/main.c:164-166 | 行為相同 | 回傳非 0 時 EDI（`menu_result`）設 1（`MAIN_MENU_QUIT`） |
| 00025e5e-00025e6f | src/life/main.c:167-169 | 行為相同 | 兩條路都以 byte 寫 1 到 `data_fd2_ui_play_active_flag`、把 `data_fd2_battle_end_code` 寫 0，呼叫 `fd2_clear_keyboard_buffer`（0x4E031）；`play_result` 仍是章節轉換選單的回傳值 |
| 00025e74-00025e76 | src/life/main.c:171 | 行為相同 | `TEST ESI,ESI`／`JE 0x25DCE`：`play_result` 是 `PLAY_LOOP_CONTINUE`（0）時回到內層迴圈開頭 |
| 00025e7c-00025e86 | src/life/main.c:172-174 | 行為相同 | `CMP ESI,-1`：`play_result` 是 `PLAY_LOOP_QUIT` 時 EDI 設 1（`MAIN_MENU_QUIT`），兩條路都到 0x25E8F |
| 00025e88-00025e8d | src/life/main.c:175-177 | 行為相同 | `menu_result` 不是 0 時與 −1（`MAIN_MENU_BACK`）比相等；相等時 `XOR EDI,EAX`（兩者都是 −1）把 EDI 設 0（`MAIN_MENU_PLAY`） |
| 00025e8f-00025e91 | src/life/main.c:178 | 行為相同 | `TEST EDI,EDI`／`JE 0x25DB1`：`menu_result` 是 `MAIN_MENU_PLAY` 時回到外層迴圈開頭；其他值往下結束 |
| 00025e97-00025eb6 | src/life/main.c:180-183 | 行為相同 | `AIL_shutdown`（0x37B88）；以 word 寫 3（`VIDEO_MODE_TEXT_80X25`）到 `data_fd2_input_int16_regs.w.ax`，`int386` 推入 0x53A8D 兩次與 0x10（`INT_BIOS_VIDEO`）。原版 0x25EB6 `JMP 0x16F04` 進另一個函式的共用尾段（`ADD ESP,0xC`、POP EDI／ESI／EBX、RET），重建版自己的結尾是同樣的五條指令，EAX 都保持 int386 的回傳值 |
