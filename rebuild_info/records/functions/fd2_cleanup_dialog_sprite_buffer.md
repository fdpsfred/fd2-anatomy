# fd2_cleanup_dialog_sprite_buffer

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，以無運算元 RET 返回由呼叫者清除）：備份緩衝區的基底位址（8 byte 檔頭後接寬度×高度 byte 像素），先傳給 fd2_restore_screen_block_from_buffer 當第 1 個參數，還原後再傳給 CRT free（0x37416）釋放。依據：00015e84, 00015e88, 00015e90, 00015e94, 00015e9d
- 第 2 個堆疊參數（入口 ESP +8）：目的像素區的基底線性位址，原樣轉傳為 fd2_restore_screen_block_from_buffer 的第 2 個參數。依據：00015e80, 00015e88
- 第 3 個堆疊參數（入口 ESP +0xC）：目的每列的列距（byte），原樣轉傳為 fd2_restore_screen_block_from_buffer 的第 3 個參數。依據：00015e7c, 00015e88

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 PUSH/POP EBX。依據：00015e71, 00015e76, 00015e8d, 00015e99, 00015e9c

## 時序敏感
- 否：只依序呼叫還原函式與 free，沒有迴圈、沒有直接存取硬體；像素複製的時間在 callee 內。依據：00015e71-00015e9d

## 計算類函式
- 否：沒有任何運算，只把三個參數轉傳給還原函式後釋放緩衝區，不計算遊戲數值。依據：00015e7c-00015e94

## 痕跡候選
- 無。依據：00015e71

## 只以位址傳出的堆疊實體
- 無：三個 `PUSH [ESP+0x10]` 與 `PUSH [ESP+0x8]` 推入的是堆疊參數的值，沒有任何堆疊位址傳給 callee。依據：00015e7c, 00015e80, 00015e84, 00015e90
