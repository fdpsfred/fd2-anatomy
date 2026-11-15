# fd2_run_sell_item_menu

判斷者：agent

## 參數
- 無：函式不讀任何入口 ESP +k 的堆疊位置，EBX、ESI、EDI 在入口推入保存後都先重新賦值才使用，RET 不帶位元組數；沒有回傳值的用途，離開時 EAX 是 0x2F71B 呼叫 fd2_close_intro_dialog_with_slide_out 後留下的值。依據：0002f64c-0002f64f, 0002f652, 0002f654, 0002f719, 0002f729, 0002f73b, 0002f87c-0002f882

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與編譯器的乘除法編碼。依據：0002f642, 0002f647, 0002f7c4-0002f7d3

## 時序敏感
- 否：本身沒有逐畫格的繪圖或等待迴圈，只依選人、選道具、確認三個 callee 的輸入結果分支，動畫與等待都在 callee 內。依據：0002f70a-0002f877

## 計算類函式
- 否：唯一的數值計算是賣價 = 道具價格 × 3 ÷ 4，輸入只是道具編號，其餘是選單流程與背包格篩選。依據：0002f7be-0002f7d6

## 痕跡候選
- 函式尾段 0x2F881（POP EBX、RET）被 fd2_run_equip_member_menu 的 0x2F8A7 `JZ 0x2F881` 跳進，是兩個函式共用的收尾。依據：0002f881, 0002f882
- 背包為空時以 `PUSH EBX`（此時 EBX = 0）而不是立即數當 fd2_paint_portrait_to_dialog_area 的畫格參數。依據：0002f68a, 0002f6f2

## 只以位址傳出的堆疊實體
- 框架 −0x14 起 8 byte 的 uint8[8] 可賣道具 ID 陣列（由背包非空格的道具 ID 依序填入）：位址以第 2 個參數傳給 fd2_open_shop_dialog_panel（0x2F762 `LEA EAX,[ESP+0x1C]`）與 fd2_shop_menu_input_loop（0x2F778 `LEA EAX,[ESP+0x1C]`）。依據：0002f683, 0002f762, 0002f766, 0002f768, 0002f778, 0002f77c, 0002f77e
