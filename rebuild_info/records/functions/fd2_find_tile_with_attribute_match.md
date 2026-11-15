# fd2_find_tile_with_attribute_match

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫，呼叫者以 `ADD ESP,0x8` 清除）：要找的格事件編號，與每格的格事件編號（fd2_read_tile_attribute_at_pos 輸出區塊 +2 word）做 32 位元相等比較；唯一呼叫者 0x13C58 推入的 EBP 同時是格事件已消耗旗標表的索引。依據：00015e03, 00015e42, 00015e53
- 第 2 個堆疊參數（入口 ESP +8）：呼叫者提供的 2 byte 輸出區塊位址，找到時 +0 寫 x、+1 寫 y（各取低 byte），找不到時不寫。依據：00015e07, 00015e57, 00015e5d
- 回傳值 EAX：找到時 0，整張地圖都沒有符合的格時 −1（0xFFFFFFFF）。依據：00015e60, 00015e67

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，雙層 for 迴圈與 cdecl 呼叫都是編譯器寫法；兩個出口以 JMP 跳到 fd2_execute_ai_physical_attack 0x15677 的相同尾段（`ADD ESP,0xc`／POP EDI、ESI、EBX／RET），是編譯器合併相同函式尾段的產物。依據：00015df3-00015e00, 00015e62, 00015e6c

## 時序敏感
- 否：只在敵方 AI 行動分派（唯一呼叫者 0x13C59）時掃描一次地圖找目標格，不在每個畫格執行，沒有直接存取硬體。依據：00015e0b-00015e6c

## 計算類函式
- 否：逐格讀格資訊並比對事件格種類與格事件編號，只回傳座標，不計算遊戲數值。依據：00015e3a-00015e5d

## 痕跡候選
- fd2_read_tile_attribute_at_pos 寫入的輸出區塊 +0 word（圖塊編號）與 +5～+7 byte 在本函式中沒有被讀取，只讀 +2 與 +4。依據：00015e42, 00015e47
- 只有一個呼叫者 fd2_enemy_turn_action_dispatcher。依據：00015df3

## 只以位址傳出的堆疊實體
- 框架 −0x18 起 8 byte（`SUB ESP,0xc` 配置區域的前 8 byte）的格資訊輸出區塊：位址由 0x15E32 `MOV EAX,ESP`（此時 ESP 為入口 −0x18）取得，以第 3 個參數傳給 fd2_read_tile_attribute_at_pos，回來後讀 +2 word 與 +4 byte。依據：00015e32, 00015e34, 00015e3a, 00015e42, 00015e47
