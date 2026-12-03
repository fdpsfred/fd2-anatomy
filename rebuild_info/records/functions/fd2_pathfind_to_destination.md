# fd2_pathfind_to_destination

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl，呼叫者以 `ADD ESP,0x28` 清除 10 個參數）：移動消耗列位址，載入 ESI 供鄰格步驟讀取，並存進 `data_fd2_battle_pathfind_move_cost_table_ptr`。依據：0004e1a7, 0004e1aa, 0004e1ad
- 第 2 個堆疊參數（入口 ESP +8）：起點 x 座標（格），低 byte 存進 `data_fd2_battle_pathfind_floodfill_seed_x`，並以 DL 傳給兩個 callee。依據：0004e1b3, 0004e1b6, 0004e240
- 第 3 個堆疊參數（入口 ESP +0xC）：起點 y 座標（格），低 byte 存進 `data_fd2_battle_pathfind_floodfill_seed_y`，並以 DH 傳給兩個 callee。依據：0004e1bb, 0004e1be, 0004e246
- 第 4 個堆疊參數（入口 ESP +0x10）：可用移動步數，低 byte 存進 `data_fd2_battle_pathfind_floodfill_max_steps`，寫進起點格標記並以 CL 傳給 fd2_pathfind_recursive_with_direction。依據：0004e1c3, 0004e1c6, 0004e24c, 0004e258
- 第 5 個堆疊參數（入口 ESP +0x14）：路徑輸出緩衝區位址，存進 `data_fd2_battle_pathfind_path_output_buffer_ptr`，由兩個目的地輔助函式寫入，本函式不經它存取。依據：0004e1cb, 0004e1ce
- 第 6 個堆疊參數（入口 ESP +0x18）：目的地 x 座標（格），低 byte 存進 `data_fd2_battle_pathfind_dst_x`。依據：0004e1d3, 0004e1d6
- 第 7 個堆疊參數（入口 ESP +0x1C）：目的地 y 座標（格），低 byte 存進 `data_fd2_battle_pathfind_dst_y`。依據：0004e1db, 0004e1de
- 第 8 個堆疊參數（入口 ESP +0x20）：鄰格步驟模式值（呼叫者推入 0、1、2），低 byte 存進 `data_fd2_battle_pathfind_mode_flags`。依據：0004e1e3, 0004e1e6
- 第 9 個堆疊參數（入口 ESP +0x24）：戰場 tile map 起點位址（header +0 寬度、+2 高度，之後每格 4 byte），存進 `data_fd2_battle_pathfind_battle_tile_map_ptr` 並讀出寬度、高度。依據：0004e1eb, 0004e1ee, 0004e1f3, 0004e1fb
- 第 10 個堆疊參數（入口 ESP +0x28）：圖塊屬性表位址，存進 `data_fd2_battle_pathfind_tile_attribute_table_ptr`。依據：0004e204, 0004e207
- 回傳：EAX 為零擴展的 `data_fd2_battle_pathfind_best_path_length`，0xFF 表示找不到路徑；其餘暫存器由 POPAD 與 POP EBP 還原。依據：0004e272, 0004e273, 0004e275, 0004e27a

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測開頭，以 PUSHAD／POPAD 保存全部暫存器，把 EBP 改當列距暫存器，並以 DL、DH、CL、EBX、EDI、EBP、ESI 暫存器傳值、不推任何堆疊參數呼叫兩個手寫 callee，都不是 Watcom 從 C 產生的寫法；格索引以 8×8 bit 的 `MUL AH` 計算。依據：0004e1a9, 0004e21a, 0004e227, 0004e268, 0004e26d, 0004e272

## 時序敏感
- 否：只把參數存進路徑搜尋狀態全域、算出起點格位址並啟動搜尋，不存取硬體、不等待畫格或計時器。依據：0004e1a6-0004e27b

## 計算類函式
- 否：本身只做參數保存、一次格位址計算與兩個初始值寫入，路徑搜尋與步數比較都在 callee，沒有遊戲數值公式或亂數。依據：0004e1aa-0004e26d

## 痕跡候選
- 寫進 `data_fd2_battle_pathfind_move_cost_table_ptr`（0x6006A）的移動消耗列位址沒有讀取參考：Ghidra 對 0x6006A 只有本函式與 fd2_init_movement_range_floodfill（0x4E047）兩個寫入，鄰格步驟改用 ESI 暫存器讀消耗列。依據：0004e1aa, 0004e1ad
- POPAD 還原的 EAX 隨即被 `XOR EAX,EAX` 覆寫。依據：0004e272, 0004e273

## 只以位址傳出的堆疊實體
- 無：0x4E1A7 的 `MOV EBP,ESP` 只用來以 [EBP+k] 讀堆疊參數，0x4E21A 起 EBP 被改成列距，框架位址沒有傳給任何 callee。依據：0004e1a7, 0004e21a
