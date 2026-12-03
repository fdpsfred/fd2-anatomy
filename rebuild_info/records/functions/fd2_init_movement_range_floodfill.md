# fd2_init_movement_range_floodfill

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl：`RET` 不帶 n，呼叫者 0x18952、0x14349 以 `ADD ESP,0x18` 清除 6 個參數）：職業移動消耗列的位址，載入 ESI 後傳過整個遞迴給 fd2_flood_fill_neighbor_step 以地形類別索引，也存進 data_fd2_battle_pathfind_move_cost_table_ptr。依據：00014349, 00018952, 0004e041, 0004e044, 0004e047, 0004e0db
- 第 2 個堆疊參數（入口 ESP +8）：起點格的 x 座標，低 byte 存進 data_fd2_battle_pathfind_floodfill_seed_x，用來算起點格位址並當 DL 傳給 fd2_flood_fill_movement_range_recursive。依據：0004e04d, 0004e050, 0004e0a7, 0004e0ba
- 第 3 個堆疊參數（入口 ESP +0xC）：起點格的 y 座標，低 byte 存進 data_fd2_battle_pathfind_floodfill_seed_y，用來算起點格位址並當 DH 傳給遞迴。依據：0004e055, 0004e058, 0004e09b, 0004e0c0
- 第 4 個堆疊參數（入口 ESP +0x10）：移動步數上限，低 byte 存進 data_fd2_battle_pathfind_floodfill_max_steps，寫進起點格的殘餘步數標記並當 CL 傳給遞迴。依據：0004e05d, 0004e060, 0004e0c6, 0004e0d2
- 第 5 個堆疊參數（入口 ESP +0x14）：戰場 tile map 起點位址（header +0 寬度、+2 高度，之後每格 4 byte），存進 data_fd2_battle_pathfind_battle_tile_map_ptr，從 header 取地圖寬高，並當起點格位址的基底。依據：0004e065, 0004e068, 0004e06d, 0004e075, 0004e0b4
- 第 6 個堆疊參數（入口 ESP +0x18）：圖塊屬性表起點位址（每個圖塊 4 byte，+1 byte 為地形類別），只存進 data_fd2_battle_pathfind_tile_attribute_table_ptr 給 fd2_flood_fill_neighbor_step 讀。依據：0004e07e, 0004e081
- 回傳：入口 `PUSHAD`、結尾 `POPAD` 使所有通用暫存器（含 EAX）回到入口值，沒有回傳值；呼叫者在 0x18952、0x14349 之後都不使用 EAX。依據：0004e043, 0004e0d9, 00018955, 0001434c

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測開頭，以 `PUSHAD`／`POPAD` 包住全部暫存器，把 EBP 改當 tile map 列距暫存器，再以 DL、DH、CL、EBX、EDI、ESI、EBP 暫存器傳值呼叫沒有堆疊參數的遞迴函式，都不是 Watcom 從 C 產生的寫法；格索引以 8 bit 的 `MUL AH` 計算。依據：0004e040, 0004e043, 0004e094, 0004e0a1, 0004e0cc, 0004e0d4, 0004e0d9

## 時序敏感
- 否：只把參數存進尋路狀態全域、算起點格位址並寫入標記後呼叫洪水填充遞迴，不存取硬體、不依賴畫格時序。依據：0004e044-0004e0d4

## 計算類函式
- 否：本身只做參數轉存、格位址計算與起點標記，移動範圍的展開與消耗相減都在 fd2_flood_fill_movement_range_recursive 與 fd2_flood_fill_neighbor_step，沒有公式或亂數。依據：0004e044-0004e0d4

## 痕跡候選
- 寫進 data_fd2_battle_pathfind_move_cost_table_ptr（0x6006A）的消耗列位址沒有任何讀取：全程式對 0x6006A 只有本函式 0x4E047 與 fd2_pathfind_to_destination 0x4E1AD 兩處寫入，鄰格步驟直接用 ESI。依據：0004e047
- data_fd2_battle_pathfind_map_height 在本函式只寫不讀，由遞迴在 0x4E12C 讀。依據：0004e078
- 起點座標沒有與地圖寬高做邊界檢查就寫入起點格標記。依據：0004e0d2

## 只以位址傳出的堆疊實體
- 無：0x4E041 的 `MOV EBP,ESP` 只用來讀 6 個堆疊參數，EBP 隨後在 0x4E088 被清 0 並改當列距，沒有堆疊位址傳給 callee。依據：0004e041, 0004e088
