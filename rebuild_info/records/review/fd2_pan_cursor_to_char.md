# fd2_pan_cursor_to_char

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012d7b-00012d80 | src/ui_menu/cursor.c:281-282 | 行為相同 | 編譯器序言 `PUSH 0xc`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；__CHK 清除它推入的參數，本函式不保存任何暫存器 |
| 00012d85-00012d98 | src/ui_menu/cursor.c:283 | 行為相同 | `[ESP+4]` 是入口 +4 的 cdecl 堆疊參數 `char_idx`（uint32）；`MOV EAX,EDX`、`SHL EAX,2`、`ADD EDX,EAX`、`SHL EDX,4` 得 `char_idx` × 0x50（`runtime_char` 的元素大小），無號 32 位元乘法沒有溢位檢查，與 C 的陣列索引相同；`MOV EAX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr`（fixup 指向該指標），相加得 `ch`；不檢查索引範圍 |
| 00012d9a-00012dab | src/ui_menu/cursor.c:285 | 行為相同 | `MOVZX EDX,byte ptr [EAX]` 讀 `ch->pos_x`（+0x00，uint8）、`MOVZX EAX,byte ptr [EAX+1]` 讀 `ch->pos_y`（+0x01，uint8），都是零擴展成 int；依 cdecl 由右到左推入（先 `pos_y` 再 `pos_x`）後 `CALL fd2_pan_cursor_to_tile_animated`（0x12CEA），`ADD ESP,8` 由呼叫者清除兩個參數；不設 EAX 就 `RET`，函式為 void，沒有全域寫入 |
