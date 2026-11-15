# fd2_composite_battle_frame_zero

判斷者：agent

## 參數
- 沒有傳入參數：片段只推入常數 0 呼叫 fd2_composite_battle_frame，不讀任何堆疊槽或呼叫者設定的暫存器；進入時 ESP 是進入者入口 −0x10，0x22BC1 起 POP EBP、EDI、ESI、EBX 還原的是進入者在自己序言中保存的四個暫存器，RET 回到進入者的呼叫者。依據：00022bb7, 00022bb9, 00022bbe, 00022bc1-00022bc5
- 沒有回傳值的用途：EAX 是 fd2_composite_battle_frame 返回時留下的值，依 callee 紀錄該函式沒有設定結果。依據：00022bb9, 00022bc5

## 手寫組語函式
- 否：本體是 `PUSH 0`、`CALL`、`ADD ESP,4` 加四個 POP 與 RET，是編譯器把 fd2_cast_status_cure_spell 與 fd2_play_chapter_21_hidden_stage_unlock_cinematic 結尾的 fd2_composite_battle_frame(0) 與暫存器還原合併成的共用尾段，0x22BBE 起的部分另被多個函式以跳躍共用。依據：00022bb7-00022bc5

## 時序敏感
- 否：只呼叫一次 fd2_composite_battle_frame，沒有迴圈、等待或硬體存取，合成畫面的耗時屬於 callee。依據：00022bb7-00022bc5

## 計算類函式
- 否：不計算任何遊戲數值，只以常數旗標呼叫畫面合成。依據：00022bb7, 00022bb9

## 痕跡候選
- 入口 0x22BB7 沒有 CALL 指令指向它，只由 fd2_cast_status_cure_spell 0x22B49 的 JGE 與 fd2_play_chapter_21_hidden_stage_unlock_cinematic 0x244B1 的 JMP 進入（Ghidra 把後者的引用標成 UNCONDITIONAL_CALL，指令本身是 JMP）。依據：00022bb7
- 0x22BBE 起的 `ADD ESP,4`、四個 POP 與 RET 是被另外 20 多處跳躍共用的尾段。依據：00022bbe

## 只以位址傳出的堆疊實體
- 無：片段沒有把堆疊位址複製到暫存器的指令，只推入常數 0。依據：00022bb7
