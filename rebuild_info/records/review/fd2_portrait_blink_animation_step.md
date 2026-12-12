# fd2_portrait_blink_animation_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000164e8-000164ed | src/dialog/dialog.c:317-319 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有 `SUB ESP` 與暫存器保存：函式沒有參數（不讀入口 ESP 以上的堆疊、不用傳入的暫存器），src/ 的 `mouth_frame` 只在 EAX 中。重建版的探測量同為 0x10 |
| 000164f2-000164ff | src/dialog/dialog.c:321-322 | 行為相同 | `INC dword ptr [0x53A14]` 以 32 位元遞增 data_fd2_dialog_portrait_blink_subtick_counter（fixup 指向 0x53A14，src/ 型別 uint32），回繞時同為 32 位元截斷；`CMP ...,0x2`、`JNZ 0x1653C` 是等於比較，不分號性，不等於 `PORTRAIT_BLINK_CALLS_PER_PHASE`（2）就跳過整個換畫格區塊、直接到播放音效。計數只在等於 2 時歸 0，所以從 0 起每 2 次呼叫進入區塊一次 |
| 00016501-00016510 | src/dialog/dialog.c:323-326 | 行為相同 | `INC dword ptr [0x53A10]` 以 32 位元遞增 data_fd2_dialog_portrait_blink_frame_idx（fixup 指向 0x53A10，uint32）；`CMP ...,0x4`、`JNZ 0x1651A` 等於比較，等於 `PORTRAIT_BLINK_PHASE_COUNT`（4）時 `MOV dword ptr [0x53A10],0x0` 以 32 位元寫 0。計數在 0～3 循環 |
| 0001651a-00016524 | src/dialog/dialog.c:327-330 | 行為相同 | `MOV EAX,[0x53A10]` 以 32 位元重讀計數（歸 0 之後的值）當 `mouth_frame`；`CMP EAX,0x3`、`JNZ 0x16529` 等於比較，等於 `PORTRAIT_BLINK_PHASE_COUNT - 1`（3）時 `MOV EAX,0x1` 改成畫格 1。src/ 的條件再讀一次全域，重建版與改寫前的建置機器碼相同（code_compare ALL SAME），同樣只讀一次記憶體；兩次讀之間沒有寫入，行為相同。畫出的畫格依序為 0、1、2、1 |
| 00016529-0001652f | src/dialog/dialog.c:331 | 行為相同 | `PUSH EAX` 是唯一的堆疊參數（32 位元畫格編號），`CALL 0x16559` 呼叫 fd2_paint_portrait_to_dialog_area（原型 `void (uint32 frame)`，cdecl），`ADD ESP,0x4` 由呼叫者清除；回傳值不用 |
| 00016532-00016532 | src/dialog/dialog.c:332 | 行為相同 | `MOV dword ptr [0x53A14],0x0` 在畫完之後才把分頻計數以 32 位元寫 0；寫入順序（畫格計數、畫肖像、分頻計數歸 0）與 src/ 相同 |
| 0001653c-0001654b | src/dialog/dialog.c:334-335 | 行為相同 | 不論有沒有換畫格都會執行。依 cdecl 由右往左推入：`PUSH 0x1` 第 3 個參數播放次數 1、`PUSH 0x2` 第 2 個參數 `COMMON_SFX_TEXT_TICK`（2）、`PUSH dword ptr [0x53EEC]` 第 1 個參數以 32 位元讀 data_fd2_audio_fdother_sfx_bank_buf_ptr（fixup 指向 0x53EEC）的值，src/ 轉成 uint32 傳；`CALL 0x25A96` 呼叫 fd2_play_sfx_with_handle（原型 `void (uint32, int, int)`），`ADD ESP,0xc` 由呼叫者清除三個參數 |
| 0001654e-00016558 | src/dialog/dialog.c:336-337 | 行為相同 | `PUSH 0x1`、`CALL 0x17AA9` 呼叫 fd2_wait_n_bios_ticks（原型 `void (uint32 n_ticks)`）等待 1 個 BIOS tick，`ADD ESP,0x4` 由呼叫者清除；`RET` 不帶清除量（cdecl，`watcom_abi.md`），沒有回傳值。全函式沒有迴圈、I/O 與亂數抽取，直接的副作用只有兩個全域計數 |
