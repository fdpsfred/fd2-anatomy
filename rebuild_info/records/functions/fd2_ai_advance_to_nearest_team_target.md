# fd2_ai_advance_to_nearest_team_target

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、以不帶位元組數的 RET 返回）：行動角色的 `runtime_char` 陣列索引，取它的 `pos_x`、`pos_y` 當距離起點，並傳給 fd2_pan_cursor_to_char 與 fd2_ai_walk_to_target_tile（第 3 個參數）。依據：00013ec4, 00013eda, 00013ee1, 00013f90, 00013fa0, 00013fd3
- 第 2 個堆疊參數（入口 ESP +8）：行動方的隊伍選擇旗標，只判斷是否為 0；為 0 時只找 `team` 非 0 的單位，非 0 時只找 `team` 為 0 的單位，並原樣傳給 fd2_ai_walk_to_target_tile 的第 4 個參數。依據：00013f0c, 00013f13, 00013f1b, 00013f22, 00013f9c
- 回傳值 EAX：沒有符合篩選的單位、或最近目標的座標等於行動角色自己的座標時回傳 0；否則呼叫 fd2_ai_walk_to_target_tile，它回傳非 0 時回傳 1、為 0 時回傳 0。依據：00013f6e, 00013f84, 00013fb4-00013fb8, 00013fc9

## 手寫組語函式
- 否：入口是 `PUSH 0x3c` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI／EBP 與 `SUB ESP,0x18` 框架，其餘是 ×0x50 索引計算、byte 欄位讀取、cdecl 呼叫 abs 與 callee，結尾是 Watcom 共用的 `ADD ESP,0x18`／POP／RET 尾段（其他函式也跳進 0x13FCC）。依據：00013e9c, 00013ea1, 00013ea6-00013eaa, 00013f38, 00013fcc-00013fd3

## 時序敏感
- 否：只走訪一次 `data_fd2_battle_runtime_char_count` 個單位做距離比較，沒有硬體存取與等待；游標平移與走動動畫的時序在 fd2_pan_cursor_to_char 與 fd2_ai_walk_to_target_tile 內。依據：00013eee-00013f65, 00013f94, 00013fac

## 計算類函式
- 否：只以 abs 算曼哈頓距離並挑選最小者（同距離保留先掃到的單位），不計算遊戲數值；接著呼叫游標平移與走動動畫，以整局差分驗證。依據：00013f35-00013f57, 00013f94, 00013fac

## 痕跡候選
- 框架 −0x24（最近目標的 y 座標）在迴圈前沒有初始化指令，只在找到目標時於 0x13F5D 寫入；src/ 的 `best_y = 0` 在 asm 沒有對應。依據：00013ead-00013ebd, 00013f5d
- 本函式的尾段 0x13FCC 被 fd2_open_settings_dialog_with_slide、fd2_close_settings_dialog_with_slide、fd2_repaint_settings_dialog_borders、fd2_text_dialog_typewriter_loop 共用（它們的框架同為入口 −0x28）。依據：00013fcc

## 只以位址傳出的堆疊實體
- 無：沒有任何把堆疊位址複製到暫存器的指令，框架變數都以 [ESP+n] 直接讀寫並以值推入給 callee。依據：00013f90, 00013f9c-00013fa8
