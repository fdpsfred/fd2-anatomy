# fd2_render_signed_modifier_with_icon

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式不清除參數、RET 不帶位元組數）：目的緩衝區中顯示起點的線性位址，正負號圖示畫在起點，數字畫在起點 +8。依據：0001aeef, 0001aef8, 0001af0c, 0001af10, 0001af14, 0001af1d
- 第 2 個堆疊參數（入口 ESP +8）：目的緩衝區的列距（byte），原樣傳給 fd2_rle_blit_sprite 的第 5 個參數與 fd2_render_decimal_number_to_buffer 的第 2 個參數。依據：0001aeeb, 0001af08
- 第 3 個堆疊參數（入口 ESP +0xC）：要顯示的有號修正值，不小於 0 時畫正號圖示 0x83，為負時畫負號圖示 0x84 並以 abs 的結果覆寫參數槽，最後以 2 位數顯示其絕對值。依據：0001aec1, 0001aec6, 0001aec8, 0001aed1, 0001aed9, 0001af04
- 沒有回傳值：最後一次呼叫後只有 ADD ESP、POP EBX 與 RET，EAX 只剩 callee 留下的值。依據：0001af14-0001af1d

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，保存 EBX 後以一般 cdecl 呼叫與 ADD ESP 清除參數，取絕對值透過 CRT 的 abs。依據：0001aeb1, 0001aeb6, 0001aebb, 0001aed1, 0001aefd, 0001af19

## 時序敏感
- 否：每次呼叫只畫一個 RLE 圖示與一個 2 位數數字，沒有迴圈、沒有直接存取硬體；呼叫者 fd2_render_terrain_info_hud_panel 繪製地形資訊面板時呼叫兩次。依據：0001aeb1-0001af1d

## 計算類函式
- 否：唯一的運算是正負判斷、取絕對值與目的位址加 8，只把修正值顯示出來，不計算遊戲數值。依據：0001aec1-0001aed9, 0001af10

## 痕跡候選
- 無。依據：0001aeb1

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域變數，傳給 callee 的都是參數值、立即數或精靈位址。依據：0001aebb-0001af13
