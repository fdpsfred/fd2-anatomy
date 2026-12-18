# fd2_pathfind_recursive_with_direction

判斷者：agent

## 參數
- DL（暫存器）：本格的 x 座標，INC DL 後與 data_fd2_battle_pathfind_map_width 無號比較右邊界、為 0 時不走左方向；隨 DX 存進框架 +0。依據：0004e27e, 0004e291, 0004e293, 0004e2ba
- DH（暫存器）：本格的 y 座標，INC DH 後與 data_fd2_battle_pathfind_map_height 無號比較下邊界、為 0 時不走上方向；隨 DX 存進框架 +1。依據：0004e27e, 0004e2df, 0004e2e1, 0004e307
- CL（暫存器）：本格的剩餘步數，每個方向原樣傳給 fd2_pathfind_neighbor_step_with_tiebreak 當來源剩餘步數；存進框架 +2；最外層由 fd2_pathfind_to_destination 傳入初始步數。依據：0004e24c, 0004e281, 0004e2ad, 0004e29e
- CH（暫存器）：不是輸入，入口立即覆寫為方向碼 3。依據：0004e27c
- EBX（暫存器）：本格在戰場 tile map 中 +3 byte（殘餘步數標記）的位址，±4 得左右鄰格、±EBP 得上下鄰格；存進框架 +4。依據：0004e237, 0004e23a, 0004e285, 0004e29b, 0004e2c0, 0004e2e9, 0004e30d
- EDI（暫存器）：`data_fd2_battle_pathfind_step_stack` 中下一個空的 8 byte 框架位址（最外層由 fd2_pathfind_to_destination 設為 0x60079），本函式推入一個框架、退出前彈出，回傳時 EDI 等於入口值。依據：0004e252, 0004e288, 0004e31b
- EBP（暫存器）：tile map 的列距 byte 數（地圖寬度 ×4），由 fd2_pathfind_to_destination 設定，本函式只讀不改。依據：0004e217, 0004e21a, 0004e2e9, 0004e30d
- ESI（暫存器）：移動消耗列的位址，本函式不讀不改，只隨暫存器傳給 fd2_pathfind_neighbor_step_with_tiebreak。依據：0004e1aa, 0004e29e
- 全域輸入輸出：入口把 data_fd2_battle_pathfind_current_depth 加 1、退出前減 1，回傳時恢復入口值。依據：0004e28b, 0004e329
- 回傳：DX、EBX 讀回入口值、EDI 還原為入口值；CX 從框架讀回，CL 是入口的剩餘步數，CH 是 0x4E304 寫進框架 +3 的方向碼 2（上），不是入口值；EAX 被 fd2_pathfind_neighbor_step_with_tiebreak 改動；呼叫者都不使用回傳的 DX、CX、EBX。依據：0004e304, 0004e31f, 0004e322, 0004e326, 0004e32f

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測開頭，以 DL、DH、CL、EBX、EDI、EBP 暫存器傳值，用 EDI 在全域緩衝區手動維護 8 byte 遞迴框架並以 16 bit 的 `SUB DI,8` 彈出，以 fd2_pathfind_neighbor_step_with_tiebreak 回傳的進位旗標 `JC` 決定是否遞迴，都不是 Watcom 從 C 產生的寫法。依據：0004e27c, 0004e288, 0004e2a3, 0004e31b

## 時序敏感
- 否：路徑搜尋的四方向遞迴展開，只讀寫 tile map 與步驟堆疊緩衝區並呼叫鄰格判斷，不存取硬體、不等待畫格或計時器，指令數不影響動畫、按鍵或音效的時序。依據：0004e27c-0004e32f

## 計算類函式
- 否：本身只做邊界檢查、鄰格位址計算、寫方向碼與遞迴走訪（右、左、下、上的順序），消耗相減、決勝與標記更新都在 fd2_pathfind_neighbor_step_with_tiebreak，沒有公式或亂數。依據：0004e291-0004e316

## 痕跡候選
- 退出前從框架讀回入口的 DX、CX、EBX，但所有返回點都不使用：遞迴呼叫者返回到 0x4E2AA、0x4E2CF、0x4E2F7 後先覆寫這三個暫存器，或到 0x4E31B 直接重讀自己的框架，最外層呼叫者在 0x4E272 以 POPAD 覆寫。依據：0004e31f, 0004e322, 0004e326, 0004e2aa, 0004e2cf, 0004e2f7, 0004e31b, 0004e272
- 框架 +4 的格位址只有本函式自己讀回，讀步驟堆疊的 fd2_pathfind_count_unique_directions 與 fd2_pathfind_check_destination_save_path 只讀框架 +3 的方向碼。依據：0004e285, 0004e3e4, 0004e437

## 只以位址傳出的堆疊實體
- 無。依據：0004e27c
