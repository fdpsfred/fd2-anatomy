# fd2_grant_spell_to_char

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫）：runtime_char 陣列索引 char_idx，乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr` 得角色紀錄。依據：0001d7b9-0001d7cf
- 第 2 個堆疊參數（入口 ESP +8）：要授予的法術編號 spell_id，以有號 /8 選 `spells_known_bitmap` 的 byte、以有號 %8 選位元遮罩。依據：0001d7ac, 0001d7d3-0001d7f3, 0001d7fb, 0001d7ff

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，MOVSD 是編譯器對 8 byte 區域陣列初始化的複製，結尾跳進編譯器合併的共用尾段。依據：0001d79c, 0001d7a1, 0001d7b7, 0001d7b8, 0001d806

## 時序敏感
- 否：只設定一個位元後返回，沒有迴圈、沒有硬體存取，只在升級授予法術時被呼叫一次。依據：0001d79c-0001d806

## 計算類函式
- 否：只把指定法術在位元圖中的位元設為 1，不計算遊戲數值。依據：0001d7fb-0001d802

## 痕跡候選
- `data_fd2_battle_spell_bit_mask_lookup_table`（0x52024）在全程式中只有本函式的 0x1D7B2／0x1D7B7 引用。依據：0001d7b2, 0001d7b7
- 以 JMP 0x114FF 進入 fd2_set_runtime_char_evade 的共用尾段（ESP 為入口 −0x1C），只借用其 ADD ESP,0x10、三個 POP 與 RET，不經過它寫閃避欄位的 0x114FB。依據：0001d806

## 只以位址傳出的堆疊實體
- 無：0x1D7B0 MOV EDI,ESP 只當 MOVSD 的目的位址把遮罩表複製到框架 −0x1C 起 8 byte 的區域陣列，沒有把堆疊位址傳給任何函式。依據：0001d7b0, 0001d7b7, 0001d7b8
