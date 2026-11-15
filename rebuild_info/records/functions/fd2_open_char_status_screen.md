# fd2_open_char_status_screen

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除；本函式最後 JMP 到 fd2_cleanup_dialog_sprite_buffer 的 0x15E94，那裡的 POP EBX、無運算元 RET 返回）：戰場 `runtime_char` 陣列索引（要顯示狀態的角色），原樣傳給 fd2_open_status_screen_with_slide_in、fd2_build_usable_spell_list 與 fd2_draw_spell_selection_list 的第 1 個參數。依據：00017af8, 00017b10, 00017c40, 00017d6a, 00015e9c, 00015e9d
- 沒有回傳值：最後一次寫 EAX 的是 0x15E94 的 free 回傳，呼叫者不讀。依據：00017d6a, 00015e94

## 手寫組語函式
- 否：入口是 `PUSH 0x18` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 `ADD ESP` 清除，結尾以 JMP 跳進 fd2_cleanup_dialog_sprite_buffer 的共用尾段（呼叫 free、POP EBX、RET）。依據：00017aed-00017af2, 00017d64, 00017d6a

## 時序敏感
- 是：法術面板的滑出與滑入各 7 個畫格、收尾 12 個畫格逐格合成並以 memmove 複製到 VGA，中間只在固定畫格播放音效，沒有等待或計時呼叫，動畫的長度取決於每格合成與複製的執行時間。依據：00017b3a-00017bb8, 00017c65-00017ce2, 00017cf2-00017d2e

## 計算類函式
- 否：只顯示狀態畫面、播放面板滑動動畫與音效、等待按鍵並釋放緩衝區；唯一的運算是畫格乘 0x10 的列位移與已學法術數是否為 0 的判斷，不計算遊戲數值。依據：00017b14-00017b1e, 00017b8b-00017b90, 00017cb6-00017cbb

## 痕跡候選
- 兩次呼叫 fd2_wait_for_input_dialog_with_blink 回傳的按鍵掃描碼都沒有被讀取，任何鍵都只是繼續。依據：00017b06, 00017b0b, 00017ce6, 00017ceb
- 結尾連續 free 0x53C5B、0x53C5F 與 0x53C63 三個緩衝區（最後一個經 0x15E94 的共用尾段），但沒有把這三個全域清成 0。依據：00017d48-00017d6a, 00015e94

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製（copies.tsv 為空），傳出的位址都是全域緩衝區。依據：00017aed-00017d6a
