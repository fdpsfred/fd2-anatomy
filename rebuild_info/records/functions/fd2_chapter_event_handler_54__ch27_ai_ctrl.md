# fd2_chapter_event_handler_54__ch27_ai_ctrl

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，事件處理表 0x51B91 第 0x54 項經呼叫者間接呼叫的統一單參數 cdecl 呼叫、呼叫者清除）：事件參數，本體與借用的共用尾段都不讀它。依據：000360c0-000360d3, 00034f37-00034f41

## 手寫組語函式
- 否：入口是 `PUSH 0x10` 加 `CALL __CHK` 的編譯器序言，推 AI 類別 0 與 `data_fd2_battle_party_member_count` − 1 後 JMP 進 fd2_chapter_event_handler_12__ch15_dialog_with_state 的共用尾段（推起始索引、CALL、ADD ESP,0xC、RET），是編譯器合併相同尾段的產物。依據：000360c0, 000360c5, 000360ca-000360d3, 00034f37, 00034f39, 00034f3e, 00034f41

## 時序敏感
- 否：只呼叫一次 fd2_set_combat_aux_block_byte_d_low4_for_char_range，沒有迴圈、沒有直接存取硬體。依據：000360ca-000360d3, 00034f39

## 計算類函式
- 否：唯一的運算是把 `data_fd2_battle_party_member_count` 減 1 當範圍結束索引，不計算遊戲數值。依據：000360cc, 000360d1, 000360d2

## 痕跡候選
- 結束索引取 `data_fd2_battle_party_member_count` − 1，起始索引固定 0x10：成員數不超過 0x10 時結束索引小於起始索引，callee 的有號比較 JLE 讓迴圈一次都不執行。依據：000360cc, 000360d1, 000360d2, 00034f37, 000341d4, 000341d6

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：000360c0-000360d3
