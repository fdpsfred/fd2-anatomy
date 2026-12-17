# fd2_item_command_menu_dispatch

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以不帶位元組數的 RET 返回）：行動角色的 `runtime_char` 陣列索引，載入 EBP 後全程保留，傳給背包選取、取道具、套用效果、標記已行動、增刪背包格與重算數值的每個 callee 當角色索引，並乘 0x50 讀該角色的 `char_id` 與 `mp_max`。依據：0001bbed, 0001bc11, 0001bce0, 0001bdba-0001bdca, 0001be44, 0001be4d, 0001bfb1, 0001bffd
- 回傳值 EAX：−1 表示沒有可用道具（不開選單）或在選單按 Esc，1 表示使用道具已執行（已標記行動），0 表示其餘情況（背包選取取消、給予、整理裝備、丟棄後），唯一呼叫者 fd2_player_inline_action_menu_dispatch 在 0 時重開選單。依據：0001bc1e, 0001bcca, 0001be56, 0001bff4, 0001bff6, 00019056

## 手寫組語函式
- 否：入口是 `PUSH 0x94` 加 `CALL __CHK` 的編譯器序言，接著保存 4 個暫存器、SUB ESP 配置框架，範本複製是編譯器內嵌的 REP MOVSD，其餘是一般 cdecl 呼叫與 ADD ESP 清除。依據：0001bbdc, 0001bbe1, 0001bbe6-0001bbea, 0001bbff, 0001bff6-0001bffd

## 時序敏感
- 否：道具指令選單的分派函式，只在玩家選「道具」時執行一次；每畫格的繪圖、輸入與游標平移都在 callee 內完成，本函式只有等待選單輸入的迴圈呼叫 fd2_settings_menu_input_step 與重開背包的外層迴圈，沒有直接存取硬體。依據：0001bc7f-0001bc95, 0001be82, 0001be85

## 計算類函式
- 否：只依選單選項分派到背包選取、目標選取、效果套用與增刪背包格，唯一的運算是 `area`+2 的疊圖模式與傳送法杖的資格比較，不計算遊戲數值。依據：0001bd0d-0001bd14, 0001bdcc-0001bdde

## 痕跡候選
- fd2_select_first_enabled_menu_slot 的 EAX 在 0x1BC65 呼叫後不被讀取（下一條是 ADD ESP 與 LEA EAX）。依據：0001bc65, 0001bc6a, 0001bc6d
- 交換分支呼叫 fd2_add_item_to_inventory 兩次（0x1BF88 給對象、0x1BF9F 給給予者）都不檢查回傳值。依據：0001bf88, 0001bf8d, 0001bf9f, 0001bfa4
- 傳送法杖的資格檢查讀使用者的 +0x46 `mp_max` 與 0x14 比較，不是 +0x44 `mp_current`，本函式也不扣除 MP。依據：0001bdd5, 0001bdd9, 0001bddc
- 傳送法杖的使用者資格（希爾法、`mp_max`）在第一次目標選取與第二次 fd2_compute_aoe_targets 之後才檢查：不合格的使用者仍要先選完被傳送的對象，接著才被當成取消、游標移回使用者重開背包，沒有任何提示。依據：0001bd54, 0001bd82, 0001bdb1, 0001bdba-0001bdde, 0001be32, 0001be60
- 目標選取模式與隊伍篩選值讀道具表項 +0x15（`item_effect` 的 `player_target_side`）。依據：0001bd24, 0001bd4f, 0001bd76

## 只以位址傳出的堆疊實體
- 框架 −0x44 起 16 byte 的 int32[4] 選單精靈組編號陣列（區域陣列 sprite_groups，初值在 0x51F05）：以第 1 個參數傳給 fd2_open_settings_dialog_with_slide、fd2_settings_menu_input_step、fd2_close_settings_dialog_with_slide。依據：0001bbf6, 0001bc72, 0001bc84, 0001bc9c
- 框架 −0x34 起 16 byte 的 int32[4] 選項停用旗標陣列（區域陣列 slot_disabled，初值在 0x53F32，0x1BC58 另寫第 1 項）：以第 1 個參數傳給 fd2_select_first_enabled_menu_slot，以第 2 個參數傳給 fd2_open_settings_dialog_with_slide、fd2_settings_menu_input_step、fd2_close_settings_dialog_with_slide。依據：0001bc06, 0001bc58, 0001bc60, 0001bc6d, 0001bc7f, 0001bc97
- 框架 −0x78 起 0x34 byte 的目標 `runtime_char` 索引 byte 陣列：以第 3 個參數傳給 fd2_compute_aoe_targets 兩次（0x1BD32、0x1BD82 `LEA EAX,[ESP+0xc]`），以第 3 個參數傳給 fd2_wait_for_action_target_input（0x1BD4B `MOV EDI,ESP`），以第 4 個參數傳給 fd2_apply_use_effect_dispatch（0x1BE37 `MOV EAX,ESP`）；0x1BDEA 另直接讀第 0 項。依據：0001bd32, 0001bd43, 0001bd4b, 0001bd54, 0001bd82, 0001bd93, 0001bdea, 0001be37, 0001be45
