# fd2_ani_decoder_chunk_pixels_fill_byte

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的填色值；讀 1 byte 後 ESI 前進 1 留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 4 項經 0x36CBC 的間接呼叫。依據：00036b8a, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，用 LODSB、REP STOSD 加 REP STOSB 字串指令並手動展開 4 byte 填色樣式，不保存改動的 EAX、EBX、ECX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036b8a, 00036b90, 00036ba8, 00036baf, 00036bb1

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，把整個輸出區（唯一呼叫路徑上是 0xFA00 byte 的 VGA 畫面 0xA0000）直接填滿，所需指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036ba8, 00036baf, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只以一個 byte 填滿輸出區，不計算遊戲數值。依據：00036b8a-00036baf

## 痕跡候選
- 無。依據：00036b8a

## 只以位址傳出的堆疊實體
- 無。依據：00036b8a
