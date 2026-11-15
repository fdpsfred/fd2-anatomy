# fd2_chapter_intro_menu_input_loop

判斷者：agent

## 參數
- 沒有參數（三個呼叫者都不推入參數，本函式不讀入口 ESP 以上的堆疊）；回傳值 EAX：選單結果碼，1 表示確認（Enter／Space）、−1 表示取消（Esc），游標位置留在 `data_fd2_ui_menu_cursor_idx`。依據：0002d7c7, 0002d842, 0002d84e, 0002d85b

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，保存 EBX 當結果變數，cdecl 呼叫後以 `ADD ESP` 清除；收尾 `MOV EAX,EBX`／`POP EBX`／`RET` 被 fd2_count_selected_chars 從 0x320ED 以 JGE 共用，是 Watcom 的尾段共用寫法。依據：0002d7bd, 0002d7c2, 0002d7c7, 0002d7d1, 0002d7e8, 0002d85b-0002d85e

## 時序敏感
- 否：迴圈每次都阻塞在 fd2_wait_input_with_chapter_dialog_blink 等待按鍵，等待與動畫的速度由該函式依 BIOS tick 控制，本函式只依掃描碼更新游標與結果。依據：0002d7ca-0002d855

## 計算類函式
- 否：只把游標在 0～3 之間加減 1 並繞回、播放音效、轉換掃描碼為結果碼，不計算遊戲數值。依據：0002d7eb-0002d84e

## 痕跡候選
- 無。依據：0002d7bd-0002d85e

## 只以位址傳出的堆疊實體
- 無。依據：0002d7c7
