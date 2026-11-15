# fd2_render_status_screen_static_layout

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫，呼叫者以 ADD ESP 清除）：戰場 `runtime_char` 陣列索引，用來取肖像編號並原樣傳給 fd2_render_full_char_stat_panel。依據：00017f04, 00017f17, 00017fb2, 00017fb6
- 第 2 個堆疊參數（入口 ESP +8）：狀態面板的目的緩衝區基底位址（列距 0x140），外框、肖像、兩個精靈都畫在它上面，也原樣傳給 fd2_render_full_char_stat_panel。依據：00017f47, 00017f59, 00017f7b, 00017f9c, 00017fae
- 沒有回傳值的用途：POP EBX、RET，EAX 是 fd2_render_full_char_stat_panel 留下的值。依據：00017fbe, 00017fbf

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 `ADD ESP` 清除。依據：00017eef-00017ef9, 00017f50, 00017fbb

## 時序敏感
- 否：開啟狀態畫面或改變裝備後畫一次面板，不是逐畫格執行。依據：00017eef-00017fbf

## 計算類函式
- 否：只載入肖像並呼叫繪製函式，不計算遊戲數值。依據：00017efa-00017fb6

## 痕跡候選
- 無。依據：00017eef

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：00017eef-00017fbf
