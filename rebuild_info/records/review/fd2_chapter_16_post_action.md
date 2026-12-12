# fd2_chapter_16_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002084a-0002084f | src/field/chpost.c:193-195 | 行為相同 | `PUSH 0x8`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP+4 的堆疊參數，與 src/ 以 `(void)event_arg` 不使用參數相符；參數由派送點推入並清除，cdecl 由呼叫者清堆疊，所以不讀它不影響堆疊 |
| 00020854-00020854 | src/field/chpost.c:197 | 行為相同 | 呼叫 0x205BE fd2_check_battle_end_condition，沒有參數，不使用回傳值 |
| 00020859-00020865 | src/field/chpost.c:199 | 行為相同 | 推入角色槽 0x41（本章以友軍 NPC 出場的蜜蒂），呼叫 0x3453E fd2_check_char_is_dead（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ 0x20871`：回傳 0（存活）時跳到 RET 不寫入，非 0（死亡）時往下寫入，對應 `!= 0` 的條件。只比較是否為 0，沒有號性問題 |
| 00020867-00020867 | src/field/chpost.c:200 | 行為相同 | `MOV dword [0x53ECC],1`：32 位元寫入 `data_fd2_battle_end_code`，值是 `BATTLE_END_DEFEAT`（1），覆蓋 fd2_check_battle_end_condition 寫的結束碼 |
| 00020871-00020871 | src/field/chpost.c:202 | 行為相同 | `RET`，沒有回傳值，與 `void` 相符 |
