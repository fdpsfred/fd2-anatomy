# fd2_ani_decoder_chunk_sparse_set_byte

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的筆數 word；之後每筆 3 byte（位移 word、像素 byte），處理完全部筆數後 ESI 停在最後一筆之後，留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 7 項經 0x36CBC 的間接呼叫。依據：00036c13, 00036c22, 00036c26, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，用 LODSW、MOVSB 與 LOOP 指令，不保存改動的 EAX、EBX、ECX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036c13, 00036c26, 00036c29, 00036c2b

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，逐筆把像素直接寫進輸出區（唯一呼叫路徑上是 VGA 畫面 0xA0000），迴圈指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036c22-00036c29, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只把串流中的像素寫到指定位移，不計算遊戲數值。依據：00036c22-00036c29

## 痕跡候選
- 無。依據：00036c13

## 只以位址傳出的堆疊實體
- 無。依據：00036c13
