# fd2_find_char_by_id_or_template

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫）：要尋找的角色編號，以 32 bit 與戰場 `runtime_char` 陣列及名冊緩衝區每筆 +0x08 `char_id` 的零擴展 byte 比較；回傳值是 id 相符且 `fd2_check_char_is_dead` 回 0 的第一個戰場元素索引，沒有就回 -1，副作用是把相符元素（或後備名冊紀錄）的位址寫進 `data_fd2_dialog_current_speaker_char_ptr`。依據：00012c6d, 00012c95, 00012ca0, 00012cac, 00012cd5, 00012ce1

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是編譯器產生的指標遞增迴圈、cdecl 呼叫與 `ADD ESP` 清除。依據：00012c60, 00012c65, 00012ca5

## 時序敏感
- 否：在對話與敵方 AI 決策時呼叫，只做兩次最多數十筆的線性搜尋，沒有直接存取硬體，也不在每畫格的繪圖或解碼迴圈中。依據：00012c89-00012cdf

## 計算類函式
- 否：只比對角色編號並查詢死亡旗標，不計算遊戲數值。依據：00012c91-00012caa

## 痕跡候選
- 函式尾段 0x12CE6（POP EDI/ESI/EBX、RET）也被 `fd2_pan_cursor_to_tile_animated` 的 0x12D48 `JZ` 跳入共用。依據：00012ce6

## 只以位址傳出的堆疊實體
- 無。依據：00012c60
