# fd2_chapter_17_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020872-00020877 | src/field/chpost.c:240-242 | 行為相同 | `PUSH 0x28`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；不保存暫存器、不配置框架。本體沒有指令讀入口 ESP+4 的堆疊參數，與 src/ 以 `(void)event_arg` 不使用參數相符；參數由派送點推入並清除，cdecl 由呼叫者清堆疊，所以不讀它不影響堆疊 |
| 0002087c-0002087c | src/field/chpost.c:244 | 行為相同 | 呼叫 0x205BE fd2_check_battle_end_condition，沒有參數，不使用回傳值 |
| 00020881-0002088d | src/field/chpost.c:246 | 行為相同 | 推入角色編號 0x12（`CHAR_MITTI`，蜜蒂），呼叫 0x33499 fd2_check_party_has_char_id（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JNZ 0x208CE`：回傳非 0（蜜蒂在名冊中）時直接跳到 RET，略過後面的判斷，對應外層 `== 0` 的條件。只比較是否為 0，沒有號性問題 |
| 0002088f-0002089b | src/field/chpost.c:247-248 | 行為相同 | 只在名冊沒有蜜蒂時走到；推入戰場角色槽 0x34，呼叫 0x3453E fd2_check_char_is_dead（cdecl 一個參數），`ADD ESP,4` 清除；`TEST EAX,EAX`／`JZ 0x208CE`：回傳 0（存活）時跳到 RET，非 0 時往下，對應 `!= 0` 的條件。第 17 章 FDFIELD.DAT 的戰場設定有 16 個隊伍槽，接著 36 筆出場組 0 的出場紀錄（槽 0x10～0x33），下一筆是出場組 1 唯一的一筆：我方的蜜蒂（角色編號 0x12）；fd2_chapter_17_init 只在名冊沒有蜜蒂時放出組 1，所以這時槽 0x34 就是客串出戰的蜜蒂。槽號是該章資料決定的，寫成字面值 |
| 0002089d-000208c1 | src/field/chpost.c:249-250 | 行為相同 | 由右到左推入 9 個參數：1（肖像眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、2（對話頁）、`PUSH dword [0x53A79]` 即 `data_fd2_current_chapter_text_ptr` 的值（src/ 轉成 `uint32` 傳入，同為 32 位元）；呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除 9 個參數，不使用回傳值 |
| 000208c4-000208c4 | src/field/chpost.c:251 | 行為相同 | `MOV dword [0x53ECC],1`：32 位元寫入 `data_fd2_battle_end_code`，值是 `BATTLE_END_DEFEAT`（1），在對話之後寫入，覆蓋 fd2_check_battle_end_condition 寫的結束碼；與 src/ 先呼叫對話再寫入的順序相同 |
| 000208ce-000208ce | src/field/chpost.c:253-254 | 行為相同 | `RET`，沒有回傳值，與 `void` 相符；0x2088D 的 JNZ 與 0x2089B 的 JZ 都跳到這裡 |
