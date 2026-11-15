# fd2_shop_menu_input_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 `ADD ESP,0xC` 清除）：道具清單的道具數，算出最後一項索引（−1）與往下一列的界限（−2），並以第 1 個參數傳給 fd2_render_shop_item_grid。依據：0002df78, 0002df91, 0002e06b, 0002dfe6
- 第 2 個堆疊參數（入口 ESP +8）：道具編號的 byte 陣列指標，本函式不解參考，只以第 2 個參數傳給 fd2_render_shop_item_grid。依據：0002df7c, 0002dfe5
- 第 3 個堆疊參數（入口 ESP +0xC）：賣出模式旗標，只取低 8 位元以第 5 個參數傳給 fd2_render_shop_item_grid。依據：0002dfd4, 0002dfd9
- 回傳值 EAX：1 表示以 Enter 或 Space 確定、−1 表示以 Esc 取消；游標位置留在 `data_fd2_ui_menu_cursor_idx`。依據：0002e09e, 0002e0aa, 0002e0b7

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、比較與分支。依據：0002df6b, 0002df70, 0002e0b9-0002e0bc

## 時序敏感
- 否：每次迴圈都阻塞在 fd2_wait_input_with_chapter_dialog_blink 等按鍵，本體只做少量比較與加減，畫格與動畫的時間由 callee 決定。依據：0002df84, 0002e0b1

## 計算類函式
- 否：只依掃描碼移動選單游標與捲動位移並重畫，不計算遊戲數值。依據：0002df8c-0002e0aa

## 痕跡候選
- 無。依據：0002df6b

## 只以位址傳出的堆疊實體
- 無。依據：0002df6b
