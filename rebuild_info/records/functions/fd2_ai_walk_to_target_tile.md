# fd2_ai_walk_to_target_tile

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：目標格 x 座標，當第 6 個參數（目的地 x）傳給 fd2_pathfind_to_destination 並用來算候選格的 dx；第一次尋路找不到路徑而長距離（0x1C 步）尋路找得到時，改寫成長距離路徑上最後一個落在本回合移動範圍內的格的 x。依據：00014c28, 00014c6d, 00014d3b, 00014de5
- 第 2 個堆疊參數（入口 ESP +8）：目標格 y 座標，用法同第 1 個參數（第 7 個參數、dy、0x14D43 改寫）。依據：00014c24, 00014c69, 00014d43, 00014dfa
- 第 3 個堆疊參數（入口 ESP +0xC）：走動角色的 `runtime_char` 陣列索引，乘 0x50 取角色紀錄（移動力、座標、職業、角色編號），並傳給 fd2_check_char_is_flying、fd2_mark_char_occupant_tiles_for_team（要排除的角色）與 fd2_walk_path_animation_loop（走動單位）。依據：00014b89-00014bbb, 00014d89, 00014ec0
- 第 4 個堆疊參數（入口 ESP +0x10）：隊伍選擇旗標，原樣傳給 fd2_paint_threat_overlay_for_team（四次）與 fd2_mark_char_occupant_tiles_for_team 的第 2 個參數，本函式不判斷它的值。依據：00014c0a, 00014ca2, 00014d55, 00014d85, 00014e69
- 回傳值 EAX：最後一次尋路回傳的步數不為 0 時呼叫 fd2_walk_path_animation_loop 走完並回傳 1，步數為 0 時回傳 0；步數是 0xFF（找不到路徑）時也不為 0，同樣走 0xFF 步並回傳 1。依據：00014e9f-00014eb9, 00014ecc, 00014ee9, 00014eeb

## 手寫組語函式
- 否：入口是 `PUSH 0x70` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI／EBP 與 `SUB ESP,0x34` 框架，其餘是一般 cdecl 呼叫、框架變數與 abs 的比較，結尾 JMP 到與 fd2_init_runtime_char_for_battle 共用的 fd2_noop_stub_1011 尾段。依據：00014b78-00014b86, 00014c3a, 00014c3f, 00014eeb

## 時序敏感
- 否：每次角色移動執行一次，只做尋路、候選格挑選與 malloc／free，沒有直接的硬體存取；逐步的走動動畫在 fd2_walk_path_animation_loop 內。依據：00014be9-00014c06, 00014dc5-00014e56, 00014ec4, 00014ed5, 00014ee1

## 計算類函式
- 否：本身只依 callee 的結果做有號整數比較與 abs，挑選曼哈頓距離最小、同距離時 ||dx| − |dy|| 最小的候選格，路徑與移動範圍的計算都在 callee；而且會呼叫走動動畫並配置堆積，以整局差分驗證。依據：00014c3a, 00014cc7, 00014d99, 00014dc5-00014e56, 00014ec4

## 痕跡候選
- 最後一次尋路的回傳值只判斷是否為 0：回傳 0xFF（找不到路徑）時照樣以 0xFF 步呼叫 fd2_walk_path_animation_loop 並回傳 1。依據：00014e9f-00014eb9, 00014ec4, 00014ecc
- 兩個 malloc 的回傳值都不檢查是否為 0。依據：00014beb-00014bf5, 00014bfe-00014c06

## 只以位址傳出的堆疊實體
- 無：傳給 callee 的緩衝區都是 malloc 配置的堆積區塊（0x20 byte 路徑方向、0x800 byte 候選格），框架內的區域變數只以 [ESP+n] 直接讀寫，沒有堆疊位址的複製。依據：00014be9, 00014bf9, 00014c2c, 00014d95, 00014e8b, 00014ebc
