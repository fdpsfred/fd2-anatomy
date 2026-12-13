# fd2_tick_status_effects_and_show_messages

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：要處理的陣營編號（0 敵方、1 NPC、2 我方），兩輪迴圈都只處理 `runtime_char` +0x06 `team` 等於它且未死亡的角色；推入四個暫存器後以 [ESP+0x14] 讀取。依據：0001a870-0001a873, 0001a8a3, 0001a8a7, 0001a988, 0001a98c
- 沒有回傳值：迴圈結束時以 JGE 跳到 fd2_player_inline_action_menu_dispatch 的共用尾段 0x190A7（POP EBP、EDI、ESI、EBX 後 RET），沒有設定 EAX；src/ 宣告為 void。依據：0001a962, 000190a7, 000190ab

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，其餘是編譯器產生的雙層迴圈、cdecl 呼叫與 `ADD ESP` 清除，並借用另一個函式的共用尾段。依據：0001a866, 0001a86b, 0001a925, 0001a962

## 時序敏感
- 否：本體只在每回合結束時對符合條件的角色扣毒傷、遞減狀態計時，沒有直接存取硬體、沒有忙等迴圈；對話逐字輸出、等待 tick 或按鍵與面板滑出的節奏都在 fd2_display_dialog_scene、fd2_wait_ticks_or_keypress_with_palette、fd2_close_battle_dialog_with_slide_out 內。依據：0001a920, 0001a92f, 0001a937, 0001a9f3, 0001aa02, 0001aa0a

## 計算類函式
- 否：唯一的遊戲數值運算是毒傷 = HP 上限 / 10 並把目前 HP 夾到不小於 0，以及六個狀態計時 byte 各減 1，輸入空間小，其餘是顯示對話與呼叫其他函式。依據：0001a8af-0001a8d0, 0001a99f

## 痕跡候選
- 無。依據：0001a866

## 只以位址傳出的堆疊實體
- 無：函式沒有配置框架，也沒有任何把堆疊位址複製到暫存器的指令。依據：0001a870-0001a873
