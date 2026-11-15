# fd2_inventory_selection_modal_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 ADD ESP 清除）：戰場 `runtime_char` 陣列索引，傳給 fd2_open_status_screen_with_slide_in 與 fd2_inventory_grid_input_step 的第 1 個參數。依據：0001b93f, 0001b947, 0001b948, 0001b95b, 0001b95c
- 第 2 個堆疊參數（入口 ESP +8）：原樣傳給 fd2_inventory_grid_input_step 第 2 個參數的旗標，非 0 時游標所在道具的 `use_effect` 為 0 就不接受確認。依據：0001b943, 0001b95a, 0001b95c
- 回傳值 EAX：1 表示在背包格中確認了選取（所選序號留在 0x53C57），0 表示按 Esc 取消。依據：0001b964, 0001b9d1-0001b9d7

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，其餘是保存暫存器、cdecl 呼叫與 `ADD ESP` 清除、SETNZ 加 MOVZX 的布林轉換。依據：0001b932, 0001b937, 0001b93c-0001b93e, 0001b9d4, 0001b9d7, 0001b9da-0001b9dd

## 時序敏感
- 是：關閉畫面時 12 個畫格逐格呼叫 fd2_render_status_screen_slide_frame（每格兩次 0xFA00 byte 的 memmove 加面板繪製），迴圈中沒有等待，動畫長度取決於每格的執行時間。依據：0001b96a-0001b98d, 0001b981

## 計算類函式
- 否：只開啟畫面、轉送輸入步驟、播放滑出動畫並釋放緩衝區，不計算遊戲數值。依據：0001b948-0001b9d7

## 痕跡候選
- 無。依據：0001b932

## 只以位址傳出的堆疊實體
- 無：沒有區域框架，也沒有把堆疊位址複製到其他暫存器的指令。依據：0001b93c-0001b943
