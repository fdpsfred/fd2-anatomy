# fd2_play_game_over_sequence

判斷者：agent

## 參數
- 沒有參數：入口序言後只 PUSH EBX 保存，EBX 在 0x22E90 以 fd2_load_dat_resource 的回傳值寫入前沒有被讀；本體沒有讀取 EAX、EDX、ECX 或入口 ESP 以上的堆疊槽；沒有回傳值，尾段 JMP 進 fd2_cleanup_dialog_sprite_buffer 的 free 呼叫後 POP EBX、RET，EAX 是 free 留下的值，src/ 宣告為 void。依據：00022e66, 00022e90, 00022ef0, 00022ef1, 00015e94, 00015e9c, 00015e9d

## 手寫組語函式
- 否：入口是 `PUSH 0x1C` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 `ADD ESP` 清除；結尾 `PUSH EBX` 後 JMP 到 fd2_cleanup_dialog_sprite_buffer 的 `CALL free`／`ADD ESP,4`／`POP EBX`／`RET` 是編譯器的尾段合併。依據：00022e5c, 00022e61, 00022e70, 00022ef0, 00022ef1, 00015e94-00015e9d

## 時序敏感
- 否：本體是固定順序的一串呼叫，沒有自己的迴圈或硬體存取；停留時間由 fd2_wait_n_bios_ticks 依 BIOS tick（1、9、0x24）決定，淡入淡出與繪圖的時間在 callee 內。依據：00022e73-00022e75, 00022ec5-00022ec7, 00022ee6-00022ee8

## 計算類函式
- 否：沒有任何運算，只依序停止樂曲、淡出、載入 FDOTHER.DAT 資源 0x4F、清畫面、畫兩張精靈並淡入、等待後釋放，不計算遊戲數值。依據：00022e67-00022ef1

## 痕跡候選
- 傳給 fd2_set_bgm_track_with_fade 的第 2 個參數 1 不會被使用：第 1 個參數是 −1，callee 在 0x259A1 走淡出停止分支並在 0x259B9 返回。依據：00022e67, 00022e69, 000259a1, 000259b9

## 只以位址傳出的堆疊實體
- 無：沒有任何把堆疊位址複製到暫存器的指令，傳給 callee 的值都是立即數、FDOTHER.DAT 檔名字串位址或 EBX 中的精靈表指標。依據：00022e5c-00022ef1
