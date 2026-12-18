# fd2_ani_decoder_chunk_palette_load_rle

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的 RLE 資料；解碼到寫滿 0x300 byte 後 ESI 停在 RLE 資料之後，留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 2 項經 0x36CBC 的間接呼叫。依據：00036b27, 00036b3d, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，條件跳躍後有 4 個 NOP 填充，以 LODSB、REP STOSW、RCL 加 REP STOSB 寫 run，不保存改動的 EAX、EBX、ECX、EDX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036b23-00036b26, 00036b27, 00036b40-00036b47, 00036b50

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，逐 byte 解碼 0x300 byte 的迴圈指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036b1e-00036b4e, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只做色盤資料的 RLE 解碼，不計算遊戲數值。依據：00036b1e-00036b4e

## 痕跡候選
- 本函式唯一的引用是分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table` 的第 2 項（類型 2 的區塊），解碼器唯一的呼叫者 `fd2_play_ani_file_animation_sequence` 只解 ANI.DAT；ANI.DAT 9 段動畫共 289 格沒有任何類型 2 的區塊（`tests/timing/ani_decode.md` 追蹤時原版呼叫次數 0），所以遊戲中不會執行。依據：00052772, 00036cbc, 00020421, 00036b0f

## 只以位址傳出的堆疊實體
- 無。依據：00036b0f
