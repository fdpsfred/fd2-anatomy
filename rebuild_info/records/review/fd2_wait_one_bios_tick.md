# fd2_wait_one_bios_tick

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013460-00013465 | src/input/input.c:64-65 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式不讀任何暫存器或堆疊參數，src/ 宣告為 `void fd2_wait_one_bios_tick(void)`，四個呼叫者（0x12F5A、0x13123、0x1326C、0x133C4）都不傳參數、不用 EAX |
| 0001346a-00013478 | src/input/input.c:66-68 | 行為相同 | 忙等迴圈：`MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 每一輪重新以 16 位元讀 BIOS 資料區的 tick 計數並有號擴展成 32 位元，src/ 是 `(int32)(int16)BIOS_TICK_WORD`（`BIOS_TICK_WORD` 是 `volatile uint16` 讀 0x46C，每輪重讀）；`CMP EAX,[0x53A0C]` 以 32 位元與 data_fd2_engine_wait_one_bios_tick_last_seen（fixup 指向 0x53A0C，int32）比較，`JZ 0x1346A` 只看相等，相等就再轉一輪，沒有有號無號之分。迴圈本體是空的，沒有寫入；進入時 tick 已經與存下的值不同就 0 輪（只讀一次、比一次）直接離開 |
| 0001347a-00013482 | src/input/input.c:69-70 | 行為相同 | 離開迴圈後 `MOV EAX,0x46C`、`MOVSX EAX,word ptr [EAX]` 再讀一次 tick（不沿用 0x1346F 讀到的值），有號擴展後的 32 位元值以 `MOV [0x53A0C],EAX` 整個寫進 data_fd2_engine_wait_one_bios_tick_last_seen；src/ 同樣第二次寫出 `BIOS_TICK_WORD` 而產生第二次讀取，轉成 `(int32)(int16)` 後存進 int32 全域。這是函式唯一的寫入 |
| 00013487-00013487 | src/input/input.c:71 | 行為相同 | `RET`，沒有要還原的暫存器、沒有堆疊參數要清除；EAX 留著最後讀到的 tick 值，呼叫者都不用，src/ 沒有回傳值 |
