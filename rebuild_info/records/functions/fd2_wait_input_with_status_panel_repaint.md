# fd2_wait_input_with_status_panel_repaint

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者 0x18978 以 `ADD ESP,0x4` 清除）：單位編號，存進 EBP 後原樣當 fd2_render_mini_char_status_panel 的第 3 個參數，選出面板要顯示的 `runtime_char`。依據：00018b92, 00018c01, 00018c14, 00018978
- 回傳值：只在 fd2_check_keyboard_buffer_nonempty 回傳非 0 時以 JNZ 跳到 fd2_player_action_menu_loop 的共用尾段 0x18B7F（POP EBP、POP EDI、POP ESI、POP EBX、RET）返回，EAX 是該非 0 值；唯一呼叫者 0x18978 清堆疊後直接推入下一組參數，不讀 EAX。依據：00018bab, 00018bb0, 00018bb2, 00018b7f-00018b83, 00018978, 0001897b

## 手寫組語函式
- 否：入口是 `PUSH 0x2c` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX、ESI、EDI、EBP，函式結尾以 JNZ 共用另一個函式的 POP／RET 尾段，是 Watcom 的尾段合併；其餘是一般 cdecl 呼叫與 `ADD ESP` 清除。依據：00018b84-00018b91, 00018bb2, 00018b7f

## 時序敏感
- 是：忙等迴圈以 BIOS tick 計數 0x46C 的 word 決定重畫時機，每個 tick 最多重畫一次戰場視窗、游標、角色、狀態面板與地形面板並推到 VGA，直到鍵盤緩衝區有按鍵；每圈另呼叫 fd2_update_palette_cycle_anim，重畫時再呼叫一次並呼叫 fd2_tick_chapter_palette_animation，畫面變化的節奏與按鍵到達時機相關。依據：00018bab-00018bc3, 00018bb4, 00018bc5, 00018bca, 00018c58, 00018c60-00018c68

## 計算類函式
- 否：只依游標畫面欄選面板位置並呼叫繪製函式，不計算遊戲數值。依據：00018b96-00018ba6, 00018bef-00018c58

## 痕跡候選
- 第一次在 0x18BC1 比較 tick 時，ESI 尚未被本函式寫入，用的是呼叫者 fd2_player_action_menu_loop 在 0x188D7 留下的 `runtime_char` 指標值；只有當它恰好等於 tick 的低 16 bit 有號延伸值時才會跳過第一次重畫。依據：00018bc1, 00018bc3, 000188d7, 00018c65
- 本函式沒有自己的返回指令，唯一出口是 JNZ 到 fd2_player_action_menu_loop 的尾段 0x18B7F。依據：00018bb2, 00018c68

## 只以位址傳出的堆疊實體
- 無。依據：00018b92
