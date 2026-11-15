# fd2_animate_shop_transaction_feedback

判斷者：agent

## 參數
- 沒有傳入參數：不讀任何呼叫者設定的暫存器或入口 ESP +k 的堆疊位置，只以 `data_fd2_chapter_intro_menu_cursor_state` 的值 1、3、4、5 選擇分支；EBX 以 PUSH／POP 保存還原，結束前呼叫 fd2_clear_keyboard_buffer 後直接 RET，EAX 沒有作為回傳值的用途（src/ 宣告為 void）。依據：0002f4d0, 0002f4d1, 0002f50c, 0002f552, 0002f602, 0002f63b, 0002f640, 0002f641

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除、以 EBX 計數的迴圈。依據：0002f4c6, 0002f4cb, 0002f4f7

## 時序敏感
- 否：每個畫格或加亮步驟只做一次呼叫，步調由 fd2_wait_n_bios_ticks 的 tick 數與 fd2_delay_ms 的毫秒數決定，本體自己的指令數極少，不影響動畫長度。依據：0002f4fc, 0002f5b9, 0002f5cb, 0002f5ec

## 計算類函式
- 否：不計算遊戲數值，只依選項值播放固定的精靈畫格、肖像切換與整個色盤的加亮減亮。依據：0002f4d1-0002f641

## 痕跡候選
- 無。依據：0002f4c6

## 只以位址傳出的堆疊實體
- 無。依據：0002f4c6
