# fd2_render_party_roster_grid

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl，呼叫者以 `ADD ESP,0x8` 清除）：要以選取色 0xC9 顯示名稱的名單槽，與捲動位移 + 格索引比較；呼叫者傳選單游標 [0x53C57]。依據：0002ebbc, 0002ebc2, 0002ebc4, 0002ebce, 0002e760, 0002e7ef
- 第 2 個堆疊參數（入口 ESP +8）：目的畫面或工作區（列距 0x140）的基底位址，肖像與名稱的目的位址都由它加上座標得到；呼叫者傳 0xA0000 或 [0x53C63]。依據：0002eb06, 0002eba4, 0002e75a, 0002e7ea

## 手寫組語函式
- 否：入口是 `PUSH 0x44` 加 `CALL __CHK` 的編譯器序言，保存四個暫存器並 `SUB ESP,0xC`，除法用編譯器的 SAR 31 符號擴展寫法，呼叫都是 cdecl 並以 `ADD ESP` 清除。依據：0002ea90, 0002ea95, 0002ea9a-0002ea9e, 0002eb52, 0002eb21, 0002ebb4

## 時序敏感
- 是：fd2_party_roster_single_select_loop 以模式 3 呼叫 fd2_wait_input_with_chapter_dialog_blink 等待按鍵，其間的對話框動畫繪製經 fd2_render_chapter_intro_dialog_panels（0x2DAA6）每個眨眼畫格呼叫本函式，依眨眼計數重畫最多 6 格的肖像 RLE 與名稱文字，指令數影響每個眨眼畫格的長度。依據：0002eaa1, 0002eb25-0002ebd3, 0002e795, 0002e797, 0002d8bb, 0002daa6

## 計算類函式
- 否：只依捲動位移與格索引算出畫面座標，畫肖像與名稱，不計算遊戲數值。依據：0002eb2f-0002ebaf

## 痕跡候選
- 無。依據：0002ea90-0002ebdf

## 只以位址傳出的堆疊實體
- 無：函式沒有把任何堆疊位址複製到暫存器或傳給 callee，三個區域變數都以 [ESP+n] 直接讀寫。依據：0002ea9e, 0002eaa6, 0002eaba, 0002eb72
