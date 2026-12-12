# fd2_chapter_18_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000208cf-000208d4 | src/field/chpost.c:263-265 | 行為相同 | `PUSH 0x8`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP+4 的堆疊參數，與 src/ 以 `(void)event_arg` 不使用參數相符；參數由派送點推入並清除，cdecl 由呼叫者清堆疊，所以不讀它不影響堆疊。本體也不呼叫 fd2_check_battle_end_condition，src/ 同樣沒有這個呼叫 |
| 000208d9-000208e5 | src/field/chpost.c:267 | 行為相同 | 推入角色槽 0，呼叫 0x3453E fd2_check_char_is_dead（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JNZ 0x20903`：回傳非 0（死亡）時直接跳到寫入敗北結束碼，對應 `\|\|` 第一項為真時短路 |
| 000208e7-000208f3 | src/field/chpost.c:268 | 行為相同 | 只在角色槽 0 存活時走到；推入角色槽 0x10 再呼叫 fd2_check_char_is_dead，`ADD ESP,4` 清除；`TEST EAX,EAX`／`JNZ 0x20903`：回傳非 0 時跳到寫入，對應 `\|\|` 第二項為真時短路 |
| 000208f5-00020901 | src/field/chpost.c:269 | 行為相同 | 只在角色槽 0 與 0x10 都存活時走到；推入角色槽 0x11 再呼叫 fd2_check_char_is_dead，`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ 0x2090D`：回傳 0（存活）時跳過寫入，非 0 時往下寫入，對應 `\|\|` 第三項。三次判斷都只比較是否為 0，沒有號性問題 |
| 00020903-00020903 | src/field/chpost.c:270 | 行為相同 | `MOV dword [0x53ECC],1`：32 位元寫入 `data_fd2_battle_end_code`，值是 `BATTLE_END_DEFEAT`（1）；三條路徑（0x208E5、0x208F3 的 JNZ 與 0x20901 的落下）都到這裡 |
| 0002090d-00020919 | src/field/chpost.c:273 | 行為相同 | 不論前段有沒有寫入都會走到；推入角色槽 0x34 再呼叫 fd2_check_char_is_dead，`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ 0x20925`：回傳 0 時跳到 RET 不寫入，只比較是否為 0 |
| 0002091b-0002091b | src/field/chpost.c:274 | 行為相同 | `MOV dword [0x53ECC],2`：32 位元寫入 `data_fd2_battle_end_code`，值是 `BATTLE_END_VICTORY`（2）；在敗北的寫入之後執行，兩個條件同時成立時留下 2，與 src/ 兩個 if 的先後相同 |
| 00020925-00020925 | src/field/chpost.c:276 | 行為相同 | `RET`，沒有回傳值，與 `void` 相符 |
