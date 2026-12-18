# fd2_ani_decoder_chunk_pixels_decode_rle

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的 RLE 資料；解碼到已寫入數等於 0x52760 的寬度後 ESI 停在 RLE 資料之後，留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 6 項經 0x36CBC 的間接呼叫。依據：00036bd9, 00036be0, 00036be9, 00036bff, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，條件跳躍後有 4 個 NOP 填充，以 LODSB、REP STOSW、RCL 加 REP STOSB 寫 run，不保存改動的 EAX、EBX、ECX、EDX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036be5-00036be8, 00036be9, 00036c02-00036c09, 00036c12

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，逐命令解碼整個輸出區（唯一呼叫路徑上是 0xFA00 byte 的 VGA 畫面 0xA0000）並直接寫入，所需指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036be0-00036c10, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只做像素的 RLE 解碼，不計算遊戲數值。依據：00036be0-00036c10

## 痕跡候選
- 無。依據：00036bce

## 只以位址傳出的堆疊實體
- 無。依據：00036bce
