# fd2_render_mini_char_status_panel_by_team

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以不帶位元組數的 RET 返回、不清除參數）：目的緩衝區（列距 0x140）的基底線性位址，加上依隊伍與章節選出的面板位移後成為 fd2_render_mini_char_status_panel 的第 1 個參數。依據：0002a2da, 0002a2de, 0002a2df, 0002a2e7
- 第 2 個堆疊參數（入口 ESP +8）：單位編號，乘 0x50 當 `data_fd2_battle_runtime_char_array_ptr` 陣列索引讀出 `team`，與 0x11 比較，並原樣成為 fd2_render_mini_char_status_panel 的第 3 個參數。依據：0002a293, 0002a2a7, 0002a2c5, 0002a2d1
- 沒有回傳值：EAX 在呼叫後不再設定，留下的是 fd2_render_mini_char_status_panel 返回時的值，該 callee 的紀錄記為沒有回傳值。依據：0002a2df, 0002a2e4, 0002a2e7

## 手寫組語函式
- 否：入口是 `PUSH 0x10` 加 `CALL __CHK` 的編譯器序言，乘 0x50 以 SHL／ADD／SHL 展開，呼叫後以 `ADD ESP,0xC` 清除參數，都是編譯器的產物。依據：0002a289, 0002a28e, 0002a297-0002a29e, 0002a2e4

## 時序敏感
- 否：本體沒有迴圈、沒有直接存取硬體，只選出位移後呼叫一次 fd2_render_mini_char_status_panel，自己的指令數固定且很少。依據：0002a289-0002a2e7

## 計算類函式
- 否：只依隊伍與章節選出面板在緩衝區中的位移，不計算遊戲數值。依據：0002a2a7-0002a2da

## 痕跡候選
- 無。依據：0002a289-0002a2e7

## 只以位址傳出的堆疊實體
- 無：沒有配置堆疊區域，也沒有把堆疊位址複製到其他暫存器的指令。依據：0002a289-0002a2e7
