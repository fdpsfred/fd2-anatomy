# fd2_run_status_screen_member_menu

判斷者：agent

## 參數
- 無：本體沒有讀取任何入口 ESP +k 的堆疊位置，EBX、ESI、EDI 在入口推入保存後才寫入使用，RET 不帶位元組數；也沒有設定回傳值，EAX 是最後一次 callee 返回後留下的值。依據：0002ffaf-0002ffb1, 0002ffc1, 0002ffc3, 0002ffca, 00030011

## 手寫組語函式
- 否：入口是 `PUSH 0x1c` 加 `CALL __CHK` 的編譯器序言，其餘是一般 cdecl 呼叫、`ADD ESP` 清除與 CMP／Jcc 的迴圈控制。依據：0002ffa5, 0002ffaa, 0002ffe0, 00030001, 0003000c

## 時序敏感
- 否：每圈都阻塞在 fd2_party_roster_single_select_loop 等按鍵，動畫節奏由 callee 決定；本體只有全域搬移與比較，沒有直接存取硬體。依據：0002ffbc, 0002ffc5, 0002ffdb, 0002fffc

## 計算類函式
- 否：只選擇隊員、開狀態畫面、還原肖像繪製位移並重新載入 DATO.DAT 肖像資源，沒有任何算術運算。依據：0002ffb2-00030004

## 痕跡候選
- 選擇結果同時存進 EBX 與 ESI 且都和 −1 比較：EBX 為 −1 時跳到 0x30009，ESI 必為 −1 而結束，所以迴圈尾的 `CMP ESI,-0x1`／`JNZ` 在從 0x2FFE3 起的路徑上恆為不等，迴圈實質是以 Esc 跳出的無窮迴圈。依據：0002ffc1, 0002ffc3, 0002ffd0, 0002ffd3, 00030009, 0003000c
- EDI 在每次選擇後讀取 `data_fd2_dialog_active_portrait_blit_offset`，只有在非 Esc 路徑上於狀態畫面返回後寫回；Esc 路徑讀了沒有使用。依據：0002ffca, 0002ffe3

## 只以位址傳出的堆疊實體
- 無：函式沒有區域框架，也沒有把堆疊位址複製到其他暫存器的指令（copies.tsv 為空），傳給 callee 的都是全域值與立即數。依據：0002ffa5-00030011
