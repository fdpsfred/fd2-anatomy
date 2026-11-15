# fd2_get_attack_anim_pattern_for_weapon

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：攻擊者所裝備武器的道具種類（`item_effect` +1 `type`），左移 2 位後加上 0x61955 讀出 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 該項的 4 byte 指標，以 EAX 回傳；不檢查範圍。唯一呼叫者 fd2_animate_attack_hit_sequence 以 MOVZX 從 fd2_get_item_effect_entry 回傳的位址讀 1 byte 後推入。依據：0001e9c5, 0001e9c8, 0001e9ce, 0004e52e, 0004e530, 0004e533, 0004e536

## 手寫組語函式
- 是：沒有 `PUSH`＋`CALL __CHK` 的堆疊探測開頭；以 EBX 計算位址卻沒有先 PUSH EBX 保存，而堆疊呼叫的被呼叫者必須保存 EBX；MOV EBP,ESP 編碼為 8B EC，與呼叫者中 Watcom 產生的暫存器搬移（0x1E9D1 的 89 C7、0x1E9DA 的 89 E8）用不同的運算碼方向；同一段位址中的 fd2_advance_rng_state（0x4E893）已判定為手寫組語，0x4E583 起的函式使用 LODSW。依據：0004e52d, 0004e52e, 0004e530, 0004e536, 0004e53c, 0001e9d1, 0001e9da

## 時序敏感
- 否：只做一次移位與一次查表讀出指標，沒有迴圈、沒有硬體存取，每次攻擊動畫只呼叫一次。依據：0004e52d-0004e53d, 0001e9c9

## 計算類函式
- 否：只從常數指標表讀出一項並回傳，不計算遊戲數值。依據：0004e530-0004e536

## 痕跡候選
- 改寫 EBX 而不保存：唯一呼叫點之後，呼叫者在 0x1E9DF 先以 LEA 覆寫 EBX 才讀它，所以這個改動沒有可觀察的效果。依據：0004e530, 0001e9df

## 只以位址傳出的堆疊實體
- 無：0x4E52E 的 MOV EBP,ESP 只用來建立框架、以 [EBP+8] 讀取參數，沒有把堆疊位址傳給任何函式。依據：0004e52e, 0004e530
