# fd2_run_chapter_intro_menu_typeB

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 fd2_chapter_transition_with_intro 在 0x2D2A1 以 PUSH EDI 推入、0x2D2F0 以 ADD ESP,4 清除）：呼叫者以 malloc(0xFA00) 配置並從 0xA0000 複製的 320×200 畫面快照位址；本函式只在退場動畫每畫格把它當 fd2_blit_scaled_chapter_pose 的第 3 個參數（來源位圖），不寫入也不釋放。依據：0002fc95, 0002fef8, 0002ff46, 0002d19a-0002d1b4, 0002d2a1, 0002d2f0
- 回傳值 EAX：在選單項目 3 的第 0x19F 頁是／否框中確認並選第 0 框時為 1（0x2FE4D 後直接到 0x2FF9E 返回），以取消離開選單時為 0（0x2FF9C XOR EAX,EAX）；呼叫者在 0x2D2F3 存進 EBP 當自己的回傳值。依據：0002fe4d, 0002fe52, 0002ff9c, 0002ff9e, 0002d2f3, 0002d314

## 手寫組語函式
- 否：入口是 `PUSH 0x3C` 加 `CALL __CHK` 的編譯器序言，暫存器保存、`SUB ESP,0x8` 框架與 cdecl 呼叫後 `ADD ESP` 清除都是一般的編譯器輸出，除法以 `SAR EDX,0x1F`／`IDIV` 實作。依據：0002fc85-0002fc92, 0002ff16-0002ff1b, 0002ff9e-0002ffa4

## 時序敏感
- 否：本體只是選單流程與退場動畫每畫格的幾個乘除，畫面時序由 callee（fd2_delay_ms、淡入淡出、fd2_blit_scaled_chapter_pose、memmove 與 fd2_set_vga_palette_range）決定，本體指令數相對可以忽略。依據：0002fce5, 0002fed5, 0002fee9-0002ff7e

## 計算類函式
- 否：只計算退場動畫的畫面座標與縮放步長，不計算遊戲數值。依據：0002fee9-0002ff73

## 痕跡候選
- 選單項目 3 確認離開的路徑在 0x2FE52 直接 JMP 到 0x2FF9E 返回，跳過退場動畫與 0x2FF84 的 free，`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 保留指向資源 0xD 的緩衝區而不清 0。依據：0002fe52, 0002ff84, 0002ff92

## 只以位址傳出的堆疊實體
- 無。依據：0002fc92
