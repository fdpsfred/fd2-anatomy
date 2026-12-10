# fd2_dialog_yes_no_prompt_loop

判斷者：agent

## 參數
- 無傳入參數：函式不讀入口 ESP 以上的堆疊槽，進入時保存 EBX、ESI、EDI、EBP 後都先重新賦值（ESI、EDI 在 0x19964～0x19966 設定、EDI 在 0x19990 改成框繪製基準、EBX 在 0x19983 載入、EBP 在 0x1998D 設成倒數），EAX、ECX、EDX 進入後沒有被讀取。依據：0001995d-00019966, 00019983, 0001998d, 00019990
- 回傳值 EAX：按下確認鍵（掃描碼 0xE0、0x52、0x1C、0x39）時為 1，按下取消鍵（0x01、0x53）時為 −1，兩條路徑都先把 `data_fd2_dialog_blink_phase_oscillator` 清為 0，再 JMP 到 0x13FCC 的共用尾段（`ADD ESP,0x18`、POP EBP／EDI／ESI／EBX、RET）返回；選中的框留在 `data_fd2_ui_menu_cursor_idx`（0 左框、1 右框），呼叫者在回傳 1 後再讀它。依據：00019d83-00019da8, 00019dad-00019dc6, 00013fcc, 00017053, 0001705c, 0002f2ae, 0002f2b9

## 手寫組語函式
- 否：入口是 `PUSH 0x44` 加 `CALL __CHK` 的編譯器序言，保存暫存器後 `SUB ESP,0x18` 配置區域變數，以兩個 MOVSD 複製陣列初值、以 SAR 31 加 IDIV 做有號取餘數，cdecl 呼叫後以 `ADD ESP` 清除，收尾跳進 fd2_ai_advance_to_nearest_team_target 內相同的編譯器尾段 0x13FCC。依據：00019953, 00019958, 00019961, 0001996b, 0001996c, 00019988, 0001998b, 000199b1, 00019da8, 00019dc6

## 時序敏感
- 是：展開動畫的 4 個畫格沒有任何 tick 等待或節流，每畫格以 memmove 還原 0x56 列 × 0x136 byte 的列帶、畫兩個框精靈並以 fd2_blit_rectangle 把 0xC0 列 × 0x138 byte 推到 VGA，動畫速度完全取決於這些迴圈的執行時間；之後的輪詢迴圈以 BIOS tick 差值至少 2 才步進，閃爍與眨眼的速度不取決於指令數。依據：00019a44-00019b05, 00019b07-00019b2e

## 計算類函式
- 否：只以 fd2_advance_rng_state 的回傳值對 30 取餘數決定眨眼間隔、計算緩衝區與畫面位址、推進框精靈位移與閃爍相位並分派按鍵，不計算遊戲數值。依據：0001997c-0001998d, 00019be0-00019bf1, 00019d0a-00019d2c, 00019d7c-00019df2

## 痕跡候選
- 肖像畫格 0 的位移只以 MOVZX 讀畫格位移表 +0 的低 byte（0x19B9F），同函式的畫格 3 以 dword 讀 +0xC（0x19C07），fd2_paint_portrait_to_dialog_area 在 0x16579 也以 dword 讀同一張表；位移不小於 0x100 時畫格 0 的位址會不同。依據：00019b9f, 00019c07, 00016579

## 只以位址傳出的堆疊實體
- 無：0x19964 的 MOV EDI,ESP 只當兩個 MOVSD 的目的指標，把 `data_fd2_dialog_prompt_expand_template` 的第 0、1 項複製到框架 −0x28 起 4 個 dword 的角落狀態陣列，之後 EDI 在 0x19990 被改寫成工作區的框繪製基準；陣列與其餘區域變數的讀寫都以 [ESP+…] 取值，傳給 callee 的都是值與全域位址。依據：00019964, 0001996b, 0001996c, 00019990, 00019a98, 00019aad, 00019d0a
