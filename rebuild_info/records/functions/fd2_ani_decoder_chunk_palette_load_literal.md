# fd2_ani_decoder_chunk_palette_load_literal

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的 0x300 byte 色盤資料；複製後 ESI 前進 0x300 留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 1 項經 0x36CBC 的間接呼叫。依據：00036b0c, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，本體只有 REP MOVSD 字串指令，不保存改動的 ECX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036b01, 00036b0c, 00036b0e

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，複製 0x300 byte 的指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036b0c, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只整段複製色盤資料，不計算遊戲數值。依據：00036b01-00036b0c

## 痕跡候選
- 無。依據：00036b01

## 只以位址傳出的堆疊實體
- 無。依據：00036b01
