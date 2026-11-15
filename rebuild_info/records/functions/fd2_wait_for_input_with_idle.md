# fd2_wait_for_input_with_idle

判斷者：agent

## 參數
- 無參數：入口後只以 PUSH EBX 保存 EBX，沒有讀取任何暫存器參數或入口 ESP +k 的堆疊位置，EAX 與 EDX 在使用前都先被覆寫。依據：00011ab2, 00011ab3, 00011ac1, 00011acf
- 回傳值 EAX：INT 16h AH=10h 讀到的按鍵掃描碼（`data_fd2_input_key_input_mode`，即 REGS 的 AH）零擴展成 int32，其中 0xE0 與 Insert（0x52）改成 Enter（0x1C）、Delete（0x53）改成 Esc（0x01）。依據：00011b0a, 00011b12-00011b38, 00011b3f, 00011b47

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，保存 EBX 後依序做一般呼叫與 cdecl 的 `ADD ESP` 清除，比較與分支都是編譯器寫法。依據：00011aa8, 00011aad, 00011ab2, 00011ae4, 00011b0f, 00011b46

## 時序敏感
- 否：迴圈是等待按鍵的輪詢，以 fd2_check_keyboard_buffer_nonempty 回傳非 0 結束；重畫只在 BIOS tick 與上次重畫的 tick 不同時才做，畫面節奏由計時器與按鍵到達決定，本函式的指令數不決定可觀察時序。依據：00011ab3-00011adb, 00011adf, 00011af5

## 計算類函式
- 否：只輪詢鍵盤、依 tick 呼叫重畫並把掃描碼重新對應，不計算遊戲數值。依據：00011ab3-00011b3f

## 痕跡候選
- 0x11AC9 寫入的全域 0x539F0（`data_fd2_input_idle_current_bios_tick_word`）在遊戲程式中沒有任何讀取，Ghidra 對它的參考只有此處與 _cstart_ 的兩筆寫入（0x3CB65、0x3CB6C）；比較改用暫存器中的 EDX。依據：00011ac9, 00011acf

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令，傳給 int386 的是全域 `data_fd2_input_int16_regs` 的位址。依據：00011afe, 00011b03
