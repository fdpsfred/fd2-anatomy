# fd2_ani_decoder_chunk_palette_load_run_pairs

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的筆數 byte；之後每筆是起始色號、色數與 色數×3 byte RGB，處理完全部筆數後 ESI 停在最後一筆之後，留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 3 項經 0x36CBC 的間接呼叫。依據：00036b51, 00036b61, 00036b6f, 00036b7d, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入並傳回串流位置，用 LODSB、REP MOVSW、RCL 加 REP MOVSB 複製，乘 3 以移位加法寫成，不保存改動的 EAX、EBX、ECX、EDX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036b51, 00036b67, 00036b6a, 00036b7b-00036b82, 00036b89

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，逐筆複製色段的指令數計入畫格解碼時間，呼叫者在解碼後才做畫格延遲（0x20559），解碼時間改變會改變動畫長度。依據：00036b61-00036b87, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只把色段資料複製到色盤緩衝區，不計算遊戲數值。依據：00036b61-00036b87

## 痕跡候選
- 本函式唯一的引用是分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table` 的第 3 項（類型 3 的區塊），解碼器唯一的呼叫者 `fd2_play_ani_file_animation_sequence` 只解 ANI.DAT；ANI.DAT 9 段動畫共 289 格沒有任何類型 3 的區塊（`tests/timing/ani_decode.md` 追蹤時原版呼叫次數 0），所以遊戲中不會執行。依據：00052776, 00036cbc, 00020421, 00036b51

## 只以位址傳出的堆疊實體
- 無。依據：00036b51
