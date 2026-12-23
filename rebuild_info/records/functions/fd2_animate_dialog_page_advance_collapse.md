# fd2_animate_dialog_page_advance_collapse

判斷者：agent

## 參數
- 無：函式不讀入口 ESP 以上的堆疊槽，進入時保存 EBX、ESI、EDI、EBP 後都先重新賦值（ESI、EDI 由 0x197F6～0x19805 設定，EBP 在 0x19856 歸零，EBX 在 0x19862 才載入），EAX、ECX、EDX 進入後沒有被讀取；結尾 JMP 到 0x17E03 的共用尾段（ADD ESP,0x10、POP、RET），沒有設定回傳值。依據：000197ef-000197f2, 000197f6-00019805, 00019856, 00019862, 0001994e

## 手寫組語函式
- 否：入口是 `PUSH 0x3c` 加 `CALL __CHK` 的編譯器序言，保存暫存器後 `SUB ESP,0x10` 配置區域陣列，以兩個 MOVSD 複製初值，其餘是 cdecl 推參數後 `ADD ESP` 清除的呼叫與迴圈，結尾跳到與 fd2_render_horizontal_bar_segments 共用的編譯器尾段 0x17E03。依據：000197e5, 000197ea, 000197f3, 000197fd, 000197fe, 0001984e, 0001994e

## 時序敏感
- 是：4 個畫格的收合動畫沒有任何 tick 等待或節流，每畫格以 memmove 還原 0x56 列 × 0x136 byte 的列帶、畫兩個選項框精靈並以 fd2_blit_rectangle 把 0xC0 列 × 0x138 byte 推到 VGA，收尾再以 memmove 直接寫 0x56 列到 VGA；動畫速度完全取決於這些迴圈的執行時間。依據：000198fc-0001990d, 0001985d-0001989f, 000198f3, 00019913-0001994c

## 計算類函式
- 否：只計算緩衝區與畫面位址、推進兩個選項框精靈的水平位移並呼叫繪圖與複製函式，不計算遊戲數值。依據：000197ff-0001994c

## 痕跡候選
- 無。依據：000197e5

## 只以位址傳出的堆疊實體
- 無：0x197F6 的 MOV EDI,ESP 只當兩個 MOVSD 的目的指標，把 `data_fd2_dialog_advance_collapse_template` 的兩項複製到框架 −0x20 起的 4 個 dword 選項框狀態陣列，之後 EDI 在 0x197FF 被改寫成工作區位址；陣列其餘的讀寫都以 [ESP+…] 取值，傳給 callee 的都是值。依據：000197f6, 000197fd, 000197fe, 000197ff, 000198a5, 000198ba
