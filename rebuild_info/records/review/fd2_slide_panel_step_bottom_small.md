# fd2_slide_panel_step_bottom_small

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b14b-0001b158 | src/anim/aniwalk.c:699-704 | 行為相同 | 入口 `PUSH 0x20`、`CALL 0x36CD7`（`__CHK`）是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。cdecl、兩個堆疊參數。EBP 是 `row_count`；EBX 先是 `frame_idx`，之後是 `row`；EDI 是 `src_buffer`；ESI 是 `dst_off`；`dst_y` 在 EAX。整個函式重建版的 50 條指令與原版逐條相同 |
| 0001b159-0001b161 | src/anim/aniwalk.c:699-706 | 行為相同 | EDI = 入口 +4 的 `src_buffer`，EBX = 入口 +8 的 `frame_idx`；EBP = 0xF（`PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT`） |
| 0001b166-0001b169 | src/anim/aniwalk.c:708 | 行為相同 | `frame_idx` 與 8 比，有號的 `JL` 跳到結尾 0x1B1E2，什麼都不畫；src/ 轉成 `int` 比較，負值同樣直接返回 |
| 0001b16f-0001b179 | src/anim/aniwalk.c:710-711 | 行為相同 | 與 0xC 比，`JLE`（有號）進入位移計算；大於 0xC 時 `dst_y` = 0xAC。呼叫者只傳 0～0xB（0x1B2E9、0x1B3EA），這個分支在遊戲中走不到 |
| 0001b17b-0001b18a | src/anim/aniwalk.c:712-716 | 行為相同 | EBX = (4 − (EBX − 8)) × 4，存回 `frame_idx` 所在的暫存器；EAX = EBX + 0xAC 是 `dst_y`。畫格 8～0xC 得 0xBC、0xB8、0xB4、0xB0、0xAC。減法與左移取低 32 位元，號性不影響結果 |
| 0001b190-0001b19e | src/anim/aniwalk.c:717-719 | 行為相同 | EBX + 0xBB（編譯器把 0xAC 與列數 0xF 合併，等於 `dst_y` + 0xF）與 0xC8 比，有號的 `JLE` 跳過；否則 EBP = `dst_y` − 0xC8。只有畫格 8 成立（0xCB），列數是 −12，不是畫面內的 12 列；src/ 照原式寫 |
| 0001b1a4-0001b1b4 | src/anim/aniwalk.c:722-724 | 行為相同 | `dst_y` × 0x140（×4 加自己再 ×64）+ 0x81 存進 ESI（`dst_off`）；EDI 加 0xD781，即來源第 0xAC 列第 0x81 欄 |
| 0001b1ba-0001b1bc | src/anim/aniwalk.c:726 | 行為相同 | `XOR EBX,EBX`，跳到 0x1B1DE 的測試：`row` 從 0 開始，先測試再執行 |
| 0001b1be-0001b1ce | src/anim/aniwalk.c:727-728 | 行為相同 | 推入長度 0x3F（`PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH`）、EDI、0x53A49 `data_fd2_graphics_work_area_ptr` 的值 + ESI，呼叫 0x373C4 `memmove`（cdecl，`ADD ESP,0xC`）；全域指標每列重讀一次 |
| 0001b1d1-0001b1d7 | src/anim/aniwalk.c:729-730 | 行為相同 | 來源與目的位移各加 0x140（`SCREEN_PITCH`） |
| 0001b1dd-0001b1e0 | src/anim/aniwalk.c:726 | 行為相同 | `INC EBX`、`CMP EBX,EBP`、`JL`（有號）：兩個變數都是 `int`；列數是負值時一次也不執行 |
| 0001b1e2-0001b1e6 | src/anim/aniwalk.c:732 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`；沒有設定回傳值，src/ 是 `void` |
