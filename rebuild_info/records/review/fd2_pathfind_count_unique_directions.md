# fd2_pathfind_count_unique_directions

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e3cf-0004e3e2 | src/util/pathfnd.c:1220-1227、src/util/pathfnd.c:1244-1247（組語版）、src/util/pathfnd.c:1204-1207（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架、沒有參數。16 位元 `PUSH BX`、`PUSH ESI`、16 位元 `PUSH AX` 保存，`MOV AH,[0x60077]` 取 `data_fd2_battle_pathfind_current_depth` 當框架數，`LEA ESI,[0x60079]` 指向 `data_fd2_battle_pathfind_step_stack`，`XOR BL,BL` 段數 0，`MOV BH,0xFF`（`PATHFIND_DIRECTION_NONE`）前一個方向。組語版七條逐條相同（`push bx`、`push ax` 編成帶 0x66 前綴的 16 位元推入）；外層函式只回傳區段 `_body` 的值（組語逐條比對 21 對全部相同）。C 版 `frame`、`run_count = 0`、`prev_direction = PATHFIND_DIRECTION_NONE`、`frames_left = 深度` |
| 0004e3e4-0004e3f4 | src/util/pathfnd.c:1228-1235（組語版）、src/util/pathfnd.c:1208-1215（可攜 C 版） | 行為相同 | 迴圈在尾端判斷：`MOV AL,[ESI+3]` 讀框架的 `direction`，與 BH 相等就跳過，不等時 `INC BL`、`MOV BH,AL`；`ADD ESI,8`（`sizeof(pathfind_step_frame)`），`DEC AH`／`JNZ` 8 位元計數，深度 0 時跑 256 次（唯一的呼叫者在深度至少 1 時才呼叫）。組語版八條逐條相同。C 版 `do { ... } while (frames_left != 0)`，`frames_left` 是 `uint8`，計數為 0 時同樣跑 256 次；`run_count` 是 `uint8`，與 BL 同寬 |
| 0004e3f6-0004e400 | src/util/pathfnd.c:1236-1242、src/util/pathfnd.c:1247（組語版）、src/util/pathfnd.c:1216（可攜 C 版） | 行為相同 | `POP AX`、`POP ESI` 還原，`MOV AL,BL`、`SHL AL,2`（8 位元，丟掉段數的最高兩位）回傳在 AL，`POP BX`、`RET`；返回時只有 AL 改變，AH、BX、ESI 是入口值。組語版五條逐條相同，`value [al]`、`modify [eax]`，`RET` 由編譯器補上。C 版 `return (uint8)(run_count << 2)` |
