# fd2_run_chapter_intro_menu_typeC

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 fd2_chapter_transition_with_intro 在 0x2D2BE 以 PUSH EDI 推入、0x2D2F0 以 ADD ESP,4 清除）：呼叫者以 malloc(0xFA00) 配置並從 0xA0000 複製的 320×200 畫面快照位址；本函式只在退場動畫每畫格把它當 fd2_blit_scaled_chapter_pose 的第 3 個參數（來源位圖），不寫入也不釋放。依據：0003073f, 0003096e, 000309bc, 0002d19a-0002d1b4, 0002d2be, 0002d2f0
- 回傳值 EAX：固定為 0；迴圈只在取消時結束，0x309FA JMP 到 fd2_run_chapter_intro_menu_typeB 的共用尾段 0x2FF84（free 背景精靈表、清 0、0x2FF9C XOR EAX,EAX）返回，呼叫者在 0x2D2F3 存進 EBP。依據：0003091e, 000309fa, 0002ff84-0002ffa4, 0002d2f3

## 手寫組語函式
- 否：入口是 `PUSH 0x3C` 加 `CALL __CHK` 的編譯器序言，暫存器保存、`SUB ESP,0x8` 框架、cdecl 呼叫後 `ADD ESP` 清除與 `SAR EDX,0x1F`／`IDIV` 除法都是一般的編譯器輸出；結尾跳進另一個函式框架相同的尾段是編譯器合併相同尾段的結果。依據：0003072f-0003073c, 0003098c-00030991, 000309fa

## 時序敏感
- 否：本體只是選單流程、金錢面板的繪製呼叫與退場動畫每畫格的幾個乘除，畫面時序由 callee（fd2_delay_ms、淡入淡出、fd2_blit_scaled_chapter_pose、memmove 與 fd2_set_vga_palette_range）決定，本體指令數相對可以忽略。依據：0003078f, 0003094b, 0003095f-000309f4

## 計算類函式
- 否：只計算退場動畫的畫面座標與縮放步長，不計算遊戲數值。依據：0003095f-000309e9

## 痕跡候選
- 回傳值固定為 0：沒有任何路徑設定非 0 的 EAX，唯一呼叫者仍把它存進 EBP 當自己的回傳值。依據：000309fa, 0002ff9c, 0002d2f3

## 只以位址傳出的堆疊實體
- 無。依據：0003073c
