# fd2_ai_score_item_use

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，尾段以不帶位元組數的 RET 返回）：施放者的角色索引，乘 0x50 後加到 `data_fd2_battle_runtime_char_array_ptr` 取得施放者的 `runtime_char`（座標與背包），並傳給 fd2_count_occupied_inventory_slots。依據：000156a3, 000156a7-000156b6, 000156e0, 000156e4, 0001587f
- 第 2 個堆疊參數（入口 ESP +8）：行動方的隊伍值（`enum team`，依 `data/params_battle_btl_aisc.md`；第 1 階段原本寫成「隊伍篩選的取法旗標」，改寫時依該設計紀錄更正），本函式只分是不是 `TEAM_ENEMY`：不是 0 時以道具 `target_side`（+0x11）直接當 fd2_compute_aoe_targets 的隊伍篩選值，為 0 時把它反轉（`target_side` 為 0 給 1、非 0 給 0）。呼叫者 fd2_enemy_turn_phase_team0 只對 `team` 為 0 的單位呼叫並傳 0，fd2_attack_action_dispatch 原樣轉傳自己的參數。依據：00015849, 0001584e, 0001578b, 00015854, 0001585a, 00015787, 00015860, 000157bf, 0001d902, 0001d922, 00014f1d
- 回傳值 EAX：兩條返回路徑都是 0（非空格數為 0 時 0x156F2 帶著 EAX=0 跳到尾段，正常結束時 0x15876 XOR EAX,EAX）；結果寫在全域 `data_fd2_battle_ai_best_item_score`、`data_fd2_battle_ai_best_item_target_x`、`data_fd2_battle_ai_best_item_target_y` 與 `data_fd2_battle_ai_best_item_slot`。依據：000156f0, 000156f2, 00015876, 00015808, 00015811, 0001581a, 00015823

## 手寫組語函式
- 否：入口是 `PUSH 0x78` 加 `CALL __CHK` 的編譯器序言，框架變數以 [ESP+n] 存取，呼叫全是 cdecl 推參數後 `ADD ESP` 清除。依據：0001567e, 00015683, 0001568c, 000157ba, 000157d9

## 時序敏感
- 否：AI 決策時對每格背包與每個可達格計分，只做表格查詢、tile map 標記與比較，沒有繪圖、等待或硬體存取；執行時間不影響動畫或輸入時序。依據：0001567e-0001587f

## 計算類函式
- 是：依背包道具的射程、範圍與目標陣營，對每個可達格計算 fd2_score_item_candidate 的分數並取有號最大值，輸出最佳道具格與目標格；輸入（角色配置、背包、地圖）空間大，結果決定 AI 是否使用道具。依據：000157f8, 00015800, 00015806, 00015808-00015823

## 痕跡候選
- 開頭以職業 0 呼叫 fd2_get_movement_cost_table_for_job，回傳值在 0x156A7 被覆蓋、沒有使用，該 callee 沒有副作用。依據：00015699, 0001569b, 000156a7
- 背包非空格數為 0 時 0x156F2 直接跳到尾段，不呼叫 free 釋放 0x156D4 malloc 的 0x190 byte 緩衝區。依據：000156d4, 000156f2, 0001586e
- 道具格迴圈只讀前「非空格數」格的道具編號，不檢查每格的旗標 0x80（`SLOT_EMPTY`）。依據：0001570a, 0001571a
- 第一次 fd2_compute_aoe_targets（0x1575A）的回傳值沒有使用，只用它在 tile map 上留下的範圍標記。依據：0001575a, 00015762
- 直線型分支（射程代碼 ≥ 0x10）不使用依 `target_side` 算出的 EAX 隊伍篩選值，固定以旗標 0 呼叫直線掃描。依據：0001579a, 000157b5
- 候選格座標緩衝區只有 0x190 byte（0xC8 項），fd2_collect_unmarked_tile_positions 寫入時不檢查容量。依據：000156cf, 00015766
- 回傳值恆為 0，兩個呼叫者都不讀：fd2_attack_action_dispatch 在呼叫後以 0x14F27 `MOV EAX,ESI` 覆蓋，fd2_enemy_turn_phase_team0 在呼叫後直接比較全域的分數。依據：000156f2, 00015876, 00014f1f, 00014f27, 0001d925, 0001d92d
- 開頭只把最佳分數清 0，最佳目標格與道具格三個全域不清；沒有候選的分數大於 0 時它們保留上一次評估的值。依據：0001568f, 00015806, 00015811, 0001581a, 00015823

## 只以位址傳出的堆疊實體
- 框架 −0x58 起 0x20 byte（到框架 −0x38 的非空格數槽為止）的目標角色索引 byte 緩衝區：0x157A8 `LEA EAX,[ESP+0x10]` 以第 3 個參數傳給 fd2_scan_chars_along_line_with_team_filter、0x157C7 `LEA EAX,[ESP+0xC]` 以第 3 個參數傳給 fd2_compute_aoe_targets，由它們寫入命中角色索引；0x157F0 `MOV EAX,ESP`（此時 ESP 為入口 −0x58）以第 3 個參數傳給 fd2_score_item_candidate 讀取。依據：000157a8, 000157b5, 000157c7, 000157d4, 000157f0, 000157f2, 000157f8
