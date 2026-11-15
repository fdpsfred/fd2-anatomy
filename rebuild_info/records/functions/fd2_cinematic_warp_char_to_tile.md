# fd2_cinematic_warp_char_to_tile

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者推入 3 個參數後以 `ADD ESP,0xC` 清除，例如 fd2_chapter_30_init 的 0x33EA9）：要傳送的角色在 runtime_char 陣列中的索引，只原值傳給 fd2_animate_warp_teleport_char 的第 1 個參數。依據：00033fa2, 00033fa6, 00033ea4, 00033ea9
- 第 2 個堆疊參數（入口 ESP +8）：目標格的 x 座標，傳給 fd2_pan_cursor_to_tile_animated 的第 1 個參數（游標平移目標 world X），並同時當 fd2_animate_warp_teleport_char 的第 2 個參數（新 pos_x）與第 4 個參數（動畫所在格 x）。依據：00033f86, 00033f8a, 00033f96, 00033f9e, 00033fa6
- 第 3 個堆疊參數（入口 ESP +0xC）：目標格的 y 座標，傳給 fd2_pan_cursor_to_tile_animated 的第 2 個參數（游標平移目標 world Y），並同時當 fd2_animate_warp_teleport_char 的第 3 個參數（新 pos_y）與第 5 個參數（動畫所在格 y）。依據：00033f82, 00033f8a, 00033f92, 00033f9a, 00033fa6
- 沒有暫存器參數、沒有回傳值：本體沒有讀取 EAX、EDX、ECX，也沒有在 RET 前設定 EAX，EAX 是 fd2_animate_warp_teleport_char 留下的值。依據：00033f82-00033fae

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是兩次 cdecl 呼叫與 `ADD ESP` 清除。依據：00033f78, 00033f7d, 00033f8f, 00033fab

## 時序敏感
- 否：本體只有轉推參數的兩次呼叫，沒有迴圈、沒有直接存取硬體；動畫時間由 callee 內的等待決定。依據：00033f82-00033fae

## 計算類函式
- 否：不做任何運算，只把參數轉給游標平移與傳送動畫函式。依據：00033f82-00033fa6

## 痕跡候選
- 傳給 fd2_animate_warp_teleport_char 的新座標（第 2、3 個參數）與動畫所在格（第 4、5 個參數）永遠是同一組值，callee 依兩者比較選音效索引的分支在這條路徑上只走相等的一邊。依據：00033f92-00033fa6

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址傳給任何 callee，只以值轉推參數。依據：00033f82-00033fa2
