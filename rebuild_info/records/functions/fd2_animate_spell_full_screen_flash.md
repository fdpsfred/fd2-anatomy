# fd2_animate_spell_full_screen_flash

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，經 0x14B72 的共用尾段以不帶位元組數的 RET 返回，呼叫者以 `ADD ESP,0x10` 清除）：施法者的 runtime_char 索引；本體從未讀取入口 +4，兩個呼叫者都轉傳自己的第 1 個參數。依據：00021148, 00021151, 000213ef, 000213f8, 0001cad5, 0001cad9, 0001cafc, 0001cb00, 00014b72
- 第 2 個堆疊參數（入口 ESP +8）：法術編號；本體從未讀取入口 +8，呼叫者 0x21147 推入自己的第 4 個參數（EBP）、0x213EE 推入自己的第 2 個參數（EDI）。依據：0002112c, 00021147, 000213c5, 000213ee
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色索引清單的項數，兩次原封轉給 fd2_composite_chars_with_spell_effect_overlay 的第 2 個參數。依據：0001cad9, 0001cb00, 0001cae3, 0001cb05
- 第 4 個堆疊參數（入口 ESP +0x10）：目標角色索引清單的位址（每項 1 byte 的 runtime_char 索引），兩次原封轉給 fd2_composite_chars_with_spell_effect_overlay 的第 3 個參數。依據：0001cad5, 0001cafc, 0001cae3, 0001cb05
- 沒有回傳值：最後的 JMP 0x14B72 進入 fd2_collect_unmarked_tile_positions 的收尾（ADD ESP,0x4 丟掉為 free 推入的 ESI、POP ESI、POP EBX、RET），EAX 是 free 的殘值，兩個呼叫者在 0x21151、0x213F8 清堆疊後不讀 EAX。依據：0001cb89-0001cb8f, 00014b72, 00021151, 00021154, 000213f8, 000213fb

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，保存 EBX/ESI 後是一般的 cdecl 呼叫與 `ADD ESP` 清除；結束時 PUSH ESI、CALL free 後以 JMP 跳到 0x14B72 與 fd2_collect_unmarked_tile_positions 共用的編譯器尾段（此時 ESP 同為入口 −0xC）。依據：0001cac7, 0001cacc, 0001cad1, 0001cad2, 0001cb89-0001cb8f, 00014b72

## 時序敏感
- 否：閃爍是 4 輪、每輪兩次「fd2_blit_rectangle 把整個戰場視窗複製到 VGA 後 fd2_delay_ms(0x5A)」，本體在兩次等待之間自己只執行固定幾條 PUSH、MOV/LEA、CALL 與 ADD ESP，畫面複製的耗時屬於另外認定的 fd2_blit_rectangle；兩次合成畫面與 malloc 只在迴圈之前各執行一次。依據：0001cad3-0001cb0f, 0001cb11-0001cb7d

## 計算類函式
- 否：只預先合成兩版畫面、在兩者之間輪流複製到 VGA 並等待，不計算遊戲數值。依據：0001cad3-0001cb8f

## 痕跡候選
- 第 1、2 個堆疊參數（入口 ESP +4 的施法者索引、入口 ESP +8 的法術編號）在本體中從未讀取：本體只讀 [ESP+0x1C] 的入口 +0x10 與 +0xC，呼叫者仍推入這兩個值。依據：0001cad5, 0001cad9, 0001cafc, 0001cb00, 00021148, 000213ef

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令；傳給 callee 的是以 PUSH [ESP+n] 推入的參數值、立即數、[0x53A49] 與 malloc 回傳值。依據：0001cad1-0001cb8f
