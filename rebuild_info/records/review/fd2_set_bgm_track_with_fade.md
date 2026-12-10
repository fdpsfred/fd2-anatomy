# fd2_set_bgm_track_with_fade

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025977-00025981 | src/audio/audio.c:34-36 | 行為相同 | 入口 `PUSH 0x14`、`CALL __CHK` 是編譯器的堆疊探測；`PUSH EBX`（本體不用 EBX）。cdecl、兩個堆疊參數在入口 +4、+8，呼叫者清除 |
| 00025982-0002598d | src/audio/audio.c:37-38 | 行為相同 | `MOVZX EAX,byte [0x51A11]`（`data_fd2_audio_bgm_last_set_track_id`）零延伸後與第 1 個參數的 32 位元值比較，`JE 0x25A94` 直接返回。參數是 −1 時記下的是 0xFF，零延伸後不等於 0xFFFFFFFF；src/ 的 uint8 全域與 uint32 參數比較相同 |
| 00025993-00025997 | src/audio/audio.c:40 | 行為相同 | 參數的低 byte 寫入 0x51A11 |
| 0002599c-000259b9 | src/audio/audio.c:42-46 | 行為相同 | `CMP dword [ESP+8],-1`（`BGM_TRACK_STOP`）、`JNE 0x259BA`；相等時推入 0xFA0（4000 毫秒）、0（音量）、0x53ED0 `data_fd2_audio_bgm_sequence_handle` 的值呼叫 AIL_set_sequence_volume（0x3ADD4，三個堆疊參數），`POP EBX`、`RET` |
| 000259ba-000259c3 | src/audio/audio.c:48 | 行為相同 | `MOVZX EAX,byte [0x53EF0]`（`data_fd2_audio_bgm_driver_available_flag`）、`TEST EAX,EAX`、`JE 0x25A94`：是 0 時返回。src/ 的 `== 0` 同為零延伸後測試 |
| 000259c9-000259dd | src/audio/audio.c:50-53 | 行為相同 | `CMP dword [0x53EE0],0`（`data_fd2_audio_bgm_sequence_data_buf_ptr`）、`JE`：不是 0 時以 0x53ED0 的值呼叫 AIL_stop_sequence（0x3AC0B，一個參數） |
| 000259e0-000259e5 | src/audio/audio.c:57 | 行為相同 | `CMP dword [ESP+8],-1`、`JE 0x25A94`：第二次與 −1 比較，−1 已在 0x259A1 返回，這個分支走不到。src/ 保留這個判斷，重建版同樣有這兩條 |
| 000259eb-00025a02 | src/audio/audio.c:58-62 | 行為相同 | 推入參數、0x53EE0 的值、0x51A79 `data_fd2_string_resource_filename_fdmus_dat`，呼叫 fd2_load_dat_resource（0x111BA），結果寫入 0x53EE0 |
| 00025a07-00025a13 | src/audio/audio.c:63-65 | 行為相同 | 推入 0x53BFF `data_fd2_resource_last_loaded_resource_size` 的值、EAX（剛載入的緩衝區）呼叫 VMM_lock（0x36316，兩個參數） |
| 00025a16-00025a29 | src/audio/audio.c:66-68 | 行為相同 | 推入 0、0x53EE0 的值、0x53ED0 的值呼叫 AIL_init_sequence（0x3AAA5，三個參數） |
| 00025a2c-00025a37 | src/audio/audio.c:69-70 | 行為相同 | 以 0x53ED0 的值呼叫 AIL_start_sequence（0x3AB9E） |
| 00025a3a-00025a4f | src/audio/audio.c:72-73 | 行為相同 | `CMP byte [0x51E61],0`（`data_fd2_audio_bgm_enabled_flag`）、`JE 0x25A70`；`CMP dword [ESP+8],0x10`（`BGM_TRACK_PROMOTION`）、`JE 0x25A6C`；`CMP dword [ESP+8],0x11`（`BGM_TRACK_REVIVE`）、`JE 0x25A6C`。src/ 寫成 `if (flag)`（`CMP byte`）與兩個不等於的 `&&` |
| 00025a51-00025a6a | src/audio/audio.c:74-78 | 行為相同 | 其他樂曲：推入 0、0、0x53ED0 的值呼叫 AIL_set_sequence_volume（音量 0、立即）；再推入 0x7D0（2000 毫秒）、0x7F（`BGM_VOLUME_FULL`），`JMP 0x25A74` 到共用的呼叫 |
| 00025a6c-00025a6e | src/audio/audio.c:79-81 | 行為相同 | 轉職與復活的樂曲：`PUSH 0`（立即）後 `JMP 0x25A68` 推入 0x7F |
| 00025a70-00025a72 | src/audio/audio.c:83-85 | 行為相同 | 音樂關閉：推入 0、0（音量 0、立即） |
| 00025a74-00025a7f | src/audio/audio.c:76-78、80-81、84-85 | 行為相同 | 三條路徑共用：推入 0x53ED0 的值呼叫 AIL_set_sequence_volume，`ADD ESP,0xC` |
| 00025a82-00025a91 | src/audio/audio.c:88-89 | 行為相同 | 推入第 2 個參數（`[ESP+0xC]`）、0x53ED0 的值呼叫 AIL_set_sequence_loop_count（0x3AE56，兩個參數） |
| 00025a94-00025a95 | src/audio/audio.c:90-91 | 行為相同 | `POP EBX`、`RET` 不清除參數。重建版與原版 72 條指令逐條相同 |
