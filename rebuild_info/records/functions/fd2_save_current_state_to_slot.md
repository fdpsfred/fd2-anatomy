# fd2_save_current_state_to_slot

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 `ADD ESP,4` 清除）：只取低 byte，每輪原樣當 fd2_save_slot_selector_ui 的第 2 個參數（讀鍵方式旗標：0 時直接以 INT 16h 讀鍵，非 0 時改用 fd2_wait_for_input_dialog_with_blink）；fd2_chapter_transition_menu 在 0x2CCB4 推入 0，fd2_run_chapter_intro_menu_typeB 在 0x2FD92 推入與 `data_fd2_ui_menu_cursor_idx` 相等的 EAX。依據：00030090, 00030095, 00030097, 0002ccb4, 0002fd8a, 0002fd92
- 沒有回傳值的用途：最後 POP 四個暫存器後 RET，EAX 是 free 返回後留下的值。依據：000301e7, 000301ef-000301f3

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 Watcom 的 ×0xA28 移位分解；0x301E7 起的 free 加收尾被 fd2_reorder_party_by_selection（0x321C3）與 fd2_chapter_transition_with_intro（0x2D17C、0x2D18B、0x2D316）跳進來共用。依據：00030012, 00030017, 000300aa-000300c6, 000301e7, 000301ec

## 時序敏感
- 否：只做檔案讀寫、緩衝區加解密與呼叫對話框和 slot 選擇 UI，迴圈每輪都等使用者在 selector 中按鍵，本身沒有畫格迴圈或硬體存取。依據：00030090-000301e0

## 計算類函式
- 否：唯一的運算是 slot 位址計算與把目前狀態原樣複製進存檔紀錄，檢查碼與加解密都交給 callee，不計算遊戲數值。依據：000300aa-00030116, 00030133, 00030147

## 痕跡候選
- 寫入用的 fopen（0x30123，模式 "wb"）回傳值存 EDI 後沒有檢查 NULL，就直接傳給 fwrite 與 fclose。依據：00030123, 00030128, 0003014f, 00030158, 00030160
- malloc（0x30025）與 fread（0x30052）的回傳值都沒有檢查：malloc 結果直接當緩衝區，fread 讀到的筆數不看。依據：0003002a, 0003002f, 00030052, 00030057
- 存檔 slot 區從 +0x312B 起 4 筆各 0xA28 byte，結尾正好是 0x59CB，所以第 3 筆 slot 紀錄的最後 4 byte（+0xA24～+0xA27）就是 +0x59C7 的檢查碼欄；本函式只寫 slot 紀錄的 +0～+0xA09。依據：000300c0, 000300dc, 00030116, 0003013b
- 迴圈在每次寫入後都回到 0x30090 再開一次 slot 選擇，直到 selector 回傳 −1 才結束；`data_fd2_ui_menu_cursor_idx` 只在迴圈前清零一次。依據：00030086, 000301dd, 000301e0

## 只以位址傳出的堆疊實體
- 無：沒有 SUB ESP 配置區域，也沒有把堆疊位址複製到其他暫存器的指令。依據：0003001c-00030020
