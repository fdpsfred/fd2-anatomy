# fd2_spell_select_input_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除）：施法者的 `runtime_char` 陣列索引，傳給 fd2_draw_spell_selection_list 與兩次 fd2_build_usable_spell_list 的第 1 個參數，並 ×0x50 加到 `data_fd2_battle_runtime_char_array_ptr` 取得施法者以讀目前 MP。依據：0001d538, 0001d544-0001d558, 0001d67e
- 回傳值 EAX：選取結果，1 表示游標所在法術的 MP 消耗不超過施法者目前 MP（確認選取）、−1 表示按了 Esc（取消）、其餘情況（游標移動、不能移動、MP 不足、其他按鍵）為 0；全部經 JMP 0x16F04 進入共用收尾（`ADD ESP,0xC`、POP EDI/ESI/EBX、RET）。依據：0001d5b1, 0001d6a8, 0001d6b7, 0001d6c1, 0001d6c3

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI 後 `SUB ESP,0xC` 配置區域，×0x50 以 SHL/ADD/SHL 編碼，cdecl 呼叫後以 `ADD ESP` 清除，收尾跳進其他函式的相同收尾序列是 Watcom 的尾段共用寫法。依據：0001d51d, 0001d522, 0001d527-0001d52a, 0001d548-0001d54f, 0001d541, 0001d6c3

## 時序敏感
- 否：每次呼叫只重畫清單、計數、以 fd2_wait_for_input_dialog_with_blink 等一個按鍵後依掃描碼處理一次，沒有自己的迴圈、延遲或直接硬體存取，等待長度取決於按鍵。依據：0001d53c, 0001d55d, 0001d569, 0001d574-0001d6c3

## 計算類函式
- 否：只依按鍵移動選單游標並比較目前 MP 與法術 MP 消耗，不計算遊戲數值。依據：0001d574-0001d6a6

## 痕跡候選
- 框架 −0x18 起的法術 ID 陣列只有 0xC byte，而 fd2_build_usable_spell_list 依其紀錄會寫出位元圖中每個已學法術（最多 40 項），本函式呼叫前不檢查已學法術數；以游標讀陣列時也沒有範圍檢查。依據：0001d52a, 0001d67b, 0001d682, 0001d693

## 只以位址傳出的堆疊實體
- 框架 −0x18 起 0xC byte（`SUB ESP,0xC` 配置的整個區域）的法術 ID 陣列（每項 1 byte）：0x1D67B `MOV EAX,ESP` 取位址（此時 ESP 為入口 −0x18），以第 2 個參數傳給 fd2_build_usable_spell_list 填入已學法術 ID；之後本函式以游標索引讀出法術 ID。依據：0001d67b, 0001d67d, 0001d682, 0001d693
