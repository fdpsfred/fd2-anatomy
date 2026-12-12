# fd2_chapter_15_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020822-00020827 | src/field/chpost.c:167-169 | 行為相同 | `PUSH 0x8`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP+4 的堆疊參數，與 src/ 以 `(void)event_arg` 不使用參數相符；參數由派送點推入並清除，cdecl 由呼叫者清堆疊，所以不讀它不影響堆疊 |
| 0002082c-0002082c | src/field/chpost.c:171 | 行為相同 | 呼叫 0x205BE fd2_check_battle_end_condition，沒有參數，不使用回傳值 |
| 00020831-0002083d | src/field/chpost.c:173 | 行為相同 | 推入角色槽 0x40，呼叫 0x3453E fd2_check_char_is_dead（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ 0x20849`：回傳 0（存活）時跳到 RET 不寫入，非 0（死亡）時往下寫入，對應 `!= 0` 條件。只比較是否為 0，沒有號性問題 |
| 0002083f-0002083f | src/field/chpost.c:174 | 行為相同 | `MOV dword [0x53ECC],1`：32 位元寫入 `data_fd2_battle_end_code`，值是 `BATTLE_END_DEFEAT`（1），覆蓋 fd2_check_battle_end_condition 寫的結束碼 |
| 00020849-00020849 | src/field/chpost.c:176 | 行為相同 | `RET`，沒有回傳值，與 `void` 相符 |
