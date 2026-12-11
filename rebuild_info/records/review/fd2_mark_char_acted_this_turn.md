# fd2_mark_char_acted_this_turn

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00013512-00013517 | src/battle/btl_turn.c:184-185 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項與編譯器產生，src/ 沒有對應的敘述；函式沒有區域變數，不配置堆疊槽，重建版的探測量同為 4 |
| 0001351c-00013530 | src/battle/btl_turn.c:186 | 行為相同 | 0x1351C `MOV EDX,[ESP+0x4]` 讀唯一的堆疊參數 `char_idx`（32 位元，不擴展、不檢查範圍）；0x13520-0x13527 `MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EAX,EDX`、`SHL EAX,0x4` 算出 `char_idx * 0x50`，即 `sizeof(runtime_char)`（`RUNTIME_CHAR_SIZE`，由 `ASSERT_SIZE` 固定），32 位元溢位時截斷，兩邊相同；0x1352A `MOV EDX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向 0x53A45，與 header 宣告的位址相同），在參數讀完之後才讀、只讀一次；0x13530 `OR byte ptr [EDX+EAX+0x5],0x80` 對 +0x05 的位元組（`runtime_char.flags`，`ASSERT_OFFSET` 固定在 0x05）設位元 7（`CHARFLAG_ACTED` = 0x80），是位元組大小的讀改寫，其餘 7 個位元不變，不碰相鄰的位元組。src/ 的 `data_fd2_battle_runtime_char_array_ptr[char_idx].flags \|= CHARFLAG_ACTED` 是同一個位址、同一個遮罩；`\|=` 的 enum 常數不必寫成 `(int)`（`src_conventions.md`「列舉、旗標與常數」）。唯一的副作用是這一個位元組的寫入，不寫全域、不呼叫別的函式。重建版這一段的指令與原版逐條相同（只有 `MOV EAX,EDX`、`ADD EAX,EDX` 的編碼方向不同） |
| 00013535-00013535 | src/battle/btl_turn.c:187 | 行為相同 | `RET` 不帶清除量：堆疊參數由呼叫者清除（`watcom_abi.md` 的堆疊呼叫）。函式是 `void`，src/ 的宣告（`src/include/battle.h`）也是 `void`：EAX 留著 `char_idx * 0x50`、EDX 留著陣列指標，都不是回傳值。原版的 11 個呼叫處是 0x13E80、0x1713D、0x18ADC、0x18FF3、0x19021、0x19094、0x1A477、0x1BE4E、0x35D7F、0x35F29、0x35F4D；第 1 階段後續事項第 226 則（0x35F31-0x35F37 第二次呼叫前重讀事件旗標陣列）與第 294 則（0x35D7D 推入固定的索引 1）講的是 `src/field/chevt2.c` 中呼叫者的寫法與註解，本函式只寫 `runtime_char.flags`、不寫事件旗標陣列，沒有要改的地方，兩則由呼叫者各自的單位處理 |
