# fd2_stop_and_free_status_effect_sfx

判斷者：agent

## 參數
- 無：不讀任何暫存器參數或入口 ESP 以上的堆疊位置，只讀全域 data_fd2_audio_status_effect_sfx_handle_ptr（0x53B13）。依據：0001d4f6-0001d518

## 手寫組語函式
- 否：入口是 `PUSH 0x10` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除，以及編譯器的尾呼叫 JMP。依據：0001d4f6, 0001d4fb, 0001d50f, 0001d518

## 時序敏感
- 否：沒有迴圈、沒有直接存取硬體，只呼叫一次 fd2_play_sfx_with_handle 停止樣本 0，再釋放音效庫。依據：0001d500-0001d518

## 計算類函式
- 否：不做任何運算，只把全域指標與兩個常數傳給 callee，再把同一指標交給 free。依據：0001d500-0001d518

## 痕跡候選
- 傳給 fd2_play_sfx_with_handle 的第 3 個參數 1 不會被讀：第 2 個參數是 −1，callee 在 0x25AD5 比較相等後直接返回，走不到讀第 3 個參數的 0x25B20。依據：0001d500, 0001d502, 0001d50a
- 釋放後沒有把 data_fd2_audio_status_effect_sfx_handle_ptr 清為 0：0x1D512 推入該指標後 JMP 0x1A80A，進入 fd2_maybe_free_speed_mode_sfx_bank 的 `CALL free; ADD ESP,4; RET` 尾段，之後沒有寫入該全域。依據：0001d512, 0001d518

## 只以位址傳出的堆疊實體
- 無。依據：0001d4f6
