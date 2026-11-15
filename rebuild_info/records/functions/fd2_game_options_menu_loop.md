# fd2_game_options_menu_loop

判斷者：agent

## 參數
- 沒有參數：入口後只用 PUSH／SUB 配置的框架與全域，不讀入口 ESP 以上的堆疊槽，也不讀 EAX／EDX／EBX／ECX 的入口值（EAX、ECX、EBX 在使用前都先被寫入）。依據：0001728c-0001729c, 000172c4, 0001732c
- 沒有有意義的回傳值：唯一出口是 0x17355 在 input step 回傳 −1 時 JZ 到 fd2_field_command_menu_loop 的尾段 0x16FDD（ADD ESP,0x20、POP EDI／ESI／EBX、RET，框架形狀相同），EAX 是 fd2_close_settings_dialog_with_slide 留下的值。依據：0001734a, 00017352, 00017355, 00016fdd-00016fe3

## 手寫組語函式
- 否：入口是 `PUSH 0x3c` 加 `CALL __CHK` 的編譯器序言，PUSH EBX／ESI／EDI 與 `SUB ESP,0x20` 配置框架，以編譯器內嵌的 REP MOVSD 初始化區域陣列、SETZ／SETNZ 取布林，cdecl 呼叫後 `ADD ESP` 清除，並與呼叫者共用編譯器產生的尾段 0x16FDD。依據：0001728c, 00017291, 00017296-00017299, 000172aa, 000172b8, 000172cd, 00017329, 00017355

## 時序敏感
- 否：本函式每輪只重算 4 個精靈組編號、呼叫滑入與滑出動畫各一次並等待按鍵確認，迴圈次數由使用者按鍵決定；畫格動畫的時序在 fd2_open_settings_dialog_with_slide／fd2_close_settings_dialog_with_slide 內，本函式沒有每畫格執行的程式。依據：000172c4-00017318, 00017324, 0001732c-00017340, 0001734a

## 計算類函式
- 否：只依 4 個開關旗標選精靈組、切換旗標並以 AIL_set_sequence_volume 調整 BGM 音量，不計算遊戲數值。依據：000172c4-00017318, 0001735b-000173e2

## 痕跡候選
- 方向槽停用旗標陣列（框架 −0x2C）由全為 0 的範本 0x53F02 複製後本函式不再寫入，傳給三個 callee 時 4 項恆為 0，callee 的停用路徑從本呼叫者走不到。依據：000172b3, 000172b8, 0001731c, 0001732c, 00017342
- 精靈組陣列（框架 −0x1C）由範本 0x51EAF 複製的 4 個值在第一次讀取前就被 0x172D6～0x17318 全部覆寫，複製的值沒有人讀。依據：000172a5, 000172aa, 000172d6, 000172ec, 00017302, 00017318

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 16 byte 的 int32[4] 角落精靈組編號陣列（0 上 BGM、1 左音效、2 右速度、3 下地形資訊）：位址以第 1 個參數傳給 fd2_open_settings_dialog_with_slide（0x1731F `LEA EAX,[ESP+0x14]`）、fd2_settings_menu_input_step（0x1732F `LEA EBX,[ESP+0x14]`）與 fd2_close_settings_dialog_with_slide（0x17345 `LEA EAX,[ESP+0x14]`）；0x172A1 `LEA EDI,[ESP+0x10]` 是範本複製的目的。依據：000172a1, 0001731f, 00017324, 0001732f, 00017334, 00017345, 0001734a
- 框架 −0x2C 起 16 byte 的 int32[4] 方向槽停用旗標陣列：0x172B1 `MOV EDI,ESP` 是範本複製的目的，位址以第 2 個參數傳給 fd2_open_settings_dialog_with_slide（0x1731C `MOV EAX,ESP`）、fd2_settings_menu_input_step（0x1732C `MOV EBX,ESP`）與 fd2_close_settings_dialog_with_slide（0x17342 `MOV EAX,ESP`），此時 ESP 皆為入口 −0x2C。依據：000172b1, 0001731c, 0001731e, 00017324, 0001732c, 0001732e, 00017334, 00017342, 00017344, 0001734a
