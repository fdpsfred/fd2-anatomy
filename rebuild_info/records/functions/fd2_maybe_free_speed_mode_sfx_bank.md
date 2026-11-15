# fd2_maybe_free_speed_mode_sfx_bank

判斷者：agent

## 參數
- 無：沒有讀取暫存器參數，也沒有讀取入口 ESP 以上的堆疊；只讀全域 0x53AF9 與 0x53B0F。依據：0001a7f1, 0001a7fb, 0001a804

## 手寫組語函式
- 否：入口是 `PUSH 0x8` 加 `CALL __CHK` 的編譯器序言，其餘是一般的條件判斷與 cdecl 呼叫 free 後 `ADD ESP,0x4` 清除；0x1A80A 起的 `CALL free; ADD ESP,4; RET` 同時被 fd2_stop_and_free_status_effect_sfx 在 0x1D518 以 JMP 共用，這是 Watcom 的尾段合併。依據：0001a7f1, 0001a7f6, 0001a80a, 0001a80f, 0001a812

## 時序敏感
- 否：只依速度旗標決定是否 free 一個緩衝區指標，沒有迴圈、等待或硬體存取。依據：0001a7fb-0001a812

## 計算類函式
- 否：沒有任何數值運算，只有一次旗標判斷與一次釋放。依據：0001a7fb, 0001a80a

## 痕跡候選
- 無。依據：0001a7f1

## 只以位址傳出的堆疊實體
- 無。依據：0001a7f1
