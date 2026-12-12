# fd2_wait_ticks_or_keypress_with_palette

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e5c0-0001e5cc | src/input/input.c:501-504 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `start_tick`（ESI）、`max_ticks`（EDI）、`done`（DL）都在暫存器。重建版的探測量同為 0x10 |
| 0001e5cd-0001e5d6 | src/input/input.c:501,506 | 行為相同 | `MOV EDI,[ESP+0x10]` 以 32 位元讀第 1 個堆疊參數 `max_ticks`（三個 PUSH 後的 +0x10 即入口 ESP+4，cdecl，由呼叫者清除）；`MOV ESI,0x46C`、`MOVSX ESI,word ptr [ESI]` 以 word 讀 BIOS 資料區的 tick 計數（`BIOS_TICK_WORD`，volatile，線性位址 0x46C，沒有 fixup）一次並有號延伸成 int，是 `start_tick = (int)(int16)BIOS_TICK_WORD` |
| 0001e5d9-0001e5e3 | src/input/input.c:507-509 | 行為相同 | 迴圈開頭（0x1E606 跳回這裡）：`CALL 0x4DFCC` 是 `fd2_update_palette_cycle_anim()`，`CALL 0x10620` 是 `fd2_check_keyboard_buffer_nonempty()`，兩者都沒有參數，呼叫順序與 src/ 相同；`MOV DL,AL` 只取回傳值的低 8 bit 當旗標，是 `done = (uint8)...`。迴圈本體至少執行 1 次（do-while） |
| 0001e5e5-0001e5f1 | src/input/input.c:510-511 | 行為相同 | `MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 重新以 word 讀 tick 並有號延伸，`SUB EAX,ESI` 減去起點（32 位元，不截斷成 16 位元），`CMP EAX,EDI`、`JGE 0x1E5FF` 是有號比較，經過量大於或等於 `max_ticks` 就去設旗標。src/ 的 `(int)(int16)BIOS_TICK_WORD - start_tick >= (int)max_ticks` 同為有號；這次讀到的值只用在這個比較 |
| 0001e5f3-0001e5fd | src/input/input.c:512 | 原本不同、已由行為修正 commit 修正 | 經過量未達參數時：`MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 第二次以 word 讀 tick（不沿用 0x1E5EA 的值），`CMP EAX,ESI`、`JGE 0x1E601` 有號比較，不小於起點就跳過設旗標；小於起點（16 位元 word 繞回或午夜歸零）時落到 0x1E5FF。`\|\|` 的短路與 asm 相同：第一個條件成立時不做第二次讀取。原本 src/ 只讀一次，已由行為修正 commit「src/input: fd2_wait_ticks_or_keypress_with_palette 迴圈內兩次比較各自重讀 BIOS tick（行為修正，0x1E5EA、0x1E5F8）」改成在條件中直接再讀一次 `BIOS_TICK_WORD`；重建版編出相同的兩次讀取 |
| 0001e5ff-0001e606 | src/input/input.c:513-515 | 行為相同 | `MOV DL,0x1` 是 `done = 1`；`MOVZX EAX,DL`、`TEST EAX,EAX`、`JZ 0x1E5D9` 在旗標為 0 時回到迴圈開頭，是 `while (done == 0)`。按鍵、經過量到達或 tick 繞回都結束迴圈；沒有按鍵且 tick 不前進時不會結束（與原版相同，等待長度由計時器決定） |
| 0001e608-0001e610 | src/input/input.c:516-517 | 行為相同 | `CALL 0x4E031` 是 `fd2_clear_keyboard_buffer()`，沒有參數；`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`），沒有回傳值。全函式的副作用只有三個 callee 與 tick 的讀取，不寫全域、沒有亂數抽取 |
