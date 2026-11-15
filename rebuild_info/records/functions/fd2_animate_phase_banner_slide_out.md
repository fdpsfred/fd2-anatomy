# fd2_animate_phase_banner_slide_out

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 `ADD ESP,0x4` 清除）：旗幟精靈在 `data_fd2_ui_anim_sprite_sheet_ptr` 精靈集中的索引，淡入迴圈中當 fd2_alloc_and_blit_indexed_sprite_chunk 的第 6 個參數、分離迴圈中當 fd2_render_phase_banner_frame 的第 2 個參數；fd2_run_full_turn_cycle 在 0x1A539 推入 0x52、在 0x1A5E6 推入 0x50。依據：0001f356, 0001f36a, 0001f412, 0001f41a, 0001a539, 0001a540, 0001a5e6, 0001a5ed

## 手寫組語函式
- 否：入口是 `PUSH 0x2c` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX/ESI/EDI/EBP，本體是以暫存器當迴圈計數的 cdecl 呼叫與 `ADD ESP` 清除，結尾依序 POP 後 RET，都是 Watcom 從 C 產生的寫法。依據：0001f30a, 0001f30f, 0001f314-0001f317, 0001f3d0, 0001f428-0001f42c

## 時序敏感
- 否：本函式每畫格只執行固定的十幾條推參數與呼叫指令；逐像素的馬賽克在 fd2_scroll_buffer_block_with_wrap 內、整張畫面複製在 memmove 內（時序屬於 callee），每畫格的節奏由 fd2_wait_n_bios_ticks 等 1 個 BIOS tick 決定。依據：0001f346-0001f3d2, 0001f34e, 0001f3bc, 0001f3c6

## 計算類函式
- 否：只以遞減的馬賽克邊長與色盤減量做畫面淡入、重繪戰場，再以畫格索引 ×0x19 算精靈位移，不計算遊戲數值。依據：0001f318, 0001f33c, 0001f3ce, 0001f3cf, 0001f416

## 痕跡候選
- EBX 在入口保存、結尾還原，但本體沒有讀寫 EBX。依據：0001f314, 0001f42b
- 0x1F3BC 的 memmove 回傳值（EAX）沒有被讀取，下一條指令就推入下一次呼叫的參數。依據：0001f3bc, 0001f3c4

## 只以位址傳出的堆疊實體
- 無：本函式沒有配置框架區域，也沒有把堆疊位址複製到暫存器；傳給 callee 的畫面緩衝區是 malloc 取得的堆積區塊（ESI）。依據：0001f314-0001f317, 0001f32a
