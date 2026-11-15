# fd2_pathfind_count_unique_directions

判斷者：agent

## 參數
- 無暫存器參數也無堆疊參數：輸入只來自全域 `data_fd2_battle_pathfind_current_depth`（0x60077，框架數）與 `data_fd2_battle_pathfind_step_stack`（0x60079 起的 8 byte 框架）；回傳值在 AL，是相鄰框架方向碼變化次數 ×4（第一個框架一定計入），BX、ESI 與 AH 保留，EAX 高 16 bit 不變。依據：0004e3cf-0004e3d4, 0004e3da, 0004e3f6-0004e3fe

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測開頭，以 16-bit `PUSH BX`、`PUSH AX` 保存暫存器並在 `POP AX` 後才 `MOV AL,BL` 回傳以保留 AH，呼叫者 fd2_pathfind_neighbor_step_with_tiebreak 以 CF 回傳結果、整組路徑搜尋以 EDI 自行管理遞迴框架，都不是 Watcom 從 C 產生的寫法。依據：0004e3cf-0004e3d2, 0004e3f6-0004e3fe, 0004e364, 0004e375

## 時序敏感
- 否：只在路徑搜尋的每次鄰格比較中走一遍步驟堆疊計數，沒有存取硬體、沒有等待畫格或計時器，指令數不影響動畫、按鍵或音效的時序。依據：0004e3e4-0004e3f4

## 計算類函式
- 否：只數相鄰框架方向碼不同的次數再乘 4，作為路徑搜尋同成本時的比較權重，不計算傷害、命中、經驗等遊戲數值，邏輯是單一計數迴圈。依據：0004e3e0-0004e3fb

## 痕跡候選
- 以 PUSH AX/POP AX 保留 AH，但兩個呼叫點返回後都立即以 `MOV AH,byte ptr [EBX-0x2]` 覆寫 AH，保留的值沒有被使用。依據：0004e3d2, 0004e3f6, 0004e369, 0004e37a
- 只讀框架 +3 的方向碼，框架其他 byte 在本函式中不讀。依據：0004e3e4

## 只以位址傳出的堆疊實體
- 無。依據：0004e3cf-0004e400
