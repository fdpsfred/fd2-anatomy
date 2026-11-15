# fd2_run_buy_item_menu

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 0x2E51A 以 `ADD ESP,8` 清除）：商店道具清單的道具數，只原樣以第 1 個參數傳給 fd2_open_shop_dialog_panel 與 fd2_shop_menu_input_loop。依據：0002e519, 0002e51f, 0002f1c7, 0002f1d6
- 第 2 個堆疊參數（入口 ESP +8）：商店道具編號的 byte 陣列指標（呼叫者 0x2E516 以 `MOV EAX,ESP` 傳自己框架內的陣列），存進 EBP；以 `data_fd2_ui_menu_saved_cursor_idx` 為索引讀出選中的道具編號，並原樣以第 2 個參數傳給 fd2_open_shop_dialog_panel 與 fd2_shop_menu_input_loop。依據：0002e516, 0002f0c1, 0002f117, 0002f1c6, 0002f1d5, 0002f20b
- 沒有回傳值：唯一的離開點是 fd2_shop_menu_input_loop 回傳 −1 後 0x2F200 跳到 0x2F4BE 的收尾，EAX 只剩 fd2_close_intro_dialog_with_slide_out 留下的值，呼叫者 0x2E522 直接 JMP 不讀 EAX；收尾 0x2F4C1～0x2F4C5（POP 四個暫存器、RET）同時是 fd2_render_save_slot_grid 0x304CC JGE 跳入的共用尾段。依據：0002f200, 0002f4be, 0002f4c1, 0002f4c5, 0002e522, 000304cc

## 手寫組語函式
- 否：入口是 `PUSH 0x90` 加 `CALL __CHK` 的編譯器序言，四個 int16[6] 文字頁表以三個 MOVSD 的結構複製到框架，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除。依據：0002f0b0, 0002f0b5, 0002f0c5-0002f0f4, 0002f195

## 時序敏感
- 否：本體是商店購買流程的選單迴圈，畫面、動畫與等待按鍵都在 callee 中進行，本體只做道具類別判斷、候選名單掃描與分支，沒有自己的畫格迴圈或硬體存取。依據：0002f0fa-0002f13d, 0002f1b0-0002f4b9

## 計算類函式
- 否：唯一的數值處理是以職業能否裝備篩選候選、比較隊伍金錢與售價、把道具編號加 0xB5 與肖像編號加 1 當文字參數，扣款由 fd2_animate_money_decrement 進行。依據：0002f120, 0002f2c6-0002f2d1, 0002f20f, 0002f38a, 0002f4b1

## 痕跡候選
- 「為誰購買」取消或選「否」（0x2F2B3、0x2F2C0）與「金錢不足」（0x2F305 經 0x2F199）路徑跳回 0x2F1AB，沒有把 0x2F244 改寫的 `data_fd2_ui_menu_visible_item_count` 還原成 EDI 保存的舊值；只有名單選擇之後的 0x2F342 會還原。依據：0002f23e, 0002f244, 0002f2b3, 0002f2c0, 0002f305, 0002f342
- 0x2F24C 把框架內候選陣列的位址寫進 `data_fd2_ui_menu_candidate_array_ptr`，函式返回後沒有清除，全域仍指向已釋放的框架。依據：0002f24a, 0002f24c, 0002f4be
- fd2_add_item_to_inventory（滿格時回傳 −1）與 fd2_wait_for_input_dialog_with_blink（回傳掃描碼）的回傳值都沒有被讀取。依據：0002f3fd, 0002f402, 0002f1a3, 0002f1a8

## 只以位址傳出的堆疊實體
- 框架 −0x68 起 0x20 byte 的候選角色索引 byte 陣列（−0x68～−0x49，`SUB ESP,0x58` 區域的開頭，到 −0x48 的文字頁表複本為止）：掃描時以 [ESP+ESI] 直接寫入、收件人以 [ESP+cursor] 直接讀出，另外位址在 0x2F24A `MOV EAX,ESP` 寫進 0x54143 `data_fd2_ui_menu_candidate_array_ptr`，並在 0x2F321 `LEA EAX,[ESP+0x4]` 以第 2 個參數傳給 fd2_party_roster_class_select_loop。依據：0002f0be, 0002f139, 0002f24a, 0002f24c, 0002f321, 0002f327, 0002f35b
- 框架 −0x48、−0x3C、−0x30、−0x24 起各 0xC byte 的四份 int16[6] 文字頁表複本（沒有人能裝備、為誰購買、是否立即裝備、金錢不足）只在本函式內以 [ESP+cursor_state*2+k] 讀取，位址只在 0x2F0C5、0x2F0D1、0x2F0DD、0x2F0E9 的 LEA 當 MOVSD 目的，沒有傳出。依據：0002f0c5, 0002f0d1, 0002f0dd, 0002f0e9, 0002f184, 0002f282, 0002f2ef, 0002f441
