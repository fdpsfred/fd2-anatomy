# fd2_check_can_default_attack_target

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者以 ADD ESP,0xC 清除）：要判斷的角色的 `runtime_char` 陣列索引，讀它的麻痺旗標、座標，並傳給 fd2_find_equipped_item_by_kind 與 fd2_get_inventory_slot_item_id。依據：0001deca, 0001df20, 0001df32, 0001449b
- 第 2 個堆疊參數（入口 ESP +8）：目標格的 X 座標，減去角色 `pos_x` 後取絕對值。依據：0001def3, 0001def7
- 第 3 個堆疊參數（入口 ESP +0xC）：目標格的 Y 座標，減去角色 `pos_y` 後取絕對值。依據：0001df08, 0001df0c
- 回傳值 EAX：角色未麻痺、與目標格曼哈頓距離為 1、裝備武器且武器 `range_min` 不超過 1 時為 1，否則為 −1。依據：0001dee8, 0001df2f, 0001df50

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其後保存 EBX、ESI，其餘是一般的堆疊參數呼叫與 ADD ESP 清除。依據：0001debe-0001dec9, 0001deed-0001deef, 0001df55-0001df57

## 時序敏感
- 否：沒有迴圈、沒有硬體存取，只讀角色欄位並呼叫三個存取函式與 abs。依據：0001debe-0001df57

## 計算類函式
- 否：只做布林條件判斷（麻痺、相鄰、武器射程），不計算遊戲數值。依據：0001dee0-0001df50

## 痕跡候選
- 無。依據：0001debe

## 只以位址傳出的堆疊實體
- 無。依據：0001debe-0001df57
