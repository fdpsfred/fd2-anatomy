# fd2_ai_seek_optimal_position

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 `ADD ESP,0x8` 清除）：要移動的角色在 `runtime_char` 陣列中的索引，乘 0x50 取角色紀錄（`pos_x`、`pos_y`、`char_id`、`job_id`），並傳給 fd2_check_char_is_flying、fd2_pan_cursor_to_char 與 fd2_ai_walk_to_target_tile（第 3 個參數）。依據：00014134, 00014157, 000141ff, 0001420f, 00013b0c
- 第 2 個堆疊參數（入口 ESP +8）：隊伍選擇旗標（呼叫者 fd2_enemy_turn_action_dispatcher 推入 EDI），原樣傳給 fd2_mark_opposing_unit_tiles 與 fd2_ai_walk_to_target_tile 的第 4 個參數，本函式不判斷它的值。依據：00013b05, 00014185, 0001420b
- 回傳值 EAX：fd2_ai_walk_to_target_tile 回傳非 0 時為 1；尋路回傳 0xFF、找到的格就是起點，或走動回傳 0 時為 0；呼叫者只以 TEST EAX,EAX 判斷。依據：000141cd, 000141f3, 00014221, 00014230, 00013b0f

## 手寫組語函式
- 否：入口是 `PUSH 0x44` 加 `CALL __CHK` 的編譯器序言，保存 EBX、ESI、EDI、EBP 後以一般的 cdecl 呼叫與 `ADD ESP` 清除，收尾以 JMP 跳到共用的 0x10B46 尾段。依據：00014121, 00014126, 0001412b-0001412f, 00014232

## 時序敏感
- 否：本身只選移動消耗列、做一次尋路與座標比較，沒有迴圈也不直接存取硬體；走動動畫的時序在 fd2_ai_walk_to_target_tile 之內。依據：00014121-00014232

## 計算類函式
- 否：只依職業、狀態與角色編號選移動消耗列，再把尋路結果交給走動函式，不自行計算遊戲數值。依據：00014153-0001417b, 000141b0, 00014215

## 痕跡候選
- 函式本體的 0x14230（`MOV EAX,EBP` 加 JMP 共用尾段）也被 fd2_apply_damage_and_award_xp 以 ESP 為入口 −0x18 跳入（0x1C8AA 的 JL 與 0x1C8E8 的 JMP），當作共用的回傳尾段。依據：00014230, 00014232
- 兩個出口都以 JMP 跳到 fd2_noop_stub_b43 的第二入口 0x10B46 做堆疊還原與返回。依據：000141cf, 00014232
- 推給 fd2_pathfind_to_destination 的目的地座標 (0, 0) 在模式 2 下只用於起點檢查（0x4E268），鄰格步驟改走 fd2_pathfind_record_destination_xy，找到的格是 0x1C 步內最後一個被記錄、格旗標有 0x40 的可到達格。依據：0001419d-000141a1, 000141b0
- 角色站在 (0, 0) 時，fd2_pathfind_to_destination 的起點檢查（0x4E268 呼叫 0x4E401）與目的地 (0, 0) 相符，把最佳長度設成 0；之後沒有找到格旗標 0x40 的格時回傳 0 而不是 0xFF，框架 −0x14 的輸出緩衝區沒有被寫過，本函式在 0x141E2、0x141E7 讀到未設定的堆疊內容當目的地。依據：0001419f-000141a1, 000141b8, 000141e2, 000141e7, 0004e261, 0004e268

## 只以位址傳出的堆疊實體
- 框架 −0x14 起 4 byte（`SUB ESP,0x8` 配置區域的後 4 byte）的路徑輸出緩衝區：位址以第 5 個參數傳給 fd2_pathfind_to_destination（0x141A3 `LEA EAX,[ESP+0x18]`），模式 2 下由 fd2_pathfind_record_destination_xy 寫入 +0 x、+1 y，本函式在 0x141E2、0x141E7 讀回當目的地座標。依據：0001412f, 000141a3, 000141a7, 000141b0, 000141e2, 000141e7
