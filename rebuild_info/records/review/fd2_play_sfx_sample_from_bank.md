# fd2_play_sfx_sample_from_bank

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025b45-00025b50 | src/audio/audio.c:220-226 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，`PUSH EBX` 保存 EBX（本體沒有用到 EBX），`SUB ESP,0x8` 配置兩個 dword 區域變數（入口 −8 的 sample_addr、入口 −0xC 的 sample_len）；src/ 沒有對應的敘述。三個參數都由堆疊傳入（cdecl，入口 +4、+8、+0xC），對應 `void (uint32 bank_ptr, uint32 sfx_id, uint32 loop_count)`；不讀任何傳入暫存器，沒有回傳值 |
| 00025b53-00025b5a | src/audio/audio.c:230 | 行為相同 | `if (!data_fd2_audio_sfx_driver_available_flag) return;`：`CMP byte ptr [0x53EF1],0x0` 以 byte 寬度讀 `uint8` 全域，`JZ 0x25BEF` 在為 0 時跳到收尾；只比較是否為 0，沒有號性問題 |
| 00025b60-00025b67 | src/audio/audio.c:231 | 行為相同 | `if (!data_fd2_audio_sfx_enabled_flag) return;`：`CMP byte ptr [0x51E62],0x0`、`JZ 0x25BEF`，同上 |
| 00025b6d-00025b74 | src/audio/audio.c:232 | 行為相同 | `if (data_fd2_battle_scripted_cinematic_mode_or_terrain_idx != 0) return;`：`CMP dword ptr [0x540FF],0x0` 以 dword 讀 `uint32` 全域，`JNZ 0x25BEF` 在不為 0 時跳到收尾；只比較是否為 0 |
| 00025b76-00025b81 | src/audio/audio.c:234 | 行為相同 | `AIL_stop_sample(data_fd2_audio_sfx_sample_handle_1)`：推入全域 0x53EE8 的 dword，呼叫 0x394B5（AIL_stop_sample，cdecl，`ailv3.h` 宣告 `modify [eax ebx ecx edx]`），`ADD ESP,0x4` 由呼叫者清除；三個條件都通過後不論索引都先停止樣本 1 |
| 00025b84-00025b89 | src/audio/audio.c:235 | 行為相同 | `if (sfx_id == (uint32)SFX_STOP) return;`：ESP 為入口 −0xC，`CMP dword ptr [ESP+0x14],-0x1` 比較入口 +8 的 sfx_id 與 0xFFFFFFFF，`JZ 0x25BEF` 相等時返回；相等比較，沒有號性問題 |
| 00025b8b-00025b9d | src/audio/audio.c:240-241 | 行為相同 | `entry = bank_ptr + sfx_id * 4; sample_addr = bank_ptr + *(uint32 *)(entry + 6);`：`MOV EAX,[ESP+0x14]`（sfx_id）、`SHL EAX,0x2`、`ADD EAX,[ESP+0x10]`（bank_ptr）得 entry；`MOV EDX,[ESP+0x10]`、`ADD EDX,[EAX+0x6]` 以 dword 讀位移表第 sfx_id 項並加上 bank_ptr，`MOV [ESP+0x4],EDX` 存進入口 −8 的 sample_addr。32 位元無號加法與左移，溢位時兩邊都環繞 |
| 00025ba1-00025ba9 | src/audio/audio.c:242-243 | 行為相同 | `sample_offset = *(uint32 *)(entry + 6); sample_len = *(uint32 *)(entry + 10) - sample_offset;`：`MOV EDX,[EAX+0x6]` 再讀一次第 sfx_id 項，`MOV EAX,[EAX+0xa]` 讀第 sfx_id+1 項，`SUB EAX,EDX` 得長度，`MOV [ESP],EAX` 存進入口 −0xC 的 sample_len。sample_offset 只在暫存器中。兩個值都在 AIL_init_sample 之前算好，和原版的讀取次序與次數相同 |
| 00025bac-00025bb7 | src/audio/audio.c:245 | 行為相同 | `AIL_init_sample(data_fd2_audio_sfx_sample_handle_1)`：推入 [0x53EE8]，呼叫 0x391D1（AIL_init_sample，cdecl），`ADD ESP,0x4` |
| 00025bba-00025bcc | src/audio/audio.c:246-247 | 行為相同 | `AIL_set_sample_address(data_fd2_audio_sfx_sample_handle_1, sample_addr, sample_len)`：由右往左推入 `[ESP]`（sample_len）、`[ESP+0x8]`（前一個 PUSH 後即入口 −8 的 sample_addr）、[0x53EE8]，呼叫 0x39344（AIL_set_sample_address，cdecl），`ADD ESP,0xc` 清除 3 個參數 |
| 00025bcf-00025bde | src/audio/audio.c:248-249 | 行為相同 | `AIL_set_sample_loop_count(data_fd2_audio_sfx_sample_handle_1, loop_count)`：ESP 為入口 −0xC，推入 `[ESP+0x18]`（入口 +0xC 的 loop_count，原樣傳出）與 [0x53EE8]，呼叫 0x3975E（AIL_set_sample_loop_count，cdecl），`ADD ESP,0x8` |
| 00025be1-00025bec | src/audio/audio.c:250 | 行為相同 | `AIL_start_sample(data_fd2_audio_sfx_sample_handle_1)`：推入 [0x53EE8]，呼叫 0x39448（AIL_start_sample，cdecl），`ADD ESP,0x4` |
| 00025bef-00025bf3 | src/audio/audio.c:251 | 行為相同 | 共同收尾：`ADD ESP,0x8` 釋放區域變數、`POP EBX`、`RET` 不清除參數（cdecl）；四個提早返回（0x25B5A、0x25B67、0x25B74、0x25B89）與正常路徑都到這裡。函式沒有迴圈，也不寫任何遊戲全域，副作用只有對樣本 1 的 AIL 呼叫 |
