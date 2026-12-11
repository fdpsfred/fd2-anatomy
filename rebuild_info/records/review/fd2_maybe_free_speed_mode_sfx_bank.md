# fd2_maybe_free_speed_mode_sfx_bank

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001a7f1-0001a7f6 | src/ui_menu/menucfg.c:442-443 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測；沒有 `SUB ESP`，沒有區域變數，src/ 沒有對應的敘述。函式不讀任何傳入暫存器，也不讀入口 ESP 以上的堆疊，對應 `void (void)`。唯一的呼叫者 fd2_run_full_turn_cycle 有兩個呼叫點（0x1A4F0、0x1A594），都不傳參數、不用回傳值 |
| 0001a7fb-0001a802 | src/ui_menu/menucfg.c:444 | 行為相同 | `if (data_fd2_ui_game_speed_flag != 0)`：`CMP byte ptr [0x53AF9],0x0` 以 byte 寬度讀全域 0x53AF9（`uint8 data_fd2_ui_game_speed_flag`），`JZ` 在等於 0 時跳到 0x1A812 的 `RET`；只比較是否為 0，沒有號性問題 |
| 0001a804-0001a80f | src/ui_menu/menucfg.c:445 | 行為相同 | `free(data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr)`：`PUSH dword ptr [0x53B0F]` 推入全域指標的整個 dword，0x1A80A 呼叫 free（0x37416），cdecl，`ADD ESP,0x4` 由呼叫者清除 1 個參數；回傳值沒有。free 之後不寫回 0x53B0F，指標保留已釋放的位址，src/ 同樣沒有清除。0x1A80A 起的 `CALL free; ADD ESP,4; RET` 另由 fd2_stop_and_free_status_effect_sfx 在 0x1D518 推入自己的指標後以 `JMP` 進入（編譯器的尾段合併）；那條路徑的行為由該函式自己的 `free()` 敘述負責，不經過本函式的旗標判斷，本函式的 src/ 不需要對應 |
| 0001a812-0001a812 | src/ui_menu/menucfg.c:446-447 | 行為相同 | `RET` 不清除參數（沒有參數）；旗標為 0 的路徑直接到這裡，沒有任何全域寫入。沒有迴圈 |
