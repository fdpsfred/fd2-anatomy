# fd2_render_recruitment_select_screen

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除）：預先畫好底圖的 64000 byte 面板緩衝區位址，每次呼叫以 memmove 整塊複製到 `data_fd2_ui_slide_composed_target_buf_ptr` 指向的工作區。依據：00031e92, 00031e97, 00031e9b, 00031ea1
- 第 2 個堆疊參數（入口 ESP +8）：可選人數上限，原值畫在工作區 +0x2BFD，減去已選人數後的剩餘人數畫在 +0x5B7D，都以 2 位數顯示。依據：00031ead, 00031ec1, 00031edb, 00031edf, 00031ef6
- 第 3 個堆疊參數（入口 ESP +0xC）：每名成員一個 byte 的選取狀態陣列位址（呼叫者的堆疊陣列），傳給 fd2_count_selected_chars 計算已選人數，並逐格讀取決定肖像畫成原色或暗灰。依據：00031e8e, 00031eca, 00031ed3, 00031fcc
- 第 4 個堆疊參數（入口 ESP +0x10）：游標所在的格位索引（有號），加 1 當 `runtime_char` 索引畫右側能力面板，除以 10 的商與餘數決定游標框的列與欄。依據：00031f19, 00031f1d, 00031f1f, 00031f35, 00031f3e, 00031f50, 00031f59
- 沒有回傳值：迴圈結束時 JGE 跳到 fd2_run_recruitment_or_branch_screen 本體內 0x31DB9 的 POP EBP／EDI／ESI／EBX／RET 共用尾段，EAX 只剩 data_fd2_shared_menu_party_member_count−1。依據：00031f7e-00031f86, 00031db9

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，暫存器保存順序與跳去共用的尾段一致，是編譯器的跨函式尾段合併；其餘是 cdecl 呼叫、`ADD ESP` 清除與 IDIV 前的 SAR 31。依據：00031e80-00031e8d, 00031f86, 00031db9

## 時序敏感
- 否：呼叫者 fd2_wait_input_with_recruitment_repaint 只在 BIOS tick 改變時呼叫一次重畫，調色盤動畫的推進由 tick 決定；本函式自身只有對成員數的單層迴圈，每格呼叫一次 24×24 圖塊繪製，耗時主要在 memmove 與 callee。依據：00031efe, 00031f79-00032002, 0003204c

## 計算類函式
- 否：只把面板、數字、能力面板、游標框與肖像畫到工作區，唯一的運算是剩餘人數的減法與格位座標換算，不計算遊戲數值。依據：00031edb-00031edf, 00031f30-00031f61, 00031f8c-00031fc9

## 痕跡候選
- fd2_count_selected_chars 連續呼叫兩次，第一次的回傳值 EAX 在第二次呼叫前沒有被讀取，只用第二次的結果。依據：00031eca, 00031ed3, 00031edf

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域堆疊空間，只把收到的第 3 個參數原樣傳給 fd2_count_selected_chars。依據：00031e8a-00031e8d, 00031ec9, 00031ed2
