# fd2_scroll_static_bg_down_by_rows

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024d22-00024d2d | src/dialog/dialog.c:1120-1123 | 行為相同 | `PUSH 0x18`、`CALL 0x36CD7`（`__CHK`）後保存 EBX、ESI。沒有堆疊區域變數：ESI 是 `wrapped_rows`，迴圈中的 EBX 是 `row`。cdecl，一個堆疊參數，沒有回傳值。重建版整個函式 61 條指令與原版逐條相同 |
| 00024d2e-00024d33 | src/dialog/dialog.c:1125 | 行為相同 | `CMP dword ptr [ESP+0xc],0`、`JZ 0x24D41`：以 32 位元比較第 1 個參數（入口 ESP +4）；`STATIC_BG_SCROLL_RUN` 是 0，不等於 0 才進入 if。只比是否相等，不受號性影響 |
| 00024d35-00024d40 | src/dialog/dialog.c:1126-1128 | 行為相同 | 只讀參數的低 byte 存進 0x51A10（`data_fd2_graphics_static_bg_scroll_row_count`，uint8）後返回；`(uint8)rows` 保留截斷，參數是 0x100 的倍數時存入 0，兩邊相同 |
| 00024d41-00024d57 | src/dialog/dialog.c:1131 | 行為相同 | `MOVZX` 讀 0x51A10（無號），乘 0x138（`BATTLE_VIEW_PITCH`）推入，呼叫 0x36D16 `malloc`，`ADD ESP,4`，回傳值存 ESI；沒有檢查是否為 0，src/ 相同 |
| 00024d59-00024d83 | src/dialog/dialog.c:1132-1135 | 行為相同 | 由右到左推入長度 N × 0x138、來源 (0xC0 − N) × 0x138 + [0x53AFF]（`data_fd2_graphics_static_bg_buffer_ptr`）、目的 `malloc` 的回傳值（EAX），呼叫 0x373C4 `memmove`，`ADD ESP,0xC`。`BATTLE_VIEW_HEIGHT` 是 0xC0；存下底部 N 列 |
| 00024d86-00024d96 | src/dialog/dialog.c:1140 | 行為相同 | EBX = 0xBF − N，跳到 0x24DC5 先測試再執行；0xBF 是 `BATTLE_VIEW_HEIGHT - 1`。N 大於 0xBF 時初值為負，一次也不執行，兩邊相同 |
| 00024d98-00024dc1 | src/dialog/dialog.c:1141-1144 | 行為相同 | 推入長度 0x138（`BATTLE_VIEW_WIDTH`）、來源 `row` × 0x138 + [0x53AFF]、目的「來源 + N × 0x138」，呼叫 `memmove`：第 `row` 列搬到第 `row` + N 列。指標與 N 每圈重讀，src/ 同樣直接用兩個全域 |
| 00024dc4-00024dc7 | src/dialog/dialog.c:1140 | 行為相同 | `DEC EBX`、`TEST EBX,EBX`、`JGE 0x24D98`（有號）：`row` 是 int，由 0xBF − N 遞減到 0，共 0xC0 − N 次；由下往上搬，來源列還沒被覆寫 |
| 00024dc9-00024de3 | src/dialog/dialog.c:1147-1148 | 行為相同 | 長度 N × 0x138、來源 ESI、目的 [0x53AFF]：存下的 N 列放回第 0 列起，`memmove` 後 `ADD ESP,0xC` |
| 00024de6-00024dec | src/dialog/dialog.c:1149 | 行為相同 | 推入 ESI，呼叫 0x37416 `free`，`ADD ESP,4` |
| 00024def-00024df1 | src/dialog/dialog.c:1150 | 行為相同 | 還原 ESI、EBX 後 `RET`；參數由呼叫者清除 |
