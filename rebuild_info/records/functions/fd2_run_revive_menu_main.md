# fd2_run_revive_menu_main

判斷者：agent

## 參數
- 無：函式不讀入口 ESP 以上的堆疊槽，EBX、ESI 在入口 PUSH 保存後都先重新賦值（EBX 在 0x30DDA 設為 fd2_build_dead_chars_list_for_revive 的回傳值、ESI 在 0x30EE1 載入費用），EAX 在 0x30DD2 才設定；結尾 ADD ESP,0x20、POP ESI、POP EBX、RET 不設定回傳值，唯一呼叫者 0x308BD 也不使用 EAX（src/ 宣告為 void）。依據：00030dcd, 00030dce, 00030dd2, 00030dda, 00030ee1, 00031013-00031018

## 手寫組語函式
- 否：入口是 `PUSH 0x50` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 `SHL`／`ADD` 的乘法分解。依據：00030dc3, 00030dc8, 00030ec4-00030ec9

## 時序敏感
- 否：本體只是選單流程，依序呼叫對話框、選人、確認、扣款與動畫函式；每個畫格的繪圖與等待按鍵都在 callee 內，本體每次互動只執行一次固定的指令，迴圈每輪都等使用者輸入。依據：00030dd2-0003100e

## 計算類函式
- 否：唯一的計算是價格 = 等級 × 職業費用表項（一次 IMUL）與 char_id + 1，輸入空間小，費用表的讀法與 fd2_render_promote_members_grid 相同。依據：00030ed7, 00030ee1, 00030eed

## 痕跡候選
- 無：函式有唯一呼叫者 0x308BD，每個分支都有路徑可走到（沒有死亡角色、取消選人、取消或選否、錢不夠、付款成功）；寫入 `data_fd2_dialog_last_action_value_param` 的價格在 0x30F3E 與 0x30F8E 讀回。依據：00030de1, 00030ea2, 00030ef0, 00030f2e, 00030f37, 00030f3e, 00030f44, 00030f8e

## 只以位址傳出的堆疊實體
- 框架 −0x28 起 0x20 byte（`SUB ESP,0x20` 配置的整個區域）的候選角色索引清單（uint8 陣列，每項是死亡角色在 `runtime_char` 陣列中的索引）：每輪迴圈開頭以 0x30DD2 `MOV EAX,ESP` 取位址，以第 1 個參數傳給 fd2_build_dead_chars_list_for_revive 填入；0x30E8C `MOV EAX,ESP` 再取位址，以第 2 個參數傳給 fd2_revive_member_select_loop；本體在 0x30EBE 以 `data_fd2_ui_menu_cursor_idx` 為索引讀回選中項。依據：00030dcf, 00030dd2, 00030dd4, 00030dd5, 00030e8c, 00030e8e, 00030e90, 00030ebe
