# fd2_field_menu_status_save_load_quit_dispatch

判斷者：agent

## 參數
- 沒有傳入參數：入口後只用 PUSH／SUB 配置的框架與全域，不讀入口 ESP 以上的堆疊槽；EBX、ESI、EDI 只以 PUSH 保存，使用前都先重新賦值，EAX、ECX、EDX 的入口值沒有被讀取；EBP 沒有保存也沒有寫入，原樣留給 0x19F03 呼叫的 fd2_open_party_status_overview_screen（其紀錄記載它的等待迴圈讀呼叫者留下的 EBP）。依據：00019e01-00019e1e, 00019e34, 00019e79, 00019f03
- 回傳值 EAX 是選單結果碼，經 fd2_field_command_menu_loop 0x16FED 的呼叫回到 0x16FF2 後原樣傳出：取消回傳 0（0x19EF3），狀態、存檔、讀取完成或取消回傳 1（JMP 0x16FD8），確認離開戰場回傳 −1（0x1A301）；三種出口都跳到 fd2_field_command_menu_loop 的尾段，框架形狀相同。依據：00019ef3, 00019ef5, 00019f08, 0001a198, 0001a2a8, 0001a301, 0001a306, 00016fd8, 00016fdd-00016fe3

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，PUSH EBX／ESI／EDI 與 `SUB ESP,0x20` 配置框架，以編譯器內嵌的 REP MOVSD 初始化兩個區域陣列，CRT 檔案函式與遊戲函式都是 cdecl 呼叫後 `ADD ESP` 清除，出口跳到 fd2_field_command_menu_loop 中框架形狀相同的編譯器尾段。依據：00019df7, 00019dfc, 00019e01-00019e04, 00019e15, 00019e23, 00019ef5

## 時序敏感
- 否：本函式只開關選單、詢問是否並分派到狀態畫面、存檔、讀取與離開；動畫與逐字輸出的時序都在 callee 內，本函式自己的迴圈只等待按鍵與掃描角色旗標，沒有每畫格執行的程式。依據：00019e79-00019eac, 00019ebe-00019ed2, 00019f58, 0001a186

## 計算類函式
- 否：只把遊戲狀態序列化進存檔緩衝區並呼叫 callee 計算檢查碼與加密，沒有自己計算遊戲數值。依據：00019fe9-0001a0dd, 0001a0fa, 0001a10e

## 痕跡候選
- 開頭以 "rb" 開啟 FD2.SAV 成功時，malloc 0x59CB byte、以 fread 讀入整個存檔後立刻 fclose、free，讀入的內容沒有人讀，只用開啟成功與否決定是否停用讀取選項。依據：00019e2f, 00019e3d-00019e67, 00019e71
- 存檔路徑沒有檢查 malloc（0x19F7F）與以 "wb" 開啟 FD2.SAV（0x1A0EA）的回傳值是否為 NULL，直接寫入緩衝區並以 fwrite 寫檔。依據：00019f7f, 00019f84, 0001a0ea, 0001a0ef, 0001a11f
- 沒有既有存檔時，malloc 的緩衝區除了 4 個存檔欄位的章號 byte 與本函式覆寫的區段外沒有初始化（例如 +0x12A3 起的 runtime_char 區塊在戰場角色數 ×0x50 之後到 +0x30A3 之前的部分、狀態區 +0x30D5 到 +0x312B 之間，以及存檔欄位的其餘 byte），就計算檢查碼、加密並寫進檔案。依據：00019fa1, 00019fcd-00019fe2, 0001a017-0001a035, 0001a0fa, 0001a11f
- 離開戰場的取消路徑跳到 fd2_field_command_menu_loop 的取消區塊 0x1716F，該區塊不呼叫 fd2_clear_keyboard_buffer；本函式自己的取消區塊 0x1A157（存檔、讀取取消）在 0x1A193 會呼叫。依據：0001a2a8, 0001a2b5, 0001716f-000171ab, 0001a157, 0001a193

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 16 byte 的 int32[4] 角落精靈組編號陣列（0 上、1 左、2 右、3 下，區域陣列 sprite_groups，以 0x51EF5 的 16 byte 為初值，值 0xC、0xD、0xE、0xF）：0x19E0C `LEA EDI,[ESP+0x10]` 是範本複製的目的，位址以第 1 個參數傳給 fd2_open_settings_dialog_with_slide（0x19EB1 `LEA EAX,[ESP+0x14]`）、fd2_settings_menu_input_step（0x19EC1）與 fd2_close_settings_dialog_with_slide（0x19ED7）。依據：00019e0c, 00019e15, 00019eb1, 00019eb6, 00019ec1, 00019ec6, 00019ed7, 00019edc
- 框架 −0x2C 起 16 byte 的 int32[4] 方向槽停用旗標陣列（區域陣列 slot_disabled，以 0x53F22 全為 0 的 16 byte 為初值，沒有存檔時第 2 項設 1 停用讀取、有活著且已行動的角色時第 1 項設 1 停用存檔）：0x19E1C `MOV EDI,ESP` 是範本複製的目的，位址以第 2 個參數傳給 fd2_open_settings_dialog_with_slide（0x19EAE `MOV EAX,ESP`）、fd2_settings_menu_input_step（0x19EBE `MOV EAX,ESP`）與 fd2_close_settings_dialog_with_slide（0x19ED4 `MOV EAX,ESP`），此時 ESP 皆為入口 −0x2C。依據：00019e1c, 00019e23, 00019e71, 00019ea4, 00019eae, 00019eb6, 00019ebe, 00019ec6, 00019ed4, 00019edc
