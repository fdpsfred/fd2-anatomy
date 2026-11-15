# fd2_draw_spell_selection_list

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 `ADD ESP,0xc` 清除）：施法者的 `runtime_char` 陣列索引，原樣以第 1 個參數傳給 fd2_build_usable_spell_list。依據：0001cf01, 0001cf05
- 第 2 個堆疊參數（入口 ESP +8）：以選取顏色 0xC9 顯示的清單索引，其餘格用 0xCD；呼叫者傳 −1 表示沒有選取格（0x17C3E、0x1D086），或傳選單游標 data_fd2_ui_menu_cursor_idx（0x1D532）。依據：0001cfd7, 0001cfdc, 0001cfe0, 0001cfe6
- 第 3 個堆疊參數（入口 ESP +0xC）：繪製目的緩衝區（列距 0x140）的起點位址，每格加上欄 x 起點 EBX 後當格的基底。依據：0001cf26, 0001cf2a
- 沒有回傳值：迴圈結束時以 JGE 跳進 fd2_display_dialog_scene 的共用尾段 0x15309（`ADD ESP,0x24`、POP EBP/EDI/ESI/EBX、RET），不設定 EAX。依據：0001cfa4, 0001cfa8, 00015309

## 手寫組語函式
- 否：入口是 `PUSH 0x5c` 加 `CALL __CHK` 的編譯器序言，有號除法用 Watcom 的 SAR/SHL/SBB 與 IDIV 編碼，結尾與其他函式共用相同框架的尾段，都是編譯器產物。依據：0001ceed, 0001cef2, 0001cfb2-0001cfcf, 0001cfa8

## 時序敏感
- 否：只把法術名稱、MP 圖示與 MP 數字畫到緩衝區，傳給 fd2_display_dialog_scene 的眨眼旗標為 0，沒有等待或直接存取硬體。依據：0001cf18, 0001cf4a, 0001cf72, 0001cf9b

## 計算類函式
- 否：只計算清單版面座標（欄 ×100 + 0x12、列 ×0x16 + 0x67）並讀出 MP 消耗顯示，不計算遊戲數值。依據：0001cfae-0001cfd4, 0001cf8b

## 痕跡候選
- 無。依據：0001ceed

## 只以位址傳出的堆疊實體
- 框架 −0x34 起 0x20 byte 的法術 ID 陣列（每項 1 byte，`SUB ESP,0x24` 配置區域的前 0x20 byte）：0x1CEFE `MOV EAX,ESP` 取位址（此時 ESP 為入口 −0x34），以第 2 個參數傳給 fd2_build_usable_spell_list 填入已學法術 ID；之後本函式以 ESI 索引讀出。依據：0001cefb, 0001cefe, 0001cf00, 0001cf05, 0001cf39, 0001cf7a
