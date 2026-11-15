# fd2_play_chapter_21_hidden_stage_unlock_cinematic

判斷者：agent

## 參數
- 沒有傳入參數：本體不讀任何入口 ESP +k 的堆疊槽或呼叫者設定的暫存器，序言只保存 EBX、ESI、EDI、EBP。依據：00024336-00024343
- 沒有回傳值的用途：結尾 JMP 到 0x22BB7 的 fd2_composite_battle_frame_zero 片段，以 fd2_composite_battle_frame(0) 收尾後 POP 四個暫存器、RET 返回，不設定 EAX。依據：000244b1, 00022bb7-00022bc5

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫加 `ADD ESP` 清除、條件放在尾端的 for 迴圈，結尾以 JMP 併入與 fd2_cast_status_cure_spell 共用的 0x22BB7 收尾，都是編譯器產生的寫法。依據：00024336, 0002433b, 0002439f, 000243f9, 00024445, 0002449a, 000244b1

## 時序敏感
- 否：每畫格本體只執行固定的 PUSH、CALL 與 ADD ESP，兩次 64000 byte 的畫面搬移與精靈解碼在 memmove 與另外認定的 fd2_blit_indexed_sprite 內，之後以 fd2_wait_n_bios_ticks(3) 等待；白光與停頓以 fd2_delay_ms 定時；本體沒有隨資料量增加的迴圈。依據：000243a1-000243f8, 00024447-00024499, 0002441d, 00024438

## 計算類函式
- 否：不計算任何遊戲數值，只循序播放精靈畫格、ANI 動畫與色盤閃光。依據：00024344-000244b1

## 痕跡候選
- 無。依據：00024336

## 只以位址傳出的堆疊實體
- 無：函式沒有區域框架，也沒有把堆疊位址複製到暫存器的指令；傳出的緩衝區是 malloc 配置的工作區、fd2_load_dat_resource 回傳的精靈表與 0x53A49 的 `data_fd2_large_game_state_buffer_ptr`。依據：00024355, 0002437d, 000243a7
