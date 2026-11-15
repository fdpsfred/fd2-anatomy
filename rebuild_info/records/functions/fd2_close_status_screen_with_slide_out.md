# fd2_close_status_screen_with_slide_out

判斷者：agent

## 參數
- 無：函式不讀任何堆疊參數，也不使用呼叫者傳入的暫存器值（EBX 先保存再當迴圈計數），只讀三個工作區指標全域；回傳值也沒有設定，EAX 是 fd2_composite_battle_frame 返回後留下的值。依據：000196d5, 000196d6, 000196dd, 000196e3, 00019703, 00019742, 0001974a, 0001974b

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是 EBX 計數的 for 迴圈、一般 cdecl 呼叫與 `ADD ESP` 清除，結尾 POP EBX / RET。依據：000196cb, 000196d0, 000196d5, 000196f5, 0001974a, 0001974b

## 時序敏感
- 否：本體只有 5 圈的迴圈，每圈約 8 條指令推參數並呼叫 fd2_slide_panel_down_step，滑出動畫每格的耗時由該 callee（還原 0xFA00 byte、複製面板列、寫 VGA）決定；本函式其餘部分是一次 memmove、三次 free 與一次重繪呼叫，沒有直接存取硬體。依據：000196dd-000196fc, 000196fe-00019747

## 計算類函式
- 否：只算面板起始列 n×0xD+0x70 並複製、釋放畫面緩衝區，不計算遊戲數值。依據：000196e9-000196ec, 000196fe-00019747

## 痕跡候選
- 釋放三個工作區（`data_fd2_ui_slide_anim_accumulator_buf_ptr`、`data_fd2_ui_slide_bg_snapshot_buf_ptr`、`data_fd2_ui_slide_composed_target_buf_ptr`）後沒有把這三個全域清成 0，指標保留已釋放的位址。依據：00019716, 0001971c, 00019724, 0001972a, 00019732, 00019738
- 除了 24 個 CALL 之外，fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger 在 0x35D03 以 JMP 跳到入口（入口 ESP 0 的尾呼叫）。依據：000196cb

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令，傳給 callee 的都是立即數、計算值與全域值。依據：000196cb-0001974b
