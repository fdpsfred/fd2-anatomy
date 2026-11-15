# fd2_revive_member_select_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者 0x30E90 以 `ADD ESP,8` 清除）：候選角色人數，寫入 `data_fd2_ui_menu_visible_item_count`、以第 1 個參數傳給 fd2_render_promote_members_grid，並以 count−1 當游標下移的上限。依據：00030c30, 00030cb3, 00030ce7, 00030d6d, 00030e97
- 第 2 個堆疊參數（入口 ESP +8）：候選角色索引清單（uint8 陣列）的位址，寫入 `data_fd2_ui_menu_candidate_array_ptr` 並以第 4 個參數傳給 fd2_render_promote_members_grid。依據：00030c34, 00030cad, 00030cda, 00030d51
- 回傳值 EAX：結果碼，Enter 或空白鍵為 1（選定位置留在 `data_fd2_ui_menu_cursor_idx`）、Esc 為 −1，由 ESI 經 0x2D3F8 共用尾段的 MOV EAX,ESI 傳回。依據：00030da5, 00030db1, 00030dbe, 0002d3f8

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除、for 迴圈與 do-while 按鍵迴圈，結尾 JMP 到另一函式的相同結尾序列是 Watcom 的尾段共用。依據：00030c22-00030c2f, 00030cf0-00030d15, 00030dbe

## 時序敏感
- 否：沒有直接存取硬體或計時，等待按鍵、滑入與捲動動畫的耗時都由 callee 決定；本體只有推參數、更新游標與捲動位移的少量指令。依據：00030d0a, 00030d19, 00030d4c, 00030d94

## 計算類函式
- 否：只做游標與捲動位移的加減比較、面板起始列 = 畫格×0xD + 0x70 與位址計算，不計算遊戲數值。依據：00030d03-00030d06, 00030d33-00030d46, 00030d78-00030d8e

## 痕跡候選
- 三次 malloc 的回傳值都直接存入全域，沒有檢查是否為 NULL；三個緩衝區在本函式內不釋放。依據：00030c47, 00030c59, 00030c6b

## 只以位址傳出的堆疊實體
- 無：函式沒有區域變數，也沒有把任何堆疊位址傳給 callee。依據：00030c22-00030dbe
