# fd2_wait_input_with_chapter_dialog_blink

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者 PUSH 後以 `ADD ESP,4` 清除）：繪製模式，原樣以第 2 個參數傳給 fd2_render_chapter_intro_dialog_panels（0 角落游標、1 左右捲動箭頭、2 箭頭加 3 格肖像列、3 名單格子加箭頭），等於 0 時進入迴圈前另畫四個角落精靈；六個呼叫點分別傳 0、1、3、2、2、2。依據：0002d8b2, 0002d8c3, 0002d939, 0002d7ca, 0002d7d1, 0002df82, 0002e795, 0002e9bc, 00030d17, 000312d5
- 回傳值 EAX：INT 16h AH=10h 讀到的按鍵掃描碼（`data_fd2_input_key_input_mode`，0x53A8E 的 byte 以 MOVZX 延伸），其中 0xE0 與 0x52（Insert）改成 0x1C（Enter）、0x53（Delete）改成 0x01（Esc）。依據：0002d9a7, 0002d9ba, 0002d9d5, 0002d9e8, 0002d9ef

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI／EBP 後 `SUB ESP,0x18` 配置區域變數，以 `REP MOVSD` 複製 16 byte 區域陣列初值、以 SAR 31 加 IDIV 做有號取餘數，cdecl 呼叫後以 `ADD ESP` 清除；收尾 `ADD ESP,0x18`／POP／RET 被 fd2_run_chapter_intro_menu_main 從 0x2E6B3 以 JMP 共用，是 Watcom 的尾段共用寫法。依據：0002d85f, 0002d864, 0002d869-0002d86d, 0002d875-0002d881, 0002d89b, 0002d89e, 0002d9f6-0002d9fd

## 時序敏感
- 否：迴圈輪詢鍵盤緩衝區直到有按鍵為止，對話框動畫與眨眼的步進只在 BIOS tick 的 16 bit 差值至少 2（或 tick 回繞）時進行，動畫速度與等待長度取決於計時器與按鍵，不取決於本函式的指令數。依據：0002d901-0002d91a, 0002d98e-0002d9a1

## 計算類函式
- 否：只以 fd2_advance_rng_state 的回傳值取餘數決定眨眼間隔（初值 %50+8、之後 %30+2）、計算角落精靈的圖集索引與畫面位址並轉換按鍵掃描碼，不計算遊戲數值。依據：0002d88f-0002d8a0, 0002d8d3-0002d8fe, 0002d95d-0002d96e, 0002d9c2-0002d9ef

## 痕跡候選
- 無。依據：0002d85f-0002d9fd

## 只以位址傳出的堆疊實體
- 框架 −0x28 起 16 byte（`SUB ESP,0x18` 配置區域的前 16 byte）的 4 個 int32 角落位移陣列，由 0x2D87A `MOV EDI,ESP` 與 `REP MOVSD` 從 `data_fd2_ui_chapter_intro_dialog_corner_offset_table_b` 複製初值：位址以第 1 個參數傳給 fd2_render_chapter_intro_dialog_panels（0x2D8B6 與 0x2D93D `LEA EAX,[ESP+0x4]`，此時 ESP 為入口 −0x2C）；本函式在模式 0 也以 0x2D8DD 直接讀它的元素。依據：0002d87a, 0002d881, 0002d8b6, 0002d8ba, 0002d8bb, 0002d93d, 0002d941, 0002d942, 0002d8dd
