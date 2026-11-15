# fd2_set_runtime_char_evade

判斷者：agent

## 參數
- EDI（進入者留下的暫存器）：角色紀錄指標，fd2_recompute_runtime_char_total_stats 進入時是 `data_fd2_shared_menu_party_roster_buffer_ptr` 名冊緩衝區的第 slot_idx 筆，fd2_recalculate_combat_stats 進入時是 `data_fd2_battle_runtime_char_array_ptr` 陣列的第 char_idx 筆。依據：0001147e, 0001b774, 000114fb
- EAX（AX，進入者留下的暫存器）：要寫入紀錄 +0x4E 的閃避合計，由進入者從自己的框架讀出（0x114F7 讀框架 −0x10、0x1B834 讀框架 −0x18）。依據：000114f7, 0001b834, 000114fb
- 進入時的堆疊：進入者 `SUB ESP,0x10` 的 0x10 byte 區域與 PUSH EBX、ESI、EDI 的保存值仍在堆疊上（ESP 為進入者入口 −0x1C），由 0x114FF 的 ADD ESP,0x10 與三個 POP 釋放後 RET 回到進入者的呼叫者。依據：00011467, 0001b75d, 000114ff, 00011502, 00011503, 00011504, 00011505

## 手寫組語函式
- 否：這是編譯器把兩個 C 函式相同的結尾合併成的共用尾段，兩個進入者都有 `PUSH 0x24`、`CALL __CHK` 的編譯器序言，尾段只有一般的欄位寫入、框架釋放與 POP、RET。依據：0001145a, 0001b750, 000114fb-00011505

## 時序敏感
- 否：只寫入一個 word 並釋放框架，沒有迴圈、沒有硬體存取。依據：000114fb-00011505

## 計算類函式
- 否：本身只把進入者算好的值存進欄位，數值計算在兩個進入者裡。依據：000114fb

## 痕跡候選
- 無。依據：000114fb

## 只以位址傳出的堆疊實體
- 無：沒有把堆疊位址複製到其他暫存器或傳給任何函式。依據：000114fb-00011505
