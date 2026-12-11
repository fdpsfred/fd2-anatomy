# fd2_compute_combat_bubble_screen_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001ec2a-0001ec34 | src/battle/battle.c:506-510 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `rc`（EBX）與 `raised_y`（EAX）都在暫存器，沒有堆疊上的區域變數 |
| 0001ec35-0001ec4d | src/battle/battle.c:512 | 行為相同 | `MOV EDX,[ESP+0x8]` 以 32 位元讀第 1 個堆疊參數 `out_pos`（`PUSH EBX` 後的 +8 即入口 ESP+4，cdecl，由呼叫者清除），之後全程以 EDX 定址；`MOV EBX,[ESP+0xc]` 讀第 2 個參數 `char_idx`，`SHL 2`、`ADD`、`SHL 4` 乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），32 位元乘法溢位時截斷，src/ 的 `uint32` 索引相同；`MOV EBX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45）一次，`ADD` 得 `rc`。不檢查索引範圍與指標是否為 0，src/ 也不檢查 |
| 0001ec4f-0001ec5e | src/battle/battle.c:513-514 | 行為相同 | `MOVZX EAX,byte ptr [EBX]` 零擴展讀 `rc->pos_x`（uint8，+0x00），`SUB EAX,[0x53AA9]` 以 32 位元減去 data_fd2_battle_view_window_origin_x（fixup 指向 0x53AA9），`IMUL EAX,EAX,0x18` 是有號乘 `TILE_SIZE`、`ADD EAX,0x4`，`MOV [EDX],EAX` 寫 `out_pos->x`（int32，+0）。src/ 把兩邊轉成 int 相減，差可以是負數，乘積與和都是 32 位元截斷，與原版相同 |
| 0001ec60-0001ec6d | src/battle/battle.c:515-516 | 行為相同 | 同上，`MOVZX` 讀 `rc->pos_y`（+0x01），減 data_fd2_battle_view_window_origin_y（fixup 指向 0x53AAD），乘 `TILE_SIZE`，`MOV [EDX+0x4],EAX` 寫 `out_pos->y`（int32，+4）。先寫 x 再寫 y，src/ 相同 |
| 0001ec70-0001ec77 | src/battle/battle.c:518 | 行為相同 | `MOVZX EAX,byte ptr [EBX+0x3]` 零擴展讀 `rc->facing`（+0x03），`CMP EAX,0x2`、`JGE 0x1ECA2` 是有號比較，不小於 `FACING_UP`（2，向上、向右）時走下方放置；src/ 的 uint8 提升成 int 再與 `(int)FACING_UP` 比，同為有號，值在 0～255 時有號與無號結果相同 |
| 0001ec79-0001ec89 | src/battle/battle.c:521-526 | 行為相同 | 面向下、左：`MOV EAX,[EDX+0x4]` 讀 `out_pos->y`，`SUB EAX,0x12` 得 `raised_y`，`TEST`、`JGE 0x1EC89` 有號判斷不小於 0；小於 0 時 `ADD dword ptr [EDX+0x4],0x5` 對記憶體讀改寫 y += 5、`JMP 0x1EC8C`，否則 `MOV [EDX+0x4],EAX` 寫回 `raised_y`。src/ 的 `raised_y` 是 int、比較是有號，兩條路各寫 y 一次 |
| 0001ec8c-0001ec9c | src/battle/battle.c:529-532 | 行為相同 | `MOV EAX,[EDX]` 讀 `out_pos->x`，`ADD EAX,0x6c`、`CMP EAX,0x13f`、`JLE 0x1EC9D` 是有號比較，x + 0x6C 不大於 `SCREEN_WIDTH - 1`（319）時跳到右側放置；大於時 `SUB dword ptr [EDX],0x56` 讀改寫 x −= 0x56，`POP EBX`、`RET` 直接返回（cdecl，不帶清除量）。src/ 以 `(int)SCREEN_WIDTH - 1` 讓比較為有號（`src_conventions.md`「列舉、旗標與常數」）並在這裡 `return` |
| 0001ec9d-0001eca1 | src/battle/battle.c:547-548 | 行為相同 | 兩個分支共用的右側放置：從 0x1EC96 的 `JLE` 與 0x1ECC0 的 `JL` 跳來，`ADD dword ptr [EDX],0x1c` 讀改寫 x += 0x1C，`POP EBX`、`RET`。src/ 的兩個分支在不 `return` 時都落到這一句 |
| 0001eca2-0001ecb5 | src/battle/battle.c:536-540 | 行為相同 | 面向上、右：`MOV EAX,[EDX+0x4]` 讀 `out_pos->y`，`ADD EAX,0x25`、`CMP EAX,0xc7`、`JLE 0x1ECB5` 是有號比較，不大於 `SCREEN_HEIGHT - 1`（199）時 `ADD dword ptr [EDX+0x4],0x16`，否則 `ADD dword ptr [EDX+0x4],0x5`、`JMP 0x1ECB9`。src/ 以 `(int)SCREEN_HEIGHT - 1` 讓比較為有號，兩條路各讀改寫 y 一次 |
| 0001ecb9-0001ecc6 | src/battle/battle.c:541-544 | 行為相同 | `MOV EAX,[EDX]` 讀 `out_pos->x`，`SUB EAX,0x56`、`TEST`、`JL 0x1EC9D` 有號判斷，x − 0x56 小於 0 時跳到右側放置；否則 `SUB dword ptr [EDX],0x58` 讀改寫 x −= 0x58，`POP EBX`、`RET`。檢查量 0x56 與左移量 0x58 不同，src/ 照原版寫。全函式的副作用只有 `out_pos` 的兩個 int32，不寫全域、沒有呼叫、I/O 與亂數抽取，沒有迴圈 |
