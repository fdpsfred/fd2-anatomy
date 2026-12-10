# fd2_wrapper_clear_keyboard_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017ee8-00017eee | src/ui_menu/status.c:231-232、src/battle/btl_init.c:42-43 | 行為相同 | `CALL 0x4E031`（fd2_clear_keyboard_buffer，沒有參數）、`POP EBX`、`RET` 不清除參數（cdecl）。這是只保存 EBX、沒有區域變數的兩個函式共用的結尾：fd2_open_status_screen_with_slide_in 的迴圈在 0x17EC8 以 `JL` 離開時進入（本片段緊接在它的迴圈之後），fd2_init_battle_state_for_chapter 在 0x20678 以 `JMP` 進入。沒有 CALL 指向它，進入時沿用進入者的框架，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版的兩個函式各自以 `CALL fd2_clear_keyboard_buffer`、`POP EBX`、`RET` 結尾 |
