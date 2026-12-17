# fd2_field_command_menu_loop

判斷者：agent

## 參數
- 沒有傳入參數：入口後只用 PUSH／SUB 配置的框架與全域，不讀入口 ESP 以上的堆疊槽；EBX、ESI、EDI 只以 PUSH 保存，使用前都先重新賦值（ESI、EDI 先當 REP MOVSD 的來源與目的，0x170A4／0x170AA 改載入游標座標），EAX、ECX、EDX 的入口值沒有被讀取。依據：00016f5f-00016f6c, 00016f78, 000170a4, 000170aa
- 回傳值 EAX 是給唯一呼叫者 fd2_game_main_loop 的結果碼：選單取消、行軍結束與詢問取消回傳 1（0x16FD8），遊戲設定回傳 0（0x17285），結束回合確認後以已確認為 1 的 EBX 回傳 1（0x1727E），上槽則原樣傳出 fd2_field_menu_status_save_load_quit_dispatch 的回傳值（0 取消、1 完成、−1 離開戰場）；呼叫者在 0 時再呼叫本函式、1 時改成 0、其餘原樣傳出。依據：00016fd8, 00016fed, 00016ff2, 0001727e, 00017285, 0001a301, 000118c6-000118d5

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，PUSH EBX／ESI／EDI 與 `SUB ESP,0x20` 配置框架，以編譯器內嵌的 REP MOVSD 初始化兩個區域陣列，cdecl 呼叫後 `ADD ESP` 清除，尾段 0x16FDD 也被框架形狀相同的 fd2_game_options_menu_loop 與 fd2_field_menu_status_save_load_quit_dispatch 共用。依據：00016f55, 00016f5a, 00016f5f-00016f62, 00016f71, 00016f81, 00016fdd-00016fe3

## 時序敏感
- 否：本函式只開關選單、依游標分派並逐一呼叫走動與事件處理；滑入滑出、逐字輸出與走動畫格的時序都在 callee 內，本函式自己的迴圈只等待按鍵或每個角色呼叫一次 callee，沒有每畫格執行的程式。依據：00016f97, 00016f9f-00016fb5, 00016fc1, 000170c5-00017145

## 計算類函式
- 否：只做選單分派、篩選可行動的我方角色並呼叫走動、事件與回合流程，沒有計算遊戲數值。依據：00016fe4-00017287

## 痕跡候選
- 方向槽停用旗標陣列（框架 −0x1C）以 0x53EF2 全為 0 的 16 byte 為初值（區域陣列 slot_disabled）後本函式不再寫入，傳給三個 callee 時 4 項恆為 0，callee 的停用路徑從本呼叫者走不到。依據：00016f7c, 00016f81, 00016f8d, 00016f9f, 00016fb7
- 游標只由 0x16F83 初始化為 0 與 fd2_settings_menu_input_step 寫入方向槽編號 0～3，因此 0x171CA 的 JNZ（游標不是 0～3 時跳到 0x17285 回傳 0）不會成立。依據：00016f83, 000171c3, 000171ca

## 只以位址傳出的堆疊實體
- 框架 −0x2C 起 16 byte 的 int32[4] 角落精靈組編號陣列（0 上、1 左、2 右、3 下，區域陣列 sprite_groups，以 0x51E9F 的 16 byte 為初值，值 7、5、6、4）：0x16F6A `MOV EDI,ESP` 是範本複製的目的，位址以第 1 個參數傳給 fd2_open_settings_dialog_with_slide（0x16F92 `LEA EAX,[ESP+0x4]`）、fd2_settings_menu_input_step（0x16FA4）與 fd2_close_settings_dialog_with_slide（0x16FBC）。依據：00016f6a, 00016f71, 00016f92, 00016f97, 00016fa4, 00016fa9, 00016fbc, 00016fc1
- 框架 −0x1C 起 16 byte 的 int32[4] 方向槽停用旗標陣列（區域陣列 slot_disabled，以 0x53EF2 的 16 byte 為初值，全部為 0）：0x16F78 `LEA EDI,[ESP+0x10]` 是範本複製的目的，位址以第 2 個參數傳給 fd2_open_settings_dialog_with_slide（0x16F8D `LEA EAX,[ESP+0x10]`）、fd2_settings_menu_input_step（0x16F9F）與 fd2_close_settings_dialog_with_slide（0x16FB7）。依據：00016f78, 00016f81, 00016f8d, 00016f97, 00016f9f, 00016fa9, 00016fb7, 00016fc1
