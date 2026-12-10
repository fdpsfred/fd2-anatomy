# fd2_flood_fill_movement_range_recursive

判斷者：agent

## 參數
- DL（暫存器）：本格的 x 座標，與 data_fd2_battle_pathfind_map_width 無號比較右邊界、為 0 時不走左方向；隨 DX 存進框架 +0。依據：0004e0dc, 0004e0e8, 0004e0ea, 0004e10b
- DH（暫存器）：本格的 y 座標，與 data_fd2_battle_pathfind_map_height 無號比較下邊界、為 0 時不走上方向；隨 DX 存進框架 +1。依據：0004e0dc, 0004e12a, 0004e12c, 0004e14c
- CL（暫存器）：本格的剩餘步數，每個方向原樣傳給 fd2_flood_fill_neighbor_step 當來源剩餘步數；存進框架 +2。依據：0004e0df, 0004e104, 0004e114
- EBX（暫存器）：本格在戰場 tile map 中 +3 byte（殘餘步數標記）的位址，±4 得左右鄰格、±EBP 得上下鄰格；存進框架 +3。依據：0004e0e2, 0004e0f2, 0004e111, 0004e134, 0004e152
- EDI（暫存器）：`data_fd2_battle_pathfind_step_stack` 中下一個空的 7 byte 框架位址（最外層由 fd2_init_movement_range_floodfill 設為 0x60079），本函式推入一個框架、退出前彈出，回傳時 EDI 等於入口值。依據：0004e0e5, 0004e160
- EBP（暫存器）：tile map 的列距 byte 數（地圖寬度 ×4），由 fd2_init_movement_range_floodfill 在 0x4E094 設定，本函式只讀不改。依據：0004e134, 0004e152
- ESI（暫存器）：職業移動消耗列的位址，本函式不讀不改，只隨暫存器傳給 fd2_flood_fill_neighbor_step。依據：0004e0f5
- 回傳：DX、CL、EBX 讀回入口值、EDI 還原為入口值，EAX 與 CH 被 fd2_flood_fill_neighbor_step 改動；呼叫者都不使用回傳的 DX、CL、EBX。依據：0004e164, 0004e167, 0004e16a, 0004e16d

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測開頭，以 DL、DH、CL、EBX、EDI、EBP 暫存器傳值，用 EDI 在全域緩衝區手動維護 7 byte 遞迴框架並以 16 bit 的 `SUB DI,7` 彈出，以 fd2_flood_fill_neighbor_step 回傳的進位旗標 `JC` 決定是否遞迴，都不是 Watcom 從 C 產生的寫法。依據：0004e0dc, 0004e0e5, 0004e0fa, 0004e134, 0004e160

## 時序敏感
- 否：移動範圍的四方向遞迴洪水填充，只讀寫 tile map 與步驟堆疊緩衝區，不存取硬體、不依賴畫格時序。依據：0004e0dc-0004e16d

## 計算類函式
- 否：本身只做邊界檢查、鄰格位址計算與遞迴走訪（右、左、下、上的順序），消耗相減與標記更新都在 fd2_flood_fill_neighbor_step，沒有公式或亂數。依據：0004e0e8-0004e15b

## 痕跡候選
- 退出前從框架讀回入口的 DX、CL、EBX，但所有返回點都不使用：遞迴呼叫者返回後在 0x4E101、0x4E120、0x4E142 先覆寫這三個暫存器，或經 0x4E160 直接重讀自己的框架，最外層呼叫者在 0x4E0D9 以 POPAD 覆寫。依據：0004e164, 0004e167, 0004e16a, 0004e101, 0004e120, 0004e142, 0004e0d9
- 框架以 32 位元的 `ADD EDI,7` 推入，卻以 16 位元的 `SUB DI,7` 彈出：框架跨過 64 KB 位址邊界時 EDI 的高 16 位元不會借位，游標會錯；原版與重建版的 `data_fd2_battle_pathfind_step_stack` 都不跨頁，所以不會發生。依據：0004e0e5, 0004e160

## 只以位址傳出的堆疊實體
- 無。依據：0004e0dc
