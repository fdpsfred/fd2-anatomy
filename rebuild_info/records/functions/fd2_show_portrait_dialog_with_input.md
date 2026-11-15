# fd2_show_portrait_dialog_with_input

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以一般 RET 返回、由呼叫者清除）：DATO.DAT 肖像編號，原樣傳給 fd2_dialog_open_speaker_portrait 當唯一參數。依據：0002c3ab, 0002c3af, 0002c404
- 第 2 個堆疊參數（入口 ESP +8）：章節文字中的對話段落編號，原樣傳給 fd2_display_dialog_scene 當第 2 個參數（頁編號），第 1 個參數是 `data_fd2_current_chapter_text_ptr` 的值。依據：0002c3d3, 0002c3d7, 0002c3dd
- 沒有回傳值的用途：fd2_wait_for_input_dialog_with_blink 回傳的掃描碼沒有被讀取，最後的 EAX 是 fd2_clear_keyboard_buffer 返回後留下的值；EBX 以 PUSH／POP 保存還原。依據：0002c3f1, 0002c3fe, 0002c3a5, 0002c403

## 手寫組語函式
- 否：入口是 `PUSH 0x2c` 加 `CALL __CHK` 的編譯器序言，其餘是一串固定順序的 cdecl 呼叫與 `ADD ESP` 清除。依據：0002c39b, 0002c3a0, 0002c3b4, 0002c3e2

## 時序敏感
- 否：本體沒有迴圈與分支，只依序呼叫 8 個函式；逐字輸出、等待按鍵與滑入滑出動畫的時間都在 callee 內決定。依據：0002c3a6-0002c3fe

## 計算類函式
- 否：只把兩個參數與固定的畫面參數轉交給開框、輸出文字、等待按鍵與關框的函式，不計算遊戲數值。依據：0002c3ab-0002c3f9

## 痕跡候選
- 無。依據：0002c39b-0002c404

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令，傳給 callee 的都是參數值、立即數與全域值。依據：0002c39b-0002c404
