# fd2_collect_unmarked_tile_positions

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00014b16-00014b22 | src/battle/btl_aitg.c:104-109 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器，`SUB ESP,0x4` 配置唯一的區域槽（y，框架 −0xC）。src/ 的 `x`、`count`、游標 `range_mark` 與參數都在暫存器（EBX、ESI、EDX、EAX），只有 `y` 在堆疊 |
| 00014b25-00014b29 | src/battle/btl_aitg.c:104,111 | 行為相同 | `MOV EAX,[ESP+0x10]` 以 32 位元讀第 1 個堆疊參數（入口 ESP+4，cdecl，由呼叫者清除），是 `out_buf`，之後當寫入游標直接前進；`XOR ESI,ESI` 是 `count = 0` |
| 00014b2b-00014b31 | src/battle/btl_aitg.c:112-116 | 行為相同 | `MOV EDX,[0x53A51]` 以 32 位元讀 data_fd2_battle_tile_map_ptr（fixup 指向 0x53A51），`ADD EDX,0x7` 加上 `offsetof(battle_tile_map, tiles)`（4）與 `offsetof(battle_tile, range_mark)`（3）的和，指向第 0 格的 range_mark；只在進入迴圈前算一次，換列時不重算。不檢查指標是不是 0 或 `BATTLE_TILE_MAP_DIALOG_ONLY`，src/ 也不檢查 |
| 00014b34-00014b37 | src/battle/btl_aitg.c:117 | 行為相同 | `MOV [ESP],ESI` 把剛清為 0 的 ESI 寫進 y 的槽，是 `y = 0`；`JMP 0x14B3C` 直接到外層條件，第一次進入不經過遞增 |
| 00014b39-00014b39 | src/battle/btl_aitg.c:117 | 行為相同 | `INC dword ptr [ESP]` 是 `y++`，由內層條件不成立時（0x14B55）跳來；游標 EDX 不重設，接著指向下一列的第 0 格 |
| 00014b3c-00014b45 | src/battle/btl_aitg.c:117 | 行為相同 | `MOV EBX,[ESP]`、`CMP EBX,[0x53AC5]` 每輪重新以 32 位元讀 data_fd2_battle_map_height_tiles（fixup 指向 0x53AC5），`JGE 0x14B70` 是有號比較，y 不小於高度就離開；src/ 的 `y` 是 int、全域是 int32，`y < data_fd2_battle_map_height_tiles` 同為有號。高度是 0 或負數時外層迴圈 0 次，回傳 0、沒有任何寫入 |
| 00014b47-00014b49 | src/battle/btl_aitg.c:118 | 行為相同 | `XOR EBX,EBX` 是 `x = 0`（EBX 在外層條件中暫放的 y 到此不再使用）；`JMP 0x14B4F` 直接到內層條件 |
| 00014b4b-00014b4e | src/battle/btl_aitg.c:118,125 | 行為相同 | `ADD EDX,0x4` 把游標前進一個 `battle_tile`（`sizeof(battle_tile)` = 4），`INC EBX` 是 `x++`；收或不收這一格都經過這裡（0x14B60、0x14B6E 都跳來），所以每格游標都前進一次 |
| 00014b4f-00014b55 | src/battle/btl_aitg.c:118 | 行為相同 | `CMP EBX,[0x53AC1]` 每輪重新以 32 位元讀 data_fd2_battle_map_width_tiles（fixup 指向 0x53AC1），`JGE 0x14B39` 是有號比較，x 不小於寬度就換下一列；src/ 的 `x` 是 int、全域是 int32，同為有號。寬度是 0 或負數時內層迴圈 0 次，游標不動 |
| 00014b57-00014b60 | src/battle/btl_aitg.c:119 | 行為相同 | `MOVZX ECX,byte ptr [EDX]` 讀游標所指格的 range_mark（uint8，零擴展），`CMP ECX,0xff`、`JZ 0x14B4B`：等於 `BATTLE_TILE_NOT_IN_RANGE`（0xFF）就跳過這一格，其餘的值（含 0）都收；只讀不寫 tile map |
| 00014b62-00014b67 | src/battle/btl_aitg.c:120-121 | 行為相同 | `MOV [EAX],BL` 寫 1 byte 到輸出項 +0（`tile_pos.x`），值是 x 的低 8 位元；`MOV CL,[ESP]`、`MOV [EAX+0x1],CL` 把 y 的低 8 位元寫到 +1（`tile_pos.y`）；src/ 的 `(uint8)x`、`(uint8)y` 同樣截成 1 byte。先寫 x 再寫 y，不檢查緩衝區大小 |
| 00014b6a-00014b6e | src/battle/btl_aitg.c:122-123 | 行為相同 | `ADD EAX,0x2` 把寫入游標前進一項（`sizeof(tile_pos)` = 2），改的是暫存器中的參數副本；`INC ESI` 是 `count++`；`JMP 0x14B4B` 回到內層的遞增 |
| 00014b70-00014b77 | src/battle/btl_aitg.c:128-129 | 行為相同 | `MOV EAX,ESI` 以 EAX 回傳項數（int）；`ADD ESP,0x4` 釋放 y 的槽，`POP ESI`、`POP EBX` 還原，`RET` 不帶清除量（cdecl，`watcom_abi.md`）。0x14B72 起的結尾也被 fd2_animate_spell_full_screen_flash 在 0x1CB8F 以 `JMP` 共用，是編譯器合併相同結尾的結果，不影響本函式。全函式的副作用只有對輸出緩衝區的 count × 2 byte 寫入，不寫全域、沒有 I/O 與亂數抽取 |
