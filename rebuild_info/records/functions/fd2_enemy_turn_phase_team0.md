# fd2_enemy_turn_phase_team0

判斷者：agent

## 參數
- 沒有傳入參數：本體不讀入口 ESP 以上的堆疊位置，也不讀呼叫者設定的暫存器（EBX、ESI 只以 PUSH／POP 保存，ESI 在 0x1D8C6 與 0x1D988 歸零後當兩輪迴圈的索引）；沒有設定 EAX 作為回傳值，唯一呼叫者是 fd2_run_full_turn_cycle 的 0x1A58F。依據：0001d8ba-0001da15

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，兩個 for 迴圈的條件都以 `JMP` 先跳到比較處，索引乘 0x50 用編譯器常見的 SHL 2／LEA／SHL 4 分解，呼叫都是 cdecl 堆疊呼叫並以 ADD ESP 清除。依據：0001d8ba, 0001d8bf, 0001d8c8, 0001d98a, 0001d8e8, 0001d8eb, 0001d8ee, 0001d91f, 0001d963

## 時序敏感
- 否：每個角色只做資格判斷、評分與分派呼叫，沒有等待迴圈也沒有直接存取硬體；每次迭代呼叫 fd2_clear_keyboard_buffer 清鍵盤緩衝，動畫與走動的節奏都在 callee 內。依據：0001d8e1, 0001d91a, 0001d925, 0001d942, 0001d999, 0001d9d2

## 計算類函式
- 否：第 1 輪只以 callee 寫入的最佳法術、道具分數與門檻 6 比較決定是否先行動，第 2 輪無條件分派，唯一的運算是索引乘 0x50，不計算遊戲數值。依據：0001d8e6-0001d8f6, 0001d92d-0001d93d, 0001d99e-0001d9ae

## 痕跡候選
- EBX 在入口 PUSH、出口 POP，本體沒有使用。依據：0001d8c4, 0001da14
- 第 1 輪每次迭代在 0x1D8D7 把 `data_fd2_battle_cursor_overlay_mode` 清成 0，第 2 輪迴圈沒有對應的寫入。依據：0001d8d7, 0001d999
- fd2_ai_score_item_use 的回傳值（兩條路徑都是 0）在 0x1D92A 之後沒有被讀取，本函式只讀它寫入的全域分數；fd2_ai_score_offensive_spell 的 EAX 同樣沒有被讀取。依據：0001d91a, 0001d925, 0001d92a, 0001d92d
- 章節行動後處理表 0x51B19 的呼叫在兩輪都對每個名單角色執行，同一個角色一回合會被呼叫兩次（第 1 輪結束碼非 0 時直接返回，不進第 2 輪）。依據：0001d96c, 0001d97d, 0001d9fc
- 兩個間接呼叫都推入角色索引 ESI，其中部分候選函式的紀錄（例如 fd2_chapter_02_post_action、fd2_check_battle_end_default_handler、fd2_chapter_event_handler_04__ch1_hawate_berserk）記錄它們不讀這個參數。依據：0001d95b, 0001d96b, 0001d9eb, 0001d9fb

## 只以位址傳出的堆疊實體
- 無：沒有任何把堆疊位址複製到其他暫存器的指令。依據：0001d8ba-0001da15
