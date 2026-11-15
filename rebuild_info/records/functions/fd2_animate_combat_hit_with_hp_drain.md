# fd2_animate_combat_hit_with_hp_drain

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，經共用尾段 0x1317D 返回）：攻擊方在 `runtime_char` 陣列中的索引，用來找已裝備武器（fd2_find_equipped_item_by_kind 類別 0、fd2_get_inventory_slot_item_id），並以第 1 個參數傳給 fd2_execute_attack_damage_calculation 與 fd2_animate_attack_hit_sequence。依據：0001e88b, 0001e898, 0001e90e, 0001e924
- 第 2 個堆疊參數（入口 ESP +8）：防守方在 `runtime_char` 陣列中的索引，乘 0x50 加陣列基底得防守方紀錄以讀 +0x40 HP 與 +0x42 最大 HP，並以第 2 個參數傳給 fd2_execute_attack_damage_calculation 與 fd2_animate_attack_hit_sequence。依據：0001e873-0001e887, 0001e8ec, 0001e8f4, 0001e90a, 0001e920
- 第 3 個堆疊參數（入口 ESP +0xC）：指向呼叫者 HP 條面板座標的指標，+0 是 x、+4 是 y（各 int32），HP 條第 0 段畫在 (y+6)×0x140 + x + 7 + 0xA0000。依據：0001e867, 0001e948-0001e962
- 回傳值 EAX：最後一次 fd2_execute_attack_damage_calculation 回傳的防守方攻擊後 HP；防守方倒下時為 0。依據：0001e91c, 0001e978, 0001e97d, 0001e983

## 手寫組語函式
- 否：入口是 `PUSH 0x2C` 加 `CALL __CHK` 的編譯器序言，保存暫存器與 `SUB ESP,0xC` 後以 cdecl 呼叫 callee、`ADD ESP` 清除，有號除法前的 SAR 31 與跳到共用結尾 0x1317D 都是 Watcom 從 C 產生的寫法。依據：0001e856, 0001e85b, 0001e864, 0001e8ca, 0001e987

## 時序敏感
- 是：扣血動畫逐段呼叫 fd2_render_combat_hp_bar_segments 畫 VGA 畫面上的 HP 條並以 fd2_delay_ms(8) 等待，段數由 HP 變化決定，動畫長度是遊戲可觀察時序；每回合也呼叫攻擊命中動畫 fd2_animate_attack_hit_sequence。依據：0001e928, 0001e93e-0001e976

## 計算類函式
- 否：本函式只決定攻擊次數（武器 special_type 3 或亂數 % 100 < 3 時打兩下）並把 HP 換算成 HP 條段數，傷害數值由 fd2_execute_attack_damage_calculation 計算；段數只影響畫面，輸入空間小。依據：0001e8ad-0001e8d4, 0001e8fb-0001e908, 0001e930-0001e93b

## 痕跡候選
- 無。依據：0001e856

## 只以位址傳出的堆疊實體
- 無：框架 −0x1C～−0x11 只有三個 int32 純量（最大 HP、攻擊前 HP 暫存兼攻擊後 HP、剩餘攻擊次數），沒有把堆疊位址傳給 callee。依據：0001e864, 0001e86b, 0001e8f0, 0001e8f8
