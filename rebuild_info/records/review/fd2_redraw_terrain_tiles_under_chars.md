# fd2_redraw_terrain_tiles_under_chars

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000129ec-000129ff | src/gfx/rndscene.c:375-384 | 行為相同 | `PUSH 0x28`／`CALL __CHK` 後推入 EBX、ESI、EDI、EBP，`SUB ESP,0x8` 配置兩個區域槽：框架 −0x18 是 `walk_phase`，−0x14 是編譯器暫存的 y − 1（src/ 沒有對應的變數）。EDI 是 `i`，歸零後先跳到 0x12A30 的測試，單位數為 0 或負時本體不執行。沒有參數與回傳值。重建版除了結尾，72 條指令與原版逐條相同。 |
| 00012a01-00012a2c | src/gfx/rndscene.c:404-406,410-411 | 行為相同 | `CMP EBP,0x1` 不等就跳到 0x12AB6；相等時 `SUB ESI,EBP`（EBP 為 1）得 x − 1，推入 y、x − 1 與 [0x53A49]（`data_fd2_graphics_work_area_ptr`）呼叫 `fd2_blit_animated_tile_at_pos`（0x12AC6），再以框架 −0x14 的 y − 1 呼叫一次，各以 `ADD ESP,0xc` 清參數。0x12A0D 起也由 `FACING_RIGHT` 的路徑（x + 1）共用，0x12A20 起的最後一次呼叫由 `FACING_DOWN`、`FACING_UP` 的路徑共用，是編譯器合併的相同尾段；src/ 每個分支各寫出自己的呼叫，座標與次序相同。 |
| 00012a2f-00012a36 | src/gfx/rndscene.c:384 | 行為相同 | `INC EDI` 後與 `data_fd2_battle_runtime_char_count`（0x53BEB，int32）比較，`JGE`（有號）成立就離開；src/ 是有號的 `i < count`，每輪重新讀全域。原版離開時跳到 0x10B46，借用另一個函式相同的結尾（`ADD ESP,0x8`、POP 四個暫存器、`RET`）；重建版跳到自己的結尾，執行的指令數相同。 |
| 00012a3c-00012a47 | src/gfx/rndscene.c:385-387 | 行為相同 | `fd2_check_char_is_flying(i)`（0x1F183），回傳的 EAX 不是 0 就跳到遞增；src/ 以 `!= 0` 測試 int 回傳值後 `continue`。 |
| 00012a49-00012a54 | src/gfx/rndscene.c:388-390 | 行為相同 | `fd2_check_char_is_dead(i)`（0x3453E），不是 0 就跳到遞增；在飛行檢查之後才呼叫，順序相同。 |
| 00012a56-00012a66 | src/gfx/rndscene.c:392 | 行為相同 | `i` × 0x50（`runtime_char` 的大小）加 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）。 |
| 00012a68-00012a77 | src/gfx/rndscene.c:393-396 | 行為相同 | 以 `MOVZX` 讀 +0 `pos_x`、+1 `pos_y`、+3 `facing`、+4 `walk_phase`，src/ 都是 uint8 欄位零擴展到 32 位元區域變數。四個值都在第一次繪製之前讀出，順序相同；`walk_phase` 存入框架 −0x18。 |
| 00012a7a-00012a87 | src/gfx/rndscene.c:398 | 行為相同 | `fd2_blit_animated_tile_at_pos`（工作區, x, y），由右到左推入，呼叫者清 0xC。 |
| 00012a8a-00012a9e | src/gfx/rndscene.c:399 | 行為相同 | `LEA EAX,[EBX-1]` 得 y − 1，存入框架 −0x14 後推入，呼叫（工作區, x, y − 1）。y 為 0 時是 −1，由 callee 的 `tile_y >= 0` 擋掉；兩邊傳的值相同。 |
| 00012aa1-00012aa5 | src/gfx/rndscene.c:401 | 行為相同 | `walk_phase` 與 0 比較，等於 0 就到下一個單位。 |
| 00012aa7-00012ab1 | src/gfx/rndscene.c:402-403 | 行為相同 | `facing` 為 0（`FACING_DOWN`）時 y 加 1，進入共用的呼叫：（工作區, x, y + 1）一次。 |
| 00012ab6-00012abd | src/gfx/rndscene.c:407-408 | 行為相同 | `facing` 為 2（`FACING_UP`）時 `SUB EBX,EBP`（EBP 為 2）得 y − 2，進入共用的呼叫：（工作區, x, y − 2）一次。 |
| 00012abf-00012ac1 | src/gfx/rndscene.c:409-411 | 行為相同 | 其他值（`FACING_RIGHT`，也包含 3 以外的任何值）推入 y、x 加 1，進入 0x12A0D 的兩次呼叫：（x + 1, y）與（x + 1, y − 1）；src/ 同樣放在最後的 `else`，沒有檢查 3。 |
