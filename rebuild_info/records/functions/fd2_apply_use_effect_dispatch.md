# fd2_apply_use_effect_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，以不帶位元組數的 RET 返回）：使用者（持有道具、施放效果者）的 `runtime_char` 索引，用來取背包格的道具編號，並當各效果 callee 的施法者參數、fd2_remove_inventory_slot_at 的單位與 fd2_process_battle_drop_entries 的掉落接收者。依據：00020c9d, 00020ca4, 00020d2b, 00020d32, 0002106b, 00021072, 00021081
- 第 2 個堆疊參數（入口 ESP +8）：要使用的道具所在背包格索引，傳給 fd2_get_inventory_slot_item_id 取道具編號，消耗道具的效果再傳給 fd2_remove_inventory_slot_at 或 fd2_apply_item_stat_modifier_with_anim 移除該格。依據：00020c96, 00020ca4, 00020d24, 00020d32, 00020d61, 00020d72
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，轉給各效果 callee 當目標數，並當效果 0xB 與 0x14／0x18 逐目標迴圈的有號上限。依據：00020cd2, 00020e0f, 00020e16, 00020fb7, 00020fbe
- 第 4 個堆疊參數（入口 ESP +0x10）：目標的 `runtime_char` 索引 byte 陣列位址，載入 EBP 後轉給各效果 callee，並在迴圈中逐項讀出、在效果 0x13 讀第 0 項。依據：00020c80, 00020e18, 00020f0f, 00020fc4
- 沒有回傳值：最後呼叫 fd2_process_battle_drop_entries 後 ADD ESP、POP 四個暫存器、RET，EAX 是 callee 留下的值，本函式沒有設定結果。依據：00021072-00021081

## 手寫組語函式
- 否：入口是 `PUSH 0x9C` 加 `CALL __CHK` 的編譯器序言，主體是以 CMP／JNZ 串成的效果代碼比較鏈與一般 cdecl 呼叫，共用的推入序列以 JMP 合併是 Watcom 的尾段合併。依據：00020c6f-00020c7d, 00020cc3-00020ccb, 00020d6a

## 時序敏感
- 否：只依道具的使用效果代碼分派到各效果函式並做收尾，本身沒有逐畫格的繪圖或解碼迴圈；兩個逐目標迴圈每項只呼叫 callee，指令數不影響演出時序。依據：00020c6f-00021081

## 計算類函式
- 否：本函式不計算遊戲數值，回復量、傷害與屬性增加都由 callee 計算；本身只把表項 +0xF 的參數原樣轉傳，效果 0x13 只保存並寫回 +0x3C 的 byte。依據：00020cb5, 00020f25, 00020f57

## 痕跡候選
- 無。依據：00020c6f

## 只以位址傳出的堆疊實體
- 框架 −0x7C 起 0x64 byte（`SUB ESP,0x6C` 配置區的低端，到框架 −0x18 的保存值之前）的掉落紀錄緩衝區（每筆 3 byte）：位址以 0x21055 `MOV EAX,ESP`（此時 ESP 為入口 −0x7C）當第 1 個參數傳給 fd2_collect_pending_death_drops 填入，再以 0x21067 `MOV EAX,ESP` 當第 3 個參數傳給 fd2_process_battle_drop_entries 處理。依據：00021055, 00021057, 00021058, 00021067, 00021069, 00021072
