# fd2_build_dead_chars_list_for_revive

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫）：輸出緩衝區指標，從第 0 byte 起依序寫入每個死亡角色的索引（`runtime_char` 陣列索引的低 byte）；回傳 EAX 是寫入的個數（1 byte 計數零擴展）。依據：00030a0e, 00030a35, 00030a3d

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是編譯器產生的計數迴圈、cdecl 呼叫與 `ADD ESP` 清除。依據：000309ff, 00030a04, 00030a29

## 時序敏感
- 否：只走訪隊伍人數次、每次呼叫一次 byte 旗標檢查，在選單開啟時執行一次，沒有直接存取硬體。依據：00030a1a-00030a3b

## 計算類函式
- 否：只依死亡旗標收集角色索引並計數，不計算遊戲數值。依據：00030a24-00030a38

## 痕跡候選
- 寫入緩衝區前不檢查上限；唯一呼叫者 fd2_run_revive_menu_main 在 0x30DD2 傳入的是自己框架 0x20 byte 的區塊，寫入個數上限只由 data_fd2_shared_menu_party_member_count 決定。依據：00030a1b, 00030a35
- 迴圈索引 EBX 與 data_fd2_shared_menu_party_member_count 以有號 `JGE` 比較，寫進緩衝區的只是 EBX 的低 byte。依據：00030a1b, 00030a21, 00030a35

## 只以位址傳出的堆疊實體
- 無：框架只有 −0xC 的 1 byte 計數，沒有任何堆疊位址被傳出。依據：00030a0b
