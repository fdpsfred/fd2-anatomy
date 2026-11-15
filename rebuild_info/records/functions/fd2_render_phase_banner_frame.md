# fd2_render_phase_banner_frame

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 `ADD ESP,0x8` 清除）：兩個精靈離基準欄的水平位移（byte），第一個精靈的欄位移是 0x55 減去它、第二個是 0xA5 加上它，值越大兩者分得越開；呼叫者 0x1F210、0x1F41A 傳迴圈計數 ×0x19，0x1F223、0x1F231 傳 1 與 0。依據：0001f444, 0001f46f, 0001f473, 0001f20c, 0001f221, 0001f22f, 0001f416, 0001f215
- 第 2 個堆疊參數（入口 ESP +8）：第一個精靈在 `data_fd2_ui_anim_sprite_sheet_ptr` 精靈集中的索引，原樣轉傳為 fd2_alloc_and_blit_indexed_sprite_chunk 的第 6 個參數；四個呼叫點都推入呼叫者自己的堆疊參數。依據：0001f439, 0001f461, 0001f208, 0001f21d, 0001f22b, 0001f412

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，接著 PUSH EBX/ESI 保存暫存器，本體是 cdecl 呼叫與 `ADD ESP` 清除；最後一次呼叫後以 JMP 跳進 fd2_render_status_screen_slide_frame 的共用尾段 0x184BA（`ADD ESP,0xC`、`POP ESI`、`POP EBX`、`RET`），跳入時 ESP 為入口 −0x14，與該尾段的框架深度相同，是 Watcom 跨函式合併結尾的產物。依據：0001f42d, 0001f432, 0001f437, 0001f438, 0001f4fe

## 時序敏感
- 否：本體是固定的指令序列，沒有迴圈、沒有直接存取硬體；推到 VGA 的逐列複製在 fd2_blit_rectangle 內（時序屬於 callee），每畫格的節奏由 fd2_wait_n_bios_ticks 等 1 個 BIOS tick 決定，與指令數無關。依據：0001f42d-0001f4fe, 0001f4bd, 0001f4c7

## 計算類函式
- 否：只以 0x55 − 位移、0xA5 + 位移算兩個精靈的欄位置，並呼叫繪製、推畫面、等待與還原函式，不計算遊戲數值。依據：0001f43f-0001f448, 0001f46f-0001f478

## 痕跡候選
- 無。依據：0001f42d

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令；傳給 fd2_cleanup_dialog_sprite_buffer 的 ESI、EBX 是兩次 fd2_alloc_and_blit_indexed_sprite_chunk 回傳的堆積備份緩衝區。依據：0001f466, 0001f494, 0001f4df, 0001f4f8
