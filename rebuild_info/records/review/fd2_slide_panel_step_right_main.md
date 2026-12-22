# fd2_slide_panel_step_right_main

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001af99-0001afa7 | src/anim/aniwalk.c:550-555 | 行為相同 | 編譯器序言：`PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP；`MOV EDI,[ESP+0x14]` 把第 1 個堆疊參數（入口 ESP +4，`src_buffer`）載入 EDI，之後當來源游標。cdecl 兩個參數，沒有回傳值。重建版整個函式的 42 條指令與原版逐條相同 |
| 0001afab-0001afab | src/anim/aniwalk.c:557 | 行為相同 | `MOV EBP,0xAA`：`row_bytes` = `PARTY_OVERVIEW_WIDE_PANEL_WIDTH` |
| 0001afb0-0001afbc | src/anim/aniwalk.c:558-560 | 行為相同 | `CMP dword [ESP+0x18],4`（入口 ESP +8，`frame_idx`）、`JLE 0x1AFBE`：有號比較，大於 4 時 `MOV EBX,0x4B`（`dst_off` = 0x4B）並跳過 else 區塊。參數是 uint32，src/ 以 `(int)` 轉成有號再比較 |
| 0001afbe-0001afca | src/anim/aniwalk.c:561-562 | 行為相同 | `MOV EAX,4`、`SUB EAX,[ESP+0x18]`、`IMUL EAX,EAX,0x32` 是 `x_shift`（畫格 0 到 4 是 200、150、100、50、0），`LEA EBX,[EAX+0x4B]` 是 `dst_off` 的欄。32 位元有號運算，不檢查負的畫格索引 |
| 0001afcd-0001afd7 | src/anim/aniwalk.c:563 | 行為相同 | `ADD EAX,0xF5`（0x4B + `PARTY_OVERVIEW_WIDE_PANEL_WIDTH`，面板右緣）、`CMP EAX,0x140`（`SCREEN_WIDTH`）、`JLE 0x1AFE0`：有號比較，等於 320 時不裁切。畫格 0 到 2 的右緣是 445、395、345，要裁切；畫格 3、4 是 295、245 |
| 0001afd9-0001afde | src/anim/aniwalk.c:564 | 行為相同 | `MOV EBP,0x140`、`SUB EBP,EBX`：`row_bytes` = `SCREEN_WIDTH` 減目的欄（畫格 0 到 2 是 45、95、145）；只縮短長度，來源起點不變 |
| 0001afe0-0001afe0 | src/anim/aniwalk.c:575 | 行為相同 | `XOR ESI,ESI`：`row = 0`，編譯器排在兩個游標的加法之前 |
| 0001afe2-0001afe8 | src/anim/aniwalk.c:572-573 | 行為相同 | `ADD EDI,0x2E8B`：`src_buffer` 加上第 0x25 列第 0x4B 欄的位移（0x25 × 0x140 + 0x4B，面板的左上角）；`ADD EBX,0x2E40`：目的欄加上第 0x25 列的起點（0x25 × 0x140） |
| 0001afee-0001afee | src/anim/aniwalk.c:575 | 行為相同 | `JMP 0x1B00F` 先到迴圈條件 |
| 0001aff0-0001afff | src/anim/aniwalk.c:576-577 | 行為相同 | 由右到左推入 EBP（長度）、EDI（來源）、`[0x53A49]` 的值加 EBX（`data_fd2_graphics_work_area_ptr` + `dst_off`，每列重讀一次全域），`CALL 0x373C4`（memmove，cdecl），`ADD ESP,0xC` 清除三個引數。只寫工作區，來源只讀 |
| 0001b002-0001b008 | src/anim/aniwalk.c:578-579 | 行為相同 | `ADD EDI,0x140`、`ADD EBX,0x140`：來源與目的各前進一列 `SCREEN_PITCH` |
| 0001b00e-0001b012 | src/anim/aniwalk.c:575 | 行為相同 | `INC ESI`、`CMP ESI,0x75`（`PARTY_OVERVIEW_MAIN_PANEL_HEIGHT`）、`JL 0x1AFF0`：有號比較，從 0 起固定 117 次，沒有 0 次的情形 |
| 0001b014-0001b018 | src/anim/aniwalk.c:581 | 行為相同 | 還原 EBP、EDI、ESI、EBX，`RET`；EAX 留著最後一次 memmove 的回傳值，呼叫者不讀 |
