# fd2_load_status_effect_sfx

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d4cb-0001d4d0 | src/audio/audio.c:117 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；函式沒有參數，也不保存任何暫存器 |
| 0001d4d5-0001d4d5 | src/audio/audio.c:119 | 行為相同 | `MOV dword ptr [0x53B13],0` 把 `data_fd2_audio_status_effect_sfx_handle_ptr` 清成空指標；0x1D4F0 之前沒有讀取，fd2_load_dat_resource 也不存取它，src/ 照原版保留這次寫入 |
| 0001d4df-0001d4ed | src/audio/audio.c:120-123 | 行為相同 | 由右往左推入 `FDOTHER_SPELL_SFX_BANK`（0x50）、舊緩衝區 0（不釋放）與 `data_fd2_string_resource_filename_fdother_dat`（0x51A4D）的位址，`CALL fd2_load_dat_resource`（0x111BA）後 `ADD ESP,0xC` 清掉 3 個 cdecl 參數 |
| 0001d4f0-0001d4f5 | src/audio/audio.c:120,124 | 行為相同 | `MOV [0x53B13],EAX` 存入載入函式回傳的緩衝區指標，`RET` 不帶位元組數返回（cdecl）；EAX 留著同一個指標，但 5 個呼叫者（6 個呼叫點：0x1D446、0x1540A、0x20C87、0x2462D、0x2474A、0x2857A）都不讀它，src/ 宣告為 void |
