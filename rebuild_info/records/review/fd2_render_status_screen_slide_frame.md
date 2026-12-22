# fd2_render_status_screen_slide_frame

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00018409-00018414 | src/anim/aniwalk.c:900-904 | 行為相同 | `PUSH 0x18`、`CALL 0x36CD7`（`__CHK`）與保存 EBX、ESI。四個 cdecl 堆疊參數，沒有區域變數：EBX 是 `frame_idx`，ESI 是 `workspace`，`src_buffer` 與 `bg_snapshot` 每次從堆疊讀。重建版 65 條指令與原版逐條相同 |
| 00018415-0001842c | src/anim/aniwalk.c:905 | 行為相同 | EBX = 入口 ESP+4、ESI = 入口 ESP+8；由右到左推入 0xFA00（`SCREEN_SIZE`）、入口 ESP+0x10 的 `bg_snapshot`（推入一次後的 [ESP+0x1C]）、`workspace`，呼叫 0x373C4 `memmove`，呼叫者清 0xC |
| 0001842f-00018432 | src/anim/aniwalk.c:910 | 行為相同 | EBX 與 6 比，`JL`（有號）跳到固定位置的那一邊；src/ 把 `frame_idx` 轉成 int，條件寫成 `>= 6`，區塊先後與原版相同 |
| 00018434-00018449 | src/anim/aniwalk.c:911-912 | 行為相同 | 推入入口 ESP+0xC 的 `src_buffer`、`workspace`，第 1 個引數 = 5 − (EBX × 0x10 − 0x60)：畫格 6 是 5，畫格 0xB 是 −75。乘法是 `SHL 4`，32 位元取低位，號性不影響結果 |
| 0001844b-00018450 | src/anim/aniwalk.c:913-914 | 行為相同 | 推入 `src_buffer`、`workspace` 與 5 |
| 00018452-00018457 | src/anim/aniwalk.c:910-915 | 行為相同 | 兩個分支共用的 `CALL 0x182AD`（`fd2_paint_status_panel_layer_left`）與 `ADD ESP,0xC`；每次呼叫都畫這個面板一次，回傳值不用 |
| 0001845a-00018462 | src/anim/aniwalk.c:917 | 行為相同 | EBX 與 9 比 `JGE`、與 2 比 `JLE`（都是有號），任一成立就跳到 0x1847B；落下去的是畫格 3～8 |
| 00018464-00018479 | src/anim/aniwalk.c:918-919 | 行為相同 | 推入 `src_buffer`、`workspace`，第 1 個引數 = 7 − (EBX × 0x10 − 0x30)：畫格 3 是 7，畫格 8 是 −73 |
| 0001847b-0001847e | src/anim/aniwalk.c:920 | 行為相同 | 再與 2 比，`JG`（有號）跳過右上面板：畫格 9 以上不畫，2 以下（含負值）畫在停住的位置 |
| 00018480-00018485 | src/anim/aniwalk.c:921 | 行為相同 | 推入 `src_buffer`、`workspace` 與 7 |
| 00018487-0001848c | src/anim/aniwalk.c:917-922 | 行為相同 | 兩個分支共用的 `CALL 0x18312`（`fd2_paint_status_panel_layer_right`）與 `ADD ESP,0xC` |
| 0001848f-00018492 | src/anim/aniwalk.c:924 | 行為相同 | EBX 與 6 比，`JGE`（有號）跳過下方面板 |
| 00018494-000184a7 | src/anim/aniwalk.c:925-927 | 行為相同 | 推入 `src_buffer`、`workspace`、EBX × 0x10 + 0x5E（畫格 0 是 94，畫格 5 是 174），呼叫 0x1839B `fd2_slide_panel_up_partial_step`，呼叫者清 0xC |
| 000184aa-000184b5 | src/anim/aniwalk.c:929 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、`workspace`、0xA0000（`SCREEN_BASE`），呼叫 0x373C4 `memmove`：整個工作緩衝區複製到畫面 |
| 000184ba-000184bf | src/anim/aniwalk.c:930 | 行為相同 | `ADD ESP,0xC`、還原 ESI、EBX、`RET`，不彈出參數；沒有設定回傳值，src/ 是 `void` |
