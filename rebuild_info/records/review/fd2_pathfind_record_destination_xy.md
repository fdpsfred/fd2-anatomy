# fd2_pathfind_record_destination_xy

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004e3b3-0004e3b8 | src/util/pathfnd.c:1148-1151、src/util/pathfnd.c:1161-1164（組語版）、src/util/pathfnd.c:1139-1140（可攜 C 版） | 行為相同 | 沒有 `__CHK` 與堆疊框架；EBX 是格 `range_mark` 的位址，DL、DH 是座標。`MOV AL,[EBX-1]` 讀 `flags`，`TEST AL,0x40`（`BATTLE_TILE_FLAG_UNIT`）`JE` 沒有就跳到 `RET`。組語版三條逐條相同；外層函式只呼叫區段 `_body`（組語逐條比對 10 對全部相同）。C 版由 `tile_mark - offsetof(battle_tile, range_mark)` 得格位址，`tile->flags & BATTLE_TILE_FLAG_UNIT` |
| 0004e3ba-0004e3ce | src/util/pathfnd.c:1152-1159、src/util/pathfnd.c:1165（組語版）、src/util/pathfnd.c:1141-1144（可攜 C 版） | 行為相同 | `PUSH EDI`、`MOV EDI,[0x60073]`，把 DL、DH 寫到 `data_fd2_battle_pathfind_path_output_buffer_ptr` 的 [0]、[1]，`MOV byte ptr [0x60078],1` 把 `data_fd2_battle_pathfind_best_path_length` 設成 1（不是步數，只讓結果不等於 `PATHFIND_UNREACHABLE`），`POP EDI`、`RET`。組語版逐條相同：`JE` 的目標是最後一條 `RET`，以單獨一個字串的標籤 `P1:` 寫在區段結尾，`RET` 由編譯器補上，跳躍落在它上面；`modify [eax]`（只改 AL）。C 版寫兩個 byte 與最佳長度 |
