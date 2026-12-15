# fd2_run_chapter_intro_menu_main

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 0x2D2EB）：結尾放大縮小姿勢動畫的來源位圖位址（320×200、每像素 1 byte），存進 EBP 後只以第 3 個參數傳給 fd2_blit_scaled_chapter_pose，本函式不釋放。依據：0002e352, 0002e5fa, 0002e648
- 回傳值 EAX：`data_fd2_ui_town_menu_cursor` 為 0 時是 1，否則 0；由框架 −0x1C 讀出後 JMP 到共用尾段 0x2D9F6 返回。依據：0002e358, 0002e69e-0002e6b3

## 手寫組語函式
- 否：入口是 `PUSH 0x50` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；結尾 JMP 到另一函式的共用尾段是 Watcom 的尾段合併。依據：0002e341-0002e34f, 0002e6b3

## 時序敏感
- 否：本體只依序呼叫載入、繪圖、淡入淡出與子選單函式，等待由 delay 與輸入迴圈決定，本身沒有逐像素迴圈；11 格姿勢動畫每格的時間由 callee 的繪圖與色盤寫入決定。依據：0002e3c1-0002e3cb, 0002e5eb-0002e680

## 計算類函式
- 否：唯一的運算是姿勢動畫的座標與步長插值（×EBX/10、0x80 − 9×EBX），不計算遊戲數值。依據：0002e5eb-0002e647

## 痕跡候選
- 選單結果碼只以 AL 存進框架 −0x18 的 byte，之後以 MOVZX 讀回與 1 比較；fd2_chapter_intro_menu_input_loop 回傳的 −1 只以低 byte 0xFF 參與比較。依據：0002e4ca, 0002e4ff, 0002e5a2
- 0x2E524 的 `CMP EAX,[0x53C57]` 借用 0x2E504 比較後留在 EAX 的值 1 判斷游標是否為 1（賣），沒有立即數。依據：0002e504, 0002e524
- ESI 先後存 FDOTHER.DAT 資源編號、金錢面板精靈位址與問候頁編號三個不重疊的值；重建版要寫成同一個區域變數才配到同一個暫存器，分成三個變數時資源編號與精靈位址被放到堆疊框架。依據：0002e35c, 0002e393, 0002e3ed, 0002e3f7, 0002e426, 0002e465, 0002e488, 0002e566, 0002e589
- 結尾以 `JMP 0x2D9F6` 進入 fd2_wait_input_with_chapter_dialog_blink 的尾段（ADD ESP,0x18、POP EBP/EDI/ESI/EBX、RET），兩者框架大小相同。依據：0002e6b3

## 只以位址傳出的堆疊實體
- 框架 −0x28 起 0xC byte（到框架 −0x1C 的回傳值區域變數為止）的商店道具編號 byte 陣列：每輪迴圈以 `MOV EAX,ESP`（此時 ESP 為入口 −0x28）取位址，以第 1 個參數傳給 fd2_load_chapter_shop_item_ids 填入（最多 0xC byte）；選「買」時再以 `MOV EAX,ESP` 取同一位址，以第 2 個參數傳給 fd2_run_buy_item_menu，第 1 個參數是填入的筆數。依據：0002e4e6, 0002e4e8, 0002e4e9, 0002e516, 0002e518, 0002e519, 0002e51a
