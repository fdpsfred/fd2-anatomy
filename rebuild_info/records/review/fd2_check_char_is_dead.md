# fd2_check_char_is_dead

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003453e-00034543 | src/battle/battle.c:1114-1115 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 char_idx，回傳值在 EAX（`watcom_abi.md`），沒有保存任何暫存器（只用 EAX、EDX） |
| 00034548-00034553 | src/battle/battle.c:1117 | 行為相同 | 從入口 +4 讀 char_idx，以 `SHL 2`、`ADD`、`SHL 4` 算出 char_idx*0x50（`sizeof(runtime_char)`）；位移是 32 位元無號乘法，與 uint32 索引的陣列下標相同，沒有有號擴展 |
| 00034556-0003455b | src/battle/battle.c:1117 | 行為相同 | 讀全域指標 `data_fd2_battle_runtime_char_array_ptr`（0x53A45），以 byte 讀第 char_idx 個元素 +0x05 的 `flags`（uint8）；只讀不寫，沒有副作用 |
| 0003455f-00034564 | src/battle/battle.c:1116-1118 | 行為相同 | `AND AL,0x1` 只留 `CHARFLAG_DEAD`，`MOVZX EAX,AL` 零擴展後回傳 0 或 1，與 src/ 的 uint8 提升成 int 後與 1 做 AND 相同。遮罩寫成 `(int)CHARFLAG_DEAD` 才編成原版的位元組 `AND AL`、之後 `MOVZX`（三條）；不轉型時重建版是 `MOVZX EAX,byte`、`AND EAX,1`（兩條），行為相同而每次呼叫少一條指令，src/ 註解附 0x3455F；`RET` 不帶堆疊調整，參數由呼叫者清除 |
