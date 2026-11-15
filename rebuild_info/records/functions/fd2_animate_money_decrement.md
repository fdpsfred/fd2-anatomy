# fd2_animate_money_decrement

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl，呼叫者清除）：要從隊伍總金額扣除的金額，直接以 SUB 從 data_fd2_shared_party_total_gold 扣掉，沒有其他用途。依據：0002d54d, 0002d551

## 手寫組語函式
- 否：入口是 `PUSH 0x58` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除，沒有字串指令或 LOOP；結尾以 JMP 共用 fd2_animate_money_increment 相同框架的收尾序列。依據：0002d516-0002d51b, 0002d53b, 0002d61b

## 時序敏感
- 是：金錢捲動動畫每個畫格對每個變動中的位數呼叫 fd2_blit_money_digit_sprite 直接寫 VGA，之後呼叫 fd2_delay_ms(10)；該延遲是計次的相對等待，本函式每畫格的比對與位址計算指令數直接加進畫格長度。依據：0002d5c4-0002d5c6, 0002d5d9-0002d611

## 計算類函式
- 否：唯一的遊戲數值運算是把金額減去參數；其餘是把金額格式化成 8 位數字、逐位比較並播放捲動畫格的畫面處理。依據：0002d551, 0002d57d-0002d615

## 痕跡候選
- 結尾 0x2D61B 的 JMP 跳進 fd2_animate_money_increment 本體中的收尾序列 0x2D50F（ADD ESP,0x3C 與三個 POP、RET），兩個函式共用同一段尾端。依據：0002d61b
- 扣款不檢查下限：金額小於參數時 data_fd2_shared_party_total_gold 會變成負值或極大值，sprintf "%0.8d" 會產生超過 8 個字元，只比較前 8 位。依據：0002d551, 0002d557-0002d567, 0002d58c

## 只以位址傳出的堆疊實體
- 框架 −0x20 起 0x14 byte 的目前位數緩衝區（扣款前金額的 8 位數字）：位址以第 1 個參數傳給 sprintf（0x2D531 `LEA EAX,[ESP+0x30]`）。依據：0002d531, 0002d535, 0002d536
- 框架 −0x48 起 0x14 byte 的目標位數緩衝區（扣款後金額的 8 位數字）：位址以第 1 個參數傳給 sprintf（0x2D562 `LEA EAX,[ESP+0x8]`）。依據：0002d562, 0002d566, 0002d567
