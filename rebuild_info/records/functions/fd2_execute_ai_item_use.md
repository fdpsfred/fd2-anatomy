# fd2_execute_ai_item_use

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 ADD ESP,0x8 清除，以不帶位元組數的 RET 返回）：施放者（使用道具的 AI 單位）的 `runtime_char` 陣列索引，乘 0x50 取施放者紀錄讀 `pos_x`、`pos_y`，並當 fd2_get_inventory_slot_item_id、fd2_pan_cursor_to_char、fd2_face_char_toward_target、fd2_play_figani_char_intro_animation、fd2_play_rising_pre_cast_effect、fd2_apply_use_effect_dispatch 的第 1 個參數。依據：00015066, 0001506a-0001507a, 00015082, 000150b9, 0001516d, 00015194, 000151a1, 000152ef, 0001503e, 00015310
- 第 2 個堆疊參數（入口 ESP +8）：行動方的隊伍（`team`），只判斷是否為 0（`TEAM_ENEMY`）；非 0 時以道具 `target_side`（+0x11）直接當 fd2_compute_aoe_targets 的隊伍篩選值，為 0 時反轉（`target_side` 為 0 給 1、非 0 給 0）；直線型分支不使用。呼叫者 fd2_attack_action_dispatch 在 0x15004、0x15037 原樣轉傳自己的第 2 個參數。依據：0001509b, 000150a0-000150b5, 000150fb, 00015114, 00015004, 00015037
- 全域輸入：道具所在背包格 `data_fd2_battle_ai_best_item_slot`、目標格座標 0x53C37／0x53C3B（`data_fd2_battle_ai_best_item_target_x`、`data_fd2_battle_ai_best_item_target_y`），由 fd2_ai_score_item_use 事先寫好；直線型分支會把目標座標改寫成投射終點。依據：0001507c, 000150e5, 000150eb, 000151ec-0001525c, 000152e9
- 回傳值 EAX：固定為 0（0x15307 XOR EAX,EAX），src/ 寫成 `int` 並 `return 0`；兩個呼叫點都不使用。依據：00015307, 0001500b, 0001503e, 0001504b

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與暫存器保存。依據：00015055-00015063, 00015309-00015310

## 時序敏感
- 否：本身只依序呼叫演出 callee，等待都經 delay 與 fd2_wait_n_bios_ticks 以時間計算，兩個迴圈（65 步淡出、8 畫格）的次數固定，本身的指令數不影響可觀察時序。依據：0001512c-00015131, 000151be-000151db, 000152a0-000152be

## 計算類函式
- 否：唯一的數值運算是直線型投射終點的座標延伸與地圖邊界截斷，輸入只有座標與步數；主要工作是收集目標、播放演出並交給 fd2_apply_use_effect_dispatch 套用效果。依據：000151e7-00015267, 000152f0

## 痕跡候選
- 回傳值 0 沒有人使用：呼叫者在 0x1500B 直接跳到 0x1503E 清堆疊，0x1504B 以 MOV EAX,1 覆寫。依據：00015307, 0001500b, 0001504b
- 道具編號寫進 `data_fd2_ui_menu_cursor_idx`（0x53C57），同一個值隨即以 EAX 直接推給 fd2_get_item_effect_entry，本函式不再讀這個全域。依據：0001508b, 00015090
- 呼叫 fd2_play_figani_char_intro_animation 時 EDI 是 0x1511C 存入的目標數；該函式的紀錄指出它的畫格迴圈從呼叫者留在 EDI 的值開始。依據：0001511c, 00015195
- 直線型分支以目標緩衝區第 0 項當 fd2_face_char_toward_target 與 fd2_pan_cursor_to_char 的角色索引，不檢查目標數；目標數為 0 時讀到的是未初始化的框架 −0x34 byte。依據：0001511c, 00015168, 000152d8
- 0x15309 起的尾段（ADD ESP,0x24、POP EBP/EDI/ESI/EBX、RET）也被 fd2_display_dialog_scene（0x164E3 JMP）與 fd2_draw_spell_selection_list（0x1CFA8 JGE）以 ESP 為入口 −0x34 跳入共用。依據：00015309-00015310

## 只以位址傳出的堆疊實體
- 框架 −0x34 起 0x20 byte 的目標角色索引 byte 緩衝區（src/ 的 target_idxs[32]，緊接其後的 −0x14 是射程代碼 byte）：位址以第 3 個參數傳給 fd2_scan_chars_along_line_with_team_filter（0x150E0 `LEA EAX,[ESP+0x10]`）或 fd2_compute_aoe_targets（0x15103 `LEA EAX,[ESP+0xC]`）由它們填入命中角色索引，最後以第 4 個參數傳給 fd2_apply_use_effect_dispatch（0x152E5 `MOV EAX,ESP`，此時 ESP 為入口 −0x34）。依據：00015063, 000150e0, 000150f1, 00015103, 00015114, 000152e5, 000152e7, 000152f0
