# fd2_execute_attack_damage_calculation

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫，呼叫者清除）：攻擊方在 `runtime_char` 陣列中的索引，乘 0x50 加上陣列基底得攻擊方紀錄（EDI），也原樣傳給 fd2_find_equipped_item_by_kind、fd2_get_inventory_slot_item_id 與 fd2_check_char_status_immunity。依據：0001ece1, 0001ecf5, 0001ed50, 0001ed5d, 0001ed7e
- 第 2 個堆疊參數（入口 ESP +8）：防守方在 `runtime_char` 陣列中的索引，乘 0x50 加上陣列基底得防守方紀錄（ESI），也傳給 fd2_check_char_status_immunity；本函式改寫防守方的 +0x40 HP 與（中毒時）+0x25 中毒值。依據：0001ecf8, 0001ed06, 0001edc3, 0001ee5d, 0001efce
- 回傳值 EAX：防守方在這次攻擊後的 HP（未命中時是原 HP，命中時是扣傷並截到 0 的值），與寫回 runtime_char +0x40 的值相同。依據：0001efca, 0001efce, 0001f041, 0001f045

## 手寫組語函式
- 否：入口是 `PUSH 0x58` 加 `CALL __CHK` 的編譯器序言，有號除法都帶 SAR 31 符號擴展，結尾以 JMP 共用 0x111B2 的編譯器尾段（ADD ESP,0x38、還原暫存器、RET）。依據：0001ecc7, 0001eccc, 0001edba, 0001f045

## 時序敏感
- 否：沒有迴圈；中毒與暴擊的色盤閃爍時間由 fd2_delay_ms 的毫秒數決定，與本函式的指令數無關，函式每次攻擊只執行一次，不是每畫格執行。依據：0001ee60-0001eeb9, 0001eefb-0001ef5a

## 計算類函式
- 是：計算物理攻擊的地形修正、暴擊率、中毒、命中骰、傷害（(AP−DP)×9/10 加亂數浮動）、扣血與經驗值，輸入包含兩個單位的能力值、武器特效、地形與亂數狀態，輸入空間大。依據：0001eda7, 0001ee0c, 0001eebc-0001eed7, 0001ef6e-0001efb7, 0001efe8-0001f03c

## 痕跡候選
- fd2_find_equipped_item_by_kind 找不到已裝備武器時回傳 −1，本函式不檢查就把它當格索引傳給 fd2_get_inventory_slot_item_id，依 callee 紀錄該 callee 會讀 runtime_char +0x09（格索引 −1 乘 2 加 0xB）當道具 ID。依據：0001ed54, 0001ed5c, 0001ed61
- 武器特效只比較 4（暴擊加成）與 2（中毒），沒有處理其他特效值。依據：0001ee17, 0001ee29
- 中毒判定與寫入防守方 +0x25 發生在命中骰之前，未命中時也會中毒。依據：0001ee5d, 0001eebc, 0001eed7

## 只以位址傳出的堆疊實體
- 框架 −0x48 起 8 byte（SUB ESP,0x38 配置區域的最低 8 byte）的圖塊資訊輸出區塊：0x1ED8E `MOV EAX,ESP`（此時 ESP 為入口 −0x48）以第 3 個參數傳給 fd2_read_tile_attribute_at_pos 取攻擊方所在格，0x1EDD3 `MOV EAX,ESP` 再以第 3 個參數傳給同一 callee 取防守方所在格；呼叫後各讀回 +5 byte 當地形修正表索引。依據：0001ed8e, 0001ed90, 0001ed9a, 0001eda2, 0001edd3, 0001edd5, 0001eddf, 0001ede7
