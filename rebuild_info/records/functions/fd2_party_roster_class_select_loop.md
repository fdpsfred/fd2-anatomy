# fd2_party_roster_class_select_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者 0x2F327 以 `ADD ESP,0xC` 清除）：候選角色的人數，存在 EDI；以第 1 個參數傳給 fd2_render_party_roster_with_item_stat_preview，減 1 當游標的下限停止點。依據：0002e8dd, 0002e98c, 0002e9cb, 0002ea1d, 0002f32c
- 第 2 個堆疊參數（入口 ESP +8）：候選角色索引 byte 陣列的位址（呼叫者 0x2F321 以 `LEA EAX,[ESP+0x4]` 傳自己框架內的陣列），只原樣以第 2 個參數傳給 fd2_render_party_roster_with_item_stat_preview。依據：0002e988, 0002ea19, 0002f321
- 第 3 個堆疊參數（入口 ESP +0xC）：預覽道具的道具編號，存在 EBP；只原樣以第 3 個參數傳給 fd2_render_party_roster_with_item_stat_preview。依據：0002e8e1, 0002e987, 0002ea18, 0002f31c
- 回傳值 EAX：結果碼，1 是按 Enter 或空白鍵確認、−1 是按 Esc 取消；由 ESI 在共用尾段 0x2D3F8 的 `MOV EAX,ESI` 帶回，選中的候選留在 `data_fd2_ui_menu_cursor_idx`。依據：0002ea72, 0002ea7e, 0002ea8b, 0002d3f8, 0002f340, 0002f34d

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除，結尾以 JMP 進另一函式的相同暫存器恢復序列，是編譯器的尾段合併。依據：0002e8cf-0002e8dc, 0002ea8b, 0002d3f8-0002d3fe

## 時序敏感
- 否：滑入只是 6 圈呼叫 fd2_slide_panel_down_step，每格耗時由 callee 決定；輸入迴圈每圈阻塞在 fd2_wait_input_with_chapter_dialog_blink 等按鍵，按鍵後的處理只是一次性的音效、捲動動畫與重畫呼叫；沒有直接存取硬體。依據：0002e99c-0002e9ba, 0002e9bc-0002ea85

## 計算類函式
- 否：運算只有面板起始列 = 畫格×0xD + 0x70、游標與捲動位移的加減與比較，不計算遊戲數值。依據：0002e9a8-0002e9ab, 0002e9ec-0002ea08, 0002ea48-0002ea61

## 痕跡候選
- 三次 malloc 的回傳值都直接存入全域，沒有檢查是否為 NULL；本函式也不釋放這三個緩衝區。依據：0002e8f4, 0002e906, 0002e918
- 結尾 JMP 0x2D3F8 跳進 fd2_load_chapter_shop_item_ids 本體內的 `MOV EAX,ESI` 與暫存器恢復序列，沒有自己的尾段。依據：0002ea8b, 0002d3f8

## 只以位址傳出的堆疊實體
- 無：函式沒有區域變數，也沒有把任何自己框架內的堆疊位址傳給 callee；第 2 個參數是呼叫者的位址，只原樣轉傳。依據：0002e8cf-0002ea8b
