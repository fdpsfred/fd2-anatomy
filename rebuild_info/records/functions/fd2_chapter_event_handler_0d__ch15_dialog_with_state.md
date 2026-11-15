# fd2_chapter_event_handler_0d__ch15_dialog_with_state

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：章節事件處理表 0x51B91 統一傳入的事件參數，本體完全沒有讀取；呼叫 fd2_display_dialog_scene 後以 `ADD ESP,0x24` 清掉自己推的 9 個參數，兩次呼叫 fd2_set_combat_aux_block_byte_d_low4_for_char_range 後各以 `ADD ESP,0xc` 清除，POP EBX 後以一般 RET 返回。依據：00034e90-00034f01

## 手寫組語函式
- 否：入口是 `PUSH 0x2c` 加 `CALL __CHK` 的編譯器序言，迴圈是先跳到條件判斷的 for 迴圈寫法，索引乘 0x50 用編譯器常見的 SHL 2／LEA／SHL 4 分解，cdecl 呼叫以 `ADD ESP` 清除。依據：00034e90, 00034e95, 00034ec7, 00034ecb-00034ed1, 00034ebf, 00034eef, 00034efd

## 時序敏感
- 否：本體只以固定參數顯示一次對話，再改寫兩段角色範圍的 AI 欄位，逐字輸出的節奏由 fd2_display_dialog_scene 決定，本函式不存取硬體，只在第 15 章的劇情節點由事件表觸發。依據：00034e9b-00034efd

## 計算類函式
- 否：沒有計算遊戲數值，只顯示對話段落 6，把 `runtime_char` 第 0x40～0x49 個元素的 +0x35 設成 0、+0x34 低 4 bit 設成 3，再把第 0x23～0x31 個元素的 +0x34 低 4 bit 設成 0。依據：00034eb2-00034ef8

## 痕跡候選
- 無。依據：00034e90

## 只以位址傳出的堆疊實體
- 無。依據：00034e90
