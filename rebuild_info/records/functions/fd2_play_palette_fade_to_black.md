# fd2_play_palette_fade_to_black

判斷者：agent

## 參數
- 沒有參數：入口序言後保存 EBX、把 EBX 設為 0 當亮度減量的計數器，JMP 進 fd2_load_and_fade_in_cinematic_image 本體內的淡出迴圈 0x1F51E（EBX 從 0 到 0x3F，每次呼叫 fd2_set_vga_palette_range(0,0xFF,EBX) 再 fd2_delay_ms(2)），迴圈結束 POP EBX 後 RET；fd2_load_and_fade_in_cinematic_image 在 0x1F87F 清完堆疊後也落入本入口。依據：0001f882, 0001f88c, 0001f88d, 0001f88f, 0001f503-0001f524, 0001f87f

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，迴圈本體是 cdecl 呼叫與 `ADD ESP` 清除；本體與 fd2_load_and_fade_in_cinematic_image 共用是編譯器的尾段合併。依據：0001f882, 0001f887, 0001f510, 0001f51a

## 時序敏感
- 是：淡出迴圈執行 0x40 次，每次寫整個 DAC 並等 2 毫秒，執行時間決定畫面淡出到全黑的長度。依據：0001f503-0001f521

## 計算類函式
- 否：只遞增亮度減量並交給 fd2_set_vga_palette_range，不計算遊戲數值。依據：0001f51d, 0001f51e

## 痕跡候選
- 無。依據：0001f882

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：0001f882-0001f88f
