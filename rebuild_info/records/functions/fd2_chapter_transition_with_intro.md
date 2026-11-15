# fd2_chapter_transition_with_intro

判斷者：agent

## 參數
- 無傳入參數：函式不讀入口 ESP 以上的堆疊槽，進入時保存 EBX、ESI、EDI、EBP 後都先重新賦值（EBP 0x2D0A4、EBX 0x2D11D 或 0x2D1BC、ESI 0x2D1C1、EDI 0x2D1A7），EAX、ECX、EDX 進入後沒有被讀取。依據：0002d09d-0002d0a4, 0002d11d, 0002d1a7, 0002d1bc, 0002d1c1
- 回傳值 EAX：0 或 1，當布林使用。對話取消、選「否」、招募畫面回傳 0 時為 0（0x2D189 XOR EAX,EAX，或 0x2D17C 以招募結果 0 直接跳）；選項值 2 確認時為 EBP 的 1；其他選項值是所進入選單的回傳值（存進 EBP）。三條路徑都 JMP 到 fd2_save_current_state_to_slot 的尾段 0x301EC（ADD ESP,0x4、POP EBP／EDI／ESI／EBX、RET）返回；唯一呼叫者 0x2CF34 只存低 byte，為 0 時重來。依據：0002d17a, 0002d17c, 0002d189, 0002d18b, 0002d182, 0002d2f3, 0002d314, 0002d316, 000301ec-000301f3, 0002cf34

## 手寫組語函式
- 否：入口是 `PUSH 0x3c` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、ADD ESP 清除與以 IDIV 做的有號除法，借用另一函式的共用尾段是 Watcom 的尾段合併。依據：0002d093-0002d0a1, 0002d1fa, 0002d1fd, 0002d316

## 時序敏感
- 否：本體只依序呼叫對話、招募與子選單函式，10 格姿勢縮放動畫每格只做兩組乘除與 4 次呼叫，畫面時序由 callee（fd2_blit_scaled_chapter_pose、64000 byte 的 memmove 與 fd2_set_vga_palette_range）決定，本體指令數相對可以忽略。依據：0002d1cb-0002d261

## 計算類函式
- 否：唯一的運算是動畫的插值座標（(表值 − 中心)×i/10）與步長 0x80 − i×9，屬於畫面效果，不計算遊戲數值。依據：0002d1cb-0002d227

## 痕跡候選
- 無。依據：0002d093-0002d316

## 只以位址傳出的堆疊實體
- 無：框架只有 −0x14 一個 4 byte 槽，存章節類別碼，沒有任何堆疊位址被複製或傳出。依據：0002d0a1, 0002d0b6, 0002d1db
