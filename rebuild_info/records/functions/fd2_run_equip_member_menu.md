# fd2_run_equip_member_menu

判斷者：agent

## 參數
- 無：本體沒有讀取任何入口 ESP +k 的堆疊位置，EBX 在入口推入保存後才寫入使用；離開時 JZ 到 fd2_run_sell_item_menu 的共用尾段 0x2F881（POP EBX／RET，不帶位元組數），EAX 留著 fd2_close_intro_dialog_with_slide_out 返回後的值，沒有回傳值的用途（src/ 宣告為 void）。依據：0002f88d, 0002f89d, 0002f8a7, 0002f881, 0002f882

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是以 JMP 回到 0x2F88E 的無窮迴圈、一般 cdecl 呼叫與 `ADD ESP` 清除，離開時跳到編譯器合併的共用尾段。依據：0002f883, 0002f888, 0002f8ba, 0002f8e0, 0002f8e8, 0002f8a7

## 時序敏感
- 否：每圈都阻塞在 fd2_party_roster_single_select_loop 與 fd2_equip_unequip_inventory_menu 等待玩家輸入，動畫節奏由 callee 決定；本體只有全域搬移、一次比較與一次載入資源，沒有直接存取硬體。依據：0002f898, 0002f8b5, 0002f8db

## 計算類函式
- 否：只把隊伍人數複製到選單項目數、依選擇結果分派到裝備子選單並重新載入說話者肖像，不計算遊戲數值。依據：0002f88e-0002f8e8

## 痕跡候選
- 無。依據：0002f883

## 只以位址傳出的堆疊實體
- 無：函式沒有區域框架，也沒有把堆疊位址複製到其他暫存器的指令，傳給 callee 的都是全域值、表格元素與字串位址。依據：0002f883-0002f8e8
