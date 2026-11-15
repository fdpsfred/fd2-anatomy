# fd2_pan_cursor_to_tile_animated

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 ADD ESP,8 清除，經共用尾段以不帶位元組數的 RET 返回）：目標格的 world X 座標，與 `data_fd2_battle_cursor_world_x` 做有號比較，決定往左或往右逐格移動直到相等。依據：00012cf7, 00012d09, 00012d11, 00012da8
- 第 2 個堆疊參數（入口 ESP +8）：目標格的 world Y 座標，在 X 相等後與 `data_fd2_battle_cursor_world_y` 做有號比較，決定往上或往下逐格移動直到相等。依據：00012cfb, 00012d42, 00012d4a
- 沒有回傳值：本函式沒有設定 EAX，Y 相等時 JZ 到 fd2_find_char_by_id_or_template 的共用尾段 0x12CE6（POP EDI、POP ESI、POP EBX、RET）返回，EAX 是最後一個 callee 留下的值；src/ 宣告為 void。依據：00012d48, 00012ce6-00012ce9

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是一般的比較、條件跳躍與 cdecl 呼叫，並與前一個函式共用 POP／RET 尾段（編譯器的尾段合併）。依據：00012cea, 00012cef, 00012d48

## 時序敏感
- 否：本體每步只執行十餘條比較與呼叫指令；在疊圖模式不為 0 也不為 6 時，每移動一格以 fd2_wait_n_bios_ticks 等 1 個 BIOS tick，平移長度由計時器決定；模式為 0 或 6 時不等待，耗時取決於 fd2_cursor_move_* 與 fd2_composite_battle_frame 的繪圖，不取決於本體的指令數。依據：00012d09-00012d40, 00012d42-00012d79

## 計算類函式
- 否：只把游標逐格移向目標座標並重繪、等待，不計算遊戲數值。依據：00012d09-00012d79

## 痕跡候選
- 無。依據：00012cea-00012d79

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址傳給任何 callee，只以值推入常數參數。依據：00012cff, 00012d31, 00012d6a
