# fd2_convert_battle_tiles_to_24px

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001399c-000139a9 | src/battle/btl_init.c:503-508 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,4` 配置一個區域變數（圖塊數）。沒有參數，cdecl |
| 000139ac-000139b5 | src/battle/btl_init.c:510 | 行為相同 | 0x53A5D `data_fd2_battle_scene_tile_gfx_ptr` 所指的 `MOVZX word [EAX+4]`（`tile_sheet_header.tile_count`）零延伸，以 32 位元存 `[ESP]`。src/ 的 `tile_count` 是 int |
| 000139b8-000139d2 | src/battle/btl_init.c:511-512 | 行為相同 | `SHL 3`、`ADD`、`SHL 6`：圖塊數 × 0x240（`TILE_SIZE * TILE_SIZE`），`ADD EAX,6`（`sizeof(tile_sheet_header)`）當 malloc（0x36D16）的大小，結果放 EDI；`TEST EAX,EAX`、`JNZ 0x139DE` |
| 000139d4-000139d9 | src/battle/btl_init.c:513-514 | 行為相同 | 配置失敗：`PUSH 0x50122`（"Out of memory at rease shape !!!\n"）後 `JMP 0x10056`：fd2_load_save_and_init_engine 結尾的 printf、`PUSH 1`、`JMP exit`，印出訊息後以 1 結束程式、不返回。src/ 直接寫 printf 與 `exit(1)`，重建版是自己的呼叫（多 3 條指令），同樣不返回 |
| 000139de-000139ec | src/battle/btl_init.c:517-519 | 行為相同 | `MOV word [EDI],0x18`、`MOV word [EDI+2],0x18`（`TILE_SIZE`）、`[EDI+4]` = 圖塊數的低 16 位元：新圖塊表的檔頭 |
| 000139f0-00013a09 | src/battle/btl_init.c:520 | 行為相同 | 推入圖塊數 × 0x240、0、`LEA EAX,[EDI+6]` 呼叫 memset（0x375C0）：圖塊區清 0 |
| 00013a0c-00013a0e | src/battle/btl_init.c:522 | 行為相同 | `XOR ESI,ESI` 後 `JMP 0x13A38` 先到測試，圖塊數是 0 時本體 0 次 |
| 00013a10-00013a1c | src/battle/btl_init.c:525-527 | 行為相同 | EDX = 0x53A5D 的值（每次從全域重讀），`MOV EBX,[EDX+EAX*4+6]`（第 i 項位移，dword）、`ADD EBX,EDX`：位移加圖塊表起點。32 位元加法，號性不影響結果 |
| 00013a1e-00013a34 | src/battle/btl_init.c:528-531 | 行為相同 | 推入 0x18（`TILE_SIZE`，目的列距）、ESI × 0x240 + EDI + 6（第 i 個圖塊的目的位址）、EBX，呼叫 fd2_tile_blit_24x24_passthrough（0x4DEDA，三個堆疊參數），`ADD ESP,0xC`。重建版只有 `MOV EAX,ESI` 的位置不同 |
| 00013a37-00013a3b | src/battle/btl_init.c:522 | 行為相同 | `INC ESI`；`CMP ESI,[ESP]`、`JL 0x13A10`：有號比較，src/ 兩邊都是 int |
| 00013a3d-00013a3f | src/battle/btl_init.c:534-535 | 行為相同 | `MOV EAX,EDI`：回傳新圖塊表的位址；`JMP 0x10C49`：共用結尾 fd2_noop_stub_c49（`ADD ESP,4` 釋放區域變數、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的結尾，指令相同、少一條 `JMP` |
