# fd2_render_circle_anim_row

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000219ad-000219bb | src/gfx/rndscene.c:1029-1040 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x14` 配置五個 dword 槽，沒有對齊的堆疊框架。重建版從序言到迴圈離開的 73 條指令與原版的助記符、暫存器與順序全部相同，只有兩個堆疊槽對調：原版 `run_length` 在 [ESP+0x8]、轉浮點用的整數暫存在 [ESP+0xC]，重建版相反；兩個槽的使用期間不重疊，也沒有位址傳出，不影響行為。[ESP+0x10] 兩邊都是 `half_width`。七個參數由堆疊傳入（入口 +4～+0x1C），呼叫者以 `ADD ESP,0x1C` 清除，沒有回傳值 |
| 000219be-000219ca | src/gfx/rndscene.c:1042 | 行為相同 | `cx` 載入 EDI、`r` 載入 EBP、`start_row` 載入 ESI 當 `row` 的初值，`JMP 0x21A19` 先跳到迴圈的測試，範圍是空的時候一次都不跑 |
| 000219cc-000219cc | src/gfx/rndscene.c:1057-1059 | 行為相同 | `left` >= 0 的路徑：`left_width`（EBX）= `half_width` |
| 000219d0-000219dc | src/gfx/rndscene.c:1060 | 行為相同 | `cx` + `half_width` 與 0x138（`BATTLE_VIEW_WIDTH`）以有號比較，`JL` 成立就用整個半寬；等於 0x138 時走裁切，結果同樣是 0x138 − cx。src/ 兩邊都是 int，`>=` 的常數就是 0x138 |
| 000219de-000219e5 | src/gfx/rndscene.c:1061 | 行為相同 | 裁切時 `right_width`（EDX）= 0x138 − `cx` |
| 000219e7-000219e7 | src/gfx/rndscene.c:1062-1064 | 行為相同 | 沒有越界時 `right_width` = `half_width` |
| 000219eb-000219ed | src/gfx/rndscene.c:1067 | 行為相同 | `run_length` = `left_width` + `right_width`，在算位址之前先存進堆疊。`cx` 在視窗內、`scale_num` 不小於 10 時至少是 1：嚴格在圓內的列 r² − dy² >= 1，半寬至少 1 |
| 000219f1-00021a05 | src/gfx/rndscene.c:1068 | 行為相同 | 讀 `data_fd2_graphics_work_area_ptr`（0x53A49），加 0x8088（`WORK_AREA_VIEW_OFFSET`），加 `row` × 0x1C8（`WORK_AREA_PITCH`，`IMUL` 取低 32 位元），再加 `left`；都是低 32 位元加法，次序不影響結果 |
| 00021a07-00021a15 | src/gfx/rndscene.c:1069 | 行為相同 | 由右到左推入 `run`、`run_length`、`palette_remap_src`，呼叫 fd2_apply_palette_remap_run（0x4DB9C，cdecl 三個參數，header 的 `modify` 是 EAX、EBX、ECX、EDX），`ADD ESP,0xC` 清除 |
| 00021a18-00021a1d | src/gfx/rndscene.c:1042 | 行為相同 | `row` 加 1 後與 `end_row` 以有號比較，`JGE` 離開。原版直接跳進 fd2_handle_tile_event_interaction 本體內 0x1951B 的結尾（`ADD ESP,0x14`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`），重建版的同一條 `JGE` 跳到自己函式末尾的同一組指令，執行的指令數相同 |
| 00021a23-00021a2b | src/gfx/rndscene.c:1043 | 行為相同 | `row` <= `cy` − `r`（有號，`JLE`）就跳回 0x21A18 做下一列 |
| 00021a2d-00021a35 | src/gfx/rndscene.c:1043-1045 | 行為相同 | `row` >= `cy` + `r`（有號，`JGE`）就跳回 0x21A18 做下一列 |
| 00021a37-00021a43 | src/gfx/rndscene.c:1050 | 行為相同 | `abs`（0x375E2）(`cy` − `row`)，結果留在 EAX 當 `dy` |
| 00021a46-00021a6f | src/gfx/rndscene.c:1051 | 行為相同 | `r` × `r` − `dy` × `dy` 以 32 位元有號整數算出，`FILD` 轉浮點，以 double 推入呼叫 `sqrt`（0x3C6FC），回傳的 double 由 EDX:EAX 存進堆疊再載入。src/ 在 math.h 之前定義 `__NO_MATH_OPS`，所以同樣是呼叫函式而不是內嵌指令 |
| 00021a72-00021a83 | src/gfx/rndscene.c:1051 | 行為相同 | 乘上 `FILD` 載入的 `scale_num`，除以 double 10.0（原版 0x501F0，`CIRCLE_ANIM_DIVISOR`），`__CHP`（0x377A4）向零取整後 `FISTP` 存成 int 的 `half_width`。src/ 寫 `(float)scale_num`，產生的仍是整數直接 `FILD`、沒有先捨入成 float，數值與原版相同 |
| 00021a87-00021a8f | src/gfx/rndscene.c:1053-1054 | 行為相同 | `left` = `cx` − `half_width`，有號 `JGE` 0 時跳到 0x219CC |
| 00021a95-00021a99 | src/gfx/rndscene.c:1055-1056 | 行為相同 | `left` < 0 時 `left` = 0、`left_width` = `cx`，跳到 0x219D0 接右端的比較 |
