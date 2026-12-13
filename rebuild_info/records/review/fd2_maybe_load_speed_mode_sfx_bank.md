# fd2_maybe_load_speed_mode_sfx_bank

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001a7bd-0001a7c2 | src/ui_menu/menucfg.c:436-437 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；函式沒有參數，也不保存 callee-saved 暫存器 |
| 0001a7c7-0001a7ce | src/ui_menu/menucfg.c:438 | 行為相同 | `CMP byte ptr [0x53AF9],0`、`JZ 0x1A7F0`：byte 旗標 `data_fd2_ui_game_speed_flag`（`uint8`）為 0 時直接跳到 `RET`，不載入也不動指標；與 0 比較的相等跳躍沒有號性問題 |
| 0001a7d0-0001a7d0 | src/ui_menu/menucfg.c:439-441 | 行為相同 | `MOV dword ptr [0x53B0F],0`：先把 `data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr` 清為 0；到 0x1A7EB 覆寫前沒有讀取，src/ 照原版保留這次寫入並以註解附位址 |
| 0001a7da-0001a7e8 | src/ui_menu/menucfg.c:442-443 | 行為相同 | 由右往左推入 `FDOTHER_SPEED_MODE_HIT_SFX_BANK`（0x40）、0（不先釋放舊緩衝區）、`data_fd2_string_resource_filename_fdother_dat`（0x51A4D，"FDOTHER.DAT"），`CALL fd2_load_dat_resource`（0x111BA）後 `ADD ESP,0xc` 清掉 3 個 cdecl 參數 |
| 0001a7eb-0001a7eb | src/ui_menu/menucfg.c:442 | 行為相同 | `MOV [0x53B0F],EAX`：回傳的緩衝區位址存入 `data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr`；`(uint8 *)` 轉型不產生指令 |
| 0001a7f0-0001a7f0 | src/ui_menu/menucfg.c:444-445 | 行為相同 | `RET`：不帶位元組數返回（cdecl），不設 EAX，函式為 void |
