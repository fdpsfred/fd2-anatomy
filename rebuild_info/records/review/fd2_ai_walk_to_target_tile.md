# fd2_ai_walk_to_target_tile

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00014b78-00014b86 | src/battle/btl_aitg.c:421-446 | 行為相同 | 入口 `PUSH 0x70`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x34` 配置區域變數。cdecl、四個堆疊參數在入口 +4～+0x10，呼叫者清除（`watcom_abi.md`）。重建版多一個堆疊槽（探測量 0x74、`SUB ESP,0x38`）：第二次 abs(dx) 的結果另佔一槽，原版存回 dx 的槽（0x14E15）；保存的暫存器相同 |
| 00014b89-00014b9d | src/battle/btl_aitg.c:448 | 行為相同 | 第 3 個參數（`[ESP+0x50]`，入口 +0xC）以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值放 EBX。src/ 以 `runtime_char *` 的索引取址，重建版編出同樣的 ×0x50，不檢查索引 |
| 00014b9f-00014bb6 | src/battle/btl_aitg.c:449-452 | 行為相同 | `MOVZX byte [EBX+0x3B]`（`move_range`）、`[EBX]`（`pos_x`）、`[EBX+1]`（`pos_y`）零延伸存進框架 −0x38、−0x34、−0x30，`[EBX+0x20]`（`job_id`）放 ESI。src/ 的 uint8 欄位指定給 uint32，同樣零延伸 |
| 00014bba-00014bc7 | src/battle/btl_aitg.c:453-455 | 行為相同 | 以第 3 個參數呼叫 fd2_check_char_is_flying（0x1F183，cdecl 一個參數），`TEST EAX,EAX`、`JZ`：回傳非 0 時 ESI 改成 0x13（`JOB_DRAGON_KNIGHT`）。src/ 的 `!= 0` 對回傳 int 的函式同為 `TEST EAX,EAX` |
| 00014bcc-00014bd5 | src/battle/btl_aitg.c:456-458 | 行為相同 | `MOVZX byte [EBX+8]`（`char_id`）、`CMP EAX,0x1c`、`JNZ`：等於 `CHAR_DAKSE` 時 ESI 改成 1（`JOB_SWORDSMAN`），排在飛行的判斷之後，所以會蓋掉 0x13 |
| 00014bda-00014be5 | src/battle/btl_aitg.c:460 | 行為相同 | 推入 ESI 呼叫 fd2_get_movement_cost_table_for_job（0x4E555，cdecl 一個參數），回傳的移動消耗列位址放 ESI 並存進框架 −0x3C |
| 00014be9-00014bf5 | src/battle/btl_aitg.c:461 | 行為相同 | 推入 0x20（`AI_PATH_BUFFER_SIZE`）呼叫 malloc（0x36D16），回傳位址放 EDI 並存進框架 −0x28；不檢查是否為 0，src/ 也不檢查 |
| 00014bf9-00014c06 | src/battle/btl_aitg.c:462 | 行為相同 | 推入 0x800（`AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE`）呼叫 malloc，回傳位址存進框架 −0x2C；不檢查是否為 0 |
| 00014c0a-00014c13 | src/battle/btl_aitg.c:463 | 行為相同 | 推入第 4 個參數（`[ESP+0x54]`，入口 +0x10）呼叫 fd2_paint_threat_overlay_for_team（0x145CD，cdecl 一個參數）；本函式不判斷這個參數的值 |
| 00014c16-00014c47 | src/battle/btl_aitg.c:465-470 | 行為相同 | 由右到左推入 0x53A69 `data_fd2_tile_attribute_flags_buffer_ptr` 的值、0x53A51 `data_fd2_battle_tile_map_ptr` 的值、0（`PATHFIND_MODE_PATH`）、第 2 個參數、第 1 個參數、路徑緩衝區、移動力、起點 y、起點 x、移動消耗列，呼叫 fd2_pathfind_to_destination（0x4E1A6，cdecl 十個參數），`ADD ESP,0x28`；`CMP EAX,0xff`、`JNZ 0x14D47`：不是 `PATHFIND_UNREACHABLE` 時直接到候選格的挑選。src/ 的十個引數依序相同。重建版在比較前多一條 `MOVZX EAX,AL`：util.h 把這個函式宣告成回傳 uint8，原版的呼叫者直接比較 EAX；callee 以 `XOR EAX,EAX`、`MOV AL,[0x60078]` 回傳，EAX 的高位元是 0，兩種比較的結果相同 |
| 00014c4d-00014c58 | src/battle/btl_aitg.c:471-472 | 行為相同 | 推入 `data_fd2_battle_tile_map_ptr` 的值呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC，cdecl 一個參數） |
| 00014c5b-00014c8e | src/battle/btl_aitg.c:473-478 | 行為相同 | 第二次呼叫 fd2_pathfind_to_destination：第 8 個參數 1（`PATHFIND_MODE_PATH_TIEBREAK`）、第 4 個參數 0x1C（`AI_PATHFIND_EXTENDED_STEPS`，取代角色的移動力），其餘與第一次相同；回傳的步數存進框架 −0x20，`CMP EAX,0xff`、`JZ 0x14D47`：仍找不到路徑時目標不變。重建版同樣多一條 `MOVZX EAX,AL`，理由同上 |
| 00014c94-00014cab | src/battle/btl_aitg.c:479-481 | 行為相同 | 清除格標記（fd2_battle_reset_tile_transient_state）後以第 4 個參數再呼叫 fd2_paint_threat_overlay_for_team |
| 00014cae-00014ccc | src/battle/btl_aitg.c:482-485 | 行為相同 | 由右到左推入屬性表、tile map、移動力（框架 −0x38）、起點 y、起點 x、移動消耗列，呼叫 fd2_init_movement_range_floodfill（0x4E040，cdecl 六個參數），`ADD ESP,0x18`：以角色自己的移動力標出可到達的格 |
| 00014ccf-00014ce3 | src/battle/btl_aitg.c:488-491 | 行為相同 | ESI＝起點 x、EBX＝起點 y（沿路徑走的目前格），框架 −0x1C、−0x18 的選定座標設成第 1、2 個參數（目標）。src/ 的四個指定相同；重建版把 x 放 EBX、y 放 ESI |
| 00014ce7-00014cef | src/battle/btl_aitg.c:494 | 行為相同 | EDI（步的索引）清 0，0x53A51 `data_fd2_battle_tile_map_ptr` 的值讀進 EDX 一次（迴圈內不重讀；迴圈內沒有呼叫，值不會變），跳到 0x14D22 的條件。src/ 在 for 的初始式中依同樣的順序指定，重建版同為 `XOR EDI,EDI`、`MOV EDX,[...]` |
| 00014cf1-00014d02 | src/battle/btl_aitg.c:498-504 | 行為相同 | 方向碼不是 0 的三種情形：等於 1（`FACING_LEFT`）時 `SUB ESI,EAX`（EAX 就是 1，x − 1）；等於 2（`FACING_UP`）時 `DEC EBX`（y − 1）；其他值 `INC ESI`（x + 1）。src/ 的 `else if` 順序相同，重建版同樣以 `SUB reg,EAX` 做 −1 |
| 00014d03-00014d1d | src/battle/btl_aitg.c:505-509 | 行為相同 | 0x53AC1 `data_fd2_battle_map_width_tiles` × y + x，`MOVZX byte [EDX+EAX*4+7]`（`tiles[...]` 的 `range_mark`：位移 4 + 3），`CMP EAX,0xff`、`JZ`：不是 `BATTLE_TILE_NOT_IN_RANGE` 時把目前格存進選定座標，所以留下的是路徑上最後一個在移動範圍內的格。寬度每一步都重讀；不檢查座標是否在地圖內（方向碼來自 callee 找到的路徑）。重建版的定址方式相同 |
| 00014d21-00014d35 | src/battle/btl_aitg.c:494-497 | 行為相同 | `INC EDI`；`CMP EDI,[ESP+0x24]`、`JGE 0x14D37` 有號比較，索引 ≥ 步數時離開（步數 0 時 0 次）；`MOVZX byte [EDI+EAX]` 零延伸讀出路徑緩衝區的方向碼，`TEST EAX,EAX`、`JNZ 0x14CF1`；是 0（`FACING_DOWN`）時 `INC EBX`（y + 1）後跳到 0x14D03。src/ 的 direction 是 int，重建版同為 `MOVZX`、`TEST EAX,EAX` |
| 00014d37-00014d43 | src/battle/btl_aitg.c:511-512 | 行為相同 | 選定座標寫回第 1、2 個參數的槽（入口 +4、+8）：之後的候選格挑選以它為目標。src/ 同樣改寫參數 |
| 00014d47-00014d5e | src/battle/btl_aitg.c:516-518 | 行為相同 | 三條路徑（第一次就找到、兩次都找不到、改過目標）的匯合點：清除格標記，再以第 4 個參數呼叫 fd2_paint_threat_overlay_for_team |
| 00014d61-00014d82 | src/battle/btl_aitg.c:519-522 | 行為相同 | 以角色自己的移動力呼叫 fd2_init_movement_range_floodfill，六個引數同 0x14CAE（移動消耗列取自框架 −0x3C） |
| 00014d85-00014d92 | src/battle/btl_aitg.c:523 | 行為相同 | 由右到左推入第 4 個參數、第 3 個參數，呼叫 fd2_mark_char_occupant_tiles_for_team（0x146D1，cdecl 兩個參數），`ADD ESP,8`：同一方其他角色所在格標成不在範圍內 |
| 00014d95-00014da1 | src/battle/btl_aitg.c:524 | 行為相同 | 推入候選格緩衝區位址呼叫 fd2_collect_unmarked_tile_positions（0x14B16，cdecl 一個參數），回傳的格數存進框架 −0x20（與長距離路徑的步數同一槽；src/ 是同一個變數 count，兩個值的生存期不重疊） |
| 00014da5-00014dbd | src/battle/btl_aitg.c:526-529 | 行為相同 | 選定座標設成（可能已改寫的）第 1、2 個參數；最小距離（框架 −0x14）與同距離的決勝值（−0x24）都設成 0xFF |
| 00014dc5-00014dce | src/battle/btl_aitg.c:530 | 行為相同 | EDI 從 0 起；0x14DC9 `INC EDI` 是遞增，也是不採用時（0x14E3E、0x14E44）與採用後（0x14E56）的落點；`CMP EDI,[ESP+0x24]`、`JGE 0x14E5B` 有號比較，格數 ≤ 0 時 0 次。重建版的排列相同 |
| 00014dd4-00014dde | src/battle/btl_aitg.c:531-532 | 行為相同 | 候選格緩衝區 + 索引 × 2（`tile_pos` 大小），`MOVZX byte` 零延伸讀出 +0（x）放 ESI、+1（y）放 EBX。重建版以 `LEA`、`ADD` 先算出該筆的位址再讀 +0、+1，指令數相同、讀的是同樣的兩個 byte |
| 00014de3-00014e0a | src/battle/btl_aitg.c:535-538 | 行為相同 | x − 第 1 個參數存進框架 −0x40（dx），呼叫 abs（0x375E2）結果放 EBP；之後才算 y − 第 2 個參數存進 −0x44（dy），呼叫 abs 加到 EBP：曼哈頓距離。32 位元減法，兩個座標都在 0～255，差值當有號數。src/ 的敘述順序相同（先取 \|dx\| 再算 dy） |
| 00014e0c-00014e36 | src/battle/btl_aitg.c:539 | 行為相同 | 再呼叫 abs(dx) 存回 dx 的槽、abs(dy)，相減後再取 abs：\|\|dx\| − \|dy\|\|，結果在 EAX 與 EDX。abs 共呼叫五次，沒有副作用。src/ 的 `abs((dx = abs(dx)) - abs(dy))` 呼叫順序相同 |
| 00014e38-00014e56 | src/battle/btl_aitg.c:540-546 | 行為相同 | `CMP EBP,[ESP+0x30]`、`JL` 採用；`JNZ` 不採用；相等時 `CMP EAX,[ESP+0x20]`、`JGE` 不採用：距離有號小於目前最小值，或相等而決勝值有號小於目前值時，更新選定座標、最小距離與決勝值，所以完全相同時保留先收集到的格。src/ 的條件與四個指定相同 |
| 00014e5b-00014e72 | src/battle/btl_aitg.c:549-551 | 行為相同 | 清除格標記，再以第 4 個參數呼叫 fd2_paint_threat_overlay_for_team |
| 00014e75-00014ea6 | src/battle/btl_aitg.c:552-556 | 行為相同 | 第三次呼叫 fd2_pathfind_to_destination：模式 0（`PATHFIND_MODE_PATH`）、目的地是選定座標（框架 −0x1C、−0x18）、步數是角色的移動力，其餘同第一次；回傳值放 EBP。重建版以 `MOVZX EBP,AL` 取回傳值（理由同 0x14C42），值相同 |
| 00014ea9-00014eb4 | src/battle/btl_aitg.c:557-558 | 行為相同 | 清除格標記 |
| 00014eb7-00014ecc | src/battle/btl_aitg.c:560-563 | 行為相同 | `TEST EBP,EBP`、`JZ 0x14ED1`：步數不為 0 時由右到左推入步數、路徑緩衝區、第 3 個參數，呼叫 fd2_walk_path_animation_loop（0x13488，cdecl 三個參數），`ADD ESP,0xC`，之後 EBP＝1。回傳 0xFF（找不到路徑）時同樣不為 0，照樣以 0xFF 步呼叫並回傳 1；src/ 的 `walked != 0` 相同 |
| 00014ed1-00014ee6 | src/battle/btl_aitg.c:565-566 | 行為相同 | 依序以路徑緩衝區、候選格緩衝區呼叫 free（0x37416）；每條路徑都會釋放 |
| 00014ee9-00014eeb | src/battle/btl_aitg.c:567 | 行為相同 | `MOV EAX,EBP` 回傳 0 或 1，`JMP 0x11011` 到 fd2_noop_stub_1011 的共用結尾（另一份紀錄）。重建版以自己的 `ADD ESP`、`POP`、`RET` 結尾，不清除參數（cdecl） |
