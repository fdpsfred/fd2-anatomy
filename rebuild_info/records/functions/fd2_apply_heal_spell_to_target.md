# fd2_apply_heal_spell_to_target

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 ADD ESP,0x8 清除）：被治療單位在 `runtime_char` 陣列中的索引，原樣轉交 fd2_apply_hp_heal_and_award_xp 的第 1 個參數。依據：0001c908, 0001c90c, 00021b72, 00021b76, 00021b7c
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，交給 fd2_get_spell_effect_entry 取得法術效果表該筆，讀其 +0x00 治療力。依據：0001c8f8, 0001c8fc, 0001c904, 00021b6d
- 回傳值 EAX：fd2_apply_hp_heal_and_award_xp 回傳的治療量（未經 hp_max 截斷，見 0x1C9D5 的 LEA EAX,[EBX+EBP]），CALL 之後的 ADD ESP,8、POP EBX、RET 都不改 EAX；唯一呼叫者在 0x21B86 把它推給 fd2_show_damage_number。依據：0001c90c, 0001c911, 0001c914, 0001c915, 00021b86

## 手寫組語函式
- 否：入口是 `PUSH 0x10` 加 `CALL __CHK` 的編譯器序言，保存 EBX 後以兩次 cdecl 呼叫與 ADD ESP 清除構成，是 Watcom 的一般編碼。依據：0001c8ed, 0001c8f2, 0001c8f7, 0001c901, 0001c911, 0001c914

## 時序敏感
- 否：沒有迴圈、沒有硬體存取，只是查表後轉呼叫一次治療函式。依據：0001c8ed-0001c915

## 計算類函式
- 否：本身只讀法術效果表的治療力並轉交，治療量與經驗值的計算在 fd2_apply_hp_heal_and_award_xp 內。依據：0001c904, 0001c90c

## 痕跡候選
- 0x1C8F7 保存、0x1C914 還原 EBX，但函式本體沒有使用 EBX。依據：0001c8f7, 0001c914

## 只以位址傳出的堆疊實體
- 無：函式中沒有把堆疊位址複製到其他暫存器或傳給 callee，兩個傳出的參數都是值。依據：0001c8f8, 0001c908
