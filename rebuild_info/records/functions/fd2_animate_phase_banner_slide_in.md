# fd2_animate_phase_banner_slide_in

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 `ADD ESP,0x4` 清除）：旗幟主精靈在 `data_fd2_ui_anim_sprite_sheet_ptr` 精靈集中的索引，第一段轉傳為 fd2_render_phase_banner_frame 的第 2 個參數、第二段轉傳為 fd2_alloc_and_blit_indexed_sprite_chunk 的第 6 個參數；fd2_run_full_turn_cycle 在 0x1A525 推 0x52、在 0x1A5CF 推 0x50。依據：0001f208, 0001f21d, 0001f22b, 0001f274, 0001a525, 0001a5cf, 0001a52c

## 手寫組語函式
- 否：入口是 `PUSH 0x2c` 加 `CALL __CHK` 的編譯器序言，接著 PUSH EBX/ESI/EDI/EBP 保存暫存器，本體是 cdecl 呼叫與 `ADD ESP` 清除、計數迴圈與 POP 後 RET 的一般結尾，都是 Watcom 從 C 產生的寫法。依據：0001f1cc, 0001f1d1, 0001f1d6-0001f1d9, 0001f305-0001f309

## 時序敏感
- 否：本函式只驅動畫格：第一段 7 次呼叫 fd2_render_phase_banner_frame（每格在 callee 內等 1 個 BIOS tick），第二段 16 格各呼叫一次馬賽克、繪精靈、調色盤、推畫面後以 fd2_wait_n_bios_ticks 等 1 個 tick，每格節奏由計時器決定；逐像素的馬賽克迴圈在手寫組語 callee fd2_scroll_buffer_block_with_wrap 內，時序屬於 callee。依據：0001f208-0001f236, 0001f264-0001f2f1, 0001f26c, 0001f2e4

## 計算類函式
- 否：只做畫面備份、清除、合成與推到 VGA，迴圈計數只當水平位移（×0x19）、馬賽克方塊邊長與色盤減量，不計算遊戲數值。依據：0001f1df-0001f1f9, 0001f20c, 0001f239-0001f255, 0001f2bf-0001f2c7

## 痕跡候選
- 無。依據：0001f1cc

## 只以位址傳出的堆疊實體
- 無：函式沒有區域框架，也沒有把堆疊位址複製到其他暫存器的指令；傳給 callee 的畫面緩衝區是 malloc 回傳、存在 ESI 的堆積位址，最後以 free 釋放。依據：0001f1e4, 0001f1ec, 0001f2f7, 0001f2f8
