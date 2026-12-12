# fd2_give_item_to_first_player_char

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c220-0001c22b | src/ui_menu/status.c:1057-1059 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存兩個被呼叫者保存的暫存器（EBX 放角色索引、ESI 放道具 ID），沒有 `SUB ESP`，沒有堆疊上的區域變數。重建版的探測量同為 0x14 |
| 0001c22c-0001c232 | src/ui_menu/status.c:1057,1061 | 行為相同 | `MOV ESI,[ESP+0xc]` 以 32 位元讀第 1 個堆疊參數 `item_id`（兩次 PUSH 後的 +0xC 即入口 ESP+4，cdecl，由呼叫者清除），之後不改寫；`XOR EBX,EBX` 是 `char_idx = 0`；`JMP 0x1C235` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001c234-0001c23b | src/ui_menu/status.c:1061 | 行為相同 | `INC EBX` 是 `char_idx++`，只有 0x1C255（不是我方）與 0x1C264（背包已滿）跳來這裡；`CMP EBX,[0x53BEB]` 以 32 位元讀 data_fd2_battle_runtime_char_count（fixup 指向 0x53BEB），`JGE 0x1C266` 是有號比較，索引不小於角色數就離開。src/ 的 `char_idx` 是 `int`、全域是 `int32`，同為有號比較；每輪重讀全域，src/ 每輪也重讀。角色數為 0 或負數時一次都不進入本體，直接返回 |
| 0001c23d-0001c255 | src/ui_menu/status.c:1062 | 行為相同 | `MOV EAX,EBX`、`SHL EAX,0x2`、`ADD EAX,EBX`、`SHL EAX,0x4` 以 32 位元把索引乘 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定）；`MOV EDX,[0x53A45]` 每輪重讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`MOVZX EAX,byte ptr [EDX+EAX+0x6]` 以 byte 零擴展讀 `team`（位移 0x06），`CMP EAX,0x2` 與 `TEAM_PLAYER`（2）比較，`JNZ 0x1C234` 不是我方就換下一個角色。src/ 直接以全域索引（不先存進區域指標），所以同樣在每輪呼叫之後重讀指標；存進區域變數時編成在迴圈前讀一次放進 ESI、多保存 EDI，行為相同但指令不同，函式標頭註明了這一點。不檢查指標是不是 0 |
| 0001c257-0001c264 | src/ui_menu/status.c:1063-1064 | 行為相同 | `PUSH ESI`、`PUSH EBX` 依 cdecl 由右到左推入 `item_id`、`char_idx`，`CALL 0x1BB8C` 呼叫 fd2_add_item_to_inventory（原型 `(uint32 char_idx, uint32 item_id)`，`int` 索引以同樣 32 bit 傳入），`ADD ESP,0x8` 由呼叫者清除；`CMP EAX,-0x1` 以完整 32 位元與 `INVENTORY_ADD_FULL`（−1）比較，`JZ 0x1C234` 背包已滿時換下一個角色，否則（`INVENTORY_ADD_DONE`）落到返回。`&&` 的短路與原版相同：不是我方時不呼叫。這個函式自己不寫全域、沒有 I/O 與亂數抽取，副作用只有 callee 寫入的背包格 |
| 0001c266-0001c268 | src/ui_menu/status.c:1064-1067 | 行為相同 | `POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`），沒有回傳值（`void`）；放入成功的提早返回與迴圈走完的結束共用這一段 |
