# fd2_pathfind_check_destination_save_path

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e401-0004e41d | src/util/pathfnd.c:1312-1319、src/util/pathfnd.c:1337-1340（組語版）、src/util/pathfnd.c:1289-1294（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架；DL、DH 是座標。`CMP DL,[0x60071]`、`CMP DH,[0x60072]` 與 `data_fd2_battle_pathfind_dst_x`／`_dst_y` 相等比較，不等就跳到 `RET`；`MOV AH,[0x60077]` 取深度，`CMP AH,[0x60078]`／`JA` 無號大於 `data_fd2_battle_pathfind_best_path_length` 就跳到 `RET`。組語版七條逐條相同；外層函式只呼叫區段 `_body`（組語逐條比對 22 對全部相同）。C 版 `x != dst_x \|\| y != dst_y \|\| depth > best`（`uint8` 無號）時返回 |
| 0004e41f-0004e427 | src/util/pathfnd.c:1320-1322（組語版）、src/util/pathfnd.c:1295-1299（可攜 C 版） | 行為相同 | `MOV [0x60078],AH` 先把深度存成新的最佳長度，`OR AH,AH`／`JE` 深度 0 就跳到 `RET`（`fd2_pathfind_to_destination` 對起點格的那一次呼叫，只會把最佳長度設成 0）。組語版三條逐條相同；C 版先寫最佳長度，深度為 0 時返回 |
| 0004e429-0004e444 | src/util/pathfnd.c:1323-1335（組語版）、src/util/pathfnd.c:1300-1308（可攜 C 版） | 行為相同 | `PUSH ESI`、`PUSH EDI`，`LEA ESI,[0x60079]`、`MOV EDI,[0x60073]`；迴圈在尾端判斷：`MOV AL,[ESI+3]` 讀框架的 `direction`、`STOSB` 寫進輸出緩衝區（DF 為 0）、`ADD ESI,8`（`sizeof(pathfind_step_frame)`）、`DEC AH`／`JNZ`，共深度次；`POP EDI`、`POP ESI`、`RET`。組語版逐條相同：前面四個跳躍的目標是最後一條 `RET`，以單獨一個字串的標籤 `H2:` 寫在區段結尾，`RET` 由編譯器補上；`modify [eax]`。重建版這個函式是 pathfnd.obj 的最後一個函式，走訪範圍多算進 CRT 模組 `stk` 開頭的 7 bytes，記在 `tests/asm_align/flow_exceptions.tsv`。C 版 `do { *path_out = frame->direction; ... } while (steps_left != 0)`，`steps_left` 是 `uint8`；只在深度不為 0 時進入，與原版相同 |
