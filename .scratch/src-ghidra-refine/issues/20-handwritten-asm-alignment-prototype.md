# 手寫組語對齊的可行性試做

Type: prototype
Status: open
Blocked by: 19

## Question

[手寫組語函式的時序對齊方式](19-handwritten-asm-timing-alignment.md) 定案以整個本體寫成 `#pragma aux` 的內嵌組語對齊原版，但目前只證明「寫得出、編得出、指令逐條相同」，還沒證明對齊後的執行計數與時序真的一致。以試做驗證（改動只為驗證可行性，不交付成正式 src/）：

- 對象：`fd2_tile_blit_24x24_passthrough`、`fd2_rle_blit_sprite`、一個 `fd2_ani_decoder_chunk_*`、存檔校驗 `fd2_save_compute_checksum`。每個都改成「預設組語、`FD2_PORTABLE_C` 選 C」的兩份實作，拿掉 `__CHK`。
- 逐函式計數：以 `proto_speed_emu.java` 在第 0 章戰場待命快照上比較 `fd2_composite_battle_frame(0)` 與 `fd2_walk_step_down(0)` 中這些函式的指令數與字串重複次數，必須分別等於原版。
- 時序：以 `proto_speed_timeline.py --stream` 在固定 7800 cycles 下確認走路一步回到與原版相同的 tick 數（第 18 張實測原版 19 tick），並列出其餘仍不同的鍵與原因。
- 片頭 ANI：依第 19 張第 4 節的拆開量測法，確認解碼函式對齊前後與原版的計數，證實或推翻第 18 張「片頭變慢來自解碼函式」的推論。
- callee-saved 暫存器：原版存檔校驗改寫 EBX 不保存。實測在宣告端加 `#pragma aux fd2_save_compute_checksum modify [ebx]` 時，9.5a 是否讓呼叫端在呼叫前後不依賴 EBX、本體不多出 PUSH／POP；對照原版呼叫端的 asm。若不可行，提出替代做法並更新 `docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`。
- C 版：以函式級模擬差分確認 C 版與原版功能等價，並確認兩份實作的切換旗標在兩支 build script 中同開同關可行。
