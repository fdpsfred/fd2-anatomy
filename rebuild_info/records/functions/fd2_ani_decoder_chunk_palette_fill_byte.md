# fd2_ani_decoder_chunk_palette_fill_byte

判斷者：agent

## 參數
- ESI（暫存器傳入、也是輸出）：ANI 畫格 chunk 串流的目前位置，指向 chunk 類型 byte 之後的填色值；讀 1 byte 後 ESI 前進 1 留給 fd2_ani_decoder_decode_frame_bytes 讀下一個 chunk。唯一的進入來源是 dispatch table 0x5276A 第 0 項經 0x36CBC 的間接呼叫。依據：00036ae7, 00036cbc

## 手寫組語函式
- 是：沒有 __CHK 堆疊探測與框架，以 ESI 暫存器傳入串流位置並以改變後的 ESI 傳回，用 LODSB 與 REP STOSD 字串指令，不保存改動的 EAX、EBX、ECX、EDI，也不設定方向旗標（依賴 DF=0）。依據：00036ae7, 00036afe, 00036b00

## 時序敏感
- 是：每個畫格由 fd2_ani_decoder_decode_frame_bytes 的 chunk 迴圈呼叫，寫 0x300 byte 的 REP STOSD 所需指令數直接計入畫格解碼時間，呼叫者在解碼後才以 0x20559 的呼叫做畫格延遲，解碼時間改變會改變動畫長度。依據：00036af3-00036afe, 00036cbc, 00020533, 00020559

## 計算類函式
- 否：只把一個 byte 填滿色盤緩衝區，不計算遊戲數值。依據：00036ae7-00036afe

## 痕跡候選
- 本函式唯一的引用是分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table` 的第 0 項（類型 0 的區塊），解碼器唯一的呼叫者 `fd2_play_ani_file_animation_sequence` 只解 ANI.DAT；ANI.DAT 9 段動畫共 289 格沒有任何類型 0 的區塊（`tests/timing/ani_decode.md` 追蹤時原版呼叫次數 0），所以遊戲中不會執行。依據：0005276a, 00036cbc, 00020421, 00036ae7

## 只以位址傳出的堆疊實體
- 無。依據：00036ae7
