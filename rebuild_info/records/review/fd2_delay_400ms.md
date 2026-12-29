# fd2_delay_400ms

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000353cc-000353cc | src/util/misc.c:398-400 | 行為相同 | `PUSH 0x190` 以 32 位元推入 400，作為 delay 的第 1 個堆疊參數（等待的毫秒數），src/ 的 `delay(400)` 相同。沒有堆疊探測序言、沒有保存暫存器、不讀任何參數，src/ 的原型是 `void fd2_delay_400ms(void)`。原版沒有 CALL 指向這個入口：0x35893 以 JMP 尾端跳入、0x353C9 之後由 fd2_chapter_event_handler_36__ch24_reinforcement 直接落入，進入方式不影響這段的行為 |
| 000353d1-000353d9 | src/util/misc.c:400-401 | 行為相同 | `CALL 0x375B2` 呼叫 CRT 的 `delay`（fixup 指向 0x375B2），`ADD ESP,0x4` 由呼叫者清除 4 byte 參數（cdecl，`watcom_abi.md`），`RET` 不帶清除量、沒有回傳值。全函式的副作用只有這次延遲，不寫全域、沒有亂數抽取；0x34A09 與 0x34BDD 以 JMP 借用 0x353D1 起的這三條指令，是那兩個函式自己的延遲，不屬於這個函式的行為 |
