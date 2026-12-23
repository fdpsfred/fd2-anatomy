# fd2_animate_combat_speech_bubbles

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001eb05-0001eb12 | src/anim/anicombt.c:1050-1055 | 行為相同 | 入口 `PUSH 0x2C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP。cdecl、兩個堆疊參數，沒有區域槽，ESP 為入口 −0x10，參數在 [ESP+0x14]（`attacker_idx`）與 [ESP+0x18]（`defender_idx`）；區域變數都在暫存器：EBX `frame`、ESI `sprite_id`、EDI `defender_block`、EBP `attacker_block`。重建版整個函式的指令序列與暫存器和原版逐條相同（80 條）。`attacker_block` 沒有初值，與原版的 EBP 相同（第一次寫入在 0x1EBBC）；讀它的地方都先判斷第 1 筆的 `x`，迴圈中沒有改變那個 `x` 的寫入，所以讀到時一定已寫過 |
| 0001eb13-0001eb21 | src/anim/anicombt.c:1057-1058 | 行為相同 | `PUSH [ESP+0x18]`（`defender_idx`）、`PUSH 0x53A30`（`data_fd2_battle_combat_speech_bubble_pos_pairs` 第 0 筆的位址），`CALL 0x1EC2A` fd2_compute_combat_bubble_screen_pos，`ADD ESP,8`。第 0 筆是防守方 |
| 0001eb24-0001eb37 | src/anim/anicombt.c:1059 | 行為相同 | 第一個 `PUSH [ESP+0x18]` 是 `defender_idx`，ESP 下移後第二個同樣寫法的是 `attacker_idx`；`CALL 0x1F0DC` fd2_check_can_counter_attack(attacker_idx, defender_idx)，回傳的 32 位元值以 `CMP EAX,1`、`JNZ` 判斷，不等於 1（−1）走 else。相等比較，沒有號性問題 |
| 0001eb39-0001eb4a | src/anim/anicombt.c:1060-1061 | 行為相同 | `PUSH [ESP+0x14]`（`attacker_idx`）、`PUSH 0x53A38`（第 1 筆的位址，0x53A30 + `sizeof(combat_bubble_pos)`），`CALL 0x1EC2A`；`JMP` 跳過 else |
| 0001eb4c-0001eb4c | src/anim/anicombt.c:1062-1064 | 行為相同 | 防守方不能反擊：把 −1（`COMBAT_BUBBLE_POS_NONE`）以 dword 寫進 0x53A38，即第 1 筆的 `x`；`y` 不寫 |
| 0001eb56-0001eb5e | src/anim/anicombt.c:1066 | 行為相同 | EBX 從 0 起，先跳到測試；0x1EB5A `INC EBX` 是各個回到迴圈開頭的跳躍（0x1EBCB、0x1EBE7、0x1EC00）的目標。`CMP EBX,0xA`、有號的 `JGE` 離開；`frame` 是 int，共 10 格，沒有跑 0 次的情形 |
| 0001eb64-0001eb8c | src/anim/anicombt.c:1067-1072 | 行為相同 | `LEA ESI,[EBX+0x27]`：`PORTRAIT_SHEET_COMBAT_PANEL_OPEN_FIRST` + `frame`（0x27～0x30）。由右到左推入 `sprite_id`、[0x53A34]（第 0 筆的 `y`）、[0x53A30]（`x`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、[0x53AD1]（`data_fd2_resource_portrait_sheet_ptr`），`CALL 0x15F0E` fd2_alloc_and_blit_indexed_sprite_chunk，`ADD ESP,0x18`；回傳的畫面備份位址存 EDI。座標每格都從全域重新讀出 |
| 0001eb8e-0001ebbc | src/anim/anicombt.c:1073-1078 | 行為相同 | `CMP dword ptr [0x53A38],-1`、`JZ` 跳過；否則以同一個 `sprite_id` 與第 1 筆的 `y`（0x53A3C）、`x`（0x53A38）再畫一次，回傳值存 EBP |
| 0001ebbe-0001ebc5 | src/anim/anicombt.c:1080 | 行為相同 | `PUSH 0x19`、`CALL 0x375B2` delay：每格等 25 ms，包括最後一格 |
| 0001ebc8-0001ebcb | src/anim/anicombt.c:1083 | 行為相同 | `CMP EBX,9`、有號的 `JGE` 回到遞增：最後一格（9）不還原畫面 |
| 0001ebcd-0001ebdd | src/anim/anicombt.c:1084 | 行為相同 | 推入 0x140、0xA0000、EDI，`CALL 0x15E71` fd2_cleanup_dialog_sprite_buffer：把防守方面板下的畫面放回並釋放備份。與畫的順序相同（先防守方），兩塊重疊時照原版的結果 |
| 0001ebe0-0001ec00 | src/anim/anicombt.c:1085-1088 | 行為相同 | 第 1 筆的 `x` 是 −1 就回到遞增；否則以 EBP 同樣還原攻擊方的畫面，再跳回遞增 |
| 0001ec05-0001ec0b | src/anim/anicombt.c:1090 | 行為相同 | 迴圈結束後 `PUSH EDI`、`CALL 0x37416` free：最後一格的備份只釋放、不還原，展開的面板留在畫面上 |
| 0001ec0e-0001ec1d | src/anim/anicombt.c:1091-1092 | 行為相同 | 第 1 筆的 `x` 不是 −1 時釋放 EBP；是 −1 時沒有配置過，跳過 |
| 0001ec20-0001ec29 | src/anim/anicombt.c:1094-1095 | 行為相同 | `MOV EAX,0x53A30`：回傳 `data_fd2_battle_combat_speech_bubble_pos_pairs` 的位址；還原 EBP、EDI、ESI、EBX，`RET`（呼叫者清堆疊） |
