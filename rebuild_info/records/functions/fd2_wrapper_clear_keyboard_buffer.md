# fd2_wrapper_clear_keyboard_buffer

判斷者：agent

## 參數
- 沒有參數：以條件跳躍（fd2_open_status_screen_with_slide_in 的 0x17EC8 `JL`）或 JMP（fd2_init_battle_state_for_chapter 的 0x20678）進入，進入時 ESP 為進入者入口 −4（進入者只保存了 EBX）；呼叫 fd2_clear_keyboard_buffer 後 POP EBX 還原進入者保存的暫存器並 RET，沒有回傳值的用途。依據：00017ec8, 00017ee8, 00017eed, 00017eee

## 手寫組語函式
- 否：是兩個進入者共用的函式結尾（最後一個呼叫加 POP EBX、RET），由編譯器的尾段合併產生。依據：00017ee8-00017eee

## 時序敏感
- 否：只呼叫一次清除鍵盤緩衝區並返回，沒有迴圈。依據：00017ee8-00017eee

## 計算類函式
- 否：不做任何計算。依據：00017ee8-00017eee

## 痕跡候選
- 無。依據：00017ee8

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：00017ee8-00017eee
