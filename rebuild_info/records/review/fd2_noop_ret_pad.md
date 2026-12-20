# fd2_noop_ret_pad

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e915-0004e915 | src/util/noop.c:29-39 | 行為相同 | 手寫組語函式：原版本體只有 0x4E915 一條 `RET`，沒有 `__CHK` 堆疊探測、沒有框架、不讀參數、不改任何暫存器與記憶體、沒有回傳值；Ghidra 對 0x4E915 沒有任何參考，原版沒有呼叫者。它緊接在 `fd2_dialog_sprite_blit_mirrored` 結尾的 0x4E912 `POPAD`、0x4E913 `POP EBP`、0x4E914 `RET` 之後，下一條 0x4E916 `OR AH,AH` 是 `fd2_decode_dialog_pixel_byte` 的開頭。預設建置是 `#pragma off (check_stack)` 下的空本體，編譯器產生的正是單一 `RET`，所以沒有 `#pragma aux` 區段；組語逐條比對與 fndiff 對原版 1 條指令相同。可攜 C 版是同樣的空函式、帶一般的堆疊探測。util.h 的原型沒有 `#pragma aux` 宣告：沒有 C 呼叫端，返回時也沒有改變的暫存器 |
