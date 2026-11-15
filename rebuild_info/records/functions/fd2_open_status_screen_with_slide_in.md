# fd2_open_status_screen_with_slide_in

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫，呼叫者以 ADD ESP 清除）：戰場 `runtime_char` 陣列索引，原樣傳給 fd2_render_status_screen_static_layout 與 fd2_render_inventory_item_grid。依據：00017e83, 00017e87, 00017e97, 00017e9b
- 沒有回傳值的用途：畫格倒數到 −1 時 JL 到共用尾段 fd2_wrapper_clear_keyboard_buffer（清除鍵盤緩衝區、POP EBX、RET）。依據：00017ec8, 00017ee8-00017eee

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 `ADD ESP` 清除，結尾跳到編譯器合併的共用尾段。依據：00017e0b-00017e15, 00017ec2, 00017ec8

## 時序敏感
- 是：12 個畫格逐格呼叫 fd2_render_status_screen_slide_frame 合成面板並複製到畫面，中間在畫格 0xB 與 5 播放音效，沒有等待呼叫，動畫的長度取決於每格合成與複製的執行時間。依據：00017ea3-00017ee6

## 計算類函式
- 否：只配置緩衝區、畫面板並播放滑入動畫，不計算遊戲數值。依據：00017e16-00017ee6

## 痕跡候選
- 每次呼叫都 malloc 三個 0xFA00 byte 緩衝區並覆寫 0x53C5B、0x53C5F、0x53C63，本函式不釋放舊緩衝區。依據：00017e16-00017e47

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：00017e0b-00017ee6
