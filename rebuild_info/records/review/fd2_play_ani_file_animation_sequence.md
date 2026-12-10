# fd2_play_ani_file_animation_sequence

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020421-0002042f | src/anim/anispell.c:44-54 | 行為相同 | 入口 `PUSH 0x38`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x14` 配置區域變數（8 byte 的畫格檔頭在框架底、調色盤緩衝區指標、音效庫指標、畫格數）。cdecl、三個堆疊參數在入口 +4～+0xC，呼叫者清除 |
| 00020432-0002043a | src/anim/anispell.c:56-57 | 行為相同 | `[ESP+0xC]`（音效庫指標）寫入 0；呼叫 fd2_clear_keyboard_buffer（0x4E031） |
| 0002043f-00020457 | src/anim/anispell.c:58-61 | 行為相同 | `CMP dword [ESP+0x28],1`（第 1 個參數與 `ANI_TITLE_MENU_REVEAL`）、`JNE`；相等時推入 0x4E（`FDOTHER_ANI_1_SFX_BANK`）、0、0x51A4D `data_fd2_string_resource_filename_fdother_dat` 呼叫 fd2_load_dat_resource（0x111BA），結果存 `[ESP+0xC]` |
| 0002045b-0002046a | src/anim/anispell.c:63 | 行為相同 | `PUSH 0x300`（0x100 × 3，`VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`）呼叫 malloc（0x36D16），結果放 EBX 並存 `[ESP+8]`；不檢查是否為 0 |
| 0002046e-0002047d | src/anim/anispell.c:64 | 行為相同 | `PUSH 0xFA00`（`SCREEN_SIZE`）呼叫 malloc，結果放 ESI 與 EBP；不檢查是否為 0 |
| 0002047f-0002048f | src/anim/anispell.c:65 | 行為相同 | 推入 EBX（調色盤緩衝區）、0xA0000（`SCREEN_BASE`）、0xFA00 呼叫 fd2_ani_decoder_set_target_buffer（0x36C7D，三個堆疊參數）：每次播放只呼叫這一次 |
| 00020492-000204a6 | src/anim/anispell.c:69 | 行為相同 | 推入 0x501C4（"rb"）、0x501C7（"ANI.DAT"）呼叫 fopen（0x36FCC），結果放 EBX 與 EDI；不檢查是否為 0 |
| 000204a8-000204bb | src/anim/anispell.c:70 | 行為相同 | 推入 0（`SEEK_SET`）、第 1 個參數 `SHL 2` 加 6（`DAT_OFFSET_TABLE_POS`）、EBX 呼叫 fseek（0x375F0） |
| 000204be-000204c9 | src/anim/anispell.c:71 | 行為相同 | 推入 EBX、8、1、ESI 呼叫 fread（0x37072）：位移表的兩項讀進畫格資料緩衝區 |
| 000204cc-000204d6 | src/anim/anispell.c:72 | 行為相同 | 推入 0、`[ESI]`（動畫起點，dword）、EBX 呼叫 fseek |
| 000204d9-000204e7 | src/anim/anispell.c:73 | 行為相同 | 推入 EBX、0xAD（`ANI_STREAM_HEADER_SIZE`）、1、ESI 呼叫 fread |
| 000204ea-000204f1 | src/anim/anispell.c:74 | 行為相同 | `MOV AX,word [ESI+0xA5]`（`ani_stream_header.frame_count`），以 dword 存 `[ESP+0x10]`，之後只讀低 word：畫格數是 16 位元變數 |
| 000204f5-00020506 | src/anim/anispell.c:76、89 | 行為相同 | `XOR ESI,ESI` 後 `JMP 0x204FF` 先到測試；0x204F9 呼叫 fd2_clear_keyboard_buffer、`INC ESI`；`MOVSX EAX,word [ESP+0x10]`、`CMP ESI,EAX`、`JGE 0x20571`：畫格數有號延伸、有號比較，0 或負數時本體 0 次。src/ 的 `frame < (int)frame_count`（int16）相同 |
| 00020508-00020517 | src/anim/anispell.c:79 | 行為相同 | 推入 EDI、8（`ANI_FRAME_HEADER_SIZE`）、1、`LEA EAX,[ESP+0xC]`（PUSH 之後即框架底的畫格檔頭）呼叫 fread |
| 0002051a-00020529 | src/anim/anispell.c:80 | 行為相同 | 推入 EDI、`MOVZX EAX,word [ESP+4]`（檔頭 +0：畫格資料的 byte 數，零延伸）、1、EBP 呼叫 fread |
| 0002052c-00020538 | src/anim/anispell.c:81 | 行為相同 | 推入 EBP、`MOVZX EAX,word [ESP+6]`（檔頭 +2：要解碼的區塊數）呼叫 fd2_ani_decoder_decode_frame_bytes（0x36C9E，兩個堆疊參數）。src/ 在兩個使用處直接讀檔頭，重建版同樣是兩條 `MOVZX word [ESP+n]`，沒有另存的區域變數 |
| 0002053b-00020552 | src/anim/anispell.c:82-84 | 行為相同 | `CMP dword [ESP+0x28],1`、`JNE`；`TEST ESI,ESI`、`JNE`：第 1 個參數是 1 而且是第 0 格時推入 1、ESI（= 0）、`[ESP+0x14]`（音效庫）呼叫 fd2_play_sfx_with_handle（0x25A96，cdecl 三個參數） |
| 00020555-0002055e | src/anim/anispell.c:85 | 行為相同 | 以第 2 個參數（`[ESP+0x2C]`）呼叫 delay（0x375B2，毫秒） |
| 00020561-0002056f | src/anim/anispell.c:86-88 | 行為相同 | `CMP dword [ESP+0x30],0`（第 3 個參數）、`JE 0x204F9`；不是 0 時呼叫 fd2_check_keyboard_buffer_nonempty（0x10620），`TEST EAX,EAX`、`JE 0x204F9`：有按鍵時落到結尾，不清鍵盤緩衝區、不讀鍵 |
| 00020571-00020583 | src/anim/anispell.c:92-93 | 行為相同 | 以 `[ESP+8]`（調色盤緩衝區）、EBP（畫格資料緩衝區）各呼叫一次 free（0x37416） |
| 00020586-000205a6 | src/anim/anispell.c:94-97 | 行為相同 | `CMP dword [ESP+0xC],0`、`JE`：音效庫不是 0 時推入 1、−1（`SFX_STOP`）、音效庫呼叫 fd2_play_sfx_with_handle，再以它呼叫 free |
| 000205a9-000205af | src/anim/anispell.c:98-99 | 行為相同 | 以 EDI 呼叫 fclose（0x37244）；`JMP 0x19518`：另一個函式本體內相同的結尾（`ADD ESP,4` 清掉 fclose 的參數、`ADD ESP,0x14` 釋放區域變數、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的結尾，七條指令相同、少一條 `JMP`；其餘與原版逐條相同 |
