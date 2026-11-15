# fd2_backup_dialog_area_to_buffer

判斷者：agent

## 參數
- 無參數：沒有讀取任何傳入暫存器或入口 ESP 以上的堆疊槽，輸入只有 `data_fd2_battle_cursor_screen_x`、`data_fd2_battle_cursor_screen_y`、`data_fd2_large_game_state_buffer_ptr` 與 `data_fd2_dialog_area_backup_buffer` 四個全域。依據：000175b3, 000175b4, 000175de, 000175e7, 000175f3

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除。依據：000175a9, 000175ae, 000175c9, 00017631

## 時序敏感
- 否：只在開啟設定對話框時由 fd2_open_settings_dialog_with_slide 呼叫一次，以 0x48 次 memmove 複製 0x48×0x48 byte，不是每個畫格都執行的迴圈，也不直接存取硬體。依據：000175cc, 0001762c, 0001763b

## 計算類函式
- 否：只計算複製區位址並搬移像素，不計算遊戲數值。依據：000175de-0001763e

## 痕跡候選
- 無。依據：000175a9

## 只以位址傳出的堆疊實體
- 無：沒有配置框架區域，也沒有把堆疊位址傳給任何函式。依據：000175b3, 000175b4, 00017640, 00017641
