# fd2_check_keyboard_buffer_nonempty

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010620-0001062a | src/input/input.c:25-26 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測與 `SUB ESP,0x4`（配置暫存 head 讀值的唯一堆疊槽），由建置選項與編譯器產生，src/ 沒有對應的敘述；函式沒有參數（入口後不讀任何暫存器或入口 ESP 以上的堆疊位置），重建版的探測量同為 8 |
| 0001062d-0001062d | src/input/input.c:27 | 行為相同 | `XOR EDX,EDX`：`key_waiting = 0`，回傳值的初值 |
| 0001062f-00010645 | src/input/input.c:29-34 | 行為相同 | 第 29-31 行的 `FD2_REPLAY` 區段（`fd2_replay_pump()`）只在 replay 建置編入，正式建置沒有對應的指令，原版也沒有。0x1062F 載入硬體位址 0x41A（`BIOS_KBD_HEAD`，BIOS 資料區，沒有 fixup）、0x10634 以 `MOVSX` 讀 16 位元的 head 並有號擴展，0x10637 存進堆疊槽；0x1063A 載入 0x41C（`BIOS_KBD_TAIL`）、0x1063F 以 `MOVSX` 讀 tail；0x10642 `CMP EAX,[ESP]`、0x10645 `JZ` 是相等比較，相等時跳過設 1。src/ 的 `(int16)BIOS_KBD_HEAD != (int16)BIOS_KBD_TAIL` 先讀 head、後讀 tail（兩個都是 volatile 讀取，各讀一次，順序與原版相同），`(int16)` 對應 `MOVSX`；只做相等比較，擴展的號性不影響結果。兩個位址只被讀取，沒有寫入，不消耗緩衝區。重建版這一段的指令與原版逐條相同（堆疊槽是編譯器為先讀的 head 產生的暫存，src/ 沒有對應的變數） |
| 00010647-00010647 | src/input/input.c:35 | 行為相同 | `MOV EDX,0x1`：`key_waiting = 1`，只在 head 與 tail 不等時執行 |
| 0001064c-00010651 | src/input/input.c:37-38 | 行為相同 | `MOV EAX,EDX` 把 0 或 1 放進 EAX 回傳，`ADD ESP,0x4` 收回堆疊槽，`RET` 不清除參數（沒有參數）。回傳值只有 0 與 1：第 1 階段後續事項第 539 則提到 `fd2_wait_input_with_status_panel_repaint` 經 0x18B7F 返回時 EAX 留著本函式的非 0 值，那是該函式的回傳型別問題，本函式的回傳不受影響，這裡沒有要改的地方 |
