# fd2_execute_ai_offensive_spell

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 ADD ESP,8 清除，本函式以不帶位元組數的 RET 返回）：施法者在 `runtime_char` 陣列中的索引，傳給 fd2_pan_cursor_to_char，並當 fd2_play_spell_cast_sequence 與處理表函式的第 1 個參數。依據：0001535c, 000153fc, 0001541b, 0001548d
- 第 2 個堆疊參數（入口 ESP +8）：施法者陣營值，只用來決定 fd2_compute_aoe_targets 的隊伍篩選值：非 0 時取 `spell_effect` +6（`target_side`）原值，為 0 時取 `target_side` 的邏輯反轉；兩個呼叫者都推入自己的第 2 個參數，與傳給 fd2_ai_score_offensive_spell 的相同。依據：00015331, 00015336, 00015338-0001534b, 00013e1a, 00014fd9
- 讀入的全域：`data_fd2_battle_ai_best_spell_id`、`data_fd2_battle_ai_best_spell_score`、`data_fd2_battle_ai_best_spell_target_x`、`data_fd2_battle_ai_best_spell_target_y`（fd2_ai_score_offensive_spell 的評估結果），掉落接收者取 `data_fd2_battle_ai_best_physical_target_idx`。依據：00015321, 0001534f, 00015375, 0001537b, 00015452
- 回傳值 EAX：分數達門檻並執行施法時為 1，`data_fd2_battle_ai_best_spell_score` 有號小於 6 時為 0；兩個呼叫者都不讀。依據：00015356, 0001547e, 00015485, 00013e21, 00014fe0

## 手寫組語函式
- 否：入口是 `PUSH 0x58` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 3 個 POP 加 RET 的收尾。依據：00015311-0001531e, 00015487-0001548d

## 時序敏感
- 否：本體沒有迴圈、不直接存取硬體，只依序呼叫游標平移、施法演出與畫面合成等函式；畫格時序由這些 callee 與 fd2_delay_ms 決定，本函式每次行動只執行一次。依據：00015311-0001548d

## 計算類函式
- 否：本體只讀評估結果與法術表欄位、組合 callee 參數，唯一的運算是 `area` 加 2 與隊伍篩選值的邏輯反轉，不計算遊戲數值。依據：00015338-0001534b, 000153aa-000153b1

## 痕跡候選
- fd2_get_spell_effect_entry 與隊伍篩選值的計算在分數門檻判斷之前執行，分數未達門檻時結果不被使用。依據：00015321-0001534b, 00015356
- 掉落接收者是 `data_fd2_battle_ai_best_physical_target_idx`，不是施法者；fd2_enemy_turn_action_dispatcher 的 0x13E1C 路徑在本函式之後才呼叫 fd2_ai_score_physical_attack（0x13E26），所以這時讀到的是先前一次物理攻擊評估留下的值。依據：00015452, 00015458, 00013e1c, 00013e26
- 以最佳法術編號 ×4 索引 `data_fd2_battle_spell_handler_table` 間接呼叫，沒有範圍檢查；表在 0x51D71 之後是章節開場與結束函式。依據：0001540f, 0001541f
- 框架 −0x1C 的掉落紀錄陣列只有 0xC byte（4 筆），fd2_collect_dead_char_drops 依其紀錄寫入筆數沒有上限，超過 4 筆會覆寫框架 −0x10 起的區域。依據：0001542e, 00015433
- 目標數同時存在 EDI 與框架 −0x10：fd2_play_spell_cast_sequence 路徑推 EDI，處理表路徑讀框架 −0x10。依據：00015386, 0001538b, 000153f5, 00015417
- 函式收尾 0x15487（ADD ESP,0x30、3 個 POP、RET）也是 fd2_chapter_26_end 在 0x2504D 跳入的共用尾段。依據：00015487, 0002504d
- 呼叫者都不讀回傳值。依據：00013e21, 00014fe0

## 只以位址傳出的堆疊實體
- 框架 −0x3C 起 0x20 byte 的目標 `runtime_char` 索引 byte 陣列：位址以第 3 個參數傳給 fd2_compute_aoe_targets 寫入（0x15370 `LEA EAX,[ESP+0xC]`，此時 ESP 為入口 −0x48），再以第 4 個參數傳給 fd2_play_spell_cast_sequence（0x153F2 `MOV EAX,ESP`，ESP 為入口 −0x3C），或以第 3 個參數傳給處理表函式（0x15414 `MOV ESI,ESP`，ESP 為入口 −0x3C）。依據：00015370, 00015374, 00015381, 000153f2, 000153f4, 00015400, 00015414, 00015416, 0001541f
- 框架 −0x1C 起 0xC byte 的掉落紀錄陣列（每筆 3 byte）：位址以第 1 個參數傳給 fd2_collect_dead_char_drops 寫入（0x1542E `LEA EAX,[ESP+0x20]`），再以第 3 個參數傳給 fd2_process_battle_drop_entries（0x1544C `LEA EAX,[ESP+0x20]`），兩處 ESP 都是入口 −0x3C。依據：0001542e, 00015433, 0001544c, 00015458
