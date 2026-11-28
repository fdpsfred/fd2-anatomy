# fd2_give_item_to_first_player_char

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫）：要給予的道具 ID，存進 ESI 後原樣當第 2 個參數傳給 fd2_add_item_to_inventory。依據：0001c22c, 0001c257, 0001c259

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是保存 EBX/ESI 的一般 for 迴圈、cdecl 呼叫與 `ADD ESP,0x8` 清除。依據：0001c220, 0001c225, 0001c22a, 0001c25e, 0001c266-0001c268

## 時序敏感
- 否：只走訪 `data_fd2_battle_runtime_char_count` 個角色並呼叫 fd2_add_item_to_inventory，沒有直接存取硬體，呼叫者是第 2 章與第 21 章結束的章節事件。依據：0001c235, 0001c259

## 計算類函式
- 否：只找第一個 `team` 為 2 且背包放得下的角色並放入道具，不計算遊戲數值。依據：0001c235-0001c264

## 痕跡候選
- 無。依據：0001c220

## 只以位址傳出的堆疊實體
- 無。依據：0001c220-0001c268
