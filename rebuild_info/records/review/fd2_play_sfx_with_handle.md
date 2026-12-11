# fd2_play_sfx_with_handle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025a96-00025aa1 | src/audio/audio.c:168-174 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX` 與 `SUB ESP,0x8` 保留兩個 dword 的框架給 sample_address（[ESP+4]）與 sample_length（[ESP]）。cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值；entry 與 sample_offset 只在暫存器 |
| 00025aa4-00025aab | src/audio/audio.c:176 | 行為相同 | `CMP byte ptr [0x53EF1],0x0`／`JZ 0x25B40`：`data_fd2_audio_sfx_driver_available_flag`（uint8）為 0 時跳到收尾返回；src/ 寫 `if (!flag)`，WPP386 對這種寫法產生同一條 `CMP byte [mem],0`（`original_compiler.md` 對照表） |
| 00025ab1-00025ab8 | src/audio/audio.c:177 | 行為相同 | `CMP byte ptr [0x51E62],0x0`／`JZ 0x25B40`：`data_fd2_audio_sfx_enabled_flag`（uint8）為 0 時返回，寫法同上一段 |
| 00025abe-00025ac5 | src/audio/audio.c:178 | 行為相同 | `CMP dword ptr [0x540FF],0x0`／`JNZ 0x25B40`：`data_fd2_battle_scripted_cinematic_mode_or_terrain_idx`（uint32）不為 0 時返回；相等比較，沒有號性問題 |
| 00025ac7-00025ad2 | src/audio/audio.c:180 | 行為相同 | 推入 `data_fd2_audio_sfx_sample_handle_0`（0x53EE4）後呼叫 `AIL_stop_sample`（0x394B5），`ADD ESP,0x4` 由呼叫者清除；三個條件都通過後無條件執行 |
| 00025ad5-00025ada | src/audio/audio.c:181 | 行為相同 | `CMP dword ptr [ESP+0x14],-0x1`（入口 +8 的 sfx_id）相等時跳到 0x25B40 返回；src/ 的 `sfx_id == SFX_STOP`（−1）是 32 位元相等比較 |
| 00025adc-00025ae3 | src/audio/audio.c:183 | 行為相同 | EAX = sfx_id << 2 + sfx_table_base（入口 +4）：`(uint32)sfx_id * 4` 與 `SHL 2` 取低 32 位元相同，加法是 32 位元；結果 entry 留在 EAX |
| 00025ae7-00025aee | src/audio/audio.c:184 | 行為相同 | EDX = sfx_table_base + [EAX+6]（位移表第 sfx_id 項，dword 讀取），存到 [ESP+4]＝sample_address；32 位元加法 |
| 00025af2-00025afa | src/audio/audio.c:185-186 | 行為相同 | EDX = [EAX+6]（sample_offset，同一項再讀一次）、EAX = [EAX+0xA]（第 sfx_id+1 項），`SUB EAX,EDX` 得 sample_length 存到 [ESP]；32 位元無號減法，與 src/ 的 `uint32` 運算相同。兩次讀之間沒有寫入同一位址，值相同 |
| 00025afd-00025b08 | src/audio/audio.c:188 | 行為相同 | 推入 sample handle 0 後呼叫 `AIL_init_sample`（0x391D1），`ADD ESP,0x4`；位址與長度已在呼叫前算好，與 src/ 的敘述順序相同 |
| 00025b0b-00025b1d | src/audio/audio.c:189-190 | 行為相同 | 依序推入 sample_length（[ESP]）、sample_address（推入後的 [ESP+8]＝[ESP+4]）、sample handle 0，呼叫 `AIL_set_sample_address`（0x39344），`ADD ESP,0xc`；參數順序 (handle, address, length) 與 src/ 相同 |
| 00025b20-00025b2f | src/audio/audio.c:191-192 | 行為相同 | 推入 loop_count（入口 +0xC）與 sample handle 0，呼叫 `AIL_set_sample_loop_count`（0x3975E），`ADD ESP,0x8` |
| 00025b32-00025b3d | src/audio/audio.c:193 | 行為相同 | 推入 sample handle 0 後呼叫 `AIL_start_sample`（0x39448），`ADD ESP,0x4` |
| 00025b40-00025b44 | src/audio/audio.c:194 | 行為相同 | 收尾：`ADD ESP,0x8` 釋放框架、`POP EBX`、`RET`（cdecl，不清除參數）；所有提早返回都跳到這裡 |
