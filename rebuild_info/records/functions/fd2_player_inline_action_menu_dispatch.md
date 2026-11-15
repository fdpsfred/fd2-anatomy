# fd2_player_inline_action_menu_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，以不帶位元組數的 RET 返回）：行動角色在 `runtime_char` 陣列中的索引，載入 EBP 後全程不變，傳給取武器、計算範圍、選單、法術、道具、攻擊演出、掉落、休息與標記已行動的每個 callee，並乘 0x50 加 0x53A45 的基底得角色紀錄（讀 +0x27 沉默、+0x21 等級、+0x20 職業）。依據：00018da0, 00018dd0, 00018ea7-00018eb7, 00018fbb, 00018fe9, 0001900e, 00019055, 00019081, 0001908a, 00019093, 000190ab
- 第 2 個堆疊參數（入口 ESP +8）：指向呼叫者框架內 4 個 int32 選項停用旗標的指標（第 0～3 項依序是攻擊、法術、道具、待機，非 0 表示停用）；本函式先把第 0 項清 0，沒有武器或武器範圍內沒有敵人時設第 0 項為 1，背包沒有非空格時設第 2 項、沒有已學法術或沉默時設第 1 項，再以第 2 個參數傳給三個選單 callee、以第 1 個參數傳給 fd2_count_active_menu_items_until_zero。依據：00018db7, 00018dbe, 00018de5, 00018e38, 00018e4c, 00018e5b, 00018e83, 00018ea0, 00018ec8, 00018ecf, 00018ede, 00018ef8
- 第 3 個堆疊參數（入口 ESP +0xC）：本回合是否已經移動的旗標，只在待機分支讀取；為 0 時先呼叫 fd2_ai_pass_turn_with_heal 休息回復。依據：00019077, 0001907f, 00019082
- 回傳值 EAX：−1 表示在行動選單按 Esc，0 表示選攻擊目標、法術清單或道具選單時取消（呼叫者重開本選單），1 表示已執行攻擊、法術、道具或待機。依據：00018f1b, 00018fac, 0001909c, 000190a1

## 手寫組語函式
- 否：入口是 `PUSH 0xB0` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 Watcom 的暫存器保存，REP MOVSD 是結構複製的編譯器寫法。依據：00018d8c-00018d9a, 00018db5, 000190a1-000190ab

## 時序敏感
- 否：本身只做選單停用判斷與分派，等待輸入與畫面動畫都在 callee 內；兩個輪詢迴圈只是重複呼叫 callee 直到有結果，迴圈本身的指令數不影響畫格時序。依據：00018ede-00018ef6, 0001900e-00019019, 00019055-00019060

## 計算類函式
- 否：唯一的數值運算是法術分支把 `data_fd2_battle_pending_xp_credit` 以有號除法除以等級（職業編號大於 8 時加 0x1E），輸入只有等級與職業兩個 byte，其餘是選單分派。依據：00019029-00019045

## 痕跡候選
- fd2_find_char_at_cursor_pos 的回傳值（沒有角色時為 −1）不經檢查就以第 2 個參數傳給 fd2_face_char_toward_target 與 fd2_play_full_combat_cinematic。依據：00018fb3, 00018fb8, 00018fba, 00018fc4

## 只以位址傳出的堆疊實體
- 框架 −0x30 起 0x10 byte 的 int32[4] 選單精靈組編號陣列（由 0x51ED5 的範本以 REP MOVSD 複製，值 0、1、2、3）：位址以第 1 個參數傳給 fd2_open_settings_dialog_with_slide、fd2_settings_menu_input_step 與 fd2_close_settings_dialog_with_slide。依據：00018dac, 00018db5, 00018e62, 00018e67, 00018ee5, 00018eea, 00018eff, 00018f04
- 框架 −0x94 起的掉落紀錄區塊（`SUB ESP,0x84` 配置區域的開頭，到 −0x30 的選單陣列之前共 0x64 byte）：0x18FD3 `MOV EAX,ESP`（此時 ESP 為入口 −0x94）以第 1 個參數傳給 fd2_collect_pending_death_drops 填入每筆 3 byte 的掉落紀錄，0x18FE5 `MOV EAX,ESP` 再以第 3 個參數傳給 fd2_process_battle_drop_entries，筆數是前者的回傳值（EBX）。依據：00018d9a, 00018fd3, 00018fd5, 00018fd6, 00018fdb, 00018fe5, 00018fe7, 00018fea
